# Paints art/Entrance.png, the Oni King's title card at twice the game's size, and writes native/Entrance.h.
# Run: python3 tools/draw_entrance.py . from the project folder, with NumPy and Pillow installed.
# The king comes from art/Boss.png and the sky from art/Worlds.png; the lettering is drawn here as polygons.
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
R=sys.argv[1]
W,H=2048,2048
sheet=np.zeros((H,W,4),np.uint8);tiles={}
def put(name,im,x,y):
    h,w=im.shape[:2];assert y+h<=H and x+w<=W and (sheet[max(y-4,0):y+h+4,max(x-4,0):x+w+4]==0).all(),name
    sheet[y:y+h,x:x+w]=im;tiles[name]=(x,y,w,h)
def vnoise(x,y,s):
    g=np.random.default_rng(s).random((64,64))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);G=lambda a,b:g[b%64,a%64]
    return (G(xi,yi)*(1-fx)+G(xi+1,yi)*fx)*(1-fy)+(G(xi,yi+1)*(1-fx)+G(xi+1,yi+1)*fx)*fy
def shift(m,dx,dy):                       # the value that lies dx,dy away, empty past the border
    o=np.zeros_like(m);h,w=m.shape
    o[max(-dy,0):h-max(dy,0),max(-dx,0):w-max(dx,0)]=m[max(dy,0):h-max(-dy,0),max(dx,0):w-max(-dx,0)]
    return o
def soften(m,r):return np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),float)/255
def lift(rgb,a):return np.dstack([np.clip(rgb,0,255),np.clip(a,0,1)*255]).round().astype(np.uint8)

# ---- enlarging: every pixel becomes a palette number, corners are rounded twice with Scale2x, and at the
# final size each pixel takes the colour that covers most of it. Edges stay hard at any scale.
def quantise(rgb,pal):
    src=np.array([p[0] for p in pal],float);d=((rgb[...,None,:].astype(float)-src)**2).sum(-1)
    return d.argmin(-1)
def scale2x(l):
    p=np.pad(l,1,mode='edge');A=p[:-2,1:-1];B=p[1:-1,2:];C=p[1:-1,:-2];D=p[2:,1:-1]
    o=l.repeat(2,0).repeat(2,1)
    for (y,x),k in {(0,0):(C==A)&(C!=D)&(A!=B),(0,1):(A==B)&(A!=C)&(B!=D),(1,0):(D==C)&(D!=B)&(C!=A),(1,1):(B==D)&(B!=A)&(D!=C)}.items():
        o[y::2,x::2]=np.where(k,{(0,0):A,(0,1):B,(1,0):C,(1,1):D}[y,x],l)
    return o
def resample(l,box,size,soft):            # l is 4 times the source, box is in source pixels
    best=np.full((size[1],size[0]),-1.);out=np.zeros((size[1],size[0]),int)
    for k in np.unique(l):
        m=Image.fromarray(((l==k)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft))
        v=np.array(Image.fromarray(np.array(m,np.float32)).resize(size,Image.BICUBIC,tuple(4*q for q in box)))
        t=v>best;best[t]=v[t];out[t]=k
    return out

# ---- the king. Each colour of the boss art and what it becomes under the eclipse
KING=[((2,0,6),(5,1,12)),((5,6,35),(13,9,46)),((46,4,29),(50,4,40)),((12,13,60),(21,17,70)),((86,3,43),(88,7,54)),
 ((24,25,84),(33,27,96)),((58,23,61),(66,20,76)),((37,39,112),(46,42,126)),((137,4,47),(132,8,54)),((89,49,74),(92,36,84)),
 ((193,6,60),(184,10,64)),((136,73,65),(138,66,84)),((52,73,152),(34,66,176)),((234,19,70),(238,24,84)),((172,103,74),(180,96,96)),
 ((119,102,133),(112,84,140)),((73,128,199),(58,120,222)),((205,133,90),(214,122,104)),((43,189,235),(86,194,246)),
 ((238,161,96),(238,148,110)),((250,190,126),(250,178,128)),((159,175,249),(166,166,252)),((144,243,252),(164,236,255)),((240,248,254),(222,240,255))]
