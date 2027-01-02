# Paints art/Reborn.png, the title card of the undead Oni King at twice the game's size, and writes native/Reborn.h.
# Run tools/draw_entrance.py first, then: python3 tools/draw_reborn.py . from the project folder, with NumPy, SciPy and Pillow.
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import draw_undead as dead
from draw_undead import vnoise
R=sys.argv[1];W,H=2048,2048
sheet=np.zeros((H,W,4),np.uint8);tiles={}
def put(name,im,x,y):
    h,w=im.shape[:2];assert y+h<=H and x+w<=W and (sheet[max(y-4,0):y+h+4,max(x-4,0):x+w+4]==0).all(),name
    sheet[y:y+h,x:x+w]=im;tiles[name]=(x,y,w,h)
card=np.array(Image.open(R+'/art/Entrance.png').convert('RGBA'))
# ---- the king, from his living picture. Its colours are the second ones of KING in tools/draw_entrance.py.
LIVING=[(5,1,12),(13,9,46),(50,4,40),(21,17,70),(88,7,54),(33,27,96),(66,20,76),(46,42,126),(132,8,54),(92,36,84),(184,10,64),(138,66,84),
 (34,66,176),(238,24,84),(180,96,96),(112,84,140),(58,120,222),(214,122,104),(86,194,246),(238,148,110),(250,178,128),(166,166,252),(164,236,255),(222,240,255)]
dead.DEAD=[(a,d[1]) for a,d in zip(LIVING,dead.DEAD)]+[((250,78,172),(86,246,146)),((178,40,132),(24,140,84))]
king=card[0:686,0:1282];S=2.8
solid=king[...,3]>128
put('DeadKingArt',dead.dress(king[...,:3],solid,S,(0,0),(0,0),(0,0),0,(0,0,1282/S,686/S)),0,0)
# ---- the sky, in the green of a graveyard
def grave(rgb):
    r,g,b=(rgb[...,i].astype(float) for i in range(3));return np.stack([r*.14+g*.62,r*.94+g*.1,b*.34+r*.16],-1).clip(0,255)
