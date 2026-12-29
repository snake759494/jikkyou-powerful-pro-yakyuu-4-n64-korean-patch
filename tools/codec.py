"""글자표·글꼴·부호화"""
import re,glob,collections,struct,pickle
import numpy as np
from kfont import mask,outline,fnt,SZ
from tbl import T
H0=0x130; SPC={4:0x41,8:0x42,12:0x43,16:0x44,20:0x45,24:0x46,28:0x47,32:0x48}
ASC0=0x60-0x21
EXT={'…':0xBE,'「':0xBF,'」':0xC0,'·':0xC1,'→':0xC2,'×':0xC3,'‼':0xC4}
RAW={'※':0x11e,'♥':0x121,'★':0x124}
def corpus():
    for f in sorted(glob.glob('tr/ko/*.txt'))+['tr/str.txt','tr/names.txt','tr/extra.txt']:
        try: yield open(f,encoding='utf8').read()
        except FileNotFoundError: pass
def charset():
    C=set()
    for t in corpus(): C.update(c for c in t if '가'<=c<='힣')
    C|=set('은는이가을를과와으로아야내제나저')
    return sorted(C)+list('ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ')
CS=charset(); assert len(CS)<=0x538-H0,len(CS)
IDX={c:H0+i for i,c in enumerate(CS)}
def place(m,w,dy=0):
    """48x48 마스크 -> 16x16(글자 왼쪽 = 1열)"""
    return m
def glyph(ch,left=True,font='Galmuri11'):
    """16x16 색번호(1=글자 2=외곽). 기준: 갈무리11 한글 9..20행 -> 2..13행"""
    m=mask(ch,font); a=np.zeros((16,16),bool); a[1:15,1:15]=m[8:22,8:22]
    return np.where(a,1,np.where(outline(a),2,0)).astype(np.uint8)
def pack(g): return bytes((g[:,0::2]<<4|g[:,1::2]).astype(np.uint8).ravel())
def comp(s,font='Galmuri11-Condensed',pitch=9):
    """다섯 글자 이름 48x16"""
    a=np.zeros((16,48),bool); x=1+(46-(pitch*len(s)-2))//2
    for c in s:
        m=mask(c,font); a[1:15,x:x+pitch]|=m[8:22,8:8+pitch][:,:max(0,48-x)]; x+=pitch
    return np.where(a,1,np.where(outline(a),2,0)).astype(np.uint8)
W=bytearray([4]*0x800)        # 폭/4 | 받침16 | ㄹ32
def adv(ch):
    return int(fnt('Galmuri11',SZ['Galmuri11']).getlength(ch))
