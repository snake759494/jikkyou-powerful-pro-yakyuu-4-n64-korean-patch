from lib import *
import struct
TB=0x1c8a40; NB=1747
P=[struct.unpack_from('>I',ROM,TB+4*i)[0]-0x802c93e0+0x195b60 for i in range(NB)]
A={0:-1,1:0,2:0,3:1,4:0,5:0,6:1,7:1,8:1,9:1,0xa:2,0xb:0,0xc:0,0x13:2,0x14:2,0x15:1,0x16:0,0x17:0,0x18:0,0x19:0,0x1a:0,0x1b:0,0x1c:0,0x1d:1,0x1e:2,0x1f:0,0x20:0,0x21:0,0x22:0,0x23:1,0x24:0,0x25:0,0x26:0,0x27:0,
0x2e:2,0x2f:2,0x30:2,0x31:1,0x32:2,0x33:2,0x34:2,0x35:2,0x36:3,0x37:3,0x38:1,0x39:2,0x3a:2,0x3b:2,0x3c:2,0x3d:1,0x3e:0,0x3f:0,0x40:0,0x41:0,0x42:1}
for k in list(range(0xd,0x13))+list(range(0x28,0x2e)): A[k]=3
def parse(o,end):
    """[(op,args,textstart)] , 실패시 (None,pos)"""
    out=[]
    while o<end:
        op=hw(o); s=o; o+=2
        if op not in A: return out,s
        n=A[op]
        if n>=0: out.append((s,op,[hw(o+2*i) for i in range(n)])); o+=2*n
        elif n==-1:
            t=[]
            while True:
                c=hw(o); o+=2; t.append(c)
                if c==0xffff or o>=end+2: break
            out.append((s,op,t))
        else:
            return out,s
        if op in (5,7): break
    return out,o
if __name__=='__main__':
    import collections
    ends=sorted(set(P))+[TB]; bad=collections.Counter(); ex={}; ok=0; left=collections.Counter()
    for p in P:
        e=ends[ends.index(p)+1]; r,o=parse(p,e)
        if r and r[-1][1] in(5,7): ok+=1; left[(e-o, )]+=1
        else:
            k=hw(o); bad[k]+=1; ex.setdefault(k,[]).append((p,o))
    print(ok,bad); print(left.most_common(12))
    for k in list(ex)[:6]:
        for p,o in ex[k][:3]: print(hex(k),hex(p),hex(o),[hex(hw(o+2*i))[2:] for i in range(-8,26)])
