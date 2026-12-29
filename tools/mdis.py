"""사용: dis.py <vaddr> [n]  /  dis.py x <addr> : lui/addiu 참조 검색 / dis.py c <addr>: jal 검색"""
import sys,struct
from capstone import *
r=open('data/orig.z64','rb').read()
SEG=[(0x80000400,0x1000,0xd3f40),(0x8028b840,0xfc1e0,0x1c0b0),(0x802ac180,0x118290,0xc000)]
def v2r(v):
    for b,o,n in SEG:
        if b<=v<b+n: return v-b+o
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_BIG_ENDIAN)
def dis(v,n):
    o=v2r(v)
    for k in range(n):
        w=r[o+4*k:o+4*k+4]; i=next(md.disasm(w,v+4*k),None)
        yield v+4*k,struct.unpack('>I',w)[0],(i.mnemonic+' '+i.op_str) if i else '.word'
def words():
    for b,o,n in SEG[:2]:
        for k in range(0,n,4): yield b+k,struct.unpack_from('>I',r,o+k)[0]
if __name__=='__main__':
    a=sys.argv
    if a[1]=='c':
        t=0x0c000000|((int(a[2],16)>>2)&0x3ffffff)
        print([hex(v) for v,w in words() if w==t])
    elif a[1]=='x':
        t=int(a[2],16); n=int(a[3],16) if len(a)>3 else 1; hi={}
        for v,w in words():
            op=w>>26; rs=(w>>21)&31; rt=(w>>16)&31; im=w&0xffff; s=im-0x10000 if im&0x8000 else im
            if op==15: hi[rt]=(im<<16,v)
            elif rs in hi and v-hi[rs][1]<0x100 and op in(9,0x20,0x21,0x23,0x24,0x25,0x28,0x29,0x2b,0x31,0x39):
                x=(hi[rs][0]+s)&0xffffffff
                if t<=x<t+n: print(hex(v),'op%x'%op,hex(x))
    else:
        for v,w,s in dis(int(a[1],16),int(a[2]) if len(a)>2 else 60): print('%08x %s'%(v,s))
