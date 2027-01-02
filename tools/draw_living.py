# Paints art/Living.png at twice the game's size, for the regions in native/Living.h, and writes audio/Cue20.wav to Cue24.wav.
# Run: python3 tools/draw_living.py . from the project folder, with NumPy and Pillow installed.
import numpy as np, wave, sys
from PIL import Image, ImageDraw
R=sys.argv[1]; rng=np.random.default_rng(20)
NAVY=(6,9,33)
def vnoise(x,y,s):
    g=np.random.default_rng(s).random((64,64))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);G=lambda a,b:g[b%64,a%64]
    return (G(xi,yi)*(1-fx)+G(xi+1,yi)*fx)*(1-fy)+(G(xi,yi+1)*(1-fx)+G(xi+1,yi+1)*fx)*fy
def rgb(h):return tuple(int(h[i:i+2],16) for i in(0,2,4))
def pal(s):return [rgb(h) for h in s.split()]
def grid(w,h):
    Y,X=np.mgrid[0:h,0:w].astype(float);return X,Y
def blank(w,h):return np.zeros((h,w,4),np.uint8)
def paint(im,m,c):im[m,:3]=c;im[m,3]=255
def tone(im,m,v,p):
    # v from 0 to 1 picks a tone of the palette p, dark to light
    k=np.clip((v*len(p)).astype(int),0,len(p)-1)
    for i,c in enumerate(p):paint(im,m&(k==i),c)
def poly(w,h,pts):
    i=Image.new('1',(w,h));ImageDraw.Draw(i).polygon([tuple(p) for p in pts],fill=1);return np.array(i)
def grow(m):
    o=m.copy();o[1:]|=m[:-1];o[:-1]|=m[1:];o[:,1:]|=m[:,:-1];o[:,:-1]|=m[:,1:];return o
def outline(im,c=NAVY):
    m=im[...,3]>0;paint(im,grow(m)&~m,c);return im
def dist(X,Y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/max(dx*dx+dy*dy,1e-6),0,1)
    return np.hypot(X-a[0]-t*dx,Y-a[1]-t*dy),t
W,H=1040,652
sheet=np.zeros((H,W,4),np.uint8);tiles={}
def put(name,im,x,y):
    h,w=im.shape[:2];assert (sheet[y:y+h,x:x+w]==0).all() and y+h<=H and x+w<=W,name
    sheet[y:y+h,x:x+w]=im;tiles.setdefault(name,(x,y,w,h))

# ---- lightning
BOLT=[(.0,(66,40,170)),(.2,(84,104,250)),(.42,(124,218,255)),(.62,(206,248,255)),(.74,(255,255,255))]
def bands(v,p):
    o=np.zeros(v.shape+(4,),np.uint8)
    for t,c in p:paint(o,v>t,c)
    return o
def jag(a,b,step,bend,g):
    # a crooked line from a to b: uneven steps, each thrown to the other side
    a=np.array(a,float);b=np.array(b,float);n=max(2,int(np.hypot(*(b-a))/step));d=(b-a)/np.hypot(*(b-a));p=np.array([-d[1],d[0]])
    t=np.sort(np.concatenate(([0,1],(np.arange(1,n)+g.uniform(-.36,.36,n-1))/n)));side=g.choice([-1,1]);o=[a]
    for k in t[1:-1]:
        o.append(a+(b-a)*k+p*side*g.uniform(.35,1)*bend);side*=-1 if g.random()<.82 else 1
    return o+[b]
def strand(v,X,Y,path,w0,w1):
    n=len(path)-1
    for i in range(n):
        d,t=dist(X,Y,path[i],path[i+1]);w=w0+(w1-w0)*(i+t)/n
        np.maximum(v,1-d/np.maximum(w,.1),out=v)
def sparks(v,g,pts,X,Y):
    for x,y,r in pts:   # four-pointed sparks
        dx,dy=np.abs(X-round(x)),np.abs(Y-round(y));np.maximum(v,1-(dx+dy+2.2*np.minimum(dx,dy))/r,out=v)
for f in range(4):
    w,h=128,480;X,Y=grid(w,h);v=np.full((h,w),-1.);g=np.random.default_rng((305,316,327,338)[f])
    # the bolt wanders in a few long strides, each broken into short crooked steps
    way=[((66,48,84,58)[f],-10)]+[((40,86,52,82,47),(74,36,70,42,78),(50,80,38,68,84),(86,58,90,50,72))[f][i]+g.uniform(-5,5) for i in range(5)]+[63.5]
    way=[way[0]]+[(way[i],80*i+g.uniform(-13,13)) for i in range(1,6)]+[(63.5,479)];main=[np.array(way[0],float)];ends=[]
    for i in range(6):main+=jag(way[i],way[i+1],18,(9,11,12,11,10,7)[i],g)[1:];ends.append(len(main)-1)
    wide=g.uniform(5.2,8.2,len(main));wide[-1]=8
    for i in range(len(main)-1):
        d,t=dist(X,Y,main[i],main[i+1]);np.maximum(v,1-d/(wide[i]+(wide[i+1]-wide[i])*t),out=v)
    for k in range(5):   # forks leave at the outside of a bend, so they never cross the bolt again
        if (f,k) in((1,0),(2,3)):continue
        i=ends[k];p=main[i];s=1 if p[0]>63 else -1;room=(122-p[0]) if s>0 else p[0]-5
        far=(p[0]+s*min(room,g.uniform(28,54)),min(p[1]+g.uniform(44,92),470));fork=jag(p,far,13,5.5,g);strand(v,X,Y,fork,4.8,1.3)
        if len(fork)>4:
            q=fork[2];strand(v,X,Y,jag(q,(q[0]-s*g.uniform(-3,5),min(q[1]+g.uniform(34,52),474)),10,3.5,g),3.1,1.1)
            q=fork[-3];strand(v,X,Y,jag(q,(np.clip(q[0]+s*g.uniform(12,20),4,123),q[1]+g.uniform(2,14)),8,2.5,g),2.5,1)
    v[:,:1]=v[:,-1:]=-1
    put('BoltArt',bands(v,BOLT),f*132,0)
