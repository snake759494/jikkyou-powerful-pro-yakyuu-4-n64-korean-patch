from lib import *
import pickle,collections
R=refs(0x600); S={}
for t in R:
    L=rdstr(t)
    if L and len(L)>1 and any(c in T and c>0x40 or c&0x800 and c<0x1000 for c in L): S[t]=L
# 거짓 제거
cov=[]
print(len(S),sum(len(v) for v in S.values()))
print(collections.Counter(seg_of(t) for t in S)); print(collections.Counter(tuple(sorted({x[0] for x in R[t]})) for t in S))
# 포인터 없는 문자열
import re
inside=set()
for t,L in S.items(): inside.update(range(t,t+2*len(L),2))
miss=[l for l in open('out/str0.txt',encoding='utf8') if int(l[:6],16) not in inside]
print('miss',len(miss)); open('out/miss.txt','w',encoding='utf8').writelines(miss)
pickle.dump((S,{t:R[t] for t in S}),open('out/str1.pkl','wb'))
open('out/str1.txt','w',encoding='utf8').write('\n'.join('%06x %s %s'%(t,seg_of(t),dec(S[t])) for t in sorted(S)))
