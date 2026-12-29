"""구장 등 RGBA16 텍스처 보기. adv.py [new] -> shots/adv_k.png"""
import sys; sys.path.insert(0,'tools')
from dlx import *
def rgb(b,o,w,h):
    g=np.frombuffer(bytes(b[o:o+w*h*2]),'>u2').reshape(h,w).astype(int); return np.stack([((g>>11)&31)*255//31,((g>>6)&31)*255//31,((g>>1)&31)*255//31],2).astype(np.uint8)[::-1]
def sheet(items,name,k=3,W=1500,H=1100):
    x=y=rh=0;M=Image.new('RGB',(W,H),(70,70,70));P=[M]
    for t,a in items:
        im=Image.fromarray(a); im=im.resize((im.width*k,im.height*k),0)
        if x+im.width>W: x=0;y+=rh;rh=0
        if y+im.height+12>H: M=Image.new('RGB',(W,H),(70,70,70));P.append(M);x=y=rh=0
        M.paste(im,(x,y+11));ImageDraw.Draw(M).text((x,y),t,fill=(255,255,0));x+=max(im.width,50)+5;rh=max(rh,im.height+13)
    for i,M in enumerate(P): M.save(f'shots/{name}_{i}.png')
    print(name,len(P))
if __name__=='__main__':
    I=[]
    for n in range(1,18):
        b=load(n)
        for o,v in sorted(tluts(n).items()):
            _,f,s,w,h,_,_=v
            if s!=2 or w*h<512: continue
            a=rgb(b,o,w,h)
            if a.std()<12: continue
            I.append(('%d:%x'%(n,o),a))
    sheet(I,'adv',3)
