"""텍스트 MIPS 어셈블러. 분기/점프 뒤 nop 자동 삽입(줄 끝에 ';;명령' 을 쓰면 그 명령을 지연슬롯에)"""
import re,struct
RN={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
IM=dict(addiu=9,slti=10,sltiu=11,andi=12,ori=13,xori=14)
FP={'f%d'%i:i for i in range(32)}
MEM=dict(lwc1=49,swc1=57,lb=32,lh=33,lw=35,lbu=36,lhu=37,sb=40,sh=41,sw=43)
RR=dict(addu=0x21,subu=0x23,and_=0x24,or_=0x25,xor=0x26,slt=0x2a,sltu=0x2b)
RR['and']=0x24;RR['or']=0x25
SH=dict(sll=0,srl=2,sra=3)
SV=dict(sllv=4,srlv=6)
def assemble(src,base,sym=None):
    sym=dict(sym or {}); L=[]; pc=base; lab={}
    def ev(x): 
        x=x.strip()
        return int(eval(x,{},{**sym,**lab}))
    def exp(l):
        p=l.replace(',',' ').split(); m=p[0]
        if m=='li':
            v=ev(p[2]) if not PASS else ev(p[2]); v&=0xffffffff
            return ['lui %s,%d'%(p[1],v>>16),'ori %s,%s,%d'%(p[1],p[1],v&0xffff)]
        if m=='la': return ['LA1 %s %s'%(p[1],p[2]),'LA2 %s %s'%(p[1],p[2])]
        if m=='move': return ['addu %s,%s,zero'%(p[1],p[2])]
        return [l]
    PASS=0; items=[]
    for ln in src.split('\n'):
        ln=ln.split('#')[0].strip()
        if not ln: continue
        m=re.match(r'^(\w+):\s*(.*)$',ln)
        if m: items.append(('L',m[1])); ln=m[2].strip()
        if not ln: continue
        if ln.startswith('.'): items.append(('D',ln)); continue
        a,_,ds=ln.partition(';;'); a=a.strip()
        for q in exp(a): items.append(('I',q))
        if re.match(r'^(j|jal|jr|jalr|b|beq|bne|beqz|bnez|blez|bgtz|bltz|bgez)\b',a):
            items.append(('I',re.sub(r'^move\s+(\w+)\s*,\s*(\w+)$',r'addu \1,\2,zero',ds.strip()) or 'nop'))
    for k,v in items:
        if k=='L': lab[v]=pc
        elif k=='I': pc+=4
        else:
            d,_,r=v.partition(' ')
            if d=='.word': pc+=4*len(r.split(','))
            elif d=='.half': pc+=2*len(r.split(','))
            elif d=='.space': pc+=ev(r)
            elif d=='.align': pc=(pc+ev(r)-1)//ev(r)*ev(r)
            elif d=='.org': pc=ev(r)
    PASS=1; out=bytearray(); pc=base
    for k,v in items:
        if k=='L': continue
        if k=='D':
            d,_,r=v.partition(' ')
            if d=='.word': b=b''.join(struct.pack('>I',ev(x)&0xffffffff) for x in r.split(','))
            elif d=='.half': b=b''.join(struct.pack('>H',ev(x)&0xffff) for x in r.split(','))
            elif d=='.space': b=bytes(ev(r))
            elif d=='.align': b=bytes((pc+ev(r)-1)//ev(r)*ev(r)-pc)
            elif d=='.org': b=bytes(ev(r)-pc)
            out+=b; pc+=len(b); continue
        p=re.sub(r'[(),]',' ',v).split(); m=p[0]; r=lambda i:RN[p[i]]; w=None
        if m=='nop': w=0
        elif m=='LA1': w=15<<26|r(1)<<16|((lab.get(p[2],sym.get(p[2]))+0x8000)>>16)
        elif m=='LA2': w=9<<26|r(1)<<21|r(1)<<16|(lab.get(p[2],sym.get(p[2]))&0xffff)
        elif m=='lui': w=15<<26|r(1)<<16|ev(p[2])&0xffff
        elif m in IM: w=IM[m]<<26|r(2)<<21|r(1)<<16|ev(p[3])&0xffff
        elif m in MEM:
            mm=re.match(r'^\w+\s+(\w+)\s*,\s*(.*)\((\w+)\)$',v); w=MEM[m]<<26|RN[mm[3]]<<21|{**RN,**FP}[mm[1]]<<16|(ev(mm[2] or '0')&0xffff)
        elif m in RR: w=r(2)<<21|r(3)<<16|r(1)<<11|RR[m]
        elif m in SH: w=r(2)<<16|r(1)<<11|ev(p[3])<<6|SH[m]
        elif m in SV: w=r(3)<<21|r(2)<<16|r(1)<<11|SV[m]
        elif m in('mult','multu','div','divu'): w=r(1)<<21|r(2)<<16|{'mult':0x18,'multu':0x19,'div':0x1a,'divu':0x1b}[m]
        elif m in('mflo','mfhi'): w=r(1)<<11|{'mflo':0x12,'mfhi':0x10}[m]
        elif m in('j','jal'): w=(2 if m=='j' else 3)<<26|(ev(p[1])>>2)&0x3ffffff
        elif m=='jr': w=r(1)<<21|8
        elif m in('b','beq','bne','beqz','bnez','blez','bgtz','bltz','bgez'):
            t=ev(p[-1]); off=((t-pc-4)>>2); assert -32768<=off<32768; off&=0xffff
            if m=='b': w=4<<26|off
            elif m in('beq','bne'): w=(4 if m=='beq' else 5)<<26|r(1)<<21|r(2)<<16|off
            elif m in('beqz','bnez'): w=(4 if m=='beqz' else 5)<<26|r(1)<<21|off
            elif m in('blez','bgtz'): w=(6 if m=='blez' else 7)<<26|r(1)<<21|off
            else: w=1<<26|r(1)<<21|(0 if m=='bltz' else 1)<<16|off
        assert w is not None,v
        out+=struct.pack('>I',w); pc+=4
    return bytes(out),lab
