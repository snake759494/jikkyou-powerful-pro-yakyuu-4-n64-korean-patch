import struct,sys; sys.path.insert(0,'tools')
from tbl import *
ROM=open('data/orig.z64','rb').read()
# 이름: (rom, ram, 크기)
SEG={'main':(0x1000,0x80000400,0xf2f40-0x1000 if 0 else 0xd2f40),'a':(0x1000c0,0x8028f720,0x56d0),'b':(0x105790,0x80294df0,0x12ab0),'c':(0x118240,0x802ac130,0xbc90),
'd':(0x123ed0,0x802b7dc0,0x36e20),'e':(0x15acf0,0x802eebe0,0x7230),'f':(0x161f20,0x802b7dc0,0x22620),'g':(0x184540,0x802b7dc0,0xd060),
'h':(0x1915a0,0x802c4e20,0x45c0),'s':(0x195b60,0x802c93e0,0x34b50),'i':(0x1ca6b0,0x802b7dc0,0x71b0),'j':(0x1d1860,0x80325800,0xb880),
'k':(0xd3f40,0x801d3670,0xb140),'l':(0xdf080,0x801d3670,0x5120),'m':(0xe41a0,0x801d3670,0xbdc0),'n':(0xeff60,0x801d3670,0xc260),'o':(0xfc1c0,0x8028b820,0x3f00)}
def seg_of(o):
    for k,(a,b,n) in SEG.items():
        if a<=o<a+n: return k
def r2v(o): a,b,n=SEG[seg_of(o)]; return o-a+b
# 오버레이끼리 겹치므로 후보를 모두 돌려준다
def v2r(v,frm=None):
    L=[]
    for k,(a,b,n) in SEG.items():
        if b<=v<b+n: L.append((k,v-b+a))
    if len(L)>1 and frm:
        s=[x for x in L if x[0]==frm]
        if s: return s
    return L
def hw(o): return ROM[o]<<8|ROM[o+1]
def okc(c): return c in T or 0x800<=c<0xb80 or c in(0x4000,0x5000) or 0x1000<=c<0x1010 or 0x2000<=c<0x2040 or 0x3000<=c<0x3800 or 0<c<0x580
def rdstr(o,lim=2000):
    L=[]
    while len(L)<lim:
        c=hw(o); o+=2; L.append(c)
        if c==0xffff: return L
        if c==0 and len(L)>1: continue
        if not okc(c): return None
    return None
def refs(win=0x80):
    """{문자열 rom주소: [(종류, 위치...)]}"""
    R={}
    for k,(a,b,n) in SEG.items():
        hi={}
        for o in range(a,a+n,4):
            w=struct.unpack_from('>I',ROM,o)[0]
            if 0x80000400<=w<0x80400000 and not w&1:
                for s,t in v2r(w,k): R.setdefault(t,[]).append(('p',o,s))
            op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; sx=im-65536 if im&0x8000 else im
            if op==15: hi[rt]=(im<<16,o)
            elif op==9 and rs in hi and o-hi[rs][1]<=win:
                v=(hi[rs][0]+sx)&0xffffffff
                if not v&1:
                    for s,t in v2r(v,k): R.setdefault(t,[]).append(('i',hi[rs][1],o,s))
    return R
