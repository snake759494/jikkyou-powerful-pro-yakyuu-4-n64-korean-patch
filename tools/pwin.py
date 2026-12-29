"""pwin.py 비밀번호 [상태=dy(빈칸 두 개 지우고 시작)] : 데이터 교환의 비밀번호 입력을 끝까지 자동으로 → shots/a.png, 상태 out/dz.npz"""
import sys; sys.path.insert(0,'tools')
from emu import *
G=['아이우에오가기구게고사시수세소','다디두데도나니누네노하히후헤호','마미무메모야_유_요라리루레로','와_워_응카키쿠케코자지주제조','타티투테토바비부베보#####']
e=Emu('out/ko.z64'); e.run(2); sram=np.ctypeslib.as_array((C.c_ubyte*e.core.retro_get_memory_size(0)).from_address(e.core.retro_get_memory_data(0)))
z=np.load('out/dy.npz'); sram[:]=z['sr']; e.load(z['st'].tobytes()); e.run(30); e.press('b',4,20); e.press('b',4,20)
cur=lambda: tuple(e.rd(0x801470f6,2))
def go(c):
    y=next(i for i,r in enumerate(G) if c in r); x=G[y].index(c)
    for _ in range(80):
        a,b=cur()
        if (a,b)==(x,y): return
        if b!=0 and a!=x: e.press('up',3,6)
        elif a!=x: d=(x-a)%15; e.press('right' if d<8 else 'left',3,6)
        else: e.press('down' if b<y else 'up',3,6)
    print('못 감',c,cur())
for c in sys.argv[1].replace(' ',''): go(c); e.press('a',3,8)
P=[]; sh=lambda: P.append(e.image().crop((8,4,312,234)))
sh(); go('#'); e.press('a',4,60); sh()
for _ in range(6): e.press('a',4,70); sh()
np.savez('out/dz.npz',st=np.frombuffer(e.save(),np.uint8),sr=sram.copy())
M=Image.new('RGB',(1216,460))
for i,m in enumerate(P): M.paste(m,(i%4*304,i//4*230))
M.save('shots/a.png'); sys.stdout.flush(); os._exit(0)
