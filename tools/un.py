"""un.py 파일.. : 고치지 않은 프레임만 모아 보기 → shots/un_첫파일_N.png
(cmp4 변형) 그 파일의 고친 4비트 프레임을 원본(위)/수정본(아래)으로 → shots/un_N.png"""
import sys; sys.path.insert(0,'tools')
import numpy as np; from PIL import Image,ImageDraw
import gfx; S0=set(map(int,sys.argv[1:])); gfx.ONLY=S0
import gfxd
C=np.array([[(v%16)*16]*3 for v in range(256)],np.uint8); C[0]=(40,60,110); S=[];seen=set()
for n in sorted(S0):
    fl=gfx.F(n)
    for i,(o,L) in enumerate(fl.F):
        if o is None or not L: continue
        a=fl.layers(i)[0]; b=fl.layers(i,True)[0]
        if a.shape!=b.shape: continue
        d=a!=b
        if d.any() or a.size>120000 or not a.any(): continue
        d=a>0; y=np.nonzero(d.any(1))[0]; x=np.nonzero(d.any(0))[0]; sl=(slice(max(0,y[0]-2),y[-1]+3),slice(max(0,x[0]-2),x[-1]+3)); k=b[sl].tobytes()
        if k in seen: continue
        seen.add(k); S.append(('%d:%d'%(n,i),a[sl],b[sl]))
W,H=1520,1500; P=[];M=None;x=y=rh=0
for k,a,b in S:
    q=2; w,h=max(a.shape[1]*q,44)+6,a.shape[0]*q+16
    if M is None or x+w>W: x=0;y+=rh;rh=0
    if M is None or y+h>H: M=Image.new('RGB',(W,H)); P.append(M); D=ImageDraw.Draw(M); x=y=rh=0
    D.text((x,y),k,fill=(255,255,0))
    for j,g in enumerate((a,)): M.paste(Image.fromarray(C[g.astype(np.uint8)]).resize((g.shape[1]*q,g.shape[0]*q),0),(x,y+11+j*(g.shape[0]*q+2)))
    x+=w; rh=max(rh,h)
for i,m in enumerate(P): m.save(f'shots/un_{sys.argv[1]}_{i}.png')
print(len(S),len(P))
