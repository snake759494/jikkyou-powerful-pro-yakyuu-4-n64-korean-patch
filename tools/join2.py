"""join2.py : 번역 단위(태그 포함) 기준 이음매 검사. 앞 단위 끝과 다음 글(직접/분기/서브루틴) 사이에 띄어쓰기·문장부호·줄바꿈이 없는 곳"""
import sys,re; sys.path.insert(0,'tools'); import chk,units
D={}
for n in range(7): D.update(chk.load(n))
R={v:k for k,v in chk.U.items()}
B={};order=[]
for i,p,r in units.blocks(): B[p]=units.split(r); order.append((i,p))
IX={i:p for i,p in order if i>=0}
P=units.P
def first(p,seen=()):
    """그 자리에서 처음 나오는 글"""
    if p in seen or p not in B: return []
    return scan(B[p],0,seen+(p,))
PASS={3,4,0x1e,0x22-0x100,0x30,0x2e,0x28-0x100}
def scan(S,j,seen):
    out=[]
    for k,x in S[j:]:
        if k=='u':
            t=units.utext(x); out.append((R.get(t),t)); return out
        op,a=x[1],x[2]
        if op in(3,4,0x1e,0x30,1): continue
        if op in(0x12,0x10,0x0d,0x2d,0x2e,0x28,0x0f,0x36): 
            if a and a[-1]<len(P): out+=first(P[a[-1]],seen)
            continue
        if op==7: return out+(first(P[a[-1]],seen) if a[-1]<len(P) else [])
        if op==8:
            q=first(P[a[-1]],seen) if a[-1]<len(P) else []
            if q: return out+q
            continue
        return out+[(-1,'')]          # 줄바꿈·대기 등
    return out
seen=set()
for i,p in order:
    S=B[p]
    for j,(k,x) in enumerate(S):
        if k!='u': continue
        a=R.get(units.utext(x)); da=D.get(a,'')
        if not da or re.search(r'( |\\n|[.!?~…」)』♥★])$',re.sub(r'\[6:\d\]$','',da)): continue
        for b,t in scan(S,j+1,(p,)):
            if b in(None,-1) and t in('','・','。','！','？','・・・','、','・・・。') : continue
            db=D.get(b,t)
            y=re.sub(r'^(\[6:\d\]|<0>)+','',db)
            if re.match(r'( |\\n|[.!?~…,」)]|$)',y): continue
            if (a,b) in seen: continue
            seen.add((a,b)); print(a,b,'|',units.utext(x)[-12:],'+',t[:10],'|',da[-16:],'+',y[:16])
print(len(seen))
