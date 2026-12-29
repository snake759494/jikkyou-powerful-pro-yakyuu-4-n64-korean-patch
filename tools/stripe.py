"""stripe.py [쪽] : 줄마다 색이 오락가락한 자리(STRIPE)를 원본/수정본으로 나란히 → shots/st{k}.png"""
import sys; sys.path.insert(0,'tools')
import numpy as np; from PIL import Image,ImageDraw
import gfx,gfxd
r=np.random.RandomState(3); C=r.randint(30,256,(256,3)).astype(np.uint8); C[0]=(40,60,50)
seen=set(); S=[]
for n,f,s,(x,y,w,h),q,z,oc in gfx.STRIPE:
    print('%s:%s'%(n,f),repr(s),(x,y,w,h),''.join('%x'%v for v in q),'>',''.join('%x'%v for v in z),'ol',oc)
    if (n,f) in seen: continue
    seen.add((n,f)); fl=gfx.F(n); fi=int(str(f).split('.')[0]) if not isinstance(f,int) else f
    a=fl.layers(fi)[0][:150,:260]; b=fl.layers(fi,True)[0][:150,:260]; k=3 if a.shape[1]<130 else 2
    im=Image.new('RGB',(max(a.shape[1]*k*2+6,60),a.shape[0]*k+12)); im.paste(Image.fromarray(C[a.astype(int)&255]).resize((a.shape[1]*k,a.shape[0]*k),0),(0,12)); im.paste(Image.fromarray(C[b.astype(int)&255]).resize((a.shape[1]*k,a.shape[0]*k),0),(a.shape[1]*k+4,12)); ImageDraw.Draw(im).text((0,0),'%d:%d'%(n,fi),fill=(255,255,0)); S.append(im)
k=0;x=y=rh=0;M=Image.new('RGB',(1560,1500))
S.sort(key=lambda m:m.height)
for im in S:
    if x+im.width>1560: x=0;y+=rh;rh=0
    if y+im.height>1500: M.save(f'shots/st{k}.png');k+=1;M=Image.new('RGB',(1560,1500));x=y=rh=0
    M.paste(im,(x,y)); x+=im.width+6; rh=max(rh,im.height)
M.crop((0,0,1560,y+rh)).save(f'shots/st{k}.png'); print('쪽',k+1)
