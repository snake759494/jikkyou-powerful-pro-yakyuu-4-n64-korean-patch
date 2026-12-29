"""구장 텍스처(RGBA16, 아래위 뒤집혀 저장) 글자 바꾸기.  S(파일,주소,글,(x,y,w,h),글자색,bg=…,…)"""
import sys; sys.path.insert(0,'tools')
from gfx import *
import gfx
from dlx import tluts
_t={}; DONE=[]
def info(n,o):
    if n not in _t: _t[n]=tluts(n)
    return _t[n][o][3:5]
def get(fl,o,w,h): 
    g=np.frombuffer(bytes(fl.d[o:o+w*h*2]),'>u2').reshape(h,w)[::-1].astype(int); return np.stack([(g>>11)&31,(g>>6)&31,(g>>1)&31],2).astype(float),g&1
def putt(fl,o,a,al):
    q=np.clip(np.rint(a),0,31).astype(int); g=(q[...,0]<<11|q[...,1]<<6|q[...,2]<<1|al)[::-1]; fl.d[o:o+g.size*2]=g.astype('>u2').tobytes()
def aa(s,fn,w,h,sp=0,v=False,k=8,full=False):
    """w×h 에 맞춘 0~1 농도"""
    f=font(fn,h*k if not v else w*k)
    if v:
        n=len(s); ch=h/n; P=np.zeros((h,w))
        for i,c in enumerate(s):
            y0=round(i*ch); y1=round((i+1)*ch)-sp; m=aa(c,fn,w,y1-y0); P[y0:y0+m.shape[0],:m.shape[1]]=m
        return P
    im=Image.new('L',(int(f.getlength(s))+4*h*k,3*h*k),0); ImageDraw.Draw(im).text((h*k,h*k//2),s,fill=255,font=f); a=np.array(im)
    ys=np.nonzero(a.max(1)>100)[0]; xs=np.nonzero(a.max(0)>100)[0]; a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
    H=h; W=min(w,max(1,round(a.shape[1]*h/a.shape[0]*(1.0 if len(s)>1 else 1.1)))); W=w if full else W
    m=np.array(Image.fromarray(a).resize((W,H),Image.BOX))/255.; P=np.zeros((h,w)); P[:,(w-W)//2:(w-W)//2+W]=m; return np.clip(P*1.25-.08,0,1)
def S(n,o,s,r,fg,bg=None,f='eHv',v=False,sp=1,sh=None,ol=None,px=None,full=False,al=None,er=None):
    """er=지울 영역(없으면 글자 영역). bg: None=왼쪽 바깥 열, 정수=그 열, (r,g,b)=단색(0~255), 'fill'=둘레에서 메우기, 'keep'=그대로"""
    if gfx.ONLY and n not in gfx.ONLY: return
    fl=F(n); w,h=info(n,o); a,A=get(fl,o,w,h); x,y,W,H=er or r; c=lambda t:np.array(t)*31/255.
    if bg is None or isinstance(bg,int): q=a[y:y+H,(x-1 if x else x+W) if bg is None else bg]; a[y:y+H,x:x+W]=q[:,None]
    elif isinstance(bg,tuple): a[y:y+H,x:x+W]=c(bg)
    elif bg=='fill':
        L=a[y:y+H,max(x-1,0)]; R=a[y:y+H,min(x+W,w-1)]; t=np.linspace(0,1,W)[None,:,None]; a[y:y+H,x:x+W]=L[:,None]*(1-t)+R[:,None]*t
    x,y,W,H=r
    if s:
        if px: 
            if v:
                P=np.zeros((H,W)); n_=len(s); st=H/n_
                for i,ch in enumerate(s): m=tmask(ch,px); mh,mw=min(m.shape[0],H),min(m.shape[1],W); yy=round(i*st+(st-mh)/2); q=P[yy:yy+mh,(W-mw)//2:(W-mw)//2+mw]; q[:]=m[:q.shape[0],:mw]
            else:
                m=tmask(s,px); 
                for q in (0,-1):
                    m=tmask(s,px,None,q)
                    if m.shape[1]<=W: break
                if m.shape[1]>W or m.shape[0]>H: gfx.LOG.append('넘침 구장 %d:%x %r %s'%(n,o,s,m.shape))
                m=m[:H,:W]; P=np.zeros((H,W)); yy=(H-m.shape[0])//2; xx=(W-m.shape[1])//2 if al is None else 0; P[yy:yy+m.shape[0],xx:xx+m.shape[1]]=m
        else: P=aa(s,f,W,H,sp,v,full=full)
        B=a[y:y+H,x:x+W]
        if ol is not None: B+=(c(ol)-B)*dil(P>.35,1)[...,None]
        if sh is not None: q=np.zeros_like(P); q[1:,1:]=P[:-1,:-1]; B+=(c(sh)-B)*q[...,None]
        B+=(c(fg)-B)*P[...,None]
    putt(fl,o,a,A); DONE.append((n,o))
def view(name='sg',k=4):
    from adv import rgb,sheet
    I=[]
    for n,o in dict.fromkeys(DONE):
        w,h=info(n,o); a=rgb(F(n).o,o,w,h); b=rgb(F(n).d,o,w,h); I.append(('%d:%x'%(n,o),np.concatenate([a,np.full((1,w,3),128,np.uint8),b])))
    sheet(I,name,k)
