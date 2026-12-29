"""그림 글자 한글화. T(파일,프레임,글,(x,y,w,h)=None,**opt) 를 gfxd.py 에 적는다. 좌표는 프레임 왼쪽 위 기준."""
import sys,os,struct
sys.path.insert(0,'tools')
from spr import *
from PIL import ImageFont
HERE='fonts/'; NEO='../NanumSquareNeo-%s.ttf'
SZ={'G14':('Galmuri14',15),'G11':('Galmuri11',12),'G9':('Galmuri9',10),'G7':('Galmuri7',8),'G11B':('Galmuri11-Bold',12),'G11C':('Galmuri11-Condensed',12)}
_f={}
def font(n,s=None):
    k=(n,s)
    if k not in _f:
        _f[k]=ImageFont.truetype(HERE+SZ[n][0]+'.ttf',SZ[n][1]) if n in SZ else ImageFont.truetype(NEO%n if len(n)==3 and n[0] in'abcde' else '../%s.ttf'%n,s)
    return _f[k]
def crop(m):
    ys=np.nonzero(m.any(1))[0]; xs=np.nonzero(m.any(0))[0]
    return m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1] if len(ys) else m[:1,:1]
def tmask(s,n,size=None,sp=0,ref=True):
    """글자 마스크. 픽셀 글꼴은 그대로, 벡터 글꼴은 크게 그려 줄인다"""
    if n in SZ:
        f=font(n); w=sum(int(f.getlength(c))+sp for c in s)+4; im=Image.new('L',(w+8,32),0); d=ImageDraw.Draw(im); d.fontmode='1'; x=2
        for c in s: d.text((x,4),c,fill=255,font=f); x+=int(f.getlength(c))+sp
        return crop(np.array(im)>127)
    f=font(n,size); im=Image.new('L',(int(f.getlength(s))+sp*len(s)+size*2,size*2),0); d=ImageDraw.Draw(im); x=size//2
    for c in s: d.text((x,size//4),c,fill=255,font=f); x+=f.getlength(c)+sp
    return crop(np.array(im)>120)
def dil(m,n=1,diag=True):
    for _ in range(n):
        p=np.pad(m,1); o=p.copy()
        o[1:]|=p[:-1]; o[:-1]|=p[1:]; 
        q=o.copy() if diag else p
        o[:,1:]|=q[:,:-1]; o[:,:-1]|=q[:,1:]
        m=o[1:-1,1:-1]
    return m
def mode(a,d=None):
    if len(a)==0: return d
    v,c=np.unique(a,return_counts=True); return int(v[c.argmax()])
class File:
    def __init__(s,n):
        s.n=n; s.o=load(n); s.d=bytearray(s.o); s.F=frames(s.o); s.B=bpp(s.o,s.F); s.done={}
    def tex(s,t,w,h,new=False):
        d=bytes(s.d) if new else s.o
        return tex8(d,t,w,h) if s.B.get(t)==8 else tex4(d,t,w,h)
    def layers(s,fr,new=False,skip=(),only=None):
        o,L=s.F[fr]; Q=[L[i] for i in only] if only else L; x0=min(t[4] for t in Q); y0=min(t[5] for t in Q); x1=max(t[4]+t[1] for t in Q); y1=max(t[5]+t[2] for t in Q)
        G=np.zeros((y1-y0,x1-x0),int); O=np.full(G.shape,-1)
        for i in range(len(L)):
            t,w,h,p,x,y,f=L[i]
            if i in skip or t in skip or only and i not in only: continue
            g=s.tex(t,w,h,new).astype(int); 
            if f&1: g=g[:,::-1]
            if f&2: g=g[::-1]
            sl=(slice(y-y0,y-y0+h),slice(x-x0,x-x0+w)); m=g>0
            G[sl]=np.where(m,g+(p*16 if s.B.get(t)!=8 else 0),G[sl]); O[sl]=np.where(m,i,O[sl])
        return G,O,L,x0,y0
    def put(s,L,i,x,y,v):
        """프레임 좌표가 아니라 스프라이트 원좌표"""
        t,w,h,p,X,Y,f=L[i]; a=x-X; b=y-Y
        if not(0<=a<w and 0<=b<h): return False
        if f&1:a=w-1-a
        if f&2:b=h-1-b
        if s.B.get(t)==8: s.d[t+b*w+a]=v
        else:
            q=t+(b*w+a)//2; v&=15; s.d[q]=(s.d[q]&0xf0)|v if a&1 else (s.d[q]&15)|v<<4
        return True
FILES={}; LOG=[]; SHOW=[]; STRIPE=[]; ONLY=None   # ONLY: 이 파일들만 처리(확인용)
def F(n):
    if n not in FILES: FILES[n]=File(n)
    return FILES[n]
def fit(s,W,H,o):
    """폭 W 높이 H 안에 드는 글자 마스크"""
    if o.get('v'):
        fn=o.get('f'); n=len(s); gp=o.get('vg',2)
        if fn in SZ: ms=[tmask(c,fn) for c in s]; u=fn
        else:
            fn=fn or 'eHv'
            for size in range(W+8,6,-1):
                ms=[tmask(c,fn,size) for c in s]
                if max(m.shape[1] for m in ms)<=W and sum(m.shape[0] for m in ms)+gp*(n-1)<=H: break
            u=fn+str(size)
        w=max(m.shape[1] for m in ms); tot=sum(m.shape[0] for m in ms); g=gp if o.get('pack') else min(o.get('vmax',99),(H-tot)//max(1,n-1)); M=np.zeros((tot+g*(n-1),w),bool); y=0
        for m in ms: x=(w-m.shape[1])//2; M[y:y+m.shape[0],x:x+m.shape[1]]=m; y+=m.shape[0]+g
        return M,u
    sp=o.get('sp',0); fn=o.get('f')
    if fn and fn not in SZ or not fn and H>=17:
        fn=fn or 'eHv'; best=None
        for size in range(H+6,6,-1):
            m=tmask('한' if o.get('hh') else s,fn,size,sp)
            if m.shape[0]<=H: break
        m=tmask(s,fn,size,sp)
        if m.shape[1]>W:
            if o.get('keep'):
                while m.shape[1]>W and size>7: size-=1; m=tmask(s,fn,size,sp)
            else:
                f=font(fn,size*4); im=Image.new('L',(int(f.getlength(s))+size*8,size*8),0); ImageDraw.Draw(im).text((size*2,size),s,fill=255,font=f)
                a=np.array(im); ys=np.nonzero(a.max(1)>127)[0]; xs=np.nonzero(a.max(0)>127)[0]
                im=Image.fromarray(a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]).resize((W,m.shape[0]),Image.BOX); m=np.array(im)>112
        return m,fn+str(size)
    c=[fn] if fn else {**{h:['G14','G11B','G11','G11C','G9','G7'] for h in(16,)},**{h:['G11B','G11','G11C','G9','G7'] for h in(12,13,14,15)},**{h:['G11','G11C','G9','G7'] for h in(11,)},**{h:['G9','G7'] for h in(9,10)}}.get(H,['G7'])
    if o.get('thin'): c=[x for x in c if x!='G11B']
    for f in c:
        for q in (sp,0,-1) if not fn else (sp,):
            m=tmask(s,f,None,q)
            if m.shape[1]<=W and (m.shape[0]<=H+1 or fn): return m,f
    LOG.append('넘침 %r %dx%d<-%s'%(s,W,H,m.shape[::-1])); return m,f
def T(n,fr,s,r=None,**o):
    if ONLY and n not in ONLY: return
    fl=F(n); G,O,L,x0,y0=fl.layers(fr,skip=o.get('skip',()),only=o.get('i'))
    if r is None and 'm' in o:
        q=o['m']; q=(q,)*4 if isinstance(q,int) else q; ys=np.nonzero((G>0).any(1))[0]; xs=np.nonzero((G>0).any(0))[0]; r=(int(xs[0])+q[0],int(ys[0])+q[1],int(xs[-1]-xs[0])+1-q[0]-q[2],int(ys[-1]-ys[0])+1-q[1]-q[3])
    if r is None: r=(0,0,G.shape[1],G.shape[0])
    x,y,w,h=r; w=min(w,G.shape[1]-x); h=min(h,G.shape[0]-y); g=G[y:y+h,x:x+w]; ow=O[y:y+h,x:x+w]
    if isinstance(o.get('bg'),tuple): o['bg']=int(G[o['bg'][1],o['bg'][0]])
    if not o.get('_c'):
        o['_c']=1; z=[t for i,t in enumerate(L) if (not o.get('i') or i in o['i'])]; pb=0 if fl.B.get(z[0][0])==8 else (mode(np.array([t[3] for t in z])) if o.get('i') or not (g>0).any() else mode(g[g>0]>>4))*16
        fx=lambda v:v+pb if isinstance(v,int) and 0<v<16 else v
        for k in('ol','fc','bg','ol2'):
            if k in o: o[k]=fx(o[k])
        for k in('no','bgs','txt','skipc'):
            if k in o: o[k]=[fx(v) for v in (o[k] if isinstance(o[k],(tuple,list)) else [o[k]])]
        if o.get('sh'): o['sh']=(o['sh'][0],o['sh'][1],fx(o['sh'][2]))
    # 배경 b2: 칸마다의 바탕색
    if 'b2' in o: b2=o['b2'][y:y+h,x:x+w]
    else:
        if 'bg' in o: b=np.full(h,o['bg'])
        elif 'rb' in o: b=G[y:y+h,o['rb']].copy()
        elif 'pat' in o or 'cl' in o or 'cp' in o or 'cg' in o or 'sib' in o: b=np.zeros(h,int)
        else:
            k0=o.get('e',2); e=np.concatenate([g[:,:k0],g[:,-k0:]],1); gb=0 if (e==0).mean()>.15 else mode(e.ravel()); b=np.array([mode(e[k]) for k in range(h)]) if o.get('rows') else np.full(h,gb)
        b2=np.repeat(b[:,None],w,1)
        if 'sib' in o:
            S=np.stack([fl.layers(q,only=o.get('i'))[0] for q in o['sib']])&(15 if o.get('nib') else 255); S=S[:,y:y+h,x:x+w]; pb2=g&0xf0 if o.get('nib') else 0
            v=np.zeros((h,w),int); c=np.zeros((h,w),int)
            for q in np.unique(S): k=(S==q).sum(0); v=np.where(k>c,q,v); c=np.maximum(c,k)
            b2=v+pb2
        if 'cg' in o: b2=np.repeat(G[o['cg'],x:x+w][None],h,0)
        if 'cp' in o:
            px,py,pw,ph=o['cp']; Y,X=np.mgrid[y:y+h,x:x+w]; b2=G[py+Y%ph,px+X%pw]
        if 'pat' in o: px,pw=o['pat']; b2=np.stack([G[y:y+h,px+(x+c-px)%pw] for c in range(w)],1)
        if 'cl' in o:
            dx,dy=o['cl']; Y,X=np.mgrid[y:y+h,x:x+w]; b2=G[np.clip(Y+dy,0,G.shape[0]-1),np.clip(X+dx,0,G.shape[1]-1)]
    if 'bgs' in o: M=~np.isin(g,o['bgs'])
    else: M=g!=b2
    if ('cl' in o or 'cp' in o): M=~np.isin(g,np.unique(b2))
    if 'txt' in o: M=np.isin(g,o['txt'])
    if o.get('all'): M=np.ones((h,w),bool)
    if 'tm' in o: M=dil(np.isin(g,o['tm']),o.get('tn',1))
    if o.get('nr'):
        M&=ow>=0; yy,xx=np.nonzero(~M&(g>0 if o['nr']==2 else True)); b2=b2.copy(); 
        for a,b in zip(*np.nonzero(M)): k=((yy-a)**2*o.get('ny',1)+(xx-b)**2).argmin(); b2[a,b]=g[yy[k],xx[k]]
        b2[~M]=g[~M]
    M&=(ow>=0)|(b2!=0)
    if not M.any(): LOG.append('글자 없음 %d:%d %r %r'%(n,fr,s,r)); return
    lines=s.split('\n')
    if len(lines)>1:
        a=M.any(1); seg=[]; k=0
        while k<h:
            if a[k]:
                q=k
                while q<h and a[q]: q+=1
                seg.append([k,q]); k=q
            k+=1
        while len(seg)>len(lines):
            i=min(range(len(seg)-1),key=lambda i:seg[i+1][0]-seg[i][1]); seg[i][1]=seg.pop(i+1)[1]
        if len(seg)<len(lines): t0,t1=seg[0][0],seg[-1][1]; q=(t1-t0)/len(lines); seg=[[int(t0+q*i),int(t0+q*(i+1))] for i in range(len(lines))]
        for i,t in enumerate(lines):
            lo=0 if i==0 else (seg[i-1][1]+seg[i][0])//2; hi=h if i==len(lines)-1 else (seg[i][1]+seg[i+1][0])//2
            T(n,fr,t,(x,y+lo,w,hi-lo),**o)
        return
    ws=s.split('|')
    if len(ws)>1:
        a=M.any(0); xs=np.nonzero(a)[0]; gp=[(0,int(c-x),int(c-x)) for c in o.pop('c')] if 'c' in o else sorted([(int(q-p),int(p),int(q)) for p,q in zip(xs[:-1],xs[1:]) if q-p>1],reverse=True)[:len(ws)-1]
        if len(gp)<len(ws)-1: LOG.append('칸 모자람 %d:%d %r'%(n,fr,s)); return
        gp.sort(key=lambda t:t[1]); cut=[0]+[(p+q+1)//2 for _,p,q in gp]+[w]
        if 'b2' not in o: q=np.zeros(G.shape,int); q[y:y+h,x:x+w]=b2; o['b2']=q
        for i,t in enumerate(ws):
            if t!='=': T(n,fr,t,(x+cut[i],y,cut[i+1]-cut[i],h),**o)
        return
    if s=='':
        for yy,xx in zip(*np.nonzero(M)):
            i=int(ow[yy,xx]); X,Y=x+xx+x0,y+yy+y0
            if i<0:
                if b2[yy,xx]!=0:
                    q=[k for k in range(len(L)) if (not o.get('i') or k in o['i']) and 0<=X-L[k][4]<L[k][1] and 0<=Y-L[k][5]<L[k][2]]
                    if q: fl.put(L,q[-1],X,Y,int(b2[yy,xx]))
                continue
            op=((ow==i)&~M).any() and b2[yy,xx]!=0; fl.put(L,i,X,Y,int(b2[yy,xx]) if op else 0)
            for j in range(len(L)):
                if j!=i and (not o.get('i') or j in o['i']) and not op and b2[yy,xx]==0: fl.put(L,j,X,Y,0)
        SHOW.append((n,fr,r,s,'',None,None,o.get('i'))); return
    # 색 배우기
    bgm=~M; ring=M&dil(bgm|False,1,False); 
    pad=np.pad(M,1); inner=M&pad[:-2,1:-1]&pad[2:,1:-1]&pad[1:-1,:-2]&pad[1:-1,2:]; ring=M&~inner
    vals=np.unique(g[M]); tot=M.sum(); oc=o.get('ol','auto'); sh=o.get('sh')
    if oc=='auto':
        n4=lambda m:(lambda p:p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])(np.pad(m,1))
        nb=n4(bgm); ad={int(v):nb[M&(g==v)].mean() for v in vals}; ct={int(v):int((M&(g==v)).sum()) for v in vals}
        th=.02 if any(ad[v]<.02 and ct[v]>=.12*tot for v in ad) else .08; FS=[v for v in ad if ad[v]<th and ct[v]>=max(3,.02*tot)]; oc=None
        if FS and len(FS)<len(ad):
            fs=n4(M&np.isin(g,FS)); c=[(int((fs&M&(g==v)).sum()),v) for v in ad if v not in FS]
            if c and max(c)[0]>=.15*tot and sum(ct[v] for v in FS)>=.12*tot: oc=max(c)[1]
        if oc is not None:
            if 'sh' not in o:
                q=[(ct[v],v) for v in ad if v not in FS and v!=oc and ct[v]>=.06*tot and fs[M&(g==v)].mean()<.3]
                if q:
                    v=max(q)[1]; z=M&(g==v); ob=np.pad(M&(g==oc),1); lf=ob[1:-1,2:][z].mean(); rt=ob[1:-1,:-2][z].mean(); up=ob[2:,1:-1][z].mean(); dn=ob[:-2,1:-1][z].mean()
                    if min(lf,rt)>.12 and min(up,dn)>.12: o={**o,'ol2':v}
                    else: sh=(1,1,v)
            o={**o,'no':[v for v in ad if v not in FS and v!=oc]+list(o.get('no',()))}
    o2=o.get('ol2')
    ex=[v for v in (oc,o2,sh[2] if sh else None) if v is not None]; f0=M&~np.isin(g,ex) if ex else M
    if not f0.any(): f0=M
    ex+=list(o.get('no',()))
    if o.get('dbg'): print(n,fr,s,'ol',oc,'ol2',o2,'sh',sh,'no',o.get('no'),'M',[(int(v),int((g[M]==v).sum())) for v in vals])
    fm=M&~np.isin(g,ex) if len(ex) else M
    if not fm.any(): fm=M
    ys=np.nonzero(f0.sum(1)>0)[0]; xs=np.nonzero(f0.any(0))[0]; fy0,fy1,fx0,fx1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
    if 'fc' in o: fc=np.full(h,o['fc'])
    else:
        gm=mode(g[fm]); fc=np.full(h,-1)
        grad=(g[fm]==gm).mean()<.72 and not o.get('flat')
        for k in range(h):
            z=g[k][fm[k]]
            if len(z)>=3 or (len(z) and k in(fy0,fy1-1)): fc[k]=mode(z) if grad else gm
        kn=np.nonzero(fc>=0)[0]
        fc=np.array([fc[kn[np.abs(kn-k).argmin()]] for k in range(h)])
        if o.get('sm'): q=o['sm']; fc=np.array([mode(fc[max(0,k-q):k+q+1]) for k in range(h)])
    W=o.get('w',(fx1-fx0) if o.get('tight') else w-(2 if oc is not None else 0)-(2 if o2 is not None else 0)-(1 if sh else 0)); H=o.get('h',fy1-fy0)
    m,used=fit(s,W,H,o); mh,mw=m.shape
    al=o.get('al','c'); cx={'l':fx0,'r':fx1-mw,'c':(fx0+fx1-mw)//2}[al]+o.get('dx',0)
    lim=(1 if oc is not None else 0)+(1 if o2 is not None else 0); cx=max(lim,min(cx,w-mw-lim-(1 if sh else 0))) if mw+2*lim<=w else (w-mw)//2
    cy=(fy0+fy1-mh+(1 if o.get('dn') else 0))//2+o.get('dy',0); cy=max(lim,min(cy,h-mh-lim)) if mh+2*lim<=h else max(0,(h-mh)//2)
    P=np.zeros((h,w),bool); 
    a0,b0=max(0,-cy),max(0,-cx); sub=m[a0:a0+h-max(cy,0),b0:b0+w-max(cx,0)]; P[max(cy,0):max(cy,0)+sub.shape[0],max(cx,0):max(cx,0)+sub.shape[1]]=sub
    N=np.full((h,w),-1); bod=P.copy()
    if oc is not None:
        q=dil(P,o.get('t',1),o.get('diag',True)); 
        if o2 is not None: q2=dil(q,1); N[q2]=o2; bod=q2
        else: bod=q
        N[q]=oc
    if sh:
        q=np.zeros_like(bod); dx,dy=sh[0],sh[1]
        for k in range(1,max(dx,dy)+1):
            i,j=min(k,dy),min(k,dx); q[i:,j:]|=bod[:h-i,:w-j]
        N[q&~bod]=sh[2]
    yy,xx=np.nonzero(P)
    if 'fc' not in o and len(yy) and 'raw' not in o:   # 줄마다 색이 오락가락하면 색 배우기가 틀린 것
        ra,rb=yy.min(),yy.max()+1; q=[int(v) for v in fc[ra:rb]]; c=[v for i,v in enumerate(q) if i==0 or q[i-1]!=v]
        if len(c)-len(set(c))>=2 or (len(c)>len(set(c)) and len(set(c))<=3):
            u,ct_=np.unique(q,return_counts=True)
            if ct_.max()>=.5*len(q) and len(c)-len(set(c))>=3: fc=np.full(h,int(u[ct_.argmax()]))
            else:
                rn=[]                       # 한 줄짜리 튀는 색을 이웃 색으로
                for v in q:
                    if rn and rn[-1][0]==v: rn[-1][1]+=1
                    else: rn.append([v,1])
                cv=lambda i:rn[i][0]
                for i in range(len(rn)):
                    if rn[i][1]==1 and len(rn)>1:
                        l=cv(i-1) if i else None; r_=cv(i+1) if i+1<len(rn) else None
                        nl=rn[i-1][1] if i else 0; nr=rn[i+1][1] if i+1<len(rn) else 0
                        if l==r_ or q.count(rn[i][0])>1: rn[i][0]=l if nl>=nr else r_
                fc=fc.copy(); fc[ra:rb]=[v for v,k in rn for _ in range(k)]
            STRIPE.append((n,fr,s,(x,y,w,h),[v&15 for v in q],[int(v)&15 for v in fc[ra:rb]],oc))
    N[yy,xx]=fc[yy]
    # 쓰기: 글자 화소를 가진 스프라이트에만
    own=[int(v) for v in np.unique(ow[M]) if v>=0]
    if 'own' in o: own=o['own']
    from collections import Counter
    CT=Counter(t[0] for t in L); own=[i for i in own if (ow[M]==i).sum()>=o.get('mino',1)]
    for i in (range(len(L)) if not o.get('i') else o['i']):
        if i not in own and CT[L[i][0]]<3 and any(L[i][5]==L[j][5] and L[i][2:4]==L[j][2:4] for j in own): own.append(i)
    own.sort()
    opaque={i:((ow==i)&~M).any() for i in own}; miss=0
    pm={}
    for i in own: pm.setdefault(L[i][3],[]).append(i)
    for yy in range(h):
        for xx in range(w):
            v=N[yy,xx]; X,Y=x+xx+x0,y+yy+y0
            cov=[i for i in own[::-1] if 0<=X-L[i][4]<L[i][1] and 0<=Y-L[i][5]<L[i][2]]
            if v<0:
                if M[yy,xx]:
                    i=int(ow[yy,xx]); 
                    if i<0:
                        if cov and b2[yy,xx]!=0: fl.put(L,cov[0],X,Y,int(b2[yy,xx]))
                        continue
                    if i in own: fl.put(L,i,X,Y,int(b2[yy,xx]) if opaque[i] else 0)
                    for j in cov:
                        if j!=i and not opaque[j]: fl.put(L,j,X,Y,0)
            elif cov:
                i=cov[0]; fl.put(L,i,X,Y,int(v))
                for j in cov[1:]:
                    if not opaque[j]: fl.put(L,j,X,Y,0)
            else: miss+=1
    if miss: LOG.append('밖으로 나감 %d:%d %r %d점'%(n,fr,s,miss))
    SHOW.append((n,fr,r,s,used,oc,sh,o.get('i')))
def U(n,k,s,r=None,**o):
    """k='프레임.스프라이트[+스프라이트…]' : 이어진 묶음 단위"""
    if ONLY and n not in ONLY: return
    import unit
    fr,a=str(k).split('.'); fr=int(fr); us=unit.units(F(n),fr); I=[]
    if a[0]=='=': return T(n,fr,s,r,i=sorted(map(int,a[1:].split('+'))),**o)
    for q in map(int,a.split('+')):
        g=[u for u in us if q in u]; I+=g[0] if g else [q]
    T(n,fr,s,r,i=sorted(set(I)),**o)
def RT(n,fr,i,fr2,j=0):
    """프레임 fr 의 i번째 스프라이트가 fr2 의 j번째 텍스처를 쓰게 한다"""
    if ONLY and n not in ONLY: return
    fl=F(n); o=fl.F[fr][0]; t=fl.F[fr2][1][j][0]; a=o+12+12*i; v=struct.unpack('>I',fl.d[a:a+4])[0]
    assert v&0xffffff==fl.F[fr][1][i][0],(hex(v),fl.F[fr][1][i]); fl.d[a:a+4]=struct.pack('>I',v&0xff000000|t)
def CP(n,a,I,b,j):
    """고친 뒤의 프레임 a(스프라이트 I) 그림을 프레임 b 의 스프라이트 j 가 덮는 만큼 그대로 옮긴다(원좌표 같음, 색번호 낮은 4비트)"""
    if ONLY and n not in ONLY: return
    fl=F(n); G,O,L,x0,y0=fl.layers(a,True,only=I); t,w,h,p,X,Y,f=fl.F[b][1][j]
    for y in range(h):
        for x in range(w):
            u,v=X+x-x0,Y+y-y0
            if 0<=v<G.shape[0] and 0<=u<G.shape[1]: fl.put(fl.F[b][1],j,X+x,Y+y,int(G[v,u]))
def AN(n,frs,s,cx,cy,f='G11B',c=(1,14,5),H=None):
    """획이 차례로 나타나는 움직임 글자: 위에서 아래로 드러난다"""
    if ONLY and n not in ONLY: return
    fl=F(n); m=tmask(s,f); h,w=m.shape; N=len(frs)
    for k,fr in enumerate(frs):
        L=fl.F[fr][1]; q=m.copy(); q[int(np.ceil(h*(k+1)/N)):]=False
        P=np.pad(q,3); a=dil(P,1); b=dil(P,2); pb=0
        for i,(t,W,H2,p,X,Y,fg) in enumerate(L):
            for y in range(H2):
                for x in range(W):
                    u,v=X+x-(cx-w//2-3),Y+y-(cy-h//2-3); z=0
                    if 0<=v<P.shape[0] and 0<=u<P.shape[1]: z=c[0] if P[v,u] else c[1] if a[v,u] else c[2] if b[v,u] else 0
                    fl.put(L,i,X+x,Y+y,(p*16+z) if z else 0)
        SHOW.append((n,fr,(0,0,1,1),s,f,None,None,None))
def MV(n,fr,I,dx,dy=0):
    """프레임 fr 의 스프라이트 I 를 옮긴다"""
    if ONLY and n not in ONLY: return
    fl=F(n); o=fl.F[fr][0]
    for i in I: a=o+12+12*i+8; x,y=struct.unpack('>hh',fl.d[a:a+4]); fl.d[a:a+4]=struct.pack('>hh',x+dx,y+dy)
def VT(n,offs,s=None,r=None,at=None,**o):
    """표시 목록이 바로 쓰는 텍스처(아래위 뒤집힘)를 나란히(at=x 자리) 놓고 T 처럼 고친다. 프레임 번호를 돌려준다"""
    if ONLY and n not in ONLY: return
    from dlx import tluts
    fl=F(n); offs=offs if isinstance(offs,(tuple,list)) else (offs,)
    if not hasattr(fl,'R'): fl.R=tluts(n); fl.V={}
    k=(tuple(offs),tuple(at or ()))
    if k not in fl.V:
        L=[];x=0
        for i,t in enumerate(offs): _,_,sz,w,h,_,p=fl.R[t]; L.append((t,w,h,p,at[i] if at else x,0,2)); x+=w; fl.B[t]=8 if sz==1 else 4
        fl.F.append((None,L)); fl.V[k]=len(fl.F)-1
    fr=fl.V[k]
    if s is not None: T(n,fr,s,r,**o)
    return fr
def shared():
    """고친 텍스처가 다른 곳에서도 쓰이는지"""
    out=[]
    for n,fl in FILES.items():
        ch={}
        for fr,(o,L) in enumerate(fl.F):
            for t,w,h,p,x,y,f in L:
                if t not in ch: q=w*h if fl.B.get(t)==8 else w*h//2; ch[t]=fl.o[t:t+q]!=bytes(fl.d[t:t+q])
        if not any(ch.values()): continue
        G=[]
        for S0 in SHOW:
            if S0[0]!=n: continue
            L=fl.F[S0[1]][1]; I=S0[7] or range(len(L)); g=[(L[i][0],L[i][4],L[i][5],L[i][6]) for i in I if ch[L[i][0]]]
            if g: G.append((S0[1],g))
        for fr,(o,L) in enumerate(fl.F):
            c=[(t[0],t[4],t[5],t[6]) for t in L if ch[t[0]]]
            for t in c:
                ok=False
                for f0,g in G:
                    for b in g:
                        if b[0]==t[0] and b[3]==t[3]:
                            dx,dy=t[1]-b[1],t[2]-b[2]
                            if all((q[0],q[1]+dx,q[2]+dy,q[3]) in c for q in g): ok=True;break
                    if ok:break
                if not ok: out.append((n,fr,[i for i,q in enumerate(L) if q[0]==t[0]][0],hex(t[0])))
    return out
def E(n,fr,r,bg=0,**o):
    """지우기"""
    if ONLY and n not in ONLY: return
    fl=F(n); G,O,L,x0,y0=fl.layers(fr); x,y,w,h=r
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            for i in range(len(L)):
                if 'only' in o and i not in o['only']: continue
                fl.put(L,i,xx+x0,yy+y0,bg)
def rgbmap(n,fl,fr,new,skip=()):
    import sheet
    d=bytes(fl.d) if new else fl.o; L=[t for i,t in enumerate(fl.F[fr][1]) if i not in skip and t[0] not in skip]
    return sheet.compose(n,d,L,None,fl.B)[0]
def show(out='shots/g',W=1500,H=1500,sel=None):
    """고친 곳 전/후 비교"""
    os.makedirs(out,exist_ok=True)
    for f in os.listdir(out): os.remove(out+'/'+f)
    it={}
    for t in SHOW: it.setdefault((t[0],t[1]),[]).append(t)
    x=y=rh=0; P=[]; M=None
    for (n,fr),ts in it.items():
        if sel and n not in sel: continue
        fl=F(n); a=rgbmap(n,fl,fr,False); b=rgbmap(n,fl,fr,True); sc=1 if a.width>330 else 2
        bx=(0,0,a.width,a.height); a=a.resize((a.width*sc,a.height*sc),0); b=b.resize(a.size,0)
        w=max(a.width+6,40); h=a.height*2+18
        if M is None or x+w>W: x=0; y+=rh; rh=0
        if M is None or y+h>H: M=Image.new('RGB',(W,H),(70,110,90)); D=ImageDraw.Draw(M); P.append(M); x=y=rh=0
        D.text((x,y),'%d:%d'%(n,fr),fill=(255,255,0)); M.paste(a,(x,y+11),a); M.paste(b,(x,y+13+a.height),b); x+=w; rh=max(rh,h)
    for i,M in enumerate(P): M.crop((0,0,W,y+rh+2 if i==len(P)-1 else H)).save(f'{out}/{i:02d}.png')
    return len(P)
def zoom(n,fr,out='shots/zoom.png',sc=3,new=False,skip=()):
    im=rgbmap(n,F(n),fr,new,skip); w,h=im.size; M=Image.new('RGB',(w*sc+24,h*sc+14),(70,110,90)); D=ImageDraw.Draw(M); b=im.resize((w*sc,h*sc),0); M.paste(b,(24,14),b)
    for k in range(0,w,10): D.line((24+k*sc,14,24+k*sc,h*sc+14),fill=(255,255,0) if k%50==0 else (90,140,110)); k%50 or D.text((25+k*sc,0),str(k),fill=(255,255,0))
    for k in range(0,h,10): D.line((24,14+k*sc,w*sc+24,14+k*sc),fill=(255,255,0) if k%50==0 else (90,140,110)); D.text((0,8+k*sc),str(k),fill=(255,255,255))
    M.save(out)
def apply(B):
    import gfxd,hashlib
    os.makedirs('out/gz',exist_ok=True); tot=0
    import klz
    from concurrent.futures import ProcessPoolExecutor
    todo=[]
    for n,fl in sorted(FILES.items()):
        if bytes(fl.d)==fl.o: continue
        c='out/gz/%03d_%s'%(n,hashlib.md5(bytes(fl.d)).hexdigest()[:12])
        todo.append((n,c,bytes(fl.d)))
    need=[t for t in todo if not os.path.exists(t[1])]
    if need:
        with ProcessPoolExecutor(3) as ex: list(ex.map(_enc,need))
    keep={os.path.basename(c) for _,c,_ in todo}
    for f in os.listdir('out/gz'):
        if f not in keep: os.remove('out/gz/'+f)
    for n,c,d in todo:
        z=open(c,'rb').read(); a=B.alloc(z); B.wr(klz.FT+8*n,a|0x80000000); B.wr(klz.FT+8*n+4,a+len(z)); tot+=len(z)
    B.log.append('그림 %d개 %#x'%(len(todo),tot)); B.log.extend(LOG)
def _enc(t):
    import klz
    raw=load(t[0]); z=klz.enc(t[2],PL.get(t[0],1)); assert klz.dec(z)[:len(t[2])]==t[2]; open(t[1],'wb').write(z)
PL={}
if __name__=='__main__':
    if sys.argv[1]=='z':
        for a in sys.argv[2:]:
            n,f=a.split(':'); zoom(int(n),int(f),f'shots/z{n}_{f}.png')
    else:
        import gfx   # 같은 모듈 하나만 쓰기
        gfx.ONLY=set(map(int,sys.argv[2:])) or None; import gfxd
        print('\n'.join(gfx.LOG)); print('공유',gfx.shared()); print(gfx.show(sel=set(map(int,sys.argv[2:])) or None),'쪽')
