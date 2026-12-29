import sys,struct,re,pickle,collections,hashlib
from codec import *
from units import *
import units,klz
from masm import assemble
from engine import *
from roster import recs
R=bytearray(ROM)+bytearray(0x1000000-len(ROM))
rd=lambda o:struct.unpack_from('>I',R,o)[0]
def wr(o,v): struct.pack_into('>I',R,o,v&0xffffffff)
def wh(o,L): struct.pack_into('>%dH'%len(L),R,o,*L)
seg=lambda k:SEG[k]
mainrom=lambda v:v-0x80000400+0x1000
top=[0xD80000]
def alloc(b,al=16):
    a=(top[0]+al-1)//al*al; R[a:a+len(b)]=b; top[0]=a+len(b); return a
def setfile(n,data,planes=1):
    c=klz.enc(data,planes); a=alloc(c); wr(klz.FT+8*n,a|0x80000000); wr(klz.FT+8*n+4,a+len(c)); return len(c)
log=[]
# ---- 글꼴
F=build_font(open('data/f/019.bin','rb').read())
import os
ck=hashlib.md5(F).hexdigest(); cf='out/font.cache'
if os.path.exists(cf) and open(cf,'rb').read(32).decode()==ck: c=open(cf,'rb').read()[32:]
else: c=klz.enc(F); open(cf,'wb').write(ck.encode()+c)
a=alloc(c); wr(klz.FT+8*19,a|0x80000000); wr(klz.FT+8*19+4,a+len(c)); log.append('글꼴 %x'%len(c))
gf='out/gly.cache'
if not os.path.exists(gf): open(gf,'wb').write(all_glyphs())
g=open(gf,'rb').read(); R[GLY_ROM:GLY_ROM+len(g)]=g
# ---- 엔진
import keys
kbdata,KS=keys.build(); R[0x194a40:0x194a40+len(kbdata)]=kbdata
KBD=0x8028b7b0
S=dict(KBD=KBD,KBC=0x8028b7a0,KBS=0x8028b7c0,**KS,CURF=0x8028b7e0,NDYN=NDYN,DYN0=DYN0,GLY_ROM=GLY_ROM,DYNRAM=0x8024b800+DYN0*128,wtab=0x8028af00,dtab=0x8028b700,josa=0x8028ae00,pron=0x8028ae80)
code,lab=assemble(SRC,CAVE,S); JOFF=0x8028ae00-CAVE; print('엔진 %x/%x'%(len(code),JOFF)); assert len(code)<=JOFF
C=bytearray(CAVE_SZ); C[:len(code)]=code
I=IDX; J=[('는','','은',''),('가','','이',''),('를','','을',''),('와','','과',''),('로','','으','로'),('야','','아',''),('','','이',''),('가','','이','')]
for k,q in enumerate(J): struct.pack_into('>4H',C,JOFF+8*k,*[I[x] if x else 0 for x in q])
struct.pack_into('>5H',C,JOFF+0x80,I['나'],I['내'],I['저'],I['제'],0)
C[JOFF+0x100:JOFF+0x900]=W; R[CAVE_ROM:CAVE_ROM+CAVE_SZ]=C
S.update(lab,CAVE=CAVE,CAVE_ROM=CAVE_ROM,CAVE_SZ=CAVE_SZ)
st,m=assemble(STUB,0x8001ad50,S); assert len(st)<=0xc4; o=mainrom(0x8001ad50); R[o:o+len(st)]=st
def patch(v,src,k='main',**kw):
    a,b,n=SEG[k]; c,_=assemble(src,v,{**S,**m}); R[v-b+a:v-b+a+len(c)]=c