# where it lands
for f in range(3):
    w,h=160,112;X,Y=grid(w,h);g=np.random.default_rng(410+f);v=np.full((h,w),-1.);cx=79.5;cy=109
    a=np.arctan2(cy-Y,X-cx);r=np.hypot(X-cx,(Y-cy)*1.0)
    for k in range((13,12,0)[f]):   # the splash: a crown of blades, some long, some short
        n=(13,12,1)[f];th=np.pi*(k+.5+g.uniform(-.38,.38))/n;up=np.sin(th);L=(40+40*up if f==0 else 52+40*up)*(g.uniform(.4,.65) if k%2 else g.uniform(.85,1.1));wd=g.uniform(5,9)*(1-.2*f)
        base=6 if f==0 else L*.38;q=np.array([np.cos(th),-np.sin(th)]);b=q*base+(cx,cy);e=q*L+(cx,cy);side=np.array([-q[1],q[0]])*g.uniform(-4,4)
        for a0,a1,w0,w1 in((b,(b+e)/2+side,1 if f==0 else .35,.62),((b+e)/2+side,e,.62,.05)):
            d,t=dist(X,Y,a0,a1);np.maximum(v,1-d/np.maximum(wd*(w0+(w1-w0)*t),.3),out=v)
    if f==0:np.maximum(v,1.4-np.hypot((X-cx)/36,(Y-cy)/32)*1.3+.12*(vnoise(a*5+9,r*0,55)-.5),out=v)
    if f==1:np.maximum(v,1-np.hypot((X-cx)/40,(Y-cy-2)/15)**2*1.05,out=v)
    for s in(-1,1):   # the charge runs out along the ground, and leaps from it
        L=(54,77,76)[f];strand(v,X,Y,jag((cx+s*(0,8,26)[f],cy),(cx+s*L,cy-1),12,(2,3.5,4)[f],g),(6,5,3.4)[f],1.2)
        if f:
            x=cx+s*(38,52)[f-1];strand(v,X,Y,jag((x,cy),(x+s*g.uniform(14,20),cy-(40,30)[f-1]),10,5,g),3.6,1)
            x=cx+s*(20,30)[f-1];strand(v,X,Y,jag((x,cy),(x+s*g.uniform(2,8),cy-(24,20)[f-1]),8,3.5,g),2.8,1)
    if f==2:
        for k in range(8):   # what is left of the blades
            th=np.pi*(k+.5)/8+g.uniform(-.15,.15);r0=g.uniform(40,62);r1=r0+g.uniform(12,30);q=np.array([np.cos(th),-np.sin(th)])
            strand(v,X,Y,jag(q*r0+(cx,cy),q*r1+(cx,cy),9,2.5,g),2.5,1.2)
        np.maximum(v,.7-np.hypot((X-cx)/32,(Y-cy-2)/8)**2*.7,out=v)
    pts=[]
    for k in range((9,15,16)[f]):
        th=g.uniform(.12,.88)*np.pi;q=(g.uniform(52,76),g.uniform(66,92),g.uniform(56,96))[f]
        pts.append((np.clip(cx+np.cos(th)*q,6,153),max(cy-np.sin(th)*q*.95,6),g.choice([3,4,6 if f else 5])))
    sparks(v,g,pts,X,Y);put('StrikeArt',bands(v,BOLT),540+f*164,212)
# crackling charge
for f in range(6):
    w=h=64;X,Y=grid(w,h);g=np.random.default_rng(520+f);v=np.full((h,w),-1.);c=31.5;turn=f*2.4
    for k in range(3):   # arcs leaping around a ring
        a0=turn+k*2.1+g.uniform(-.3,.3);a1=a0+g.uniform(1.1,1.9);q0,q1=g.uniform(17,26,2);n=6
        p=[(c+np.cos(a0+(a1-a0)*i/n)*(q0+(q1-q0)*i/n+(0 if i in(0,n) else (-1)**i*g.uniform(1.5,4.5))),c+np.sin(a0+(a1-a0)*i/n)*(q0+(q1-q0)*i/n+(0 if i in(0,n) else (-1)**i*g.uniform(1.5,4.5)))) for i in range(n+1)]
        strand(v,X,Y,p,2.,3.1);q=p[g.integers(2,5)];an=np.arctan2(q[1]-c,q[0]-c)+g.uniform(-.5,.5)
        strand(v,X,Y,jag(q,(c+np.cos(an)*30,c+np.sin(an)*30) if k%2 else (c+np.cos(an)*6,c+np.sin(an)*6),6,2.5,g),2.5,1)
        sparks(v,g,[(p[-1][0],p[-1][1],6)],X,Y)
    an=turn*1.7+1;strand(v,X,Y,jag((c+np.cos(an)*14,c+np.sin(an)*14),(c-np.cos(an)*13,c-np.sin(an)*13),7,4,g),1.4,3)
    sparks(v,g,[(c+np.cos(a)*q,c+np.sin(a)*q,3) for a,q in zip(g.uniform(0,6.3,3),g.uniform(12,28,3))],X,Y)
    v[0]=v[-1]=-1;v[:,0]=v[:,-1]=-1;put('SparkArt',bands(v,BOLT),540+f*68,330)

