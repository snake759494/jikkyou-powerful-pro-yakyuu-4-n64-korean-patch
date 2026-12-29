"""auto.py 이름 상태 프레임수 씨앗 [버튼:비중 ...] : 자동 진행하며 새 화면만 shots/auto/이름_NN.png 로 모은다. 끝 상태는 out/z_이름.npz"""
import sys,os,random; sys.path.insert(0,'tools')
from emu import *
def main():
    nm,ld,N,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); W=[]
    for a in sys.argv[5:] or ['a:12','down:2','right:1','up:1']: b,w=a.split(':'); W+=[b]*int(w)
    R=random.Random(seed); os.makedirs('shots/auto',exist_ok=True)
    e=Emu('out/ko.z64'); e.run(2); sram=np.ctypeslib.as_array((C.c_ubyte*e.core.retro_get_memory_size(0)).from_address(e.core.retro_get_memory_data(0)))
    z=np.load('out/'+ld+'.npz'); sram[:]=z['sr']; e.load(z['st'].tobytes()); e.run(1); sram[:]=z['sr']
    seen=[]; page=[]; k=0; cur=None; end=e.frame+N
    def flush():
        nonlocal page,k
        if not page: return
        M=Image.new('RGB',(304*5,230*((len(page)+4)//5)))
        for i,m in enumerate(page): M.paste(m,(i%5*304,i//5*230))
        M.save(f'shots/auto/{nm}_{k:02d}.png'); k+=1; page=[]
    def sig(m): return np.asarray(m.convert('L').resize((76,58))).astype(int)
    def load(z): sram[:]=z['sr']; e.load(z['st'].tobytes()); e.run(1); sram[:]=z['sr']
    # 메인 메뉴로 나가 버리면 두 지점 앞으로 되돌린다
    load(np.load('out/k_menu.npz')); e.run(4); ref=sig(e.image().crop((8,4,312,234)))[4:46]; load(z); CK=[z]; last=e.frame; tot=e.frame; end=e.frame+N; back=0
    while e.frame<end:
        if e.frame-last>2500:
            last=e.frame; CK=CK[-3:]+[dict(st=np.frombuffer(e.save(),np.uint8).copy(),sr=sram.copy())]
            np.savez('out/z_'+nm+'.npz',**CK[-1])
        if seen and (abs(sig(e.image().crop((8,4,312,234)))[4:46]-ref)>40).mean()<.12: back+=1; load(CK[max(0,len(CK)-3)]); last=e.frame
        prev=None
        for _ in range(12):                      # 화면이 멈출 때까지
            e.run(8); m=e.image().crop((8,4,312,234)); s=sig(m)
            if prev is not None and (abs(s-prev)>24).mean()<.004: break
            prev=s
        if all((abs(s-t)>40).mean()>.02 for t in seen[-60:]): seen.append(s); page.append(m)
        if len(seen)==int(os.environ.get('STOP',0)): break   # STOP=화면 번호 : 그 화면에서 멈춘다
        if len(page)>=30: flush()
        e.press(R.choice(W),4,6)
    flush(); np.savez('out/z_'+nm+'.npz',st=np.frombuffer(e.save(),np.uint8),sr=sram.copy()); print(nm,'화면',len(seen),'되돌림',back,flush=True); os._exit(0)
main()
