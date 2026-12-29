"""대본 -> 메시지 단위. 단위=연속된 문자열+인라인 출력(+색)"""
from script import *
import collections
INL={0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1f,0x20,0x21,0x24,0x25,0x3f,6,0x3e,0x40,0x41,0x26,0x27}
INL-={0x26,0x27,0x40,0x41}
ends=sorted(set(P))+[TB]
nxt={p:ends[ends.index(p)+1] for p in set(P)}
def tag(op,a): return '[%x%s]'%(op,''.join(':%x'%x for x in a))
XP=[(0x1917e0+4*i) for i in range(40)]+[(0x1934f0+4*i) for i in range(60)]
XT=[struct.unpack_from('>I',ROM,o)[0]-0x802c93e0+0x195b60 for o in XP]+[0x19fe64]
_R=refs(0x600); XI={}
for _t,_L in _R.items():
    if 0x19d7a0<=_t<TB and _t not in set(P)|set(XT):
        _q=[x for x in _L if x[0]=='i' and (0xe41a0<=x[1]<0xeff60 or 0x195b60<=x[1]<0x19d7a0)]
        _p=parse(_t,TB)[0]
        if _q and _p and _p[-1][1] in(5,7) and len(_p)<200: XI[_t]=_q
XX=set(XT)|set(XI)
ALL=sorted(set(P)|set(XT)|{TB})
def blocks():
    seen=set()
    for i,p in sorted(enumerate(P),key=lambda x:x[1]):
        if p in seen: continue
        seen.add(p); yield i,p,parse(p,nxt[p])[0]
    for t in sorted(XX-set(P)):
        r=parse(t,TB)[0]; assert r[-1][1] in(5,7); yield -1,t,r
def split(r):
    """[('u',[ops])|('o',op)]"""
    out=[];cur=[]
    def fl():
        nonlocal cur
        if cur:
            if any(x[1]!=6 for x in cur): out.append(('u',cur))
            else: out.extend(('o',x) for x in cur)
            cur=[]
    for x in r:
        if x[1]==0 or x[1] in INL: cur.append(x)
        else: fl(); out.append(('o',x))
    fl(); return out
def utext(u): return ''.join(dec(a[:-1]) if op==0 else tag(op,a) for s,op,a in u)
if __name__=='__main__':
    U=collections.OrderedDict(); W=collections.Counter(); H=collections.Counter()
    pre=collections.Counter()
    for i,p,r in blocks():
        for k,x in split(r):
            if k=='u':
                t=utext(x); U.setdefault(t,[]).append((i,x[0][0]))
                import re
                ls=re.sub(r'\[6:\d\]','',t).split('\\n'); H[len(ls)]+=1
                for l in ls:
                    if '[' not in l: W[len(l)]+=1
    print(len(U),sum(len(t) for t in U)); print(sorted(W.items())[-18:],H)
    L=[t for t in U if '[' not in t]; L.sort(key=lambda t:-max(map(len,t.split('\\n'))))
    print('\n'.join(L[:12])); print([t for t in U if '\\n' in t][:14])
    print([t for t in U if '<' in t or '{' in t][:20])
def gaps():
    """참조되지 않는 빈틈 (포인터·lui/addiu 참조가 있는 곳은 제외)"""
    cov=sorted((p,r[-1][0]+2*(1+len(r[-1][2]))) for i,p,r in blocks()); G=[];e=0x19d7a0
    for a,b in cov:
        if a>e: G.append((e,a))
        e=max(e,b)
    G.append((e,TB)); T=sorted(t for t in refs(0x600) if 0x19d7a0<=t<TB)
    return [(a,b) for a,b in G if b-a>=8 and not any(a<=t<b for t in T)],[(a,b,[hex(t) for t in T if a<=t<b]) for a,b in G if any(a<=t<b for t in T)]
