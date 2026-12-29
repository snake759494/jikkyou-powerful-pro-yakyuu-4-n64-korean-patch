import struct,os
import numpy as np
from PIL import Image,ImageDraw
def load(n): return open(f'data/f/{n:03d}.bin','rb').read()
def frames(d):
    """[(오프셋,[ (tex,h,w,pal,x,y) ])]"""
    out=[];o=0;N=len(d)
    while o+24<=N:
        c,a,b=struct.unpack_from('>III',d,o)
        if 0<c<=900 and o+12+12*c<=N and d[o+12]==6:
            L=[]
            for k in range(c):
                t,w,h,p,x,y=struct.unpack_from('>IHBBhh',d,o+12+12*k)
                if t>>24!=6 or (t&0xffffff)>=N or h==0 or w&255==0 or w%8 or w>>8>3 or abs(x)>900 or abs(y)>900: L=None;break
                L.append((t&0xffffff,w&255,h,p,x,y,w>>8))
            if L: out.append((o,L)); o+=12+12*c; continue
        o+=4
    return out
def bpp(d,F):
    """텍스처 간격으로 8비트 텍스처 찾기"""
    T=sorted({(t,w,h) for o,L in F for t,w,h,p,x,y,f in L}); O=sorted({t for t,_,_ in T}|{o for o,_ in F}); import bisect; S={}
    for t,w,h in T:
        i=bisect.bisect_right(O,t); g=(O[i] if i<len(O) else len(d))-t
        S[t]=8 if g>=w*h else 4
    return S
def tex8(d,t,w,h): return np.frombuffer(d[t:t+w*h].ljust(w*h,b'\0'),np.uint8).reshape(h,w)
def tex4(d,t,w,h):
    n=w*h//2; g=np.frombuffer(d[t:t+n].ljust(n,b'\0'),np.uint8); return np.stack([g>>4,g&15],1).ravel().reshape(h,w)
