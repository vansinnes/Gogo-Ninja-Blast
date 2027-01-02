# Paints art/Haunt.png, everything the undead Oni King calls up, and writes native/Haunt.h. The bones are solid shapes, lit
# and then drawn in a few flat colours. The sheet is drawn at twice the game's size.
# Run: python3 tools/draw_haunt.py . from the project folder, with NumPy and Pillow installed.
import sys, numpy as np
from PIL import Image, ImageDraw
R=sys.argv[1];W,H=2048,1400
sheet=np.zeros((H,W,4),np.uint8);tiles={}
def put(name,im,x,y):
    h,w=im.shape[:2];assert y+h<=H and x+w<=W and (sheet[max(y-2,0):y+h+2,max(x-2,0):x+w+2]==0).all(),name
    sheet[y:y+h,x:x+w]=im;tiles.setdefault(name,(x,y,w,h))
def vnoise(x,y,s):
    g=np.random.default_rng(s).random((64,64))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);G=lambda a,b:g[b%64,a%64]
    return (G(xi,yi)*(1-fx)+G(xi+1,yi)*fx)*(1-fy)+(G(xi,yi+1)*(1-fx)+G(xi+1,yi+1)*fx)*fy
FIRE=[(.16,(4,44,34,255)),(.3,(8,104,62,255)),(.47,(34,190,88,255)),(.66,(122,255,136,255)),(.84,(236,255,214,255))]
EDGE=[(.1,(4,40,34,255)),(.24,(8,112,66,255)),(.42,(48,222,104,255)),(.6,(150,255,160,255)),(.74,(244,255,230,255))]
def bands(v,pal):
    o=np.zeros(v.shape+(4,),np.uint8)
    for t,c in pal:o[v>=t]=c
    return o
# ---- solid shapes: the distance to them, y down, z towards the eye
L=lambda v:np.sqrt((v*v).sum(-1))
def ball(p,c,r):
    r=np.array(r,float)*np.ones(3);q=(p-c)/r;k=L(q);return k*(k-1)/np.maximum(L(q/r),1e-6)
def limb(p,a,b,r,s=None):
    a,b=np.array(a,float),np.array(b,float);s=r if s is None else s;t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1)
    return L(p-a-t[...,None]*(b-a))-(r+(s-r)*t)
def join(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def carve(a,b,k):return -join(-a,b,k)
def bone(p,a,b,r,knob=1.5):               # a shaft with a knuckle at each end
    d=limb(p,a,b,r);a,b=np.array(a,float),np.array(b,float)
    for c in(a,b):d=join(d,L(p-c)-r*knob,r*1.1)
    return d
def solid(shape,box,size,pal,light=(-.45,-.65,.6),far=3.,turn=0,rough=.12,seed=3,dark=None):
    w,h=size;X,Y=np.meshgrid(box[0]+(np.arange(w)+.5)/w*(box[2]-box[0]),box[1]+(np.arange(h)+.5)/h*(box[3]-box[1]))
    c,s=np.cos(turn),np.sin(turn);spin=lambda q:np.stack([q[...,0]*c-q[...,2]*s,q[...,1],q[...,0]*s+q[...,2]*c],-1)
    f=lambda q:shape(spin(q));z=np.full(X.shape,far);on=np.ones(X.shape,bool);hit=np.zeros(X.shape,bool)
    for _ in range(70):
        d=f(np.stack([X[on],Y[on],z[on]],-1));zz=z[on]-d*.85;z[on]=zz
        a=np.where(on);near=d<.004;gone=zz<-far
        hit[a[0][near],a[1][near]]=True;on[a[0][near|gone],a[1][near|gone]]=False
        if not on.any():break
    out=np.zeros((h,w,4),np.uint8);P=np.stack([X[hit],Y[hit],z[hit]],-1);e=.01
    if not len(P):return out
    n=np.stack([f(P+np.eye(3)[i]*e)-f(P-np.eye(3)[i]*e) for i in range(3)],-1);n/=np.maximum(L(n),1e-6)[:,None]
    l=np.array(light)/np.linalg.norm(light);open_=np.clip(.5+.5*f(P+n*.16)/.16,0,1)*np.clip(.4+.6*f(P+n*.4)/.4,0,1)
    v=(np.clip(n@l,0,1)*.78+.16*np.clip(n[:,2],0,1)+.5*np.clip(1-n[:,2],0,1)**3*np.clip(n[:,0]*2,0,1))*(.25+.75*open_)
    i,j=np.where(hit);v+=(vnoise(j/7,i/7,seed)*.6+vnoise(j/2.5,i/2.5,seed+1)*.4-.5)*rough*2
    if dark:v*=dark(P)
    k=np.clip((v*len(pal)*1.06).astype(int),0,len(pal)-1);out[i,j,:3]=np.array(pal)[k];out[i,j,3]=255
    # a dark line around it, which also parts bones that lie before others
    zf=np.where(hit,z,-9);edge=np.zeros_like(hit)
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
        m=np.roll(zf,(dy,dx),(0,1));edge|=hit&(zf-m<-.22)
    out[edge,:3]=np.array(pal[0]);ring=np.zeros_like(hit)
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):ring|=np.roll(hit,(dy,dx),(0,1))
    ring&=~hit;ring[[0,-1]]=False;ring[:,[0,-1]]=False;out[ring]=pal[0]+(255,);return out