COL=np.array([k[1] for k in KING]+[(0,0,0),(250,78,172),(178,40,132)],float)
CLEAR=len(KING);PINK=CLEAR+1;MAUVE=CLEAR+2;BLACK=0;CYAN=18;BLUE=12
boss=np.array(Image.open(R+'/art/Boss.png').convert('RGBA').crop((455,385,913,630)))
solid=boss[...,3]>128
king=quantise(boss[...,:3],KING);king[~solid]=CLEAR
# his outline is a dark line around a cyan one: the dark one goes, or the rim light would float off him
edge=solid&~(shift(solid,1,0)&shift(solid,-1,0)&shift(solid,0,1)&shift(solid,0,-1))
king[edge&(boss[...,:3].sum(2)<150)]=CLEAR
king[215:,250:338]=CLEAR                 # shadow under the apron
king[:19,283:300]=CLEAR                   # the knob on the right horn
whole=king!=CLEAR;part=np.zeros_like(whole);part[120,300]=True;size=0
while part.sum()>size:                    # keep only what hangs together with his body
    size=part.sum()
    for d in ((1,0),(-1,0),(0,1),(0,-1)):part|=shift(part,*d)&whole
king[~part]=CLEAR
king[240:]=np.where(king[240:]==CYAN,BLACK,king[240:])
fine=scale2x(scale2x(king))
horn=Image.new('L',fine.shape[::-1]);ImageDraw.Draw(horn).polygon([(4*x,4*y) for x,y in
  [(288.6,26),(289,21),(290,15),(291.6,9),(294.2,3.4),(296,9),(297.2,15),(297.5,21),(296.5,26)]],fill=1)
fine[(np.array(horn)>0)&(fine==CLEAR)]=3
def light(l,left,right,thin=1):           # eclipse light on his left edges, cold light on his right ones
    full=l!=CLEAR;o=l.copy()
    def reach(n,dx,dy):
        m=np.zeros_like(full)
        for t in range(1,n+1):m|=~shift(full,round(dx*t),round(dy*t))
        return m&full
    cold=reach(right,1,-.45);o[cold]=CYAN
    o[reach(left+thin,-1,-.5)]=MAUVE;o[reach(left,-1,-.5)]=PINK
    return o
S=2.8;kw,kh=1282,686                      # sheet pixels per pixel of the boss art
big=resample(fine,(0,0,kw/S,kh/S),(kw,kh),1.5)
lit=light(big,5,2)
cloth=np.isin(big,[2,4,8,10,13])&(np.arange(kw)>1040)   # the banner only shines along its pole
lit[cloth]=big[cloth]
same=sum((shift(lit+1,*d)==lit+1).astype(int) for d in ((1,0),(-1,0),(0,1),(0,-1)))
lit[same==0]=big[same==0]                 # no lone pixels of light
body=(big!=CLEAR).astype(int);lit[sum(shift(body,*d) for d in ((1,0),(-1,0),(0,1),(0,-1)))<2]=CLEAR
def eye(l,x,y,rx,ry):                     # small burning eyes that keep their shape at this size
    Y,X=np.mgrid[0:kh,0:kw];d=np.hypot((X-x)/rx,(Y-y+(X-x)*.3)/ry)
    l[d<1]=13;l[d<.34]=23
eye(lit,755,164.5,4.5,3);eye(lit,785.5,154.5,6.5,3.6)
kingArt=lift(COL[lit],lit!=CLEAR);kingArt[lit==CLEAR]=0
put('KingArt',kingArt,0,0)

# ---- the sky
SKY=[((27,17,74),(24,13,58)),((44,15,67),(32,15,68)),((46,26,96),(27,28,84)),((83,21,93),(78,26,106)),((65,38,122),(40,36,118)),
 ((124,30,117),(104,36,116)),((92,45,142),(84,44,132)),((100,69,170),(98,62,156)),((176,40,133),(156,48,140)),((140,55,163),(126,52,158)),
 ((126,81,189),(122,76,176)),((184,67,175),(176,70,184)),((230,59,147),(206,62,156)),((156,96,206),(152,94,212)),((240,92,178),(238,80,176)),
 ((193,117,224),(180,112,236)),((231,134,234),(214,132,240)),((251,173,193),(250,150,200))]
