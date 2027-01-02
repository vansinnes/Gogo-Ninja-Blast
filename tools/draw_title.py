# Makes the pictures of the title screen from tools/title/Title.png. The pixel art is cut into layers that
# can move apart, and redrawn with smooth edges at twice the size. Also draws the words of the logo.
#
# Needs Python 3 with numpy, scipy, Pillow and opencv-python. Takes about two minutes:
#   python3 tools/draw_title.py
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "tools/title/Title.png"
ART = ROOT / "art"
rng=np.random.default_rng(3)
im=np.asarray(Image.open(SOURCE).convert('RGB')).astype(np.float32)
def lab(a):
    # perceptual-ish space
    a=np.sqrt(a/255); return np.stack([a@[.4,.5,.1]*1.5,(a[...,0]-a[...,1]),(a[...,2]-(a[...,0]+a[...,1])/2)*.7],-1)
def kmeans(x,k,it=25):
    s=x[rng.choice(len(x),30000)]; c=[s[0]]
    d=((s-c[0])**2).sum(1)
    for _ in range(k-1):
        c.append(s[rng.choice(len(s),p=d/d.sum())]); d=np.minimum(d,((s-c[-1])**2).sum(1))
    c=np.array(c)
    for _ in range(it):
        l=((s[:,None]-c)**2).sum(2).argmin(1)
        for j in range(k):
            if (l==j).any(): c[j]=s[l==j].mean(0)
    return c
# Redraws a picture as flat areas of k colours whose borders are smoothed by sig pixels.
def vector(im,k,sig,S=4):
    L=lab(im); c=kmeans(L.reshape(-1,3),k)
    h,w=im.shape[:2]
    lb=np.concatenate([((r.reshape(-1,1,3)-c)**2).sum(2).argmin(1) for r in np.array_split(L,40)]).reshape(h,w)
    H,W=h*S,w*S
    b1=np.full((H,W),-1,np.float32);b2=b1.copy()
    col1=np.zeros((H,W,3),np.float32);col2=col1.copy()
    for j in range(k):
        m=(lb==j).astype(np.float32)
        if m.sum()<5: continue
        g=nd.zoom(nd.gaussian_filter(m,sig),S,order=1,grid_mode=True,mode='nearest')
        wide=nd.gaussian_filter(m,sig*1.5)+1e-5
        cc=np.stack([nd.zoom(nd.gaussian_filter(im[...,q]*m,sig*1.5)/wide,S,order=1,grid_mode=True,mode='nearest') for q in range(3)],-1)
        t=g>b1; u=(~t)&(g>b2)
        b2=np.where(t,b1,np.where(u,g,b2)); col2=np.where(t[...,None],col1,np.where(u[...,None],cc,col2))
        b1=np.where(t,g,b1); col1=np.where(t[...,None],cc,col1)
    # antialias between the best two
    d=(b1-b2); gy,gx=np.gradient(d); slope=np.hypot(gx,gy)+1e-4
    a=np.clip(.5+d/slope*.6,.5,1)[...,None]
    return col1*a+col2*(1-a)

