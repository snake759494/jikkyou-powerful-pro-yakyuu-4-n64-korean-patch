"""hole.py : 원본에서 꽉 차 있던(불투명) 그림이 고친 뒤 구멍(0)이 생긴 프레임을 찾는다"""
import sys; sys.path.insert(0,'tools')
import numpy as np, gfx, gfxd
R=[]
for n in sorted(gfx.FILES):
    fl=gfx.F(n)
    for i,(o,L) in enumerate(fl.F):
        if o is None or not L: continue
        try: a=fl.layers(i)[0]; b=fl.layers(i,True)[0]
        except Exception: continue
        if a.shape!=b.shape or not (a!=b).any(): continue
        A=a.astype(int)>0; B=b.astype(int)>0
        ys,xs=np.nonzero((a!=b)); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        s=A[y0:y1,x0:x1].mean(); h=(A&~B)[y0:y1,x0:x1].sum()
        if s>.93 and h>=3: R.append((h/((y1-y0)*(x1-x0)),n,i,h,round(s,2),(x0,y0,x1-x0,y1-y0)))
for q in sorted(R,reverse=True): print('%d:%d 구멍 %d 채움 %.2f'%(q[1],q[2],q[3],q[4]),tuple(int(v) for v in q[5]))