# ---- the lantern post
RED=pal('3a0a24 6c0f30 a3182f d62a38 f4534a ff9a78');WOOD=pal('1c1230 33203f 4d2f4c 6d4256 94606a');IRON=pal('0c0f2a 1a2147 2e3a68 52639c 8fb4e4')
GOLD=pal('5c2c28 a8612c e8a53a ffdf7c');STONE=pal('1b1b40 2f3060 484a80 6266a2 7f93cc 8fe6f4')
def post():
    w,h=112,208;X,Y=grid(w,h);im=blank(w,h);n=vnoise(X/1.3,Y/17,61);n2=vnoise(X/5,Y/5,62);px0,px1=17,36
    def bar(x0,y0,x1,y1,v,p):m=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1);tone(im,m,v,p)
    # curved brace under the arm, behind the post and the arm
    for i in range(46):
        t=i/45;bx,by=36+34*t,58-38*t**.62;m=np.hypot(X-bx,Y-by)<5.1;tone(im,m,np.clip(.62-(Y-by+(X-bx)*.5)/11+(n2-.5)*.25,0,.99),WOOD)
    b=im.copy();outline(b);im[:]=b
    # the shaft, lit from the left, with a warm edge towards the lantern
    u=(X-px0)/(px1-px0);v=np.select([u<.07,u<.17,u<.34,u<.62,u<.86],[.55,.93,.72,.55,.37],.2)+(n-.5)*.24
    v-=.22*np.clip((26-Y)/12,0,1)+.12*np.clip((Y-130)/50,0,1)
    bar(px0,8,px1,182,np.clip(v,0,.99),RED);m=(X==px1)&(Y>34)&(Y<112);paint(im,m,RED[3]);paint(im,m&(Y>46)&(Y<84),RED[4])
    for x,y0,y1 in((23,92,112),(28,40,61),(30,120,150),(24,140,158),(33,66,80)):paint(im,(X==x)&(Y>=y0)&(Y<=y1),RED[1])
    def band(y0,y1,p,rim):   # a metal sleeve round the shaft
        q=np.select([u<.0,u<.14,u<.3,u<.66],[.5,.9,.7,.5],.25);bar(px0-2,y0,px1+2,y1,q,p)
        bar(px0-2,y0,px1+2,y0,np.select([u<.3,u<.7],[.99,.7],.45),rim);bar(px0-2,y1,px1+2,y1,np.select([u<.3,u<.7],[.7,.5],.3),rim)
        for y in(y0-1,y1+1):paint(im,(X>=px0-2)&(X<=px1+2)&(Y==y),NAVY)
    band(36,47,IRON,GOLD);band(160,178,IRON,GOLD)
    for y in(41,166,172):   # studs
        for x in(21,27,32):paint(im,(np.abs(X-x-.5)<1)&(np.abs(Y-y-.5)<1),GOLD[2]);im[y,x,:3]=GOLD[3]
    # paper charm tied to the shaft
    c=(X>=21)&(X<=31)&(Y>=66)&(Y<=90);paint(im,grow(c),NAVY);tone(im,c,.9-.35*(X>28)-.3*(Y>86),pal('8c7f9c c9bccb f6ecd8'))
    for j,row in enumerate(('....#....','....#....','#########','....#....','.#######.','.........','.#######.','.#.....#.','.#.....#.','.#######.')):   # "luck"
        for i,q in enumerate(row):
            if q=='#':im[70+j,22+i,:3]=(178,26,50)
    paint(im,c&(Y>=84)&(Y<=85),(178,26,50));paint(im,c&(Y==67),(178,26,50))
    # the arm
    y0,y1=4,14;t=(Y-y0)/(y1-y0);g=vnoise(X/15,Y/1.4,63)
    arm=(X>=4)&(X<=107)&(Y>=y0)&(Y<=y1);tone(im,arm,np.clip(np.select([t<.1,t<.35,t<.75],[.97,.68,.48],.2)+(g-.5)*.3*(t>.1),0,.99),WOOD)
    paint(im,grow(arm)&~arm,NAVY);paint(im,arm&(Y==y0+2)&(X>13)&(X<93),GOLD[2]);paint(im,arm&(Y==y0+2)&(X>13)&(X<93)&(vnoise(X/6,Y*0,64)>.62),GOLD[3]);paint(im,arm&(Y==y0+3)&(X>13)&(X<93),GOLD[0])
    for x0,x1 in((4,12),(94,107)):   # iron caps at both ends
        m=(X>=x0)&(X<=x1)&(Y>=y0-1)&(Y<=y1+1);tone(im,m,np.select([Y<y0,Y<y0+3,Y<y0+7,Y<y0+10],[.99,.75,.5,.35],.15),IRON)
        for x in(x0,x1):paint(im,m&(X==x),GOLD[2] if x==x0 else GOLD[1])
        paint(im,(X>=x0-1)&(X<=x1+1)&(Y>=y0-2)&(Y<=y1+2)&~m,NAVY)
        cx=(x0+x1)//2;paint(im,(np.abs(X-cx-.5)<1)&(np.abs(Y-y0-4.5)<1),GOLD[2]);im[y0+4,cx,:3]=GOLD[3]
    # cap over the shaft
    m=(X>=px0-3)&(X<=px1+3)&(Y>=1)&(Y<=17);q=(X-px0+3)/(px1-px0+6)
    tone(im,m,np.select([Y<2,q<.1,q<.4,q<.75],[.95,.85,.6,.45],.2)-.15*(Y>12),IRON);paint(im,grow(m)&~m,NAVY)
    c=np.hypot(X-26.5,Y-9.5);paint(im,c<5.2,GOLD[1]);paint(im,(c<5.2)&(Y<9),GOLD[2]);paint(im,c<3.4,NAVY);paint(im,(c<2)|((np.hypot(X-25.5,Y-8.5)<1)),GOLD[3])
    # the hook, its bend at (100, 18)
    k=((np.abs(X-100)<1.6)&(Y>=15)&(Y<=17))|((np.abs(np.hypot(X-100,Y-20.5)-3)<1.1)&~((X<99)&(Y<20)))
    paint(im,grow(k)&(Y>y1+2),NAVY);tone(im,k&(Y>y1+1),.99-(Y-15)/16-.2*(X>100),IRON[1:])
    # stone foot, two courses, as under the temple gate
    def course(x0,x1,y0,y1,joints,s):
        m=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1);m&=~(((X==x0)|(X==x1))&(Y==y0));e=vnoise(X/7,Y/5,s)
        v=.56+(e-.5)*.5-.22*(Y-y0)/(y1-y0)-.2*(X>x0+(x1-x0)*.72);tone(im,m,np.clip(v,0,.66),STONE)
        paint(im,m&(Y==y0),STONE[5]);paint(im,m&(Y==y0)&(vnoise(X/5,Y*0,s+1)<.42),STONE[4]);paint(im,m&(X==x0),STONE[4]);paint(im,m&(Y==y0+1)&(X<x0+(x1-x0)*.5),STONE[4])
        for j in joints:paint(im,m&(X==j)&(Y>y0),NAVY);paint(im,m&(X==j+1)&(Y>y0),STONE[3])
        moss=m&(vnoise(X/6,Y/4,s+2)+.12*(Y-y0)/(y1-y0)>.7);tone(im,moss,.8-(Y-y0)/(y1-y0)*.6+(n-.5)*.5,pal('123038 2c5038 5d7c3a a3ac48'))
        paint(im,grow(m)&~m&((Y<=y0)|(X<x0)|(X>x1)),NAVY)
    course(10,43,179,189,(),71);course(3,50,190,206,(19,37),74);paint(im,(Y==207)&(X>=3)&(X<=50),NAVY)
    return outline(im)
