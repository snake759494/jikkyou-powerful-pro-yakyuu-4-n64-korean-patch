"""edge.py : 새로 그린 글자 중 자리(r) 끝에 닿고 그 바로 옆이 테두리 색인 것 → 잘려 보일 수 있는 후보"""
import sys; sys.path.insert(0,'tools')
import numpy as np, gfx
C=[]
_a=gfx.T
def T(n,fr,s,r=None,**o):
    k=len(gfx.SHOW); _a(n,fr,s,r,**o)
gfx_show=gfx.SHOW
import gfxd
for n,fr,r,s,used,oc,sh,i in gfx.SHOW:
    if not s or not r: continue
    fl=gfx.F(n); G=fl.layers(fr,True,only=i)[0]; O=fl.layers(fr,only=i)[0]; x,y,w,h=map(int,r)
    if x+w+1>=G.shape[1]: continue
    a=G[y:y+h,x+w-1]; b=G[y:y+h,x+w]; same=(a==b).mean(); bg=np.bincount(G[y:y+h,x:x+w].ravel()).argmax()
    if len(set(b.tolist()))==1 and b[0]!=bg and (a!=bg).any() and oc is None: print(n,fr,r,s,used)