SPIRIT=[(3,18,18),(5,34,30),(8,58,44),(14,92,60),(26,136,78),(58,188,100),(122,236,140),(204,255,196)]
OLD=[(10,12,16),(34,38,38),(64,66,58),(104,102,82),(146,142,110),(188,184,146),(224,222,186),(246,250,222)]
STONE=[(8,10,20),(18,22,36),(30,36,52),(44,52,68),(60,72,86),(84,98,106),(118,134,132),(160,178,164)]
def cranium(p):
    q=p.copy();q[...,0]=np.abs(q[...,0])
    d=ball(p,(0,-.2,-.05),(.93,.74,1.));d=join(d,limb(q,(0,.1,.9),(.72,-.1,.62),.15),.12)
    d=join(d,limb(q,(.82,.4,.42),(.42,.56,.74),.13,.16),.14);d=join(d,ball(q,(0,.72,.55),(.45,.42,.38)),.2)
    d=carve(d,ball(q,(1.16,.3,.35),(.36,.42,.5)),.12)
    m=q-np.array((.4,.3,.95));a=.42;r=np.stack([m[...,0]*np.cos(a)+m[...,1]*np.sin(a),-m[...,0]*np.sin(a)+m[...,1]*np.cos(a),m[...,2]],-1)
    d=carve(d,ball(r,(0,0,0),(.32,.25,.8)),.03);d=carve(d,limb(q,(0,.52,1.1),(.11,.74,1.05),.07,.13),.02)
    for i in range(5):
        x=.06+i*.108;d=np.minimum(d,limb(q,(x,.98,.84-.9*x*x),(x,1.16-.03*i,.86-.9*x*x),.055,.046))
    crack=np.minimum(limb(p,(.34,-.85,.5),(.22,-.6,.85),.018),np.minimum(limb(p,(.22,-.6,.85),(.38,-.42,.95),.018),limb(p,(.38,-.42,.95),(.3,-.22,1.),.014)))
    return carve(d,crack-.012,.02)
def jaw(p):
    q=p.copy();q[...,0]=np.abs(q[...,0]);d=limb(q,(.78,.42,.05),(.66,1.1,.3),.12,.13)
    d=join(d,limb(q,(.66,1.1,.3),(.3,1.48,.72),.13,.15),.08);d=join(d,limb(q,(.3,1.48,.72),(0,1.53,.8),.16),.08)
    for i in range(5):
        x=.055+i*.108;d=np.minimum(d,limb(q,(x,1.36-.03*i,.86-.9*x*x),(x,1.22,.86-.9*x*x),.055,.045))
    return d
