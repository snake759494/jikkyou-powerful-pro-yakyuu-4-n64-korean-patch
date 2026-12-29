"""이름 입력 자동화: 글자열 -> 버튼 명령. 커서 시작 (x,y)"""
import sys
sys.path.insert(0,'tools')
from keys import TABS,CHO,JUNG,JONG
def seq(s,pos=(11,0)):
    out=[];x,y=pos
    P={c:(r.index(c),j) for j,r in enumerate(TABS[0]) for c in r if c!=' '}
    SP={'ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ','ㅞ':'ㅜㅔ'}
    for c in s:
        n=ord(c)-0xac00; js=CHO[n//588]+JUNG[n%588//28]+JONG[n%28].strip()
        for j in ''.join(SP.get(q,q) for q in js):
            tx,ty=P[j]
            while x!=tx:
                d=(tx-x)%12; out.append('right:4' if d<=6 else 'left:4'); x=(x+(1 if d<=6 else -1))%12
            while y!=ty: out.append('down:4' if ty>y else 'up:4'); y+=1 if ty>y else -1
            out.append('a')
    return out+['start']
if __name__=='__main__': print(' '.join(seq(sys.argv[1])))
