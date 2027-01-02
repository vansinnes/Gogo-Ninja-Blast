# Paints art/Storm.png at twice the game's size, and writes the sounds audio/Cue12.wav to Cue15.wav.
# Run: python3 tools/draw_storm.py . from the project folder, with NumPy and Pillow installed.
import numpy as np, wave, sys
from PIL import Image
R=sys.argv[1]; rng=np.random.default_rng(7)
def vnoise(x,y,s):
    g=np.random.default_rng(s).random((64,64))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);G=lambda a,b:g[b%64,a%64]
    return (G(xi,yi)*(1-fx)+G(xi+1,yi)*fx)*(1-fy)+(G(xi,yi+1)*(1-fx)+G(xi+1,yi+1)*fx)*fy
FIRE=[(.16,(120,16,24,255)),(.3,(214,40,22,255)),(.47,(255,112,24,255)),(.66,(255,190,56,255)),(.84,(255,246,196,255))]
MOON=[(.1,(70,6,40,255)),(.24,(168,10,48,255)),(.42,(255,44,72,255)),(.6,(255,140,140,255)),(.74,(255,246,238,255))]
def bands(v,pal):
    o=np.zeros(v.shape+(4,),np.uint8)
    for t,c in pal:o[v>=t]=c
    return o
def over(a,b):
    m=b[...,3]>0;a[m]=b[m];return a
W,H=1024,400
sheet=np.zeros((H,W,4),np.uint8);tiles={}
def put(name,im,x,y):
    h,w=im.shape[:2];assert (sheet[y:y+h,x:x+w]==0).all() and y+h<=H and x+w<=W,name
    sheet[y:y+h,x:x+w]=im;tiles.setdefault(name,(x,y,w,h))
# flaming arrow, pointing right
for f in range(5):
    w,h=136,32;Y,X=np.mgrid[0:h,0:w].astype(float);c=15.5
    u=(w-8-X)/(w-8)                       # 0 at the head, 1 at the tail end
    wob=(vnoise(X/13+f*5.3,Y*0+f,3)-.5)*9*u
    half=(3+17*np.clip(u+.06,0,1)**.5*(1-np.clip(u,0,1))**.8)
    d=np.abs(Y-c-wob)/half
    n=vnoise(X/9+f*3.7,Y/3.2,11+f)
    v=(1-d)*1.25*(1-u*.5)+(n-.5)*.9*(.3+u);v[(u<0)|(u>1)]=0
    im=bands(np.clip(v,0,1)*(f<4),FIRE)   # the last frame does not burn
    shaft=(np.abs(Y-c)<1.6)&(X>34)&(X<w-20);im[shaft]=(58,34,40,255);im[(Y==15)&(X>34)&(X<w-20)]=(150,98,66,255)
    for k in range(3):                    # lacquered bands
        im[(np.abs(Y-c)<2)&(X>=58+k*18)&(X<61+k*18)]=(230,180,70,255)
    fl=(X>30)&(X<56)&(np.abs(Y-c)<(56-X)*.45+1.5)&(np.abs(Y-c)>1)&(np.abs(Y-c)<7.5-(np.abs(X-36)<0)*1)
    im[fl]=(206,28,56,255);im[fl&((X.astype(int)%6)<2)]=(92,10,40,255);im[fl&(np.abs(np.abs(Y-c)-6.5)<1)]=(255,120,110,255)
    hd=(X>w-26)&(X<w-1)&(np.abs(Y-c)<np.minimum((w-1-X)*.42,(X-(w-26))*1.3+1))
    im[hd]=(178,190,226,255);im[hd&(Y<c)]=(250,252,255,255);im[hd&(np.abs(Y-c)>np.minimum((w-1-X)*.42,9)-1.3)]=(74,70,120,255)
    put('ArrowArt',im,f*140,0)
# upright flame
for f in range(6):
    w,h=44,64;Y,X=np.mgrid[0:h,0:w].astype(float);t=(h-1-Y)/h
    sway=(vnoise(t*3-f*.5+9,t*0+2,5)-.5)*22*t
    half=17*np.sin(np.pi*np.clip(t*.86+.14,0,1))**.8*(1-t*.55)
    d=np.abs(X-21.5-sway)/np.maximum(half,.5)
    n=vnoise(X/7,Y/9+f*1.15,21)
    v=(1-d)*1.25-t*.55+(n-.5)*.9*t**.5
    v[(X<1)|(X>w-2)]=0
    put('FlameArt',bands(np.clip(v,0,1),FIRE),f*48,40)