def skull(p):return np.minimum(cranium(p),jaw(p-np.array((0,-.02,0))))
def fingers(p,spread,curl,reach=1.,up=1):  # a hand, its fingers towards -y; curl bends them to the eye
    d=np.full(p.shape[:-1],9.)
    for i,(x,l,a) in enumerate(((-.36,.86,-.34),(-.13,1.02,-.1),(.12,.98,.12),(.35,.8,.36))):
        at=np.array((x*.5,.16,0));t=a*spread;to=np.array((x,-.42,.06));d=np.minimum(d,bone(p,at,to,.062))
        bend=.25*curl
        for s in(.46,.36,.3):
            v=np.array((np.sin(t)*np.cos(bend),-np.cos(t)*np.cos(bend),np.sin(bend)));end=to+v*s*l*reach
            d=np.minimum(d,bone(p,to+v*.03,end,.056,1.4) if s>.3 else limb(p,to,end+v*.05,.062,.012));to=end;bend+=.62*curl
    at=np.array((-.2,.16,.05));to=np.array((-.56,-.1,.2));d=np.minimum(d,bone(p,at,to,.06));end=to+np.array((-.2*spread,-.36,.16*curl));d=np.minimum(d,bone(p,to,end,.056))
    d=np.minimum(d,limb(p,end,end+np.array((.02,-.32,.2*curl)),.06,.012))
    for c in((-.16,.3,0),(.02,.28,.05),(.18,.3,0),(-.08,.42,.03),(.1,.43,.03)):d=join(d,ball(p,c,.1),.04)
    return d
def arm(p,long):
    return np.minimum(bone(p,(-.11,.58,0),(-.15,long,0),.085,1.35),bone(p,(.13,.58,-.04),(.15,long,-.04),.07,1.35))

# ---- fire, souls and blades
for f in range(6):
    w,h=88,128;Y,X=np.mgrid[0:h,0:w].astype(float);X=X/2;Y=Y/2;t=(64-.5-Y)/64
    sway=(vnoise(t*3-f*.5+9,t*0+2,5)-.5)*22*t;half=17*np.sin(np.pi*np.clip(t*.86+.14,0,1))**.8*(1-t*.55)
    d=np.abs(X-21.5-sway)/np.maximum(half,.5);n=vnoise(X/7,Y/9+f*1.15,21);v=(1-d)*1.25-t*.55+(n-.5)*.9*t**.5;v[(X<1)|(X>42)]=0
    put('GhostFire',bands(np.clip(v,0,1),FIRE),f*92,0)
for f in range(4):
    w,h=112,72;Y,X=np.mgrid[0:h,0:w].astype(float);u=(80-X)/80
    wob=(vnoise(X/15+f*4.1,Y*0+f,3)-.5)*20*np.clip(u,0,1);half=30*np.clip(1-np.maximum(u,0),0,1)**.55*np.where(X>80,np.sqrt(np.clip(1-((X-80)/31)**2,0,1)),1)
    d=np.abs(Y-36-wob)/np.maximum(half,.5);n=vnoise(X/10+f*3.7,Y/5,11+f);im=bands(np.clip((1-d)*1.1+(n-.5)*.8*(d>.25),0,.8),FIRE)
    gap=(0,.1,.2,.1)[f];shape=lambda p:np.minimum(cranium(p),jaw(p-np.array((0,gap,0))))
    s=solid(shape,(-1.15,-1.3,1.15,1.75),(46,61),OLD,turn=-.75);a=s[...,3]>0
    at=im[5:66,58:104];at[a]=s[a]
    for x,y in((78,39),(92,38)):
        r=np.hypot(X-x,(Y-y)*1.2);im[r<4.6]=(20,140,70,255);im[r<3.2]=(122,255,136,255);im[r<1.7]=(240,255,220,255)
    put('SoulArt',im,f*116,132)
