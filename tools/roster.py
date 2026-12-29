from lib import *
import struct
def recs():
    a,r,n=SEG['o']; out=[]
    # 레코드 기준 위치 맞추기: 平井 0xfdd6c
    base=0xfdd6c%44; o=a+((base-a)%44)
    while o+12<=a+n:
        out.append((o,struct.unpack_from('>6H',ROM,o))); o+=44
    return out
if __name__=='__main__':
    for i,(o,c) in enumerate(recs()):
        print('%06x'%o,' '.join('%03x'%x for x in c),''.join('_' if x==0 else dec([x]) for x in c), ROM[o+12:o+32].hex())