world=np.array(Image.open(R+'/art/Worlds.png').convert('RGB').crop((839,474,1669,938)))
far=scale2x(scale2x(quantise(world,SKY)))
Z=2.796/1.5;ox,oy=-257/1.5,-46/1.5        # the eclipse sits where the card has it
sw,sh=1280,720
def sky(soft=3.2):
    l=resample(far,(-ox/Z,-oy/Z,(sw-ox)/Z,(sh-oy)/Z),(sw,sh),soft)
    im=np.array([k[1] for k in SKY],float)[l]
    Y,X=np.mgrid[0:sh,0:sw].astype(float);cx,cy=925/1.5,321/1.5
    r=np.hypot(X-cx,Y-cy)*1.5;a=np.arctan2(Y-cy,X-cx)
    rough=lambda s,n:(vnoise((a+4)*n,r*0+s,70+s)-.5)
    cloud=np.isin(l,[8,11,12,14,15,16,17])
    for rim,wob,c,front in [(356,26,(70,24,94),1),(326,24,(106,34,90),1),(302,20,(112,35,130),1),(286,14,(178,52,160),0),(270,10,(250,80,180),0),
                            (250,8,(255,98,204),0),(231,3,(255,140,146),0),(224,3,(108,36,126),0),(210,9,(58,21,88),0),(200,9,(27,14,62),0)]:
        m=r<rim+rough(int(rim)%50,7)*wob*1.4+rough(int(rim)%50+1,17)*wob
        im[m&~(cloud&bool(front))]=c
    sea=vnoise(X/31,Y/25,91)*.6+vnoise(X/12,Y/10,92)*.4-np.hypot((X-cx+10)/190,(Y-cy+75)/105)*.3
    im[(r<190)&(sea>.45)]=(17,10,40)
    return im
S1=sky();put('SkyArt',lift(S1,np.ones((sh,sw))),0,690)

# ---- his eyes in the dark, before they light up
ew,eh,E=1280,360,24.;ex,ey=269.9-512/E,58.9-202/E
LEFT,RIGHT=(512/ew,202/eh),(768/ew,121/eh)
face=fine.copy()
spot=np.isin(face,[4,8,10,13,2,9]);spot[:,:4*264]=0;spot[:,4*285:]=0;spot[:4*52]=0;spot[4*61:]=0
face[spot]=BLACK
m=4                                       # drawn with a margin, so the picture's border gets no rim light
f=resample(face,(ex-m,ey-m,ex+ew/E+m,ey+eh/E+m),(ew+int(2*m*E),eh+int(2*m*E)),3.2)
body=soften((f!=CLEAR)*1.,13)>.5;f[~body]=CLEAR;f[body&(f==CLEAR)]=BLACK
f=light(f,46,0,0)[int(m*E):-int(m*E),int(m*E):-int(m*E)]
col=COL.copy()*.27+np.array([0,0,4]);col[PINK]=(238,50,104)
near=resample(far,(330,150,330+ew/16,150+eh/16),(ew,eh),3)
back=np.array([k[1] for k in SKY],float)[near]*(.22,.19,.24)
eyes=np.where((f==CLEAR)[...,None],back,col[f])
X=np.arange(ew)/ew;eyes*=(1-.35*np.clip((X-.6)/.4,0,1))[None,:,None]
put('EyesArt',lift(eyes,np.ones((eh,ew))),0,1414)

# ---- the lit eyes and their flare, in full colour with a soft fall-off
def cover(polys,w,h,at=(0,0),k=1.,holes=()):    # polygons to coverage, 8 samples each way
    im=Image.new('L',(w*8,h*8));d=ImageDraw.Draw(im)
    for c,ps in ((255,polys),(0,holes)):
        for p in ps:d.polygon([((x-at[0])*k*8,(y-at[1])*k*8) for x,y in p],fill=c)
    return np.array(im.resize((w,h),Image.BOX),float)/255