# Finds the ninja and the roof. Returns 1 where they are.
def cut_out():
    im=np.asarray(Image.open(SOURCE).convert('RGB'))
    h,w=im.shape[:2]
    m=np.full((h,w),cv2.GC_BGD,np.uint8)
    # generous outline, in the picture's pixels
    outer=np.array([(1040,215),(1120,145),(1270,95),(1320,180),(1420,140),(1500,125),(1580,70),(1672,60),(1672,941),(670,941),(670,890),(880,840),(890,780),(980,745),(972,704),(905,668),(876,610),(862,520),(880,455),(960,430),(1040,455),(1030,390),(1100,350)])
    cv2.fillPoly(m,[outer],cv2.GC_PR_BGD)
    inner=np.array([(1100,230),(1180,160),(1265,130),(1290,180),(1320,250),(1420,290),(1480,310),(1540,480),(1560,560),(1540,700),(1672,720),(1672,930),(700,930),(1000,870),(1080,740),(1000,690),(960,630),(915,590),(900,500),(950,460),(1080,520),(1230,600),(1225,500),(1160,380),(1150,300),(1110,260)])
    cv2.fillPoly(m,[inner],cv2.GC_PR_FGD)
    red=(im[...,0]>90)&(im[...,0]>im[...,1]*1.8+10)&(im[...,0]>im[...,2]*1.3)
    t=np.zeros_like(m);cv2.fillPoly(t,[outer],1)
    m[red&(t>0)]=cv2.GC_FGD
    b=np.zeros((1,65));f=np.zeros((1,65))
    cv2.grabCut(im[...,::-1].copy(),m,None,b,f,8,cv2.GC_INIT_WITH_MASK)
    fg=((m==1)|(m==3)).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(fg); fg=(l==1+s[1:,4].argmax()).astype(np.uint8)
    im=im.astype(int)
    r,g,b=im[...,0],im[...,1],im[...,2]
    yy,xx=np.mgrid[:h,:w]
    moon=(xx-1194)**2+(yy-276)**2<279**2
    moon&=yy<492
    k3=np.ones((3,3),np.uint8);el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    cy=(g>165)&(b>190)&(g>r+15)&~moon&(xx>670)
    # city lights and mist are never this cyan right against him
    grow=fg.copy()
    for _ in range(9): grow=np.where((cv2.dilate(grow,k3)>0)&cy,1,grow).astype(np.uint8)
    grow=cv2.morphologyEx(grow,cv2.MORPH_CLOSE,el(5))
    def holes(m):
        n,l,s,c=cv2.connectedComponentsWithStats(1-m,connectivity=4)
        out=m.copy()
        for i in range(1,n):
            x,y,ww,hh,a=s[i]
            if a<1e4: 
                keep=a>260 and y>200 and not(1120<x<1200 and 230<y<300)
                if not keep: out[l==i]=1
        return out
    zone=np.zeros_like(grow);zone[90:245,1060:1295]=1;zone[360:402,1030:1180]=1
    line=(g<100)&(cv2.dilate(grow,el(27))>0)&moon&(zone>0)
    t=(grow|line).astype(np.uint8)
    t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,el(13))
    grow=np.where(zone>0,t,grow).astype(np.uint8)
    grow=holes(grow)
    # drop hairs
    op=cv2.morphologyEx(grow,cv2.MORPH_OPEN,el(3))
    t=(slice(440,476),slice(1008,1062));op[t]=np.minimum(op[t],cv2.morphologyEx(op,cv2.MORPH_OPEN,el(9))[t])
    n,l,s,_=cv2.connectedComponentsWithStats(op);op=(l==1+s[1:,4].argmax()).astype(np.uint8)
    return op

h,w=im.shape[:2]
yy,xx=np.mgrid[:h,:w].astype(np.float32)
def half(a): return a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,-1).mean((1,3))
def smooth(img,k,sig):
    return half(vector(img,k,sig))
def edge(mask,sig):
    g=nd.zoom(nd.gaussian_filter(mask.astype(np.float32),sig),4,order=1,grid_mode=True,mode='nearest')
    gy,gx=np.gradient(g);a=np.clip(.5+(g-.5)/(np.hypot(gx,gy)+1e-4),0,1)
    return half(a)
def extend(img,valid):
    i=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True); return img[i[0],i[1]]
def save(n,rgb,a=None):
    o=rgb.clip(0,255)
    if a is not None: o=np.concatenate([o,a*255],-1)
    Image.fromarray(o.round().astype('uint8')).save(ART/n,optimize=True)

