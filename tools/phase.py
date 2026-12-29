"""phase.py 이름 상태 프레임 단계(16진).. : 진행 단계(0x80142472)를 바꿔 화면을 모은다 → shots/auto/이름_NN.png (왼쪽 위: 시작단계>현재단계)
단계 자리에 a-b 범위 가능, +주소:값 은 매번 함께 써 넣음"""
import sys,os; sys.path.insert(0,'tools')
from emu import *
from PIL import ImageDraw
nm,ld,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); I=[];W=[]
for a in sys.argv[4:]:
    if a[0]=='+': p,v=a[1:].split(':'); W.append((int(p,16),int(v,16),len(v)//2))
    elif '-' in a: p,q=a.split('-'); I+=range(int(p,16),int(q,16)+1)
    else: I.append(int(a,16))
e=Emu('out/ko.z64'); e.run(2); sram=np.ctypeslib.as_array((C.c_ubyte*e.core.retro_get_memory_size(0)).from_address(e.core.retro_get_memory_data(0)))
z=np.load('out/'+ld+'.npz'); page=[]; k=0
def flush():
    global page,k
    if not page: return
    M=Image.new('RGB',(304*5,230*((len(page)+4)//5)))
    for i,m in enumerate(page): M.paste(m,(i%5*304,i//5*230))
    M.save(f'shots/auto/{nm}_{k:02d}.png'); k+=1; page=[]
sig=lambda m: np.asarray(m.convert('L').resize((76,58))).astype(int)
for n in I:
    sram[:]=z['sr']; e.load(z['st'].tobytes()); e.run(1); sram[:]=z['sr']
    for p,v,l in W: e.wr(p,v.to_bytes(l,"big"))
    e.wr(0x80142472,bytes([n])); seen=[]; end=e.frame+N; t=0; tr=[]
    while e.frame<end:
        e.run(20); c=e.rd(0x80142472,1)[0]
        if not tr or tr[-1]!=c: tr.append(c)
        m=e.image().crop((8,4,312,234)); s=sig(m); t+=1
        if s.max()-s.min()>12 and all((abs(s-q)>40).mean()>.02 for q in seen):
            seen.append(s); m=m.copy(); ImageDraw.Draw(m).text((2,0),'%x>%x'%(n,c),fill=(255,0,0)); page.append(m)
            if len(page)==30: flush()
        if t%4==0: e.press('a',4,8)
    print('%x'%n,len(seen),' '.join('%x'%x for x in tr[:24])); sys.stdout.flush()
flush(); print('끝'); sys.stdout.flush(); os._exit(0)
