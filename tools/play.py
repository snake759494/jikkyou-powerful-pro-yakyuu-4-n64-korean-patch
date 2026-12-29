"""play.py [-r rom] [-l 상태] [-s 저장상태] [-o out.png] [-c 열수] 명령...
명령: 버튼[*n] (press) / wN 대기 / S 스냅 / 버튼:hold"""
import sys,os; sys.path.insert(0,'tools')
from emu import *
import live
def main():
    a=sys.argv[1:]; rom=None;ld=sv=None;out='shots/play.png';cols=4;cmds=[];sc=1
    while a:
        x=a.pop(0)
        if x=='-r': rom=a.pop(0)
        elif x=='-l': ld=a.pop(0)
        elif x=='-s': sv=a.pop(0)
        elif x=='-o': out=a.pop(0)
        elif x=='-c': cols=int(a.pop(0))
        else: cmds.append(x)
    e=Emu(rom or ROM_ORIG); e.run(2)
    sram=np.ctypeslib.as_array((C.c_ubyte*e.core.retro_get_memory_size(0)).from_address(e.core.retro_get_memory_data(0)))
    if ld:
        z=np.load('out/'+ld+'.npz'); sram[:]=z['sr']; e.load(z['st'].tobytes()); e.run(1); sram[:]=z['sr']
    acc={}
    ims=[]
    for c in cmds:
        if c=='S': ims.append((e.image().crop((8,4,312,234)),e.frame)); live.harvest(e,acc) if not rom else 0; continue
        if c[0]=='w' and c[1:].isdigit(): e.run(int(c[1:])); continue
        if c.startswith('poke='): ad,v=c[5:].split(':'); e.wr(int(ad,16),bytes.fromhex(v)); continue
        n=1; h=4
        if '*' in c: c,n=c.split('*'); n=int(n)
        if ':' in c: c,h=c.split(':'); h=int(h)
        for _ in range(n): e.press(c,h,16)
    if acc: live.merge(acc)
    if sv: np.savez('out/'+sv+'.npz',st=np.frombuffer(e.save(),np.uint8),sr=sram.copy())
    if not ims: ims=[(e.image(),0)]
    W,H=ims[0][0].size; r=(len(ims)+cols-1)//cols; M=Image.new('RGB',(W*min(cols,len(ims)),H*r))
    for i,(m,f) in enumerate(ims): M.paste(m,(i%cols*W,i//cols*H))
    M.save(out)
    if os.environ.get('RAM'): open('out/ram_'+os.path.basename(out)+'.bin','wb').write(e.dump()); sys.stdout.flush(); os._exit(0)
main()