for f in range(3):                        # the low wave runs over the ground, its front on the right
    w,h=170,84;Y,X=np.mgrid[0:h,0:w].astype(float);u=X/(w-1);top=10+62*(1-np.clip(u/.84,0,1)**1.7)*1.
    crest=h-8-66*np.clip(u/.8,0,1)**1.4*np.sqrt(np.clip((1-u)/.2,0,1));n=vnoise(X/17-f*2.3,Y/8,31+f);n2=vnoise(X/6-f*4,Y/4,41+f)
    v=(Y-crest)/30;v=np.where(Y<crest,v*3.2,np.exp(-np.clip((Y-crest)/34,0,9)*1.2)*.95)+.08+(n-.5)*.62+(n2-.5)*.3
    v[u>.985]=0;v*=np.clip(u*5,0,1);put('LowWave',bands(np.clip(v,0,1),EDGE),f*174,208)
for f in range(3):                        # the high one is a hanging crescent
    w,h=120,260;Y,X=np.mgrid[0:h,0:w].astype(float);y=(Y-130)/128;front=116-74*y*y-20*np.abs(y)**6;thick=46*np.clip(1-y*y,0,1)**.8
    u=(front-X)/np.maximum(thick,.5);n=vnoise(X/12-f*3,Y/20,51+f);n2=vnoise(X/5-f*5,Y/9,61+f)
    v=np.where(u<0,0,1.08-u*.95)+((n-.5)*.9+(n2-.5)*.4)*np.clip(u,0,1);v[(np.abs(y)>=.99)|(u>1.5)]=0
    put('HighWave',bands(np.clip(v,0,1),EDGE),530+f*124,208)
w=h=192;Y,X=np.mgrid[0:h,0:w].astype(float);r=np.hypot(X-95.5,Y-95.5)/94;a=np.arctan2(Y-95.5,X-95.5)
n=vnoise((a+4)*6,r*9,51);v=(1-np.abs(r-.88)/.1)+(n-.5)*.9*(r<.9);v[(r>.99)|(r<.55)]=0;v=np.where(np.abs(r-.95)<.012,1,v)
put('GhostRing',bands(np.clip(v,0,1)*.9,EDGE),910,208)
for f in range(4):                        # a column of ghost fire
    w,h=180,640;Y,X=np.mgrid[0:h,0:w].astype(float);wob=(vnoise(Y/46+f*2.9,Y*0+f,71)-.5)*26
    half=52+22*(vnoise(Y/30+f*3.3,Y*0,72)-.5)+26*np.clip((Y-560)/80,0,1);d=np.abs(X-90-wob*(1-Y/h))/half
    n=vnoise(X/11,Y/34+f*3.1,73);n2=vnoise(X/5,Y/15+f*5.7,74);put('PillarArt',bands(np.clip((1-d)*.95+(n-.5)*.9+(n2-.5)*.35,0,1)*(d<1.35),EDGE),1120+f*184,0)
# ---- hands out of the ground: open, then closed
for f,(s,c) in enumerate(((1.25,.15),(.75,.8),(.35,1.35))):
    put('GraveHand',solid(lambda p:np.minimum(fingers(p,s,c),arm(p,2.6)),(-.95,-1.75,.95,1.95),(108,210),OLD,seed=5),f*112,472)
# ---- graves
def slab(p,c,r,k=.06):q=np.abs(p-np.array(c))-np.array(r)+k;return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-k
def tilt(p,a):c,s=np.cos(a),np.sin(a);return np.stack([p[...,0]*c-p[...,1]*s,p[...,0]*s+p[...,1]*c,p[...,2]],-1)
def writing(im,x,y0,y1,seed,c):           # worn letters, with light in them
    r=np.random.default_rng(seed);d=Image.fromarray(im);g=ImageDraw.Draw(d)
    for y in range(y0,y1,11):
        for _ in range(4):
            a,b=x+r.integers(-5,6),y+r.integers(0,8);g.line((a,b)+((a+r.integers(3,7),b) if r.random()<.55 else (a,b+r.integers(2,6))),fill=c)
    return np.array(d)
