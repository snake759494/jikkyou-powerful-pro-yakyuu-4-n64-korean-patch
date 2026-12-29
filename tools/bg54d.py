from bg54 import *
from gfx import tmask,dil,font
import gfx
def make(b):
    M=screen(b); L=pal(b).astype(int)
    c=lambda x,y:int(M[y,x]); BG=c(130,14); NV=c(178,40); PN=c(44,36)
    ltv=sorted(set(M[36:70,42:170].ravel())-{NV,PN}); W=max(ltv,key=lambda v:L[v].sum()); 
    pale=c(200,14) if 0 else int(np.unique(M[160:225,20:32][(M[160:225,20:32]!=BG)&(M[160:225,20:32]!=NV)],return_counts=True)[0][np.unique(M[160:225,20:32][(M[160:225,20:32]!=BG)&(M[160:225,20:32]!=NV)],return_counts=True)[1].argmax()])
    print('색',BG,NV,PN,[(v,L[v]) for v in ltv],pale)
    # 작은 제목
    M[9:28,58:120]=BG; m=np.pad(tmask('파워프로4','G11B',None,1),1); h,w=m.shape; y,x=12,60; o=dil(m); M[y:y+h,x:x+w][o]=NV; M[y:y+h,x:x+w][m]=W
    # 큰 제목: 기울인 굵은 글자 + 그림자
    M[34:71,42:171]=PN; f=font('eHv',240); im=Image.new('L',(1100,360),0); d=ImageDraw.Draw(im); X=100
    for ch in '석세스': d.text((X,20),ch,fill=255,font=f); X+=f.getlength(ch)+20
    a=np.array(im); ys=np.nonzero(a.max(1))[0]; xs=np.nonzero(a.max(0))[0]; a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; H,WW=a.shape; s=np.zeros((H,WW+60),np.uint8)
    for k in range(H): q=int(60*(1-k/H)); s[k,q:q+WW]=a[k]
    m=np.array(Image.fromarray(s).resize((112,29),Image.BOX))>120; P=np.zeros((37,129),bool); P[2:31,7:119]=m; o=dil(P,1)
    for k in (1,2,3): z=np.zeros_like(P); z[k:,k:]=dil(P,1)[:-k,:-k]; o|=z
    R=M[34:71,42:171]; R[o]=NV; R[P]=W
    e=P&~np.roll(np.roll(P,-1,1),-1,0); pc=[v for v in ltv if v!=W]
    # 세로글
    s='석세스를 할 수 있는 건 파워프로뿐!'; n=len(s.replace(' ','')); y=42; M[41:232,19:33]=BG; rest=screen(b)[41:232,32:33]
    M[41:232,32:33]=rest
    for ch in s:
        if ch==' ': y+=4; continue
        m=np.pad(tmask(ch,'G9'),1); h,w=m.shape; x=26-w//2; yy=y+(11-h)//2 if ch!='!' else y; yy=max(yy,41); q=M[yy:yy+h,x:x+w]; o=dil(m); q[o&(q==BG)]=pale; q[m]=NV; y+=11
    for k in range(150,232):
        if M[k,34]==BG: M[k,31:34]=BG if M[k,31]!=NV and M[k,31]!=pale else M[k,31:34]*0+[M[k,31],BG,BG]
    return bytes(write(b,M))
def go():
    if gfx.ONLY and 54 not in gfx.ONLY: return
    fl=gfx.F(54); fl.d=bytearray(make(fl.o))
if __name__=='__main__':
    b=make(load(54)); Image.fromarray(pal(b)[screen(b)]).resize((1280,1024),0).save('shots/a.png')
