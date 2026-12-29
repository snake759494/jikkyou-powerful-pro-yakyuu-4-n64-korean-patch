"""54번(석세스 메뉴 배경): 8×8 타일 + 32×32 블록. read()→256색 번호 그림(블록 64개), write(그림들)→파일"""
import sys; sys.path.insert(0,'tools')
from spr import *
TE=0x4380; MP=0x4380; EN=0x4424; PO=0x4c30
def tiles(b): g=np.frombuffer(bytes(b[:TE]),np.uint8); return np.stack([g>>4,g&15],1).reshape(-1,8,8)
def pal(b): P=np.frombuffer(bytes(b[PO:PO+0x200]),'>u2').astype(int); return np.stack([((P>>11)&31)*255//31,((P>>6)&31)*255//31,((P>>1)&31)*255//31],1).astype(np.uint8)
def blocks(b):
    T=tiles(b); E=np.frombuffer(bytes(b[EN:EN+0x800]),'>u2').astype(int); B=np.zeros((64,32,32),int)
    for i,e in enumerate(E):
        k,j=divmod(i,16); y,x=divmod(j,4); t=T[min(e&0x3ff,len(T)-1)].astype(int)
        if e&0x4000: t=t[:,::-1]
        if e&0x8000: t=t[::-1]
        B[k,y*8:y*8+8,x*8:x*8+8]=t[::-1]+(((e>>10)&7)+8)*16
    return B
def screen(b):
    B=blocks(b); m=np.frombuffer(bytes(b[MP:EN]),'>u2').astype(int)[:80]; M=np.zeros((256,320),int)
    for i,v in enumerate(m): y,x=divmod(i,10); M[y*32:y*32+32,x*32:x*32+32]=B[v]
    return M
def write(b,M):
    """바뀐 칸만 다시 타일로. 안 쓰게 된 타일 자리를 다시 쓴다"""
    b=bytearray(b); O=screen(b); T=tiles(b).copy(); E=np.frombuffer(bytes(b[EN:EN+0x800]),'>u2').astype(int).copy(); m=np.frombuffer(bytes(b[MP:EN]),'>u2').astype(int)[:80]; ch={}
    for i,v in enumerate(m):
        Y,X=divmod(i,10)
        for j in range(16):
            y,x=divmod(j,4); sl=(slice(Y*32+y*8,Y*32+y*8+8),slice(X*32+x*8,X*32+x*8+8))
            if (O[sl]!=M[sl]).any():
                assert (v,j) not in ch or (ch[v,j]==M[sl]).all(),('겹침',hex(v),j); ch[v,j]=M[sl].copy()
    for v,j in ch: E[v*16+j]=-1
    used=set(int(e)&0x3ff for e in E if e>=0); free=[t for t in range(1,len(T)) if t not in used]; new={}
    for (v,j),t in ch.items():
        p=t>>4; assert (p==p[0,0]).all(); q=(t&15)[::-1]; hit=None
        for fl,f in ((0,q),(0x4000,q[:,::-1]),(0x8000,q[::-1]),(0xc000,q[::-1,::-1])):
            z=np.nonzero((T==f).all((1,2)))[0]; z=[int(c) for c in z if int(c) in used]
            if z: hit=fl|z[0]; break
        if hit is None: k=free.pop(0); T[k]=q; used.add(k); hit=k
        E[v*16+j]=hit|0x2000|((p[0,0]-8)<<10)
    print('54 타일 남음',len(free),'바뀐 칸',len(ch))
    g=T.reshape(-1,2); b[:TE]=(g[:,0]<<4|g[:,1]).astype(np.uint8).tobytes(); b[EN:EN+0x800]=E.astype('>u2').tobytes(); assert (screen(b)==M).all(); return b
if __name__=='__main__':
    b=load(54); B=blocks(b); L=pal(b); m=np.frombuffer(b[MP:EN],'>u2').astype(int); print([hex(v) for v in m])
    M=screen(b)
    im=Image.fromarray(L[M]).resize((1280,1024),0); im.save('shots/a.png')
    N=np.zeros((6*32,12*32),int)
    for k in range(64): y,x=divmod(k,12); N[y*32:y*32+32,x*32:x*32+32]=B[k]
    im=Image.fromarray(L[N]).resize((1536,768),0); d=ImageDraw.Draw(im)
    for k in range(64): y,x=divmod(k,12); d.rectangle((x*128,y*128,x*128+127,y*128+127),outline=(255,0,0)); d.text((x*128+2,y*128+1),'%x'%k,fill=(255,0,0))
    im.save('shots/b.png')
