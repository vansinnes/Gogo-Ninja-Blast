# Paints art/Undead.png, the Oni King after his death: every frame of art/Boss.png in the colours of a grave, with a bare
# skull, an open ribcage and horns of bone. The frames keep their places, so native/Boss.h describes both sheets.
# Run: python3 tools/draw_undead.py . from the project folder, with NumPy, SciPy and Pillow installed.
import re, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
# What each colour of the living king turns into. The order is that of KING in tools/draw_entrance.py.
DEAD=[((2,0,6),(3,4,8)),((5,6,35),(9,10,20)),((46,4,29),(6,30,24)),((12,13,60),(16,17,31)),((86,3,43),(8,58,40)),
 ((24,25,84),(27,28,45)),((58,23,61),(24,36,44)),((37,39,112),(43,44,64)),((137,4,47),(12,82,52)),((89,49,74),(58,58,54)),
 ((193,6,60),(20,120,68)),((136,73,65),(94,90,72)),((52,73,152),(66,74,96)),((234,19,70),(74,222,112)),((172,103,74),(134,128,98)),
 ((119,102,133),(92,100,112)),((73,128,199),(72,140,122)),((205,133,90),(170,164,126)),((43,189,235),(52,224,132)),
 ((238,161,96),(200,194,152)),((250,190,126),(224,220,180)),((159,175,249),(96,226,146)),((144,243,252),(176,255,192)),((240,248,254),(236,255,226))]
# Bone and ghost light, from dark to bright.
INK,SHADE,DULL,BONE,PALE=(8,10,14),(70,64,56),(130,122,98),(190,184,146),(236,232,198)
DEEP,MOSS,GHOST,GLOW,HOT=(4,34,24),(10,92,54),(36,186,92),(112,255,140),(234,255,214)
COLORS=[INK,SHADE,DULL,BONE,PALE,DEEP,MOSS,GHOST,GLOW,HOT]
NONE=len(COLORS)
def vnoise(x,y,s):
    g=np.random.default_rng(s).random((64,64))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);G=lambda a,b:g[b%64,a%64]
    return (G(xi,yi)*(1-fx)+G(xi+1,yi)*fx)*(1-fy)+(G(xi,yi+1)*(1-fx)+G(xi+1,yi+1)*fx)*fy
class Paint:
    """Shapes in pixels of his first frame, in flat colours. K of its pixels are one of the picture's."""
    def __init__(s,box,size,turn=0,about=(0,0),K=6):
        s.box,s.size,s.K=box,size,K;s.im=Image.new('L',(size[0]*K,size[1]*K),NONE);s.d=ImageDraw.Draw(s.im)
        s.c,s.s,s.about=np.cos(turn),np.sin(turn),about;s.k=size[0]*K/(box[2]-box[0])
    def at(s,p):
        x,y=p[0]-s.about[0],p[1]-s.about[1];x,y=s.about[0]+x*s.c-y*s.s,s.about[1]+x*s.s+y*s.c
        return ((x-s.box[0])*s.k,(y-s.box[1])*s.k)
    def poly(s,c,*p):s.d.polygon([s.at(q) for q in p],fill=c)
    def line(s,c,w,*p):
        q=[s.at(v) for v in p];s.d.line(q,fill=c,width=max(1,round(w*s.k)),joint='curve');r=w*s.k/2
        for x,y in (q[0],q[-1]):s.d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def dot(s,c,x,y,rx,ry=None):
        x,y=s.at((x,y));rx*=s.k;ry=rx if ry is None else ry*s.k;s.d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c)
    def done(s):                          # every pixel takes the colour that covers most of it
        a=np.array(s.im);K=s.K;h,w=s.size[1],s.size[0];best=np.zeros((h,w));out=np.full((h,w),NONE)
        for c in np.unique(a):
            v=(a==c).reshape(h,K,w,K).mean((1,3));t=v>best;best[t]=v[t];out[t]=c
        return out
I,S,D,B,P,DE,MO,GH,GL,HO=range(10)
def curve(a,b,c,n=10):
    t=np.linspace(0,1,n)[:,None];a,b,c=map(np.array,(a,b,c));return [tuple(q) for q in (1-t)**2*a+2*t*(1-t)*b+t*t*c]
def horns(p):
    def prong(a,b,c,w):                   # from a root towards a tip, thinner all the way
        q=curve(a,b,c,14);n=len(q)
        for col,k,off in ((I,1.45,0),(D,1,0),(B,.62,-.35),(P,.2,-.6)):
            for i in range(n-1):p.line(col,max(.35,w*k*(1-i/(n-.4))+(.9 if col==I else 0)),(q[i][0]+off,q[i][1]+off),(q[i+1][0]+off,q[i+1][1]+off))
    prong((296,24),(303,20),(309,9),3.4);prong((291,35),(302,34),(310,25),3.4)
    prong((249,46),(238,47),(231,37),3.2);prong((244,38),(237,34),(235,25),2.6)
    prong((273,44),(277,33),(271,21),3.4)