patch(0x80019d84,'.word %d'%(0x0c000000|((m['layinit']&0xfffffff)>>2)))
patch(0x8001ac90,'j setpos')
patch(0x8001ae18,'sh zero,0x3a(a0)')   # 줄바꿈 때 반칸 표시를 지운다
patch(0x8001aa0c,'j special')
patch(0x8001a4c0,'jal render\nb 0x8001a4f4')
patch(0x800182e0,'j label ;;addiu a1,sp,0x40')
# ---- 이름 스프라이트·저장
patch(0x80006b64,'j spr1'); patch(0x80006f44,'j spr2 ;;lh v0,6(s7)')
patch(0x80098d68,'.word %d'%(0x0c000000|((lab['packn']&0xfffffff)>>2))); patch(0x800990c4,'.word %d'%(0x0c000000|((lab['unpackn']&0xfffffff)>>2)))
# ---- 대화창: 칸 7px -> 8px, 한계 36칸 -> 32칸
for k_,v_,x_ in(('s',0x802c956c,8),('s',0x802ca0d8,8),('s',0x802cf034,8),('k',0x801dda1c,8),('m',0x801d3d20,8),('m',0x801d44ec,8),('s',0x802c957c,32),('m',0x801d3d50,32),('m',0x801d451c,32)):
    a_,b_,_=SEG[k_]; o_=v_-b_+a_; r_=(rd(o_)>>16)&31
    q_=next(q for q in range(o_-4,o_-0x90,-4) if rd(q)>>26==9 and (rd(q)>>16)&31==r_ and (rd(q)>>21)&31==0)
    assert rd(q_)&0xffff in(7,8,32,36); wr(q_,rd(q_)&0xffff0000|x_)
# ---- 자판
B=lambda v,t:patch(v,t,'b')
B(0x802952f0,'.word 0'); B(0x802952f8,'sb zero,0x2522(at)'); B(0x80295304,'sb zero,0x2526(at)')
B(0x80295380,'jal kbreset')
for v in(0x80295c40,0x80295d34,0x80295e28,0x80295f78): B(v,'j kbdraw')
B(0x802960ec,'j kbdel')
B(0x802961bc,'b 0x80296434')            # 쪽 넘김 없음
B(0x80296540,'b 0x80296568')            # 커서는 모두 12x5
B(0x80296888,'andi t8,t7,0 ;;' .split(';;')[0]); B(0x80296914,'andi t7,t6,0')
B(0x802969d0,'jal kbpress\nb 0x80296bac')
B(0x80296dc8,'sll t4,t3,2')
B(0x8029712c,'b 0x80297154')
B(0x80297470,'addiu a1,a1,%d'%(KBD-0x80290000)); B(0x80297464,'lui a1,0x8029')
B(0x802974a8,'jal kbfin\nb 0x80297518')
SY=lambda c:0x6000+ord(c)-0xac00
for a,t in((0x802c80e8,'오'),(0x802c80e0,'노모'),(0x802c80ec,'야마'),(0x802c80f4,'고바')): wh(a-0x802c4e20+0x1915a0,[SY(c) for c in t])
B(0x8029b044,'lhu t6,6(v1)'); B(0x8029b0c4,'lhu t4,8(v1)')
# ---- 비밀번호 입력: 맵 칸(0x8580+n) -> 코드 0x800+n
patch(0x802bd298,'lb t7,5(t0)\nlw t6,0x124(t0)\nsll t8,t7,1\naddiu t9,v0,0x280\naddu t6,t6,t8\nandi t9,t9,0xfff\nsh t9,0(t6)\naddiu t8,t7,1\naddiu t7,zero,0x47\nsb t8,5(t0)','g')
# ---- 문자열
Sx,Rx=pickle.load(open('out/str1.pkl','rb'))
NOTP={0xce504}   # 값만 문자열 주소와 같은 함수 주소표 칸(페넌트 옵션 화면) - 건드리면 멈춘다
_h=[(t,r) for t,L in Rx.items() for r in L if r[0]=='p' and r[1] in NOTP]; assert len(_h)==1,_h
Rx={t:[r for r in L if not(r[0]=='p' and r[1] in NOTP)] for t,L in Rx.items()}; Rx={t:L for t,L in Rx.items() if L}
TR={}
for l in open('tr/str.txt',encoding='utf8'):
    if '|' in l: a,b=l.rstrip('\n').split('|',1); TR[int(a,16)]=b
def olen(t):
    o=t
    while hw(o)!=0xffff: o+=2
    return o+2-t
def setref(refs,new):
    """new=(rom주소). 참조 고치기"""
    for r in refs:
        if r[0]=='p': a,b,n=SEG[r[2]]; wr(r[1],new-a+b)
        else:
            a,b,n=SEG[r[3]]; v=new-a+b; hi=(v+0x8000)>>16
            assert rd(r[1])&0xffff==hi,(hex(r[1]),hex(v)); wr(r[2],rd(r[2])&0xffff0000|v&0xffff)