def draw(part):
    fg=cut_out()
    r,g,b=im[...,0],im[...,1],im[...,2]
    CX,CY,R=1194,276,273
    if part=='ninja':
        r,g,b=im[...,0],im[...,1],im[...,2]
        near=(fg>0)&~nd.binary_erosion(fg>0,iterations=1)&((xx-1194)**2+(yy-276)**2<280**2)&(yy<470)&(g>60)&~(r>g*1.3)
        nin=im.copy();nin[near]=(2,3,12)
        c=(slice(40,941-1),slice(632,1672)) # even
        save('TitleNinja.png',smooth(extend(nin,fg>0)[c],44,2.1),edge(fg[c],2.4))
    if part=='moon':
        cloud=(b-g>45)&(b>120)&(r<150)
        bad=(nd.binary_dilation(fg>0,iterations=5))|nd.binary_dilation(cloud,iterations=6)|((yy>480))
        disc=(xx-CX)**2+(yy-CY)**2<(R-5)**2
        leaf=(r>g*1.5)&(r>70)
        ok=disc&~bad&~nd.binary_dilation(leaf,iterations=4)
        moon=im.copy();have=ok.copy()
        for deg in (14,346,26,334,180,140,220,100,260,60,300):
            t=np.deg2rad(deg);X=CX+(xx-CX)*np.cos(t)-(yy-CY)*np.sin(t);Y=CY+(xx-CX)*np.sin(t)+(yy-CY)*np.cos(t)
            Xi=X.round().astype(int).clip(0,w-1);Yi=Y.round().astype(int).clip(0,h-1)
            m=disc&~have&ok[Yi,Xi]; moon[m]=im[Yi,Xi][m]; have|=m
        moon=extend(moon,have)
        pad=np.pad(moon,((40,0),(0,0),(0,0)),mode='edge')
        q=pad[CY+40-276:CY+40+276,CX-276:CX+276]
        y2,x2=np.mgrid[:1104,:1104]+.5;rr=np.hypot(x2-552,y2-552)
        save('TitleMoon.png',smooth(q,10,2.4),np.clip(2*R-4-rr+.5,0,1)[...,None])
    if part=='clouds':
        boxes=[(735,28,1100,86),(590,160,1000,232),(695,322,1032,376),(1270,66,1556,112),(1476,38,1632,72)]
        H=0;cl=[]
        for x0,y0,x1,y1 in boxes:
            s=(slice(y0,y1),slice(x0,x1)); sky=(s[0],s[1])
            onm=(xx[s]-CX)**2+(yy[s]-CY)**2<(R+4)**2
            m=np.where(onm,(b-g)[s]>42,(b[s]>90)&(g[s]>30)&(r[s]>16)&((b-g)[s]>58)) & (fg[s]==0) & ((r<160)[s])
            n,l,ss,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
            for i in range(1,n):
                if ss[i,4]<60: m[l==i]=0
            C,Am=(smooth(extend(im[s],cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0 if 0 else m),8,2.3),edge(m,2.3))
            Am=Am*np.clip((215-C[...,1:2])/20,0,1)
            teal=nd.binary_dilation((C[...,1]>C[...,2]*.6)&(C[...,0]<45),iterations=4);Am[teal]=0;cl.append((C,Am))
        W=max(c[0].shape[1] for c in cl);H=sum(c[0].shape[0]+4 for c in cl)
        RGB=np.zeros((H,W,3));A=np.zeros((H,W,1));y=0
        for c,a in cl:
            RGB[y:y+c.shape[0],:c.shape[1]]=c;A[y:y+c.shape[0],:c.shape[1]]=a;y+=c.shape[0]+4
        save('TitleClouds.png',RGB,A)
    if part=='city':
        lv=nd.binary_dilation((r>g*1.9)&(r>90)&(b>35)&(g<70),iterations=3)
        bad=nd.binary_dilation(fg>0,iterations=12)|lv
        t=slice(570,940)
        city=extend(im[t],~bad[t])
        save('TitleCity.png',smooth(city,48,1.15),np.repeat(np.clip((np.mgrid[:740,:1][0]-4)/70.,0,1),3344,1)[...,None])

