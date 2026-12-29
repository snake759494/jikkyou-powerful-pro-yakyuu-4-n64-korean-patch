import numpy as np
from PIL import Image,ImageDraw,ImageFont
_c={}
def fnt(n,s):
    if (n,s) not in _c: _c[n,s]=ImageFont.truetype(f'fonts/{n}.ttf',s)
    return _c[n,s]
SZ={'Galmuri14':15,'Galmuri11':12,'Galmuri9':10,'Galmuri7':8,'Galmuri11-Bold':12,'Galmuri11-Condensed':12}
def mask(ch,n='Galmuri14',w=16,h=16,ref='한'):
    f=fnt(n,SZ[n]); im=Image.new('L',(48,48),0); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((8,8),ch,font=f,fill=255); return np.array(im)>127
def bbox(a):
    y,x=np.nonzero(a); return x.min(),y.min(),x.max()+1,y.max()+1
def outline(m):
    o=np.zeros_like(m); p=np.pad(m,1)
    for dy in(0,1,2):
        for dx in(0,1,2): o|=p[dy:dy+m.shape[0],dx:dx+m.shape[1]]
    return o&~m
if __name__=='__main__':
    from font import gl
    for n in SZ:
        a=np.zeros((48,48),bool)
        for ch in '가힣뷁뚫꽥읊홍빼쁨왜': a|=mask(ch,n)
        print(n,bbox(a),bbox(mask('한',n)))
    o=np.concatenate([gl(c) for c in(0x82,0x4b,0x42,0x107,0x178,0x180,0x18f,0x3b1,0x3e8,0x4a7)],1)
    out=[o]
    for n in('Galmuri14','Galmuri11','Galmuri11-Bold'):
        r=[]
        for ch in '한글패치를빼뷁뚫왜읊':
            m=mask(ch,n); b=bbox(mask('한',n)|mask('빼',n)|mask('뷁',n)); y0=b[1]-(16-(b[3]-b[1])+1)//2; x0=b[0]-(16-(b[2]-b[0]))//2
            c=m[y0:y0+16,x0:x0+16]; r.append(np.where(c,1,np.where(outline(c),2,0)))
        out.append(np.concatenate(r,1))
    P=np.array([235,0,150,99,99,99,99,99,99,99,99,99,99,99,99,99],np.uint8)
    im=Image.fromarray(P[np.concatenate(out,0)]); im.resize((im.width*6,im.height*6),0).save('shots/cmp.png')
