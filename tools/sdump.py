from script import *
import collections
ends=sorted(set(P))+[TB]
C=collections.Counter(); uniq=collections.OrderedDict(); out=[]; tot=0
for i,p in sorted(enumerate(P),key=lambda x:x[1]):
    e=ends[ends.index(p)+1]; r,o=parse(p,e); out.append('@%d %x'%(i,p))
    for s,op,a in r:
        if op==0:
            for c in a:
                if c not in T: C[c]+=1
            t=dec(a); uniq.setdefault(t,[]).append(s); tot+=len(a); out.append('  "%s"'%t)
        else: out.append('  %02x %s'%(op,' '.join('%x'%x for x in a)))
    if e-o>2: out.append('  !! left %d: %s'%(e-o,dec([hw(o+2*k) for k in range((e-o)//2)])))
open('out/script.txt','w',encoding='utf8').write('\n'.join(out))
print(len(out),tot,'uniq',len(uniq),sum(map(len,uniq)))
print({hex(k):v for k,v in C.most_common(60)})