sky=card[690:1410,0:1280].copy();sky[...,:3]=grave(sky[...,:3]);put('DeadSkyArt',sky,0,690)
# ---- his face, close up in the dark
w,h=1280,360;u=24;x0,y0=246.5,55.2
p=dead.Paint((x0,y0,x0+w/u,y0+h/u),(w,h),K=1);dead.skull(p);a=np.array(p.im)
Y,X=np.mgrid[0:h,0:w].astype(float)       # the edges wander, like those of chipped bone
wx=(X+(vnoise(X/46,Y/46,81)-.5)*34+(vnoise(X/13,Y/13,82)-.5)*9).clip(0,w-1).astype(int);wy=(Y+(vnoise(X/46,Y/46,83)-.5)*26+(vnoise(X/13,Y/13,84)-.5)*9).clip(0,h-1).astype(int)
a=a[wy,wx]
from scipy import ndimage
level=np.choose(np.where(a<5,a,0),(0,.3,.55,.8,1.)).astype(float);hole=(a==0)|(a>=5);level=ndimage.gaussian_filter(np.where(hole,.0,level),11)
pit=ndimage.gaussian_filter(hole.astype(float),26)
ridge=np.abs(vnoise(X/70,Y/60,85)*.65+vnoise(X/26,Y/24,86)*.35-.5);level+=(vnoise(X/60,Y/20,87)-.5)*.3+(vnoise(X/16,Y/9,88)-.5)*.16-.34*pit-.5*np.exp(-(ridge/.012)**2)*(vnoise(X/150,Y/110,89)>.58)
level*=1-.5*np.clip(X/w-.62,0,1)/.38
PAL=np.array([(3,7,8),(10,20,20),(20,38,34),(36,58,46),(58,82,60),(86,108,76),(118,134,96)]);k=np.where(hole,0,np.clip((level*8.2).astype(int)-0,0,6))
face=PAL[k].astype(float);face[hole]=(2,6,7)
outside=np.array(p.im)[wy,wx]==dead.NONE;face[outside]=(2,8,8)
put('SkullArt',np.dstack([face,np.full((h,w),255)]).astype(np.uint8),0,1414)
# ---- what burns in his eyes: a flame that trails up and out. Both are the same, one is mirrored.
w,h=320,300;Y,X=np.mgrid[0:h,0:w].astype(float);cx,cy=150,200;dx,dy=X-cx,Y-cy
rise=np.clip(-dy/170,0,1);sway=rise**1.3*95+(vnoise(Y/24,Y*0,91)-.5)*26*rise;half=66*np.clip(1-rise,0,1)**.8*np.where(dy>0,np.sqrt(np.clip(1-(dy/40)**2,0,1)),1)
d=np.abs(dx-sway)/np.maximum(half,.5);n=vnoise(X/17,Y/30,92);v=np.clip((1-d)*1.2-rise*.35+(n-.5)*.7*(.25+rise),0,1)*(np.maximum(-dy/175,dy/40)<1)
core=np.hypot(dx/34,dy/24)
im=np.zeros((h,w,4))
for t,c in ((.1,(6,70,44)),(.24,(18,150,76)),(.42,(72,236,118)),(.62,(168,255,170)),(.8,(240,255,224))):im[v>=t]=c+(255,)
im[core<1]=(168,255,170,255);im[core<.62]=(250,255,240,255)
glow=np.exp(-(np.hypot(dx,dy)/78)**2)*np.clip(1-np.hypot(dx/150,dy/96),0,1)**.5;m=im[...,3]==0;im[m]=np.stack([0*glow+40,0*glow+220,0*glow+110,glow*190],-1)[m]
put('EyeFireArt',im.astype(np.uint8),1288,596)
flare=card[0:592,1288:2048].copy();f=flare[...,:3].astype(float);flare[...,:3]=np.stack([f[...,1]*.9+20,f[...,0],f[...,2]*.5+f[...,1]*.5],-1).clip(0,255);put('DeadFlareArt',flare,1288,0)
# ---- lettering, cut as in tools/draw_entrance.py
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'draw_entrance.py')).read()
def piece(a,b):i=src.index(a);return src[i:src.index(b,i)]
from PIL import ImageFilter
exec(piece('def shift(','# ---- enlarging'));exec(piece('def cover(','def burning('));exec(piece('def cut(','# traced'));exec(piece('KINGLY=','PAPER'));exec(piece('TALL,LEAN','def letters'))
PAPER,INK=(232,255,222),(6,92,54)
FU=[[(40,62),(700,24),(706,104),(424,124),(36,150)],[(338,112),(452,122),(318,330),(66,540),(28,488),(214,306)],
 [(322,262),(424,232),(420,706),(330,730)],[(436,300),(520,262),(706,436),(652,520)]]
SHI=[[(24,46),(706,14),(712,86),(26,126)],[(186,104),(296,104),(214,286),(74,428),(34,380),(128,250)],
 [(176,226),(372,196),(362,306),(226,634),(50,744),(26,694),(176,530),(262,290),(160,306)],[(148,356),(236,404),(212,486),(122,428)],
 [(420,136),(526,122),(520,566),(636,560),(668,446),(712,452),(708,668),(420,676)],[(656,186),(708,266),(516,408),(516,312)]]