class Pool:
    def __init__(s): s.f=[]; s.d={}
    def free(s,a,b):
        s.f.append((a,b)); s.f.sort(); L=[]
        for x,y in s.f:
            if L and x<=L[-1][1]: L[-1]=(L[-1][0],max(y,L[-1][1]))
            else: L.append((x,y))
        s.f=L
    def put(s,b,ok=lambda a:True):
        if b in s.d and ok(s.d[b]): return s.d[b]
        for i,(x,y) in enumerate(sorted(s.f,key=lambda z:z[1]-z[0])):
            x4=(x+3)&~3
            if y-x4>=len(b) and ok(x4):
                s.f.remove((x,y)); 
                if x4+len(b)<y: s.f.append((x4+len(b),y))
                if x<x4: s.f.append((x,x4))
                R[x4:x4+len(b)]=b; s.d[b]=x4; return x4
        raise MemoryError(len(b))
P4=collections.defaultdict(Pool)
def raw(L): return struct.pack('>%dH'%len(L),*L)
todo=[]
def campwrap(s,lim=248):
    """캠프 설명창은 줄바꿈 코드를 모르고 31칸(248px)이 차면 다음 글자부터 넘긴다(반칸 표시는 안 지움)
    → 낱말이 안 잘리게 줄 끝을 빈칸으로 정확히 248px 까지 채운다"""
    out=[]; pw=lambda L:sum((c-0x40)*4 if 0x41<=c<=0x48 else (W[c]&15)*4 if c<0x800 else 12 for c in L); x=0
    for i,ln in enumerate(s.split('\\n')):
        for j,wd in enumerate(ln.split(' ')):
            c=enc(wd); w=pw(c)
            if (i and not j) or (j and x+8+w>lim):
                if x%8: k=0x43 if x+12<=lim else 0x41; out.append(k); x+=(k-0x40)*4
                while x<lim: out.append(0x42); x+=8
                x=0
            elif j: out.append(0x42); x+=8
            out+=c; x+=w
    return out