def skull(p):
    p.poly(I,(253,51),(293,45),(298,58),(295,68),(292,73),(291,82),(282,89),(267,90),(259,85),(258,75),(253,69),(251,60))
    p.poly(D,(256,53),(292,47),(295.5,58),(292.5,66),(289.5,71),(288.5,80),(281,86.5),(268,87.5),(261.5,83),(261,73.5),(256,68),(253.5,60))
    p.poly(B,(256,53),(288,48),(290,57),(288,66),(285,71),(284,76),(262.5,77),(261.5,73),(257,67.5),(254.5,60))
    p.poly(P,(257,53.5),(276,50),(274,56),(271,60),(259,56))
    p.poly(P,(262,68.5),(270,70),(268,73.5),(263,72.5));p.poly(P,(277,68),(286,67),(284,71.5),(278,72.5))
    # eyes: slanted sockets with a flame in each
    for dark,lit in ((((254.5,56.5),(270,61.5),(270.5,65),(266,69),(258,67.5),(255,62)),(262.5,63.8)),(((274.5,61.5),(291.5,51.5),(293,58),(289,65.5),(280,67.5),(275,66)),(283.8,61))):
        p.poly(I,*dark);p.dot(MO,*lit,5,3.3);p.dot(GH,*lit,4,2.7);p.dot(GL,*lit,2.9,2);p.dot(HO,*lit,1.5,1.2)
    p.poly(I,(271.5,65.5),(274,65.5),(276.5,72),(273.5,70.8),(270,72.3))
    # teeth, clenched, with light behind them
    p.poly(I,(260.5,74.5),(287.5,73.5),(287,81),(262.5,83))
    p.line(GH,1.1,(262.5,79),(286,77.8))
    for i in range(8):
        x=263+i*3.05;w=2.3
        p.poly(P if i<5 else B,(x,75),(x+w,75-.1),(x+w-.4,78.1 if i not in(1,6) else 79.6),(x+.5,78.3 if i not in(1,6) else 79.8))
        if i!=4:p.poly(B if i<5 else D,(x+.4,80),(x+w-.3,79.9),(x+w,82),(x,82.3))
    p.line(I,.8,(283,48.5),(281,52),(284,55));p.line(I,.7,(262,52.4),(264,55.5),(262.6,58))
    p.line(S,.8,(290,68),(287,72));p.line(S,.9,(267,85.5),(280,84.8))
def ribs(p):
    hole=((247,93),(252,96),(259,89),(268,91),(276,88),(289,91),(300,87),(307,92),(317,91),(313,100),(319,107),(315,115),(317,122),(305,122),(297,127),(286,125),(274,127),(264,123),(252,124),(251,115),(245,109),(249,101))
    p.poly(D,*[(282+(x-282)*1.05,107+(y-107)*1.09) for x,y in hole]);p.poly(I,*hole)
    for c,r in ((MO,1.05),(GH,.74),(GL,.45),(HO,.2)):p.dot(c,281,108,29*r,16.5*r)
    for j in range(6):p.poly(S if j%2 else D,(278.6,90+j*6.2),(284.2,89.8+j*6.2),(285,94.4+j*6.2),(278,94.8+j*6.2))
    for j in range(4):
        y=94.5+j*7.6;w=(27,31,30,24)[j]
        for side in(-1,1):
            x=281+side*3;q=curve((x,y-1.5),(x+side*w*.75,y-4.5),(x+side*(w-3),y+6.5));r=q[:-1] if (j,side)!=(2,1) else q[:6]
            p.line(I,4.3,*r);p.line(D,2.9,*r);p.line(B,1.7,*[(a,b-.6) for a,b in r]);p.line(P,.8,*[(a,b-1) for a,b in r[1:5]])
def crest(p):                             # his flower has withered into a skull
    p.dot(DE,378.6,39.4,10.4);p.dot(GL,378.3,37.4,7.4,6.5);p.poly(GL,(374,40),(383,40),(382.5,47.5),(374.5,47.5))
    p.dot(I,375.3,38.4,2.2,2.5);p.dot(I,381.6,38.4,2.2,2.5);p.poly(I,(378.5,41),(377.4,43.3),(379.6,43.3))
    for x in(376.6,378.7,380.8):p.line(I,.7,(x,44.8),(x,47.5))
HORNS=((238,24),(247,24),(254,42),(266,43),(283,30),(284,4),(301,4),(302,25),(289,42),(278,50),(262,52),(250,52),(238,44))
def recolour(rgb,table):
    src=np.array([c[0] for c in table],float);i=((rgb[...,None,:].astype(float)-src)**2).sum(-1).argmin(-1)
    return np.array([c[1] for c in table],np.uint8)[i],i