def burning(shape,tilt,w=288,h=224):
    cx,cy=w/2,h/2;s=[(cx+x*1.45,cy+y*1.45) for x,y in shape]
    body=cover([s],w,h);Y,X=np.mgrid[0:h,0:w]+.5;x,y=X-cx,Y-cy
    fade=np.clip(1-np.hypot(x/cx,y/cy),0,1)
    glow=np.clip(soften(body,7)*.75+soften(body,20)*1.5+.25*fade**2,0,1)*np.clip(fade*2.2,0,1)
    d=np.hypot((x+y*tilt)/15,(y-x*tilt)/10.5);pupil=np.clip((1-d)*9,0,1);hot=np.clip(1.9-d,0,1)*body
    rgb=np.ones((h,w,3))*(228,10,34)
    for m,c in ((body,(255,26,44)),(hot*.8,(255,120,96)),(pupil,(255,250,236))):rgb+=(np.array(c)-rgb)*m[...,None]
    return lift(rgb,np.maximum(np.maximum(glow*.85,body),pupil))
put('EyeLeftArt',burning([(-41,-23),(-20,-19),(5,-10),(41,9),(4,14),(-22,6)],.25),1288,596)
put('EyeRightArt',burning([(51,-29),(40,-6),(5,17),(-50,10),(-36,-2),(-10,-15)],-.3),1580,596)
w,h=760,592;Y,X=np.mgrid[0:h,0:w]+.5;x,y=X-w/2,Y-h/2;r=np.hypot(x,y)
def ray(u,v,long,wide):
    t=np.clip(1-np.abs(u)/long,0,1);return np.clip(wide*t**1.3-np.abs(v)+.5,0,1)*np.clip(t*4,0,1)
q=.5**.5
star=np.maximum.reduce([ray(x,y,378,6),ray(y,x,294,5)]+[.8*ray((x+k*y)*q,(x-k*y)*q,176,2) for k in (1,-1)])
fade=np.clip(1-np.hypot(x/380,y/296),0,1)
glow=.75*np.exp(-(r/85)**2)+.5*np.exp(-np.abs(y)/16-np.abs(x)/190)+.35*np.exp(-np.abs(x)/14-np.abs(y)/150)+.3*fade**2
core=np.clip(1.5-r/24,0,1);heat=np.clip(star*np.exp(-r/190)*1.15+core,0,1)
rgb=np.ones((h,w,3))*(255,24,52);rgb+=(np.array((255,112,112))-rgb)*star[...,None];rgb+=(np.array((255,250,246))-rgb)*heat[...,None]
put('FlareArt',lift(rgb,np.maximum(np.maximum(star,core),glow*np.clip(fade*4,0,1))),1288,0)

# ---- hand-cut lettering: paper letters on a fat red outline that is dragged down and to the right
def cut(polys,holes,at,k,size,fat,drag,paper,red):
    w,h=size;m=cover(polys,w,h,at,k,holes);big=Image.fromarray((cover(polys,w*4,h*4,at,k*4,holes)>.5).astype(np.uint8)*255)
    out=np.array(big)>0;disc=[(i,int((( fat*4)**2-i*i)**.5)) for i in range(-int(fat*4),int(fat*4)+1)]
    pad=np.cumsum(np.pad(out,((0,0),(1,0))).astype(int),1);n=w*4;ring=np.zeros_like(out);cols=np.arange(n)
    for dy,half in disc:                  # a round brush, one row of it at a time
        run=pad[:,np.minimum(cols+half+1,n)]-pad[:,np.maximum(cols-half,0)]>0;ring|=shift(run,0,dy)
    full=ring.copy()
    for t in range(1,int(drag*4)+1):full|=shift(ring,-t,-t)
    a=np.array(Image.fromarray(full.astype(np.uint8)*255).resize((w,h),Image.BOX),float)/255
    Y,X=np.mgrid[0:h,0:w].astype(float);grain=1+.035*(vnoise(X/2.1,Y/2.1,5)-.5)+.03*(vnoise(X/23,Y/17,6)-.5)
    return lift((np.array(red)+(np.array(paper)-red)*m[...,None])*grain[...,None],a)
# traced from the card; 3 units are one sheet pixel
ONI=[[(93,121),(220,115),(222,162),(270,153),(256,70),(426,76),(303,149),(663,93),(647,434),(558,438),(555,410),(388,443),(350,452),(134,496)],
 [(208,480),(236,477),(336,521),(109,766),(93,764)],
 [(350,450),(388,443),(472,443),(437,662),(655,621),(679,570),(692,570),(740,733),(346,756)],
 [(503,434),(586,459),(516,548),(497,548)],[(457,546),(608,546),(612,561),(477,643)],[(589,483),(600,478),(695,549),(622,612)]]
