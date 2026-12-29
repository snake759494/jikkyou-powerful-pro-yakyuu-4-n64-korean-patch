"""비밀번호 왕복 시험: 선수 기록 -> 부호화 -> 복호화 (unicorn)"""
import sys,struct,random
from unicorn import *; from unicorn.mips_const import *
f=sys.argv[1]; raw=open(f,'rb').read()
def new():
    u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN); u.mem_map(0,0x800000); u.mem_write(0,raw[:0x800000]); return u
def call(u,a,*x):
    u.reg_write(UC_MIPS_REG_29,0x807f0000); u.reg_write(UC_MIPS_REG_31,0x807ff000)
    for i,v in enumerate(x): u.reg_write(UC_MIPS_REG_4+i,v)
    u.emu_start(a,0x807ff000,count=2000000); return u.reg_read(UC_MIPS_REG_2)
K=0x80000000; P=0x8012d3d0; Q=0x8012dcc0; LAY={1:[0x44,-1],2:[0x41,-1,0x44,-1],3:[-1,0x41,-1,0x41,-1],4:[-1]*4}
SY=lambda c:0x6000+ord(c)-0xac00
def name(L):
    it=iter(L); o=[next(it) if v<0 else v for v in LAY[len(L)]]; return (o+[0]*6)[:6]
if __name__=='__main__':
    u=new(); print('엔진',u.mem_read(0x289800,4).hex()); random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 1); bad=0; ex=None
    rom=open('out/ko.z64','rb').read(); N=0
    base=u.context_save()
    for t in range(60):
        kind=t%2+1; idx=(0 if kind==1 else 26)   # 1=투수? 자리
        u.mem_write(0,raw[:0x800000])
        n=random.randint(1,4); nm=name([SY(chr(random.randint(0xac00,0xd7a3))) for _ in range(n)])
        k=random.randrange(300); r=bytearray(rom[0xfc1c0+44*k:0xfc1c0+44*k+44]); ty=r[0x12]
        for i in range(12): pass
        struct.pack_into('>6H',r,0,*nm)
        for slot in range(int(sys.argv[3]) if len(sys.argv)>3 else 0,1): idx=slot
        u.mem_write(P-K+44*idx,bytes(r)); buf=0x80700000; L=call(u,0x80093e18,idx,0,buf)&0xffff; pw=bytes(u.mem_read(buf-K,max(L,1)))
        u.mem_write(P-K,b'\xff'*(44*52)); v=call(u,0x800944a0,buf); v=v if v<1<<31 else v-(1<<32)
        got=bytes(u.mem_read(P-K+44*max(v,0),44)); d=[i for i in range(44) if got[i]!=r[i]]; ok=v>=0 and got[:12]==bytes(r[:12])
        bad+=not ok
        if t<8 or not ok and bad<6: print(k,'형',ty,'길이',L,'자리',v,'이름',ok,'다른칸',d,pw[:8].hex(),r.hex() if d else '',got.hex() if d else '')
    print('실패',bad)