def decay(out,i,solid,k,x0,y0):
    """Cracks with light in them, rust, and a tattered banner. k is how much larger than the frames the picture is."""
    h,w=solid.shape;Y,X=np.mgrid[0:h,0:w]/k;X=X+x0;Y=Y+y0
    plate=np.isin(i,(3,5,7,12))&solid
    ridge=np.abs(vnoise(X/15,Y/13,61)*.7+vnoise(X/6,Y/6,62)*.3-.5);where=vnoise(X/38,Y/30,64)
    crack=plate&(where>.54)
    out[crack&(ridge<.030)]=MOSS;out[crack&(ridge<.016)]=GHOST if k<2 else GLOW
    moss=plate&(vnoise(X/9,Y/5,65)*.6+vnoise(X/3,Y/3,66)*.4>.7);out[moss]=(out[moss]*.55+np.array((20,62,44))*.45).astype(np.uint8)
def boneHorns(out,rgb,solid,mask):
    l=rgb.astype(float)@(.3,.5,.2);m=mask&solid&(rgb[...,0]<150)
    for t,c in ((-1,INK),(14,SHADE),(24,DULL),(36,BONE),(62,PALE)):out[m&(l>t)]=c
def dress(rgb,solid,k,head,chest,flag,turn,box,keep=None):
    """Turns a picture of him into the dead king. head, chest and flag are how far those are moved from the first frame."""
    h,w=solid.shape;out,i=recolour(rgb,DEAD);decay(out,i,solid,k,box[0]-chest[0],box[1]-chest[1]);full=solid.copy()
    def part(draw,by,about=(0,0),turn=0):
        p=Paint((box[0]-by[0],box[1]-by[1],box[2]-by[0],box[3]-by[1]),(w,h),turn,about,6 if k<2 else 3);draw(p);return p.done()
    neck=(276,62)
    boneHorns(out,rgb,solid,part(lambda p:p.poly(B,*HORNS),head,neck,turn)!=NONE)
    table=np.array(COLORS,np.uint8)
    def lay(a,where=True):
        nonlocal full
        m=(a!=NONE)&where;out[m]=table[a[m]];full|=m
    a=part(ribs,chest);lay(a,solid&(True if keep is None else keep))
    lay(part(crest,flag),solid)
    a=part(horns,head,neck,turn);lay(a);lay(part(skull,head,neck,turn))
    return np.dstack([out*full[...,None],full*255]).astype(np.uint8)
if __name__=='__main__':
    R=sys.argv[1]
    sheet=np.array(Image.open(R+'/art/Boss.png').convert('RGBA'));new=np.zeros_like(sheet)
    frames=[tuple(map(int,m)) for m in re.findall(r'\{\{(\d+), (\d+), (\d+), (\d+)\}, (-?\d+), (-?\d+)\}',open(R+'/native/Boss.h').read())]
    L=(sheet[...,:3].mean(2)+1)*(sheet[...,3]>128);f0=frames[0]
    base=L[f0[1]:f0[1]+f0[3],f0[0]:f0[0]+f0[2]]
    def find(f,x0,y0,x1,y1,turns=(0,)):   # where a part of the first frame is in another one
        G=np.pad(L[f[1]:f[1]+f[3],f[0]:f[0]+f[2]],60);best=(1e9,)
        for turn in turns:
            m=8;T=base[max(y0-m,0):y1+m,x0-m:x1+m];T=ndimage.rotate(T,-turn,reshape=False,order=1)[min(m,y0):,m:-m][:y1-y0]
            ex=x0+f0[4]-f[4]+60;ey=y0+f0[5]-f[5]+60
            for dy in range(-10,28):
                for dx in range(-45,20):
                    a=G[ey+dy:ey+dy+y1-y0,ex+dx:ex+dx+x1-x0]
                    if a.shape==T.shape:
                        e=((a[::2,::2]-T[::2,::2])**2).mean()
                        if e<best[0]:best=(e,dx,dy,turn)
        return best
    for n,f in enumerate(frames):
        rgb=sheet[f[1]:f[1]+f[3],f[0]:f[0]+f[2],:3];solid=sheet[f[1]:f[1]+f[3],f[0]:f[0]+f[2],3]>128
        b=find(f,250,85,312,128);c=find(f,362,24,394,54);a=find(f,252,20,300,76,(0,) if n<4 else range(-16,17,2))
        sx,sy=f0[4]-f[4],f0[5]-f[5]
        # what hangs before his chest, such as a raised hand, stays in front of his ribs
        mine=L[f[1]:f[1]+f[3],f[0]:f[0]+f[2]];Y,X=np.mgrid[0:f[3],0:f[2]]
        other=base[np.clip(Y-sy-b[2],0,f0[3]-1),np.clip(X-sx-b[1],0,f0[2]-1)]
        keep=ndimage.uniform_filter(np.abs(mine-other),9)<30
        keep=ndimage.binary_opening(keep,iterations=2)
        im=dress(rgb,solid,1,(sx+a[1],sy+a[2]),(sx+b[1],sy+b[2]),(sx+c[1],sy+c[2]),np.radians(a[3]),(0,0,f[2],f[3]),keep)
        new[f[1]:f[1]+f[3],f[0]:f[0]+f[2]]=im
        print(n,'head',a[1:],round(a[0]**.5),'chest',b[1:3],round(b[0]**.5),'flag',c[1:3],round(c[0]**.5))
    Image.fromarray(new).save(R+'/art/Undead.png',optimize=True)
