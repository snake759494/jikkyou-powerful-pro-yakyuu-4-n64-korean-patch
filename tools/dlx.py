"""dlx.py [파일..] : 파일 속 표시 목록이 쓰는 텍스처를 모두 뽑아 shots/d/N_k.png 로 보기"""
import sys,os,struct; sys.path.insert(0,'tools')
from spr import *
from PIL import ImageDraw
def texs(n):
    b=load(n); m=len(b)//8; d=np.frombuffer(b[:m*8],'>u4').reshape(-1,2).astype(np.int64); out={}
    op=d[:,0]>>24
    for i in np.nonzero(op==0xfd)[0]:
        w0,a=int(d[i,0]),int(d[i,1]); seg=a>>24; o=a&0xffffff
        if seg>15 or o>=len(b) or w0&0x7ffff: continue
        fmt=None; wh=None; tl=False
        for j in range(i+1,min(i+14,m)):
            p,q=int(d[j,0]),int(d[j,1]); c=p>>24
            if c==0xfd: break
            if c==0xf0: tl=True; break
            if c==0xf5 and (q>>24)&7==0 : fmt=((p>>21)&7,(p>>19)&3,(p>>9)&511)
            if c==0xf2 and fmt: wh=(((q>>12)&0xfff)//4-((p>>12)&0xfff)//4+1,(q&0xfff)//4-(p&0xfff)//4+1); break
        if tl or not fmt or not wh: continue
        f,s,l=fmt; w=l*16 if s==0 else l*8 if s==1 else l*4
        if s==3: w=l*4
        h=wh[1]
        if 0<w<=512 and 0<h<=512: out.setdefault((o,f,s,w),h); out[(o,f,s,w)]=max(h,out[(o,f,s,w)])
    return b,out
def tluts(n):
    """텍스처마다 (오프셋,fmt,siz,폭,높이,팔레트 파일주소,팔레트칸)"""
    b=load(n); m=len(b)//8; d=np.frombuffer(b[:m*8],'>u4').reshape(-1,2).astype(np.int64); _,T=texs(n); R={}
    lut=None; img0=None; key={(k[0]):k for k in T}
    for i in range(m):
        p,q=int(d[i,0]),int(d[i,1]); c=p>>24
        if c==0xfd and (q>>24)<16 and (q&0xffffff)<len(b): img0=q&0xffffff
        elif c==0xf0 and img0 is not None: lut=img0
        elif c==0xf5 and (q>>24)&7==0 and img0 in key:
            k=key[img0]
            if ((p>>21)&7,(p>>19)&3)==k[1:3]: R.setdefault(img0,(*k,T[k],lut,(q>>20)&15))
    return R
def img(b,o,f,s,w,h):
    if s==0: 
        g=np.frombuffer(b[o:o+w*h//2],np.uint8); g=np.stack([g>>4,g&15],1).ravel(); g=g*16+8
    elif s==1:
        g=np.frombuffer(b[o:o+w*h],np.uint8); g=(g>>4)*17 if f==3 else g
        if f==2: g=(g.astype(int)*37%256).astype(np.uint8)
    elif s==2:
        g=np.frombuffer(b[o:o+w*h*2//2*2],'>u2'); g=((g>>11)+((g>>6)&31)+((g>>1)&31))*8//3 if f==0 else g>>8
    else: g=np.frombuffer(b[o:o+w*h*4],np.uint8)[::4]
    g=np.asarray(g,np.uint8); k=len(g)//w; return Image.fromarray(g[:k*w].reshape(k,w)) if k else None
if __name__=='__main__':
    os.makedirs('shots/d',exist_ok=True)
    for n in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(1,132)):
        if not os.path.exists('data/f/%03d.bin'%n): continue
        b,T=texs(n)
        if not T: continue
        P=[Image.new('L',(1500,1100),40)]; x=y=0; H=0
        for (o,f,s,w),h in sorted(T.items()):
            im=img(b,o,f,s,w,h)
            if im is None: continue
            g=np.array(im); u=np.unique(g); g=(np.searchsorted(u,g)*(255//max(1,len(u)-1))).astype(np.uint8) if len(u)<17 else g; im=Image.fromarray(g[::-1]); k=3 if w<=96 else 2; im=im.resize((w*k,im.height*k)); W=max(im.width,34)+4
            if x+W>1500: x=0; y+=H; H=0
            if y+im.height+12>1100: P.append(Image.new('L',(1500,1100),40)); x=y=H=0
            P[-1].paste(im,(x,y+10)); ImageDraw.Draw(P[-1]).text((x,y),'%x'%o,255); x+=W; H=max(H,im.height+12)
        for i,p in enumerate(P): p.save('shots/d/%d_%d.png'%(n,i))
        print(n,len(T),len(P),end=' | ')
