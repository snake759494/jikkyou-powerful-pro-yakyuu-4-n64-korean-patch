"""unit.py [파일...] : 프레임 안의 이어진 스프라이트 묶음(글자 덩어리)을 텍스처 기준으로 한 번씩만 모아 번호(프레임.첫스프라이트)와 함께 보여줌 → shots/u/N_k.png"""
import sys,os; sys.path.insert(0,'tools')
import gfx; from gfx import *
def units(fl,fr):
    L=fl.F[fr][1]; used=[False]*len(L); out=[]
    from collections import Counter; C=Counter(t[0] for t in L)
    op=lambda i:C[L[i][0]]>=3 or len(np.unique(fl.tex(*L[i][:3])))<3 and not (fl.tex(*L[i][:3])==0).any()
    for i in range(len(L)):
        if used[i] or op(i): continue
        g=[i]; used[i]=True; ch=True
        while ch:
            ch=False
            for j in range(len(L)):
                if used[j] or op(j): continue
                for k in (g[0],g[-1]):
                    a,b=L[k],L[j]
                    if a[5]==b[5] and a[2]==b[2] and a[3]==b[3] and (a[4]+a[1]==b[4] or b[4]+b[1]==a[4]):
                        g.append(j) if a[4]+a[1]==b[4] else g.insert(0,j); used[j]=True; ch=True; break
                if ch: break
        out.append(g)
    return out
if __name__=='__main__':
    import sheet; os.makedirs('shots/u',exist_ok=True)
    for f in os.listdir('shots/u'): os.remove('shots/u/'+f)
    for n in map(int,sys.argv[1:]):
        fl=F(n); seen=set(); W,H=1560,1300; Ms=[]; M=None; x=y=rh=0; it=[]
        for fr in range(len(fl.F)):
            us=units(fl,fr)
            if len(us)<2: 
                continue
            for g in us:
                k=tuple(fl.F[fr][1][i][0] for i in g)
                if k in seen: continue
                seen.add(k); im=sheet.compose(n,fl.o,[fl.F[fr][1][i] for i in g],None,fl.B)[0]; it.append((im,'%d.%d'%(fr,g[0])))
        it.sort(key=lambda t:-t[0].height//8)
        for im,s in it:
            sc=2; w=max(im.width*sc,len(s)*6)+6; h=im.height*sc+13
            if M is None or x+w>W: x=0;y+=rh;rh=0
            if M is None or y+h>H: M=Image.new('RGB',(W,H),(70,110,90)); D=ImageDraw.Draw(M); Ms.append(M); x=y=rh=0
            D.text((x,y),s,fill=(255,255,0)); b=im.resize((im.width*sc,im.height*sc),0); M.paste(b,(x,y+11),b); x+=w; rh=max(rh,h)
        for i,M in enumerate(Ms): M.crop((0,0,W,y+rh+4 if i==len(Ms)-1 else H)).save(f'shots/u/{n}_{i}.png')
        print(n,len(it),len(Ms))