# --- The logo ---
S=4      # drawn this much larger, then shrunk, for smooth edges
# Each letter: width, filled shapes, holes. 100 units high, y down.
L={
'G':(84,[[(18,0),(84,0),(77,26),(30,26),(27,29),(27,71),(30,74),(55,74),(55,62),(42,62),(48,40),(83,40),(83,84),(67,100),(16,100),(0,84),(0,18)]],[]),
'O':(86,[[(18,0),(70,0),(86,16),(86,84),(70,100),(16,100),(0,84),(0,18)]],[[(30,26),(56,26),(59,29),(59,71),(56,74),(30,74),(27,71),(27,29)]]),
'N':(92,[[(0,0),(30,0),(64,52),(64,0),(92,0),(92,100),(64,100),(28,46),(28,100),(0,100)]],[]),
'I':(28,[[(0,0),(28,0),(28,100),(0,100)]],[]),
'J':(78,[[(50,0),(78,0),(78,82),(61,100),(16,100),(0,84),(0,62),(27,62),(27,71),(30,74),(47,74),(50,71)]],[]),
'A':(94,[[(28,0),(66,0),(94,100),(65,100),(60,80),(34,80),(29,100),(0,100)]],[[(44,26),(50,26),(56,57),(38,57)]]),
'B':(86,[[(0,0),(68,0),(82,14),(82,37),(72,48),(86,60),(86,84),(70,100),(0,100)]],[[(27,24),(52,24),(55,27),(55,36),(52,39),(27,39)],[(27,60),(56,60),(59,63),(59,73),(56,76),(27,76)]]),
'L':(70,[[(0,0),(28,0),(28,74),(70,74),(63,100),(0,100)]],[]),
'S':(84,[[(18,0),(84,0),(77,25),(31,25),(28,28),(28,35),(31,38),(68,38),(84,53),(84,84),(68,100),(0,100),(7,75),(53,75),(56,72),(56,65),(53,62),(16,62),(0,47),(0,17)]],[]),
'T':(84,[[(0,0),(84,0),(77,26),(56,26),(56,100),(28,100),(28,26),(0,26)]],[]),
'!':(32,[[(0,0),(32,0),(27,64),(5,64)],[(3,75),(29,75),(29,100),(3,100)]],[]),
}
def word(name,text,size,gap,cols,streaks,cut=None):
    k=size/100*S*4; pad=int(30*4*S*.5); skew=.24; rise=-.055
    W=sum(L[c][0] for c in text)+gap*(len(text)-1)
    lead=size*.95*4*S
    w=int(W*k+skew*100*k+2*pad+lead); h=int(100*k+2*pad+abs(rise)*w+size*.2*4*S)
    w+=-w%S;h+=-h%S
    m=np.zeros((h,w),np.uint8)
    def P(pts,x0): 
        o=[]
        for x,y in pts:
            X=pad+lead+(x0+x)*k+(100-y)*skew*k; Y=pad+y*k+rise*(X-w)
            o.append((X*16,Y*16))
        return np.round(np.array(o)).astype(np.int32)
    x=0
    for c in text:
        ww,add,sub=L[c]
        for a in add: cv2.fillPoly(m,[P(a,x)],255,cv2.LINE_8,4)
        for a in sub: cv2.fillPoly(m,[P(a,x)],0,cv2.LINE_8,4)
        x+=ww+gap
    face=m>0
    for (y,t,l,x0) in streaks:
        q=np.zeros_like(m);cv2.fillPoly(q,[P([(-l,y+t*.5),(x0,y),(x0,y+t)],0)],255,cv2.LINE_8,4);face|=q>0
    yy,xx=np.mgrid[:h,:w].astype(np.float32)
    yl=(yy-rise*(xx-w)-pad)/k     # height within the letters, 0 to 100
    if cut:
        y0,sl,wd=cut; d=(yl-(y0+sl*(xx-pad-lead)/k))
        # the lower part slides along the cut
        sh=int(3*k); M=face
        low=np.roll(M,(0,sh),(0,1))&(np.roll(d,(0,sh),(0,1))>wd/2)
        face=(M&(d<-wd/2))|(low&(d>wd/2))
    f8=face.astype(np.uint8)
    el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    drop=int(size*.11*4*S); body=f8.copy()
    n=12
    for i in range(1,n+1):
        t=np.roll(f8,round(drop*i/n),0); t=np.roll(t,-round(drop*.45*i/n),1); body|=t
    line=cv2.dilate(body,el(int(size*.045*4*S)))
    rgb=np.zeros((h,w,3),np.float32)
    hi,top,mid,bot,side1,side2=[np.array([int(c[i:i+2],16) for i in (0,2,4)],np.float32) for c in cols]
    rgb[:]=np.array([5,7,28])
    gd=np.clip(yl/110,0,1)[...,None]
    b=body>0; rgb[b]=(side1*(1-gd)+side2*gd)[b]
    split=53-.10*(xx-pad-lead)/k+6
    g=np.clip(yl/split,0,1)[...,None]; up=top*(1-g)+mid*g
    g2=np.clip((yl-split)/(100-split),0,1)[...,None]; dn=mid*.86*(1-g2)+bot*g2
    col=np.where((yl<split)[...,None],up,dn); rgb[face]=col[face]
    e=max(1,int(size*.022*4*S))
    hl=face&~(np.roll(f8,(e,-e//3),(0,1))>0); rgb[hl]=hi
    a=(line>0).astype(np.float32)*255
    o=np.concatenate([rgb*(a[...,None]/255),a[...,None]],-1)
    o=o.reshape(h//S,S,w//S,S,4).mean((1,3)); al=o[...,3:]
    o[...,:3]=np.where(al>0,o[...,:3]*255/np.maximum(al,1),0)
    ys,xs=np.where(al[...,0]>0); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
    Image.fromarray(o.round().clip(0,255).astype('uint8')).save(ART/f'Logo{name}.png',optimize=True)

# The leaf on the roof, by itself, for those on the wind.
def leaf():
    a=Image.open(ART/'TitleNinja.png').convert('RGB').crop((1760,1480,2050,1740))
    x=np.asarray(a).astype(float);m=(x[...,0]>120)&(x[...,0]>x[...,1]*2.2)
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'));m=(l==1+s[1:,4].argmax())
    al=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0)-.35)/.5,0,1)
    inside=cv2.erode(m.astype('uint8'),np.ones((3,3)))
    o=np.dstack([cv2.inpaint(np.asarray(a),1-inside,5,cv2.INPAINT_TELEA),al*255]).astype('uint8')
    ys,xs=np.where(al>0);Image.fromarray(o[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(ART/'TitleLeaf.png')

if __name__=='__main__':
    with Pool(4) as pool:
        pool.map(draw,['ninja','moon','clouds','city'])
    leaf()
    word('Gogo','GOGO',38,7,['fffbd8','ffe45c','ffc42e','ff8a12','b2420c','6d1c10'],[(22,10,62,24),(62,8,44,24)])
    word('Ninja','NINJA',66,8,['ffffff','ffffff','e4fbff','8fe6ff','2f62d6','142a80'],[(14,7,64,20),(34,5,44,20),(66,9,78,20),(86,5,40,20)],(60,-.055,3.4))
    word('Blast','BLAST!',54,8,['ffe9a8','ff8a3c','ff4a30','f0122e','8a0a30','45062a'],[(20,7,50,24),(70,9,74,24)])
