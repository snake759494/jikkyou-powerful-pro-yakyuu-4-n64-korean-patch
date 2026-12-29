import sys,struct; sys.path.insert(0,'tools'); from tbl import *
r=open('data/orig.z64','rb').read(); w=struct.unpack('>%dH'%(0x1dd000//2),r[:0x1dd000])
def ok(c): return c in T or 0x800<=c<0x960 or c in(0x4000,0x5000) or 0x1000<=c<0x1010 or 0x2000<=c<0x2040 or 0x3000<=c<0x3800 or 0x120<=c<0x580
out=[];i=0x1000//2
while i<len(w):
    if ok(w[i]):
        j=i
        while j<len(w) and ok(w[j]): j+=1
        if j<len(w) and w[j]>=0xf000 and sum(1 for k in range(i,j) if w[k] in T)>=1:
            s=dec(w[i:j+1]); jp=sum('ぁ'<=c<='ヿ' or '一'<=c<='龠' for c in s)
            if jp>=2 or (jp>=1 and j-i<=2): out.append((i*2,j-i,s))
        i=j
    i+=1
open('out/str0.txt','w',encoding='utf8').write('\n'.join('%06x %s'%(a,s) for a,n,s in out))
print(len(out),sum(n for a,n,s in out))
import collections
print(sorted(collections.Counter(a>>14 for a,n,s in out).items()))