k=.235
put('KanjiFuArt',cut(FU,[],(-24,-24),k,(190,200),8,4,PAPER,INK),1288,910)
put('KanjiShiArt',cut(SHI,[],(-24,-24),k,(190,200),8,4,PAPER,INK),1484,910)
put('KanjiOArt',cut(KINGLY,[],(30,752),k,(190,186),8,4,PAPER,INK),1680,910)
def letters():
    P,Q=[],[];x=[93]
    N=lambda a:[bar(a,0,a+53,TALL),bar(a+87,0,a+140,TALL),[(a,0),(a+59,0),(a+140,TALL),(a+81,TALL)]]
    E=lambda a:[bar(a,0,a+62,TALL),bar(a,0,a+121,58),bar(a,113,a+116,167),bar(a,234,a+121,TALL)]
    def add(w,p,q=()):P.extend(p);Q.extend(q);x[0]+=w+34
    a=x[0];add(129,[bar(a,0,a+129,58),bar(a+34,0,a+95,TALL)])
    a=x[0];add(149,[bar(a,0,a+63,TALL),bar(a+86,0,a+149,TALL),bar(a+43,101,a+103,159)])
    a=x[0];add(121,E(a));x[0]+=44
    a=x[0];add(146,[oval(a,a+146,40,TALL+4,62,76),bar(a,0,a+60,200),bar(a+86,0,a+146,200)],[bar(a+60,-9,a+86,190),oval(a+55,a+91,120,TALL-51,18,24)])
    a=x[0];add(140,N(a))
    for n in range(2):
        if n:a=x[0];add(121,E(a));a=x[0];add(160,[[(a,TALL),(a+50,0),(a+112,0),(a+162,TALL),(a+102,TALL),(a+92,232),(a+70,232),(a+60,TALL)]],[[(a+81,70),(a+89,178),(a+73,178)]])
        a=x[0];add(152,[oval(a,a+152,0,TALL,70,82),bar(a,0,a+70,TALL)],[oval(a+55,a+96,54,TALL-54,20,26),bar(a+62,54,a+76,TALL-54)])
    x[0]+=44
    a=x[0];add(150,[bar(a,0,a+60,TALL),[(a+60,176),(a+60,104),(a+87,0),(a+150,0),(a+117,138),(a+150,TALL),(a+88,TALL),(a+70,168)]])
    a=x[0];add(60,[bar(a,0,a+60,TALL)]);a=x[0];add(140,N(a))
    a=x[0];add(153,[oval(a,a+153,-4,TALL+4,66,76),bar(a+121,160,a+150,TALL)],[oval(a+61,a+93,52,TALL-51,16,22),bar(a+77,101,a+165,121),bar(a+77,110,a+93,176),[(a+102,TALL+9),(a+121,TALL+9),(a+121,258)]])
    return P,Q,x[0]
P,Q,end=letters();P,Q=([[(x-y*LEAN,y+67) for x,y in p] for p in ps] for ps in (P,Q));z=.2366
put('DeadNameArt',cut(P,Q,(30,41),z,(int((end+10)*z),90),5,3.5,PAPER,INK),1288,1120)
Image.fromarray(sheet).save(R+'/art/Reborn.png',optimize=True)
eyes=[((262.5-x0)*u/1280,(63.8-y0)*u/360),((283.8-x0)*u/1280,(61-y0)*u/360)]
out=['#pragma once','#include "Sprites.h"','namespace blast {','// The undead Oni King\'s title card, regions of art/Reborn.png. The sheet is drawn at twice the game\'s size.',
 '// rebornSheet is that texture\'s index in the ART list in main.gd. Written by tools/draw_reborn.py.','inline constexpr int rebornSheet = 14;']
out+=[f"inline constexpr Tile {k} = {{{', '.join(map(str,v))}}};" for k,v in tiles.items()]
out+=['// Where his eyes are in SkullArt, as fractions of the tile, and where the middle of an eye is in EyeFireArt.']
out+=[f'inline constexpr float deadEyeX[] = {{{eyes[0][0]:.4f}f, {eyes[1][0]:.4f}f}}, deadEyeY[] = {{{eyes[0][1]:.4f}f, {eyes[1][1]:.4f}f}};','inline constexpr float fireEyeX = 150, fireEyeY = 200;','}']
open(R+'/native/Reborn.h','w').write('\n'.join(out)+'\n');print('\n'.join(out))