for t,s in TR.items():
    b=raw((campwrap(s) if 0xc97a0<=t<0xc9d90 and t not in(0xc9bc0,0xc9be8,0xc9bf8) else enc(s))+[0xffff]); refs=Rx.get(t)
    n=olen(t)
    if t not in Rx:
        if len(b)<=n: R[t:t+n]=b+raw([0xffff])*((n-len(b))//2)
        else: log.append('참조 없음·넘침 %x %s'%(t,s))
        continue
    if t==0xdeba4: R[t:t+n]=b+raw([0xffff])*((n-len(b))//2); continue
    P4[seg_of(t)].free(t,(t+n+3)&~3 if hw(t+n)==0 else t+n); todo.append((t,b,refs))
P4['h'].free((0x194a40+len(kbdata)+3)&~3,0x1959a0)
todo.sort(key=lambda x:-len(x[1]))
# ---- 성격별 말끝·호칭 표 (h 세그먼트)
ED=['',' 하노라',' 말입니다','니께','고요','지 뭐예요','해','는 것이오','카이',' 아이가',' 안카나','는 느낌']
TB={0x5120:['나','짐','본인','지','저','미','우리 사람','소생','이 사람','내','이내'],0x514c:ED,0x517c:ED,0x51dc:ED,
0x51ac:['야','인고','입니까','여','예요','인가요','야해','요','꼬','가','잉교','라는 느낌'],
0x520c:['요','라 하오','요 말입니다','유','요','요 호호','요 해','라 하오','카이','예','예','요 라는 느낌'],
0x523c:['어머니','어마마마','어머니','엄니','어머니','마이 마더','어마니','어머님','엄마','어무이','오마니','마미']}
hp=P4['h']
hptr=lambda v:v-0x802c4e20+0x1915a0
tabs=[]
for b0,L in TB.items():
    for i,s in enumerate(L):
        e=hptr(0x802c0000+b0+4*i); old=rd(e); oo=hptr(old)
        if 0x193dd0<=oo<0x19402c: hp.free(oo,oo+olen(oo))
        tabs.append((e,raw(enc(s)+[0xffff])))
kb=[t for t in Sx if 0x194888<=t<0x1959b0]
for t,b,refs in todo:
    k=seg_of(t)
    def ok(a,refs=refs):
        for r in refs:
            if r[0]=='i':
                x,y,n=SEG[r[3]]
                if (a-x+y+0x8000)>>16!=rd(r[1])&0xffff: return False
        return True
    try: setref(refs,P4[k].put(b,ok))
    except MemoryError: log.append('자리 부족 %s %x %d'%(k,t,len(b)))
for e,b in sorted(tabs,key=lambda x:-len(x[1])): a=hp.put(b); wr(e,a-0x1915a0+0x802c4e20)
# ---- 이름
nm=re.findall(r'\S+',open('tr/names.txt',encoding='utf8').read()); assert len(nm)==312
for (o,c),n in zip(recs(),nm): wh(o,enc_name(n))
# ---- 대본
KO={}
for i in range(7):
    for l in open(f'tr/ko/{i}.txt',encoding='utf8'):
        a,_,b=l.rstrip('\n').partition('\t')
        if a.isdigit(): KO[int(a)]=b
import json; HU=json.load(open('meta/units.json')); uh=lambda t:hashlib.md5(t.encode()).hexdigest()[:12]   # 원문 대신 해시로 번역 번호를 찾는다
def emit(s):
    s=re.sub(r'\[17\]\{이\}','[17]{P}',s); out=[]; 
    for part in re.split(r'(\[[0-9a-f]+(?::[0-9a-f]+)*\])',s):
        if not part: continue
        if part[0]=='[': out+=[int(x,16) for x in part[1:-1].split(':')]
        else: out+=[0]+enc(part)+[0xffff]
    return out
newb={}; spans=[]
for i,p,r in blocks():
    out=[]; pt=''
    for k,x in split(r):
        if k=='u':
            t=utext(x); pt,qt=t,pt
            if t=='ん' and qt=='そ': pass          # 'そ・そ・ん・な' -> '그.그런' (한 박자는 비운다)
            elif uh(t) in HU: out+=emit(KO[HU[uh(t)]])
            else:
                for s_,op,a in x:
                    if op==0: out+=[0]+[{0x134:0xC1}.get(c,c) for c in a]
                    else: out+=[op]+a
        else: out+=[x[1]]+x[2]
    e=r[-1][0]+2*(1+len(r[-1][2])); newb[p]=raw(out); spans.append((p,e))
sp=Pool()
for a,b in spans+gaps()[0]: sp.free(a,b)
tot=sum(b-a for a,b in sp.f); need=sum(map(len,newb.values())); log.append('대본 자리 %d / 필요 %d'%(tot,need))
loc={}; print(log[-1])
def hiok(p):
    H={rd(r[1])&0xffff for r in XI.get(p,[])}|({rd(r[1])&0xffff for r in Rx[p] if r[0]=='i'} if p==0x19fe64 else set())
    return lambda a:all((sv(a)+0x8000)>>16==h for h in H)
sv=lambda o:o-CAVE_ROM+CAVE if o>=CAVE_ROM else o-0x195b60+0x802c93e0
cp=Pool(); cp.free(CAVE_ROM+((len(code)+15)&~15),CAVE_ROM+JOFF)
for p,b in sorted(newb.items(),key=lambda x:(x[0] not in XI and x[0]!=0x19fe64,-len(x[1]))):
    try: loc[p]=sp.put(b,hiok(p))
    except MemoryError: loc[p]=cp.put(b)
log.append('남은 자리 %d, 엔진 구역 %d'%(sum(b-a for a,b in sp.f),sum(b-a for a,b in cp.f)))
for i,p in enumerate(P): wr(units.__dict__['TB']+4*i,sv(loc[p]))
for e,t in zip(XP,XT): wr(e,sv(loc[t]))
setref([r for r in Rx[0x19fe64] if r[0]=='i'],loc[0x19fe64])
for t,L in XI.items(): setref(L,loc[t])
# ---- CRC (6102)
def crc(rom):
    M=0xffffffff; t1=t2=t3=t4=t5=t6=0xF8CA4DDC
    for d in struct.unpack('>262144I',bytes(rom[0x1000:0x101000])):
        if (t6+d)&M<t6: t4=(t4+1)&M
        t6=(t6+d)&M; t3^=d; q=d&31; r=((d<<q)|(d>>(32-q)))&M; t5=(t5+r)&M
        t2^= r if t2>d else t6^d
        t1=(t1+(t5^d))&M
    return t6^t4^t3,t5^t2^t1
assert crc(ROM)==struct.unpack_from('>II',ROM,16)
if __name__=='__main__':
    try:
        import gfx; gfx.apply(sys.modules['__main__'])
    except ImportError: log.append('그림 없음')
    struct.pack_into('>II',R,16,*crc(R))
    open('out/ko.z64','wb').write(R); print('\n'.join(log)); print('끝',hex(top[0]))
