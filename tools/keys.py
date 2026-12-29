"""한글 자판 자료 (h 세그먼트의 옛 가나 자판 자리)"""
import struct
from codec import IDX,ASC0,EXT,RAW,SPC
KBV=0x802c82c0                 # rom 0x194a40
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; JONG=' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
TABS=[['ㄱㄴㄷㄹㅁㅂㅅ ㅏㅑㅓㅕ','ㅇㅈㅊㅋㅌㅍㅎ ㅗㅛㅜㅠ','ㄲㄸㅃㅆㅉ   ㅡㅣㅐㅔ','        ㅒㅖㅘㅙ','        ㅚㅝㅟㅢ'],
['ABCDEFGHIJKL','MNOPQRSTUVWX','YZ          ','            ','            '],
['abcdefghijkl','mnopqrstuvwx','yz          ','            ','            '],
['0123456789  ','!?.,-+=*/~  ',"()[]:;'&%#  ",'♥★·→        ','            ']]
def build():
    o=bytearray(); sym={}
    def put(n,b,al=4):
        while len(o)%al: o.append(0)
        sym[n]=KBV+len(o); o.extend(b)
    def code(c):
        if c==' ': return 0
        if c in CHO: return 0x100+CHO.index(c)+1
        if c in JUNG: return 0x200+JUNG.index(c)+1
        return 0x1000|({**IDX,**EXT,**RAW}.get(c) or ASC0+ord(c))
    KT=[code(c) for t in TABS for r in t for c in r]; assert len(KT)==240
    put('KT',struct.pack('>240H',*KT))
    ptr=[]
    for t in TABS:
        for r in t:
            assert len(r)==12; L=[]
            for c in r:
                if c==' ': L.append(SPC[16]); continue
                k=code(c); 
                if k<0x1000: L+=[IDX[c],SPC[4]]
                elif c in RAW: L.append(RAW[c])
                else:
                    from codec import W
                    w=(W[k&0xfff]&15)*4; L+=[k&0xfff]+([SPC[16-w]] if w<16 else [])
            while L and L[-1] in SPC.values(): L.pop()
            put('r',struct.pack('>%dH'%(len(L)+1),*L,0xffff)); ptr.append(sym['r'])
    put('KR',struct.pack('>20I',*ptr))
    put('JI',struct.pack('>20H',0,*[IDX[c] for c in CHO]))
    put('C2J',bytes([0]+[JONG.index(c) if c in JONG else 0 for c in CHO]),1)
    JC=['ㄱㅅㄳ','ㄴㅈㄵ','ㄴㅎㄶ','ㄹㄱㄺ','ㄹㅁㄻ','ㄹㅂㄼ','ㄹㅅㄽ','ㄹㅌㄾ','ㄹㅍㄿ','ㄹㅎㅀ','ㅂㅅㅄ']
    put('JC',bytes(x for a,b,c in JC for x in(JONG.index(a),CHO.index(b)+1,JONG.index(c)))+b'\0',1)
    VC=['ㅗㅏㅘ','ㅗㅐㅙ','ㅗㅣㅚ','ㅜㅓㅝ','ㅜㅔㅞ','ㅜㅣㅟ','ㅡㅣㅢ']
    put('VC',bytes(JUNG.index(x)+1 for t in VC for x in t)+b'\0',1)
    js=[(0,0)]
    for j in JONG[1:]:
        q=[t for t in JC if t[2]==j]; js.append((JONG.index(q[0][0]),CHO.index(q[0][1])+1) if q else (0,CHO.index(j)+1))
    put('JS',bytes(x for t in js for x in t),1)
    vs=[0]+[next((JUNG.index(t[0])+1 for t in VC if t[2]==v),0) for v in JUNG]
    put('VS',bytes(vs),1)
    sym['VSx']=0
    return bytes(o),sym