g1=lambda p:np.minimum(np.minimum(slab(tilt(p,.05),(0,-.35,0),(.34,1.05,.28)),slab(p,(0,.82,.05),(.55,.16,.45))),slab(p,(0,1.1,.05),(.72,.18,.55)))
g2=lambda p:np.minimum(carve(slab(tilt(p,-.12),(0,-.05,0),(.5,.95,.24),.2),limb(p,(.25,-1.2,.3),(.75,-.55,.3),.2),.03),slab(p,(0,1.1,.05),(.8,.18,.55)))
def g3(p):                                # a stone lantern
    d=np.minimum(slab(p,(0,1.14,0),(.5,.14,.45)),limb(p,(0,1,0),(0,.1,0),.15));d=np.minimum(d,slab(p,(0,0,0),(.44,.1,.4)))
    d=np.minimum(d,carve(slab(p,(0,-.36,0),(.32,.28,.3)),slab(p,(0,-.36,.3),(.17,.17,.3)),.02))
    roof=np.maximum(slab(p,(0,-.76,0),(.66,.16,.55)),(np.abs(p[...,0])*.55-p[...,1]-1.)*-.8*0+(-p[...,1]-.95+np.abs(p[...,0])*.42)*.9);return np.minimum(np.minimum(d,roof),ball(p,(0,-1.02,0),(.13,.17,.13)))
g4=lambda p:np.minimum.reduce([slab(tilt(p,a),(x,-.1,z),(.085,1.35,.05),.02) for x,a,z in((-.42,.1,0),(-.12,-.03,.1),(.2,-.1,0),(.5,-.2,.08))])
for i,(g,b) in enumerate(((g1,(-.95,-1.5,.95,1.3)),(g2,(-.95,-1.3,.95,1.3)),(g3,(-.95,-1.3,.95,1.3)),(g4,(-.95,-1.5,.95,1.3)))):
    im=solid(g,b,(92,int(92/1.9*(b[3]-b[1]))),STONE,seed=20+i,rough=.16)
    if i<2:im=writing(im,46 if i==0 else 42,34+i*8,84,i,(70,214,112,255))
    if i==2:
        m=im[...,3]>0;Y,X=np.mgrid[0:im.shape[0],0:92];r=np.hypot(X-46,Y-45);im[(r<9)&m]=(30,150,80,255);im[(r<6)&m]=(122,255,136,255);im[(r<3)&m]=(236,255,214,255)
    put(f'Grave{i}',im,350+i*100,472)
# ---- the giant behind the shrine
def hollow(p):                            # no light reaches into its eyes and nose
    x=np.abs(p[:,0]);a=.42;u,v=x-.4,p[:,1]-.3;e=np.hypot((u*np.cos(a)+v*np.sin(a))/.32,(-u*np.sin(a)+v*np.cos(a))/.25)
    k=np.hypot((x-.075)/.1,(p[:,1]-.68)/.2);return np.where((e<.93)|(k<.8),.0,1.)
def horned(p):
    q=p.copy();q[...,0]=np.abs(q[...,0]);d=cranium(p);t=np.linspace(0,1,9);c=np.stack([.55+1.1*t-.45*t**3,-.55+.05*t-1.25*t**2.2,.35-.1*t],-1)
    for i in range(8):d=join(d,limb(q,c[i],c[i+1],.2*(1-t[i])+.015,.2*(1-t[i+1])+.015),.03)
    return d
