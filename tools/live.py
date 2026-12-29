"""RAM의 디스플레이리스트에서 (파일,텍스처)->팔레트 수집. 파일은 내용 비교로 가려낸다"""
import struct,pickle,os,glob
import numpy as np
G=0x8012d3c0
_D={}
def fdat(n):
    if n not in _D:
        p=f'data/f/{n:03d}.bin'; _D[n]=open(p,'rb').read() if os.path.exists(p) else b''
    return _D[n]
def filetab(e):
    b=struct.unpack('>I',e.rd(G,4))[0]; T={}
    for n in range(1,130): 
        a=struct.unpack('>I',e.rd(b+0x40070+n*4,4))[0]&0x7fffff
        if a: T.setdefault(a,[]).append(n)
    return T
def who(e,T,bases,v,size=64):
    """주소 v 를 담은 파일(내용 일치)"""
    r=e.rd(v,size); best=None
    for b in reversed(bases):
        if b>v: continue
        for n in T[b]:
            d=fdat(n)
            if v-b<len(d) and d[v-b:v-b+size]==r: return n,v-b
    return None
def cmds(e):
    a=e.ram; 
    idx=[int(x) for x in np.nonzero(((a>>24)==0xfd)|(a==0xbc001806)|(((a>>24)==0xf5)&((a&0xffff)<0x4000)))[0] if x%2==0]
    return idx
def harvest(e,acc):
    a=e.ram; T=filetab(e); bases=sorted(T); seg=pal=cur=None; seen=0; last=-9999; memo={}
    for i in cmds(e):
        if i-last>4000: seg=pal=cur=None
        w0,w1=int(a[i]),int(a[i+1]); op=w0>>24
        if w0==0xbc001806: seg=w1&0x7fffff; last=i
        elif op==0xfd:
            if w1>>24==6: v=(seg+(w1&0xffffff)) if seg else None
            elif w1>>24 in(0,0x80): v=w1&0x7fffff
            else: continue
            last=i
            if w0>>16&0xff==0x10:
                try: pal=np.frombuffer(e.rd(v,512),'>u2')
                except Exception: pal=None
            else: cur=v
        elif op==0xf5 and w1>>24==0 and cur is not None and pal is not None and len(pal)==256:
            k=(w1>>20)&15; sz=(w0>>19)&3
            if cur not in memo: memo[cur]=who(e,T,bases,cur)
            f=memo[cur]
            if f:
                if sz==0: acc.setdefault(f,tuple(int(x) for x in pal[k*16:k*16+16]))
                elif sz==1: acc.setdefault(f+(8,),tuple(int(x) for x in pal))
                seen+=1
    return seen
def merge(acc):
    os.makedirs('out/pal',exist_ok=True); pickle.dump(acc,open(f'out/pal/{os.getpid()}.pkl','wb'))
def allpal():
    import json
    A={tuple(k):tuple(v) for k,v in json.load(open('meta/pal.json'))} if os.path.exists('meta/pal.json') else {}
    for f in glob.glob('out/pal/*.pkl'):
        for k,v in pickle.load(open(f,'rb')).items(): A.setdefault(k,v)
    return A