put('PostArt',post(),540,0)

# ---- paper lanterns
FLAME=pal('5a0722 8f0d2a c4152f ee3330 ff6a2c ffa538 ffd65c fff3a6 fffbe2')
JADE=pal('0a3038 10504c 1c7a62 36a87a 66cf92 9be9ac c6f7bd e8ffd2 fbfff0')
# the painted signs, drawn dot by dot: fire on the red ones, water on the jade ones
FIRE=""".......##........
.......##........
.......##........
.......##....#...
..#....##...##...
..##...##..##....
...##..##.##.....
...##..##.#......
.......###.......
......####.......
......##.##......
.....##..##......
....##....##.....
...##......##....
.##.........###..
##...........####""".split()
WATER=""".......##........
.......##........
.......##.....#..
.......##....##..
.#####.##...##...
.#####.##.###....
....##.####......
....##.###.......
...##..####......
...##..##.##.....
..##...##..##....
..##...##...##...
.##....##....###.
##.....##.....###
.....#.##........
.....####........""".split()
def lantern(f,p,sign,ink):
    w,h=56,76;X,Y=grid(w,h);im=blank(w,h);cx=27.5;cy=36.5;hh=22.;hw=23.
    y=(Y-cy)/hh;half=hw*np.clip(1-np.abs(y)**2.5,0,1)**.5;body=(np.abs(Y-cy)<=hh-1)&(np.abs(X-cx)<=np.maximum(half,10))
    u=(X-cx)/np.maximum(half,10);bow=Y-cy-2.6*(1-u*u)*np.where(y>-.2,1,.5);seg=np.mod(bow,6)
    gx,gy=((0,2),(1,0),(0,-1),(-1,1))[f];amp=(1,.93,1.05,.97)[f]
    glow=.98*amp-np.hypot((X-cx-gx)/25,(Y-cy-gy-3)/25)**1.35*.98
    v=glow+.07*np.select([seg<1.3,seg>4.6],[1,-1.6],0)-.1*np.clip(-y-.45,0,1)+(vnoise(X/4,Y/4,81)-.5)*.07
    tone(im,body,np.clip(v,.03,.99),p)
    rib=body&(seg>=5);k=np.clip((v*len(p)).astype(int)-2,0,len(p)-1)
    for i,c in enumerate(p):paint(im,rib&(k==i),c)
    rim=body&~grow(~body)&grow(grow(~body));paint(im,rim&(X<cx-10)&(Y<cy-3),p[4])   # moonlight on the shoulder
    for j,row in enumerate(sign):
        for i,q in enumerate(row):
            if q=='#':im[29+j,20+i,:3]=ink
    def cap(y0,y1,x0,x1,up):
        m=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1);tone(im,m,np.select([X<x0+2,X<x0+6,X<x1-6],[.5,.8,.4],.15),pal('0a0c24 161a3a 2a325c 5668a0'))
        g=y1 if up else y0;paint(im,m&(Y==g),GOLD[2]);paint(im,m&(Y==g)&(np.abs(X-cx+4)<5),GOLD[3]);paint(im,m&(Y==g)&(X>x1-5),GOLD[1])
        paint(im,grow(m)&~m,NAVY)
    cap(11,16,17,38,True);cap(7,10,22,33,True);cap(57,61,18,37,False)
    # cord and ring at the top
    r=np.hypot(X-28,Y-3.6);m=(r>1.3)&(r<3);paint(im,m,GOLD[2]);paint(im,m&(Y<3)&(X<29),GOLD[3]);paint(im,m&(Y>4)&(X>28),GOLD[1])
    # tassel, stirring in the draught
    s=(0,.6,0,-.6)[f];paint(im,(np.abs(X-27.5)<2)&(Y>=63)&(Y<=64),GOLD[3]);paint(im,(np.abs(X-27.5)<3)&(Y>=65)&(Y<=66),GOLD[2])
    m=(np.abs(X-27.5-s*(Y-66)/3)<2.2+(Y-66)*.13)&(Y>=67)&(Y<=74);tone(im,m,np.select([X<27,X<29],[.95,.6],.25)-.15*((X+Y//3)%3==0),[p[1],p[2],p[3],p[4]])
    return outline(im)
for f in range(4):
    put('LanternArt',lantern(f,FLAME,FIRE,(92,8,30)),660+f*60,0);put('JadeLanternArt',lantern(f,JADE,WATER,(10,62,66)),660+f*60,80)
# a fallen one, burning away
def wreck(f):
    w,h=96,48;X,Y=grid(w,h);im=blank(w,h);g=np.random.default_rng(90);cx=46.;floor=46
    tall=(25,20,11)[f];slump=np.where(X>cx,1+(X-cx)*.012,1);dent=(7,8,2)[f]*np.exp(-((X-54)/7)**2)
    top=floor-tall*np.clip(1-np.abs((X-cx)/34)**2.6,0,1)**.5*slump+dent;body=(Y>=top)&(Y<=floor)&(np.abs(X-cx)<34)
    t=(Y-top)/np.maximum(floor-top,1);n=vnoise(X/8,Y/6,91)*.85+vnoise(X/3,Y/3,92)*.15
    seg=np.mod(X+3.2*np.sin(np.clip(t,0,1)*np.pi)*np.sign(cx-X)+40,6.5)
    left=n-(.27,.47,.95)[f]-.1*np.exp(-((X-56)/10)**2)-.12*(t<.25)   # what the fire has not reached
    # broken hoops standing out of it
    def stick(pts,c,hi,w0=1.25):
        d=np.full((h,w),9.);up=d.copy()
        for a,b in zip(pts,pts[1:]):d=np.minimum(d,dist(X,Y,a,b)[0]);up=np.minimum(up,dist(X,Y+.9,a,b)[0])
        m=d<w0;paint(im,m,c);paint(im,m&(up>1.1),hi)
    def arc(x,r,a0,a1,sq,y0=46):return [(x+np.cos(a)*r*sq,y0-np.sin(a)*r) for a in np.linspace(a0,a1,9)]
    B=((124,70,56),(214,148,88));C=((58,34,48),(112,72,72))
    if f==0:stick(arc(50,38,0,1.45,.62),*B);stick(arc(42,35,0,1.2,-.7),*B)
    if f==1:stick(arc(50,33,0,1.8,.66),*B);stick(arc(40,30,0,1.5,-.7),*C);stick([(44,40),(50,22),(57,17)],*B)
    if f==2:stick(arc(52,22,0,1.9,.9),*C);stick(arc(38,19,0,1.7,-.9),*C);stick([(44,44),(52,27)],*C)
    # the inside, seen through the holes, with the far ribs
    paint(im,body,(26,10,28));paint(im,body&(Y>floor-7)&(n>.4),(70,18,30))
    paint(im,body&(np.mod(X+1.5*np.sin(np.clip(t,0,1)*np.pi)*np.sign(X-cx)+37,6.5)<1),(64,32,42))
    v=.72-.62*t+(n-.5)*.3+.16*(seg<1.4)-.12*(np.abs(X-cx)>24);paper=body&(left>0);tone(im,paper,np.clip(v,.02,.99),pal('3e0820 6c0c28 9c142e cc2a34 ee5a3c'))
    paint(im,paper&(left<.1),(44,16,28));hot=body&(left<=0)&grow(paper);paint(im,hot,(238,84,34));paint(im,hot&(vnoise(X/3,Y/3,93)>.5),(255,178,70))
    if f<2:
        rib=body&(seg<1.1);tone(im,rib&(left>0),.95-t,pal('5a1428 a04030 dc8a48'));tone(im,rib&(left<=0),.95-t,pal('3a1c28 6c3a34 a8683e'))
    # the two caps
    def cap(x,y,a,p):
        c,s=np.cos(a),np.sin(a);U=(X-x)*c+(Y-y)*s;V=-(X-x)*s+(Y-y)*c;m=(np.abs(U)<4)&(np.abs(V)<(11,10,9)[f])&(Y<=floor)
        paint(im,grow(m),NAVY);tone(im,m,np.select([U<-2,U<1],[.8,.5],.2)-.25*(V>4)+.15*(V<-6),p);e=m&(U*(1 if x<48 else -1)>2);paint(im,e,GOLD[2] if f<2 else GOLD[1]);paint(im,e&(V<-2),GOLD[3] if f<1 else GOLD[2])
    M=pal('0a0c24 161a3a 2a325c 5668a0');cap(11,(37,37,38)[f],.22,M);cap(83,(38,39,41)[f],(-.35,-.6,-1.1)[f],M)
    # ash
    a=(1.5,5,10)[f];pile=floor+1-a*(.5+.8*vnoise(X/8,X*0,95))*np.clip(1-np.abs((X-cx-2)/42)**2.2,0,1);m=(Y>=pile)&(Y<=floor)
    tone(im,m,np.clip(.8-(Y-pile)/max(a*1.3,1)*.7+(n-.5)*.7,.02,.99),pal('1a1430 2c2442 463c5c 6c6080 a296ac'))
    e=m&(vnoise(X/2.1,Y/1.8,96+f)>(.84,.76,.8)[f]);paint(im,e,(232,70,34));paint(im,e&(vnoise(X/2.1,Y/1.8,96+f)>.87),(255,206,92))
    for k in range((3,6,8)[f]):   # scraps
        x=int(g.integers(8,88));y=floor-int(g.integers(0,2));im[y-1:y+1,x:x+int(g.integers(1,4)),:3]=((150,22,46),(70,50,72))[k%2];im[y-1:y+1,x,3]=255
    im[47]=0;im[:,0]=0;im[:,-1]=0;return outline(im)
for f in range(3):put('WreckArt',wreck(f),660+f*100,160)

# ---- rubble: small solids, looked at through a grid of depths, lit from above and the left
N=40;ZS=72;gy_,gx_,gz_=np.meshgrid(np.arange(N)-19.5,np.arange(N)-19.5,np.linspace(20,-20,ZS),indexing='ij')
def spin(a,b,c):
    ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])
def n3(p,q,r,s,k):return vnoise(p/k+r/k*.73,q/k-r/k*.61+9,s)
LIGHT=np.array([-.42,-.8,.43])
def solid(shape,rot,colour,light=True):
    # shape gives a distance at local p, q, r. colour paints the face that is seen
    M=spin(*rot);P=np.stack([gx_,gy_,gz_],-1)@M;d=shape(P[...,0],P[...,1],P[...,2]);hit=d<0;m=hit.any(2);z=hit.argmax(2)
    G=np.stack(np.gradient(d,1,1,-40/(ZS-1)),-1);I=np.indices((N,N));n=G[I[0],I[1],z];n=np.stack([n[...,1],n[...,0],n[...,2]],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    L=P[I[0],I[1],z];lit=n@LIGHT;im=blank(N,N);front=-np.where(m,np.linspace(20,-20,ZS)[z],-99.)
    colour(im,m,lit,L,n,front);return outline(im)
def edges(front,m,lit):
    # the brink of a face: nearer than what lies up or left of it
    up=np.roll(front,1,0);le=np.roll(front,1,1);return m&((up-front>1.6)|(le-front>2.2)),m&((np.roll(front,-1,0)-front>1.6))
def boxd(p,q,r,a,b,c):return np.maximum(np.maximum(np.abs(p)-a,np.abs(q)-b),np.abs(r)-c)
def breaks(s,k,size):
    g=np.random.default_rng(s);o=[]
    for i in range(k):
        v=g.normal(size=3);v/=np.abs(v).max();v/=np.linalg.norm(v);o.append((v,size*g.uniform(.72,.95)))
    return o
def chip(d,p,q,r,s,cuts):
    for v,e in cuts:d=np.maximum(d,p*v[0]+q*v[1]+r*v[2]-e+(n3(p,q,r,s,4)-.5)*3)
    return d
def flat(im,m,v,p,front,lit,rim=None):
    tone(im,m,np.clip(v,.01,.99),p);e,b=edges(front,m,lit);paint(im,e&(lit>-.2),rim or p[-1]);
# Stage 1: the kawara tiles of the roofs, and its timber
TILE=pal('0c0c24 1a2148 2c3a6c 4e649f 7690cf a0c0ff');BEAM=pal('140f2a 2a1f44 43305a 644a72 8c7096')
def tiled(im,m,lit,L,n,front):
    v=.36+lit*.44+(n3(L[...,0],L[...,1],L[...,2],7,5)-.5)*.16;flat(im,m,v,TILE,front,lit)
    paint(im,m&(lit>.9),TILE[5])
def pipe(s,long,rad=8.5,cut=3):
    c=breaks(s,cut,long)
    def d(p,q,r):
        k=np.hypot(q,r+3);o=np.maximum(np.maximum(k-rad,rad-2.6-k),np.maximum(-(r+3),np.abs(p)-long));o=np.maximum(o,p-long+4*n3(q,r,p*0,s,3))
        return chip(o,p,q,r,s,c[1:])
    return d
def eave(s):   # a round end tile with its crest
    def d(p,q,r):
        k=np.hypot(q,r);disc=np.maximum(k-11,np.abs(p)-2.2);disc=np.maximum(disc,-np.maximum(np.maximum(k-8,4.6-k),1-p))
        tail=np.maximum(np.maximum(np.maximum(k-9,6.6-k),-r),np.maximum(p,-p-13+4*n3(q,r,p*0,s,3)));return np.minimum(disc,tail)
    return d
def pan(s,a=12,b=10):   # a flat tile, gently curved, with a broken side
    c=breaks(s,3,13)
    def d(p,q,r):
        z=r-q*q*.035+2;o=np.maximum(np.maximum(np.abs(z)-1.7,np.abs(q)-b),np.abs(p)-a);o=np.minimum(o,np.maximum(np.maximum(np.abs(z-2)-2.2,np.abs(q)-b),np.abs(p-a+1.5)-1.5));return chip(o,p,q,r,s,c)
    return d
def timber(s,a,b,c):
    def d(p,q,r):return np.maximum(boxd(p,q,r,a,b,c),np.abs(p)-a+8*n3(q*1.0,r*1.0,p*0,s,1.9))
    return d
def wooden(p_,bolt=None):
    def c(im,m,lit,L,n,front):
        p,q,r=L[...,0],L[...,1],L[...,2];g=vnoise(p/9,(q+r)*1.15,17);v=.44+lit*.42+(g-.5)*.34;flat(im,m,v,p_,front,lit)
        paint(im,m&(vnoise(p/7+5,(q-r)*.9,18)>.8),p_[0])
        if bolt is not None:
            b=m&(np.abs(p-bolt)<2.6);tone(im,b,.5+lit*.45,IRON);paint(im,m&(np.abs(np.abs(p-bolt)-2.8)<.55),NAVY)
    return c
def course(s):   # tiles still holding together: two round ribs on a bed
    c=breaks(s,3,13.5)
    def d(p,q,r):
        o=np.maximum(np.maximum(np.abs(r+3)-2,np.abs(q)-13),np.abs(p)-10)
        for k in(-7,6):o=np.minimum(o,np.maximum(np.hypot(q-k,r+1)-4.6,np.abs(p)-11-k*.2))
        return chip(o,p,q,r,s,c)
    return d
ROOF=[(eave(1),(.35,-.95,.3),tiled),(pipe(2,13),(.5,.3,.5),tiled),(pan(3),(-.75,.35,-.35),tiled),(timber(4,17,4.6,4.6),(.6,.25,.45),wooden(BEAM,-3)),
      (course(5),(-.6,.25,-.3),tiled),(timber(6,15,2,4.4),(.9,.3,-.7),wooden(BEAM)),(pipe(7,8,8,3),(-.5,.5,-.9),tiled),(pan(8,8,8),(-.8,-.4,.6),tiled)]
# Stones, cut and broken
def stone(s,a,b,c,cuts,size):
    k=breaks(s,cuts,size)
    def d(p,q,r):return chip(boxd(p,q,r,a,b,c)+(n3(p,q,r,s+5,5)-.5)*1.1,p,q,r,s,k)
    return d
def rocky(p_,s,rim=None,moss=0,ember=0,coping=False):
    def c(im,m,lit,L,n,front):
        p,q,r=L[...,0],L[...,1],L[...,2];a=n3(p,q,r,s,4.5);v=.42+lit*.4+(a-.5)*.3;flat(im,m,v,p_,front,lit,rim)
        e,b=edges(front,m,lit);pit=m&(n3(p,q,r,s+1,1.9)>.86)&(lit<.8);paint(im,pit,p_[0])
        turn=m&(np.roll(lit,1,0)-lit>.35)&np.roll(m,1,0);paint(im,turn,p_[-2])   # the lit brink between two faces
        if coping:paint(im,m&(q<-4.4)&(lit>.1),rgb('6ce4f0'));paint(im,m&(q<-4.4)&(a>.66)&(lit>.1),rgb('d8fcff'))
        if moss:
            g=m&(n3(p,q,r,s+2,4)+.3*lit>moss);tone(im,g,.35+lit*.4+(vnoise(L[...,0]*.9,L[...,1]*.9+r,s+3)-.5)*.8,pal('0c4848 18846c 3fa87a 6cc084 a4f48a'))
            hang=np.roll(g,1,0)&m&~g;paint(im,hang,rgb('06282f'))
        if ember:
            f=np.abs(n3(p,q,r,s+4,9)-.5);k=m&(n3(p,q,r,s+6,8)>.5);paint(im,k&(f<.05),rgb('8e1f2c'));paint(im,k&(f<.025),rgb('ff6a30'));paint(im,k&(f<.009),rgb('ffc860'))
            out=m&grow(~m)&(lit>.25);paint(im,out,rgb('d0483a'));paint(im,out&(a>.55),rgb('ff8c44'));paint(im,out&(a>.72),rgb('fcb460'))
    return c
GREY=pal('18183c 2a2a58 3e3f70 565890 6e78b4 8ca8dc');WET=pal('04182a 0c2c3c 184650 2a6468 48888a 78b8ac');FORT=pal('12081a 1e0e20 30142a 481c32 662a38 8c3c40')
SHAPES=[((11,7,8),2,15,(.55,.5,.25)),((8,8,8),3,10.5,(.6,.75,-.3)),((13,5.5,7),1,15,(.5,-.45,-.35)),((6,6,6),3,8.5,(.7,.4,.5)),
        ((9,10,7),4,11.5,(.45,-.7,.5)),((12,4,8),3,12,(.75,.4,.6)),((4.8,4.8,4.8),3,6.8,(.5,.9,.2)),((10,8,10),5,11,(.65,.35,-.55))]
def stones(s,paintwork):return [(stone(s+i,*a,k,z),(r[0],r[1]+(s%3-1)*.25,r[2]+(s%5-2)*.18),paintwork(i,s+i)) for i,(a,k,z,r) in enumerate(SHAPES)]
ROWS=[ROOF,stones(110,lambda i,s:rocky(GREY,s,coping=i in(0,2,5))),stones(140,lambda i,s:rocky(WET,s,moss=(.74,.8,.72,.8,.76,.7,.66,.78)[i])),
      stones(170,lambda i,s:rocky(FORT,s,rim=rgb('d0483a'),ember=1))]
for j,row in enumerate(ROWS):
    for i,(d,rot,c) in enumerate(row):put('RubbleArt',solid(d,rot,c),540+i*44,400+j*44)

# ---- cracks along the top of a roof, each stage further along the same lines
def cracks(f):
    w,h=256,64;X,Y=grid(w,h);im=blank(w,h);v=np.full((h,w),-1.);g=np.random.default_rng(700);reach=(.6,.82,1.)[f]
    def run(path,w0,w1,full):   # only the first part of the path has opened yet
        n=len(path)-1;k=full*n
        for i in range(n):
            if i>=k:break
            a=np.array(path[i],float);b=np.array(path[i+1],float);b=a+(b-a)*min(1,k-i);d,t=dist(X,Y,a,b);q=(i+t)/max(k,1);np.maximum(v,1-d/np.maximum(w0+(w1-w0)*q,.3),out=v)
    for k,x in enumerate((128,62,196,96,164,30,226,12,244,112)):
        x+=g.uniform(-5,5);deep=g.uniform(30,40) if k>4 else g.uniform(46,60);lean=g.uniform(-16,16);path=jag((x,-1),(x+lean,deep),8,4.5,g);s0=1 if k%2 else -1
        fork=[]
        for j in(2,3,5):
            if j<len(path)-1:s0=-s0;q=path[j];fork.append((j/len(path),jag(q,(q[0]+s0*g.uniform(16,34),q[1]+g.uniform(3,17)),7,3,g)))
        if k<(5,7,10)[f]:
            o=reach if k<3 else (.34,.62,.95)[f] if k<7 else .8;run(path,(3.3,3.8,4.4)[f]*(1 if k<3 else .8),.8,o)
            for at,p in fork:
                if o>at+.05:run(p,1.9,.6,min(1,(o-at)*1.7))
    bite=np.zeros((h,w),bool)   # chips gone from the edge itself
    for k,x in enumerate((128,62,196,164,96,226,30)):
        if k<(3,5,7)[f]:
            a=(7,9,11)[f]*(1 if k<3 else .7);e=a-np.abs(X-x-.5*Y)*.75-Y+(vnoise(X/2.5,Y/2.5,71)-.5)*3;bite|=e>0
    m=(v>0)|bite;light=(np.roll(m,1,1)|np.roll(m,1,0)|np.roll(np.roll(m,1,1),1,0))&~m;light[:,0]=False;light[0]&=False
    paint(im,light,(138,154,206));paint(im,light&(vnoise(X/4,Y/4,73)>.42),(214,228,252))
    paint(im,m,NAVY);paint(im,m&(v>.55)&(Y>6),(2,2,12));return im
for f in range(3):put('CrackArt',cracks(f),f*264,584)
Image.fromarray(sheet).save(R+'/art/Living.png',optimize=True)
for k,v in tiles.items():print(f"inline constexpr Tile {k} = {{{', '.join(map(str,v))}}};")
# ---- sounds
S=32000
def t(d):return np.arange(int(S*d))/S
def filt(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/S);F*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4);return np.fft.irfft(F,len(x))
def hiss(T,lo,hi):x=filt(rng.normal(size=len(T)),lo,hi);return x/np.abs(x).max()
def add(x,at,y,loud=1.):
    s=int(at*S);y=y[:max(0,len(x)-s)];x[s:s+len(y)]+=y*loud
def save(i,x,peak,fade=.03,drive=1.4):
    x=np.tanh(x/np.abs(x).max()*drive);x=x/np.abs(x).max()*peak;k=int(S*fade);x[-k:]*=np.linspace(1,0,k)**2;x[:16]*=np.linspace(0,1,16)
    with wave.open(f'{R}/audio/Cue{i:02d}.wav','wb') as o:
        o.setnchannels(1);o.setsampwidth(2);o.setframerate(S);o.writeframes((x*32767).astype('<i2').tobytes())
def knock(f,d,ring=2.4,T_=.3):   # something hard and hollow being struck
    q=t(T_);return sum(a*np.sin(2*np.pi*f*m*q+m)*np.exp(-q*d*(.6+.4*m)) for m,a in((1,1),(ring,.5),(ring*1.83,.25)))+hiss(q,f,7000)*np.exp(-q*220)*.7
T=t(1.85);x=np.zeros(len(T))                                           # thunder: the sky tears, then it rolls away
for k in range(26):
    at=.26*rng.random()**1.6;q=t(.05);add(x,at,hiss(q,900,9000)*np.exp(-q*rng.uniform(70,200)),rng.uniform(.3,1)*(1-at*2.2))
x+=hiss(T,300,8000)*np.exp(-T*17)*.9;x+=np.sin(2*np.pi*np.cumsum(44+150*np.exp(-T*22))/S)*np.exp(-T*5)*1.5
swell=.15+np.clip(vnoise(T*7.5,T*0,401)*1.5-.35,0,1)
x+=hiss(T,45,300)*swell*np.minimum(T/.08,1)*np.exp(-np.maximum(T-.35,0)*1.9)*1.7+hiss(T,200,900)*swell*np.exp(-T*2.8)*.7
save(20,x,.85,.25)
T=t(.72);x=np.zeros(len(T))                                            # a beam giving way, and tiles trickling off
def groan(d,f0,f1,rough):   # wood sticks and slips: a row of tiny knocks that quickens
    q=t(d);o=np.zeros(len(q));ph=np.cumsum(f0+(f1-f0)*(q/d)**1.5+rough*(vnoise(q*40,q*0,int(f0))-.5))/S;at=np.flatnonzero(np.diff(np.floor(ph))>0)
    z=t(.03);ping=sum(a*np.sin(2*np.pi*f*z)*np.exp(-z*b) for f,a,b in((410,1,120),(930,.8,170),(1710,.5,230),(2600,.25,300)))
    for s in at:y=ping[:len(o)-s];o[s:s+len(y)]+=y*rng.uniform(.6,1)
    return o/np.abs(o).max()*np.sin(np.pi*np.clip(q/d,0,1)**.7)**.6
add(x,0,groan(.34,62,118,50));add(x,.3,groan(.26,90,58,40),.7);add(x,.02,knock(170,26),.35);add(x,.3,knock(140,24),.45)
for k in range(11):add(x,.16+.045*k+rng.uniform(-.02,.02),knock(rng.uniform(1500,2900),75,1.52,.09),rng.uniform(.12,.3))
save(21,x,.6,.06)
T=t(1.25);x=np.zeros(len(T))                                           # the roof falls in
x+=np.sin(2*np.pi*np.cumsum(46+95*np.exp(-T*14))/S)*np.exp(-T*5.5)*1.7+hiss(T,120,2600)*np.exp(-T*7)*1.5+hiss(T,60,420)*np.exp(-T*3.6)*.8
for k in range(9):add(x,.3*rng.random()**1.3,knock(rng.uniform(120,330),24),rng.uniform(.4,.9))
for k in range(46):
    at=.02+1.05*rng.random()**1.7;add(x,at,knock(rng.uniform(700,2700),rng.uniform(45,90),1.47,.1),rng.uniform(.15,.5)*(1.15-at*.85))
x+=hiss(T,1500,7000)*np.exp(-((T-.3)/.3)**2)*.18
save(22,x,.85,.12)
T=t(.18);x=hiss(T,1400,11000)*np.exp(-T*150)*1.1+hiss(T,500,5000)*np.exp(-np.abs(T-.012)*210)*.7   # a taut rope, cut
tw=2*np.pi*np.cumsum(210+620*np.exp(-T*55))/S;x+=(np.sin(tw)+.5*np.sin(2*tw)+.3*np.sin(3.02*tw))*np.exp(-T*30)*.75
add(x,.05,hiss(t(.09),1800,6500)*np.sin(np.pi*t(.09)/.09)**2,.16);save(23,x,.65,.04)
T=t(.75);x=np.zeros(len(T))                                            # a lantern bursts, and its oil goes up
for k in range(15):q=t(.05);add(x,.07*rng.random()**1.4,hiss(q,1300,9000)*np.exp(-q*rng.uniform(90,220)),rng.uniform(.4,1))
for f,at in((620,.0),(880,.018),(510,.045)):add(x,at,knock(f,45),.55)
up=np.clip((T-.05)/.17,0,1)**1.6*np.exp(-np.maximum(T-.22,0)*5.2);low=hiss(T,90,520);mid=hiss(T,400,1900);hi=hiss(T,1500,5200)
flut=1+.35*np.sin(2*np.pi*np.cumsum(26-14*T)/S)+.3*(vnoise(T*38,T*0,402)-.5)
x+=(low*1.5+mid*.9*np.exp(-((T-.2)/.16)**2)+hi*.35*np.exp(-((T-.17)/.1)**2))*up*flut*1.5
for k in range(12):q=t(.012);add(x,.2+.48*rng.random(),hiss(q,2000,9000)*np.exp(-q*420),rng.uniform(.15,.45))
save(24,x,.75,.1)