SX=250                                    # sheet pixels to one of its units
im=solid(horned,(-1.42,-1.85,1.42,1.3),(int(2.84*SX*.78),int(3.15*SX*.78)),SPIRIT,dark=hollow,light=(-.2,-.5,.9),rough=.14,seed=8)
Y,X=np.mgrid[0:im.shape[0],0:im.shape[1]];x=np.abs(-1.42+(X+.5)/im.shape[1]*2.84)-.4;y=-1.85+(Y+.5)/im.shape[0]*3.15-.3;a=.42
im[(np.hypot((x*np.cos(a)+y*np.sin(a))/.32,(-x*np.sin(a)+y*np.cos(a))/.25)<1)&(im[...,3]==0)]=(3,18,18,255)
put('GiantSkull',im,0,700)
put('GiantJaw',solid(jaw,(-1.05,.25,1.05,1.75),(int(2.1*SX*.78),int(1.5*SX*.78)),SPIRIT,light=(-.2,-.3,.95),rough=.14,seed=9),560,700)
def chest(p):
    q=p.copy();q[...,0]=np.abs(q[...,0]);d=np.full(p.shape[:-1],9.)
    for i in range(6):d=np.minimum(d,ball(p,(0,.1+i*.3,-.05),(.17,.13,.2)))
    d=np.minimum(d,bone(q,(.12,.1,.3),(1.75,-.12,.1),.1,1.5));d=np.minimum(d,bone(q,(1.85,-.02,0),(2.15,1.9,.1),.16,1.45))
    for i in range(4):
        y=.42+i*.38;w=(1.05,1.3,1.38,1.3)[i]
        pts=[(.1,y-.1,-.1),(w*.6,y-.16,.2),(w,y+.08,.3),(w*.86,y+.34,.5),(w*.4,y+.42,.62)]
        c=np.array(pts);t=np.linspace(0,1,13);s=np.linspace(0,1,5);basis=[1,4,6,4,1]
        pts=sum(basis[k]*(1-t)[:,None]**(4-k)*t[:,None]**k*(c[k]*(1 if k in(0,4) else np.array((1.22,1,1)))) for k in range(5))
        for a,b in zip(pts,pts[1:]):d=np.minimum(d,limb(q,a,b,.075))
    return d
put('GiantChest',solid(chest,(-2.4,-.35,2.4,1.45),(960,360),SPIRIT,light=(-.2,-.6,.8),rough=.14,seed=10),980,720)
# its hand comes down, so it hangs with the fingers at the bottom
im=solid(lambda p:np.minimum(fingers(p,.95,.55),arm(p,3.4)),(-1.05,-1.72,1.05,3.1),(300,688),SPIRIT,light=(.3,.6,.75),rough=.14,seed=12)
put('GiantHand',np.rot90(im),980,1090)    # lies on its back: turn it by a quarter to hang down
n=max(y+h for x,y,w,h in tiles.values())+2;Image.fromarray(sheet[:min(n,H)]).save(R+'/art/Haunt.png',optimize=True)
out=['#pragma once','#include "Sprites.h"','namespace blast {','// What the undead Oni King calls up, regions of art/Haunt.png. The sheet is drawn at twice the game\'s size.',
 '// undeadSheet and hauntSheet are the indices of art/Undead.png and art/Haunt.png in the ART list in main.gd.',
 '// Written by tools/draw_haunt.py. Frames of GhostFire, SoulArt, LowWave, HighWave, PillarArt and GraveHand are a step apart.',
 'inline constexpr int undeadSheet = 12, hauntSheet = 13;']
out+=[f"inline constexpr Tile {k} = {{{', '.join(map(str,v))}}};" for k,v in tiles.items()]
out+=['inline constexpr int fireStep = 92, soulStep = 116, lowStep = 174, highStep = 124, pillarStep = 184, graveStep = 112;','}']
open(R+'/native/Haunt.h','w').write('\n'.join(out)+'\n');print('\n'.join(out))
