"""zc.py [-o] N:F:배율[:x,y,w,h] ... : 고친 뒤(-o 원본) 프레임을 구별색으로 확대 → shots/zc.png"""
import sys; sys.path.insert(0,'tools')
import numpy as np; from PIL import Image,ImageDraw
import gfx
a=sys.argv[1:]; new='-o' not in a; a=[x for x in a if x!='-o']
gfx.ONLY={int(x.split(':')[0]) for x in a}
if new: import gfxd
r=np.random.RandomState(3); C=r.randint(30,256,(256,3)).astype(np.uint8); C[0]=(40,60,50)
M=Image.new('RGB',(1560,1500)); D=ImageDraw.Draw(M); x=y=rh=0
for q in a:
    p=q.split(':'); n,f,s=map(int,p[:3]); G=gfx.F(n).layers(f,new)[0]
    if len(p)>3: X,Y,W,H=map(int,p[3].split(',')); G=G[Y:Y+H,X:X+W]
    im=Image.fromarray(C[G.astype(int)&255]).resize((G.shape[1]*s,G.shape[0]*s),0)
    if x+im.width>1560: x=0; y+=rh+14; rh=0
    D.text((x,y),q,fill=(255,255,0)); M.paste(im,(x,y+12)); x+=im.width+8; rh=max(rh,im.height)
M.crop((0,0,1560,min(1500,y+rh+14))).save('shots/zc.png')