GAPS=[[(222,182),(400,195),(316,200),(322,250),(226,238)],[(440,199),(543,207),(548,281),(435,265)],
 [(228,327),(332,318),(341,387),(230,387)],[(433,307),(549,296),(555,390),(428,388)]]
KINGLY=[[(86,800),(680,826),(680,834),(345,885),(456,882),(456,1060),(645,1068),(645,1076),(456,1115),(456,1328),(745,1333),(745,1341),
 (82,1447),(77,1325),(354,1326),(340,1141),(165,1177),(159,1049),(332,1055),(319,890),(91,924)]]
PAPER,RED=(226,221,217),(180,0,22)
put('KanjiOniArt',cut(ONI,GAPS,(54,30),1/3,(252,258),11,5,PAPER,RED),1288,824)
put('KanjiKingArt',cut(KINGLY,[],(39,760),1/3,(258,249),11,5,PAPER,RED),1544,824)
# THE ONI KING: upright letters in a box 291 high, then slanted. 4.226 units are one sheet pixel
TALL,LEAN=291,.147
def oval(x0,x1,y0,y1,rx,ry,n=2.3):
    p=[]
    for j in range(96):
        t=j*np.pi/48;c,s=np.cos(t),np.sin(t);p.append(((x1-rx if c>0 else x0+rx)+rx*np.sign(c)*abs(c)**(2/n),(y1-ry if s>0 else y0+ry)+ry*np.sign(s)*abs(s)**(2/n)))
    return p
bar=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def letters():
    P,Q=[],[]
    P+=[bar(93,0,222,58),bar(127,0,188,TALL)]                                   # T
    P+=[bar(257,0,320,TALL),bar(343,0,406,TALL),bar(300,101,360,159)]           # H
    P+=[bar(450,0,512,TALL),bar(450,0,571,58),bar(450,113,566,167),bar(450,234,571,TALL)]   # E
    P+=[oval(709,869,-4,TALL+4,68,78)];Q+=[oval(771,807,52,TALL-51,18,24)]      # O
    def n(x):return [bar(x,0,x+53,TALL),bar(x+87,0,x+140,TALL),[(x,0),(x+59,0),(x+140,TALL),(x+81,TALL)]]
    P+=n(901);P+=[bar(1091,0,1151,TALL)]                                        # N I
    P+=[bar(1291,0,1351,TALL),[(1351,176),(1351,104),(1378,0),(1441,0),(1408,138),(1441,TALL),(1379,TALL),(1361,168)]]   # K
    P+=[bar(1473,0,1533,TALL)]+n(1576)                                          # I N
    P+=[oval(1760,1913,-4,TALL+4,66,76),bar(1881,160,1910,TALL)]                 # G
    Q+=[oval(1821,1853,52,TALL-51,16,22),bar(1837,101,1925,121),bar(1837,110,1853,176),[(1862,TALL+9),(1881,TALL+9),(1881,258)]]
    return P,Q
P,Q=([[(x-y*LEAN,y+67) for x,y in p] for p in ps] for ps in letters())
put('NameArt',cut(P,Q,(60,41),2/3/2.817,(446,88),5,3.5,(208,211,203),(164,0,22)),1288,1086)

# ---- the sheet and its header
Image.fromarray(sheet).save(R+'/art/Entrance.png',optimize=True)
out=['#pragma once','#include "Sprites.h"','namespace blast {',
 '// The Oni King\'s title card, regions of art/Entrance.png. The sheet is drawn at twice the game\'s size.',
 '// entranceSheet is that texture\'s index in the ART list in main.gd. Written by tools/draw_entrance.py.',
 'inline constexpr int entranceSheet = 8;']
out+=[f"inline constexpr Tile {k} = {{{', '.join(map(str,v))}}};" for k,v in tiles.items()]
out+=['// Where his eyes are in EyesArt, as fractions of the tile. The lit eyes and the flare are centred on these points.']
out+=[f'inline constexpr float {k} = {v:.4f}f;' for k,v in zip(('eyeLeftX','eyeLeftY','eyeRightX','eyeRightY'),LEFT+RIGHT)]+['}']
open(R+'/native/Entrance.h','w').write('\n'.join(out)+'\n');print('\n'.join(out))
