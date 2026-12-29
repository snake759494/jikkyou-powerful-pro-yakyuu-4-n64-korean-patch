import numpy as np
from PIL import Image,ImageDraw
F=open('data/f/019.bin','rb').read()
PAL=np.array([255,0,200,140,180,170,160,150,140,130,120,110,100,90,80,70],np.uint8)
def gl(n,f=F): 
    g=np.frombuffer(f[n*128:n*128+128],np.uint8); return np.stack([g>>4,g&15],1).ravel().reshape(16,16)
def sheet(a,n,cols,sc,path):
    rows=(n+cols-1)//cols; im=Image.new('L',(cols*(16*sc+6)+44,rows*(16*sc+6)),225); dr=ImageDraw.Draw(im)
    for i in range(n):
        y,x=divmod(i,cols)
        if x==0: dr.text((2,y*(16*sc+6)+12),'%x'%(a+i),fill=0)
        if (a+i+1)*128>len(F): break
        im.paste(Image.fromarray(PAL[gl(a+i)]).resize((16*sc,16*sc),0),(44+x*(16*sc+6),y*(16*sc+6)))
    im.save(path)
if __name__=='__main__':
    print(np.unique(np.frombuffer(F,np.uint8),return_counts=True)[0][:30])
    sheet(0,64*5,32,3,'shots/g0.png')
    for k in range(5): sheet(0x140+k*0xe0,0xe0,28,3,f'shots/g{k+1}.png')
    sheet(0x580,20*32,32,2,'shots/g6.png')