DIGF={'0':16,'1':48,'3':16,'6':16,'7':48,'8':48,'L':48,'M':16,'N':16,'R':48,'l':48,'m':16,'n':16,'r':48}
COMP={}
def build_font(F):
    F=bytearray(F)
    def put(i,g): F[i*128:i*128+128]=pack(g)
    for i in range(0x41,0xc8): put(i,np.zeros((16,16),np.uint8))
    for px,i in SPC.items(): W[i]=px//4
    for c,i in IDX.items():
        put(i,glyph(c)); k=(ord(c)-0xac00)%28 if c>='가' else 0; W[i]=3|(16 if k else 0)|(32 if k==8 else 0)
    for o in range(0x21,0x7f):
        c=chr(o); w=max(8,(int(max(np.nonzero((glyph(c)==1).any(0))[0]))+4)//4*4); put(ASC0+o,glyph(c)); W[ASC0+o]=w//4|DIGF.get(c,0)
    for c,i in EXT.items():
        if c=='…':
            a=np.zeros((16,16),bool); a[11:13,[1,2,5,6,9,10]]=True; a[11]=False; a[12:14,[2,3,6,7,10,11]]=False; a[11:13]=False
            for x in(1,5,9): a[11:13,x:x+2]=True
            put(i,np.where(a,1,np.where(outline(a),2,0)).astype(np.uint8)); W[i]=3
        elif c=='‼':
            a=mask('!','Galmuri11')[8:22,8:22]; m=np.zeros((16,16),bool); m[1:15,1:15]=a; m[1:15,5:16]|=a[:,:11]
            put(i,np.where(m,1,np.where(outline(m),2,0)).astype(np.uint8)); W[i]=2
        else: w=max(8,(adv(c)+1+3)//4*4); put(i,glyph(c)); W[i]=w//4
    for d in range(10):
        for b in (0x580+d,0xfb+d): W[b]=2|DIGF.get(str(d),0)
        put(0xfb+d,glyph(str(d)))
    put(0x10d,glyph('.')); W[0x10d]=2     # 대본의 낱개 '・'(한 박자씩 찍는 점)
    for i,c in ((0x107,'.'),(0x108,','),(0x106,'!'),(0x105,'?')): put(i,glyph(c)); W[i]=2   # 번역 없이 기호만 있는 줄
    # 비밀번호 글자(8px): 가나 한 글자 = 한글 한 글자. 코드 0x801~0x82e, 0x838~0x84b
    PWS='아이우에오가기구게고사시수세소다디두데도나니누네노하히후헤호마미무메모야유요라리루레로와워응카키쿠케코자지주제조타티투테토바비부베보'
    for n,c in zip([*range(1,0x2f),*range(0x38,0x4c)],PWS):
        m=np.zeros((16,16),bool); m[2:14,1:9]=mask(c,'Galmuri11-Condensed')[8:20,8:16]
        put(0x580+n,np.where(m,1,np.where(outline(m),2,0)).astype(np.uint8))
    # 수비 위치 한 글자(큰 것 0x541~0x547, 작은 것 0x548~0x54d)
    for n,c in enumerate('투포123유외포123유외'):
        big=n<7; m=mask(c,'Galmuri11' if big else 'Galmuri7'); ys,xs=np.nonzero(m); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,w=m.shape
        a=np.zeros((16,16),bool); y=14-h if big else 14-h; x=4+((11 if big else 8)-w+1)//2; a[y:y+h,x:x+w]=m
        put(0x541+n,np.where(a,1,np.where(outline(a),2,0)).astype(np.uint8))
    # 다섯 글자 이름
    k=1
    for n in dict.fromkeys(re.findall(r'\S+',open('tr/names.txt',encoding='utf8').read())):
        if len(n)==5:
            g=comp(n); f=(ord(n[-1])-0xac00)%28
            COMP[n]=[k,k+1,k+2]
            for j in range(3): put(k+j,g[:,16*j:16*j+16]); W[k+j]=4|(16 if f else 0)
            k+=3
    return bytes(F)
def all_glyphs():
    out=bytearray()
    for i in range(11172): out+=pack(glyph(chr(0xac00+i)))
    return bytes(out)
JO={'은':0,'이':1,'을':2,'과':3,'로':4,'아':5,'이다':6}
def enc(s):
    """문자열 -> u16 목록 (끝표시 없음)"""
    s=s.replace('...','…').replace('!!','‼'); out=[]; i=0; prev=''
    while i<len(s):
        c=s[i]
        if s.startswith('\\n',i): out.append(0x4000); i+=2; prev='\n'; continue
        if s.startswith('<0>',i): out.append(0x44); i+=3; prev=' '; continue
        if c=='{':
            j=s.index('}',i); out.append(0xE000|JO[s[i+1:j]] if s[i+1:j]!='P' else 0xE007); i=j+1; prev='}'; continue
        if c=='<':
            j=s.index('>',i); out.append(int(s[i+1:j],16)); i=j+1; continue
        if c==' ': out.append(SPC[4] if prev in '.,…!?~' and prev else SPC[8])
        elif c in IDX: out.append(IDX[c])
        elif c in EXT: out.append(EXT[c])
        elif c in RAW: out.append(RAW[c])
        elif 0x21<=ord(c)<0x7f: out.append(ASC0+ord(c))
        else: raise ValueError('부호화 불가 %r in %r'%(c,s))
        prev=c; i+=1
    return out
def enc_name(n):
    """선수 이름 6칸"""
    if n in COMP: L=COMP[n]
    else:
        g=enc(n)
        L={1:[SPC[16]]+g,2:[SPC[4],g[0],SPC[16],g[-1]],3:[g[0],SPC[4],g[1],SPC[4],g[-1]] if len(g)==3 else g}.get(len(g),g)
    return (L+[0]*6)[:6]
