"""파일별 스프라이트 프레임 모음 그림. sheet.py N... -> shots/f/N_k.png"""
import sys,os
sys.path.insert(0,'tools')
from spr import *
import live
A=live.allpal()
def rgba(v): 
    r,g,b,a=(v>>11)&31,(v>>6)&31,(v>>1)&31,v&1
    return (r*255//31,g*255//31,b*255//31,255 if a else 0)
def compose(n,d,L,src=None,B={}):
    x0=min(t[4] for t in L);y0=min(t[5] for t in L);x1=max(t[4]+t[1] for t in L);y1=max(t[5]+t[2] for t in L)
    im=Image.new('RGBA',(x1-x0,y1-y0),(0,0,0,0)); ok=False
    for t,w,h,p,x,y,f in L:
        if B.get(t)==8:
            g=tex8(src or d,t,w,h); q=A.get((n,t,8)); 
            lut=np.array([rgba(v) for v in q],np.uint8) if q else np.array([(0,0,0,0)]+[(i,i,i,255) for i in range(1,256)],np.uint8)
        else:
            g=tex4(src or d,t,w,h); q=A.get((n,t))
            lut=np.array([rgba(v) for v in q],np.uint8) if q else np.array([(0,0,0,0)]+[(i*16+15,)*3+(255,) for i in range(1,16)],np.uint8)
        g=lut[g]
        if f&1: g=g[:,::-1]
        if f&2: g=g[::-1]
        im.alpha_composite(Image.fromarray(np.ascontiguousarray(g),'RGBA'),(x-x0,y-y0))
    return im,ok
def sheets(n,W=1040,H=740,sc=1.5,src=None,only=None):
    d=src or load(n); F=frames(d); B=bpp(d,F); seen=set(); items=[]
    for i,(o,L) in enumerate(F):
        k=tuple(sorted(t[0] for t in L))
        if k in seen or (only and i not in only): continue
        seen.add(k); im,ok=compose(n,d,L,None,B); 
        if im.width>900 or im.height>700: continue
        items.append((i,im))
    items.sort(key=lambda t:-t[1].height)
    out=[];M=None;x=y=rowh=0
    for i,im in items:
        w,h=max(im.width,20)+3,im.height+11
        if M is None or x+w>W:
            x=0;y+=rowh;rowh=0
        if M is None or y+h>H:
            M=Image.new('RGB',(W,H),(70,110,90)); D=ImageDraw.Draw(M); out.append(M); x=y=0; rowh=0
        M.paste(im,(x,y+10),im); D.text((x,y-1),str(i),fill=(255,255,0)); x+=w; rowh=max(rowh,h)
    os.makedirs('shots/f',exist_ok=True)
    for k,M in enumerate(out):
        b=M.getbbox(); M.resize((int(W*sc),int(H*sc)),0 if sc==int(sc) else 3).save(f'shots/f/{n}_{k}.png')
    return len(out),len(items)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]): print(n,sheets(n),end='; ')