# flying cut, its front on the right
for f in range(3):
    w,h=560,72;Y,X=np.mgrid[0:h,0:w].astype(float);c=35.5;u=X/(w-1)
    body=30*np.clip(u/.8,0,1)**1.5*np.clip((1-u)/.2,0,1)**.62
    d=np.abs(Y-c)/np.maximum(body,.01)
    n=vnoise(X/34-f*2.1,Y/3.,31+f);n2=vnoise(X/12-f*4,Y/2.,41+f)
    v=(1-d)+( n-.5)*1.0*np.clip(d,0,1)*(1.15-u)+(n2-.5)*.35*np.clip(d,0,1)
    v=np.where(body>0.6,v,0)
    # the edge itself is a white-hot line from end to end, and the curved front shines
    v=np.where((np.abs(Y-c)<np.minimum(1+2.5*u,(w-X)*.2+.6))&(u>.03),np.maximum(v,.9),v)
    put('CutArt',bands(np.clip(v,0,1),MOON),0 if f<2 else 0,112+f*76)
# shock ring
w=h=192;Y,X=np.mgrid[0:h,0:w].astype(float);r=np.hypot(X-95.5,Y-95.5)/94;a=np.arctan2(Y-95.5,X-95.5)
n=vnoise((a+4)*6,r*9,51);v=(1-np.abs(r-.88)/.1)+(n-.5)*.9*(r<.9);v[(r>.99)|(r<.55)]=0;v=np.where(np.abs(r-.95)<.012,1,v)
put('RingArt',bands(np.clip(v,0,1)*.9,MOON),600,112)
Image.fromarray(sheet).save(R+'/art/Storm.png',optimize=True)
for k,v in tiles.items():print(f"inline constexpr Tile {k} = {{{', '.join(map(str,v))}}};")
# ---- sounds
S=32000
def t(d):return np.arange(int(S*d))/S
def filt(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/S);F*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4);return np.fft.irfft(F,len(x))
def save(i,x,peak):
    x=np.tanh(x/np.abs(x).max()*1.4);x=x/np.abs(x).max()*peak;k=int(S*.03);x[-k:]*=np.linspace(1,0,k)
    with wave.open(f'{R}/audio/Cue{i:02d}.wav','wb') as o:
        o.setnchannels(1);o.setsampwidth(2);o.setframerate(S);o.writeframes((x*32767).astype('<i2').tobytes())
T=t(1.25);p=2*np.pi*np.cumsum(86-34*T+5*np.sin(2*np.pi*23*T))/S      # roar
saw=sum(np.sin(p*k)/k for k in range(1,16));env=np.minimum(T/.07,1)*np.exp(-np.maximum(T-.45,0)*3.6)
grit=filt(rng.normal(size=len(T)),180,1500);save(12,(filt(saw,60,1300)*(1+.5*np.sin(2*np.pi*31*T))+grit/np.abs(grit).max()*1.1)*env,.85)
T=t(1.1);x=np.zeros(len(T))                                            # bows loosed, then whistling up
for k in range(22):
    s=int((.01+.3*rng.random()**1.3)*S);q=t(.14);x[s:s+len(q)]+=.6*np.sin(2*np.pi*(190+rng.random()*150)*q)*np.exp(-q*38)
    s=int((.05+.35*rng.random())*S);q=t(.55);f0=900+rng.random()*900;x[s:s+len(q)]+=.16*np.sin(2*np.pi*np.cumsum(f0+900*q/.55)/S)*np.sin(np.pi*q/.55)**2
air=filt(rng.normal(size=len(T)),700,5200);save(13,x+air/np.abs(air).max()*np.sin(np.pi*T/1.1)**2*.9,.6)
T=t(.55);x=np.zeros(len(T))                                            # a wave of arrows striking
for k in range(14):
    s=int(.3*rng.random()*S);q=t(.12);x[s:s+len(q)]+=np.sin(2*np.pi*(95+rng.random()*70)*q)*np.exp(-q*34)+.5*filt(rng.normal(size=len(q)),900,5000)*np.exp(-q*70)
save(14,x,.6)
T=t(1.1);ring=sum(a*np.sin(2*np.pi*f*T)*np.exp(-T*d) for f,a,d in((2140,.5,5),(3270,.42,6),(4730,.3,8),(6110,.2,11)))  # the great cut
sw=filt(rng.normal(size=len(T)),900,7000);sw/=np.abs(sw).max();boom=np.sin(2*np.pi*np.cumsum(38+120*np.exp(-T*16))/S)*np.exp(-T*4.5)
save(15,ring*.8+sw*np.exp(-((T-.05)/.07)**2)*1.5+boom*1.5,.85)
