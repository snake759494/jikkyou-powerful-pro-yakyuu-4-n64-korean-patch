# pron.sh : 호칭 여러 개로 석세스를 시작해 자기소개 대사 확인 → shots/a.png
go(){ c=$1; D=""; [ $c -ge 6 ] && D="right w10"; r=$((c%6)); while [ $r -gt 0 ]; do D="$D down w10"; r=$((r-1)); done
A=""; for i in $(seq 1 13); do A="$A a w50"; done
./p tools/play.py -r out/ko.z64 -l k_nm -o shots/h$c.png a w60 a w60 a w60 $D a w60 a w60 a w60 a w60 $A S a w50 a w50 a w50 a w50 a w50 a w50 S >/dev/null; }
for c in 1 4 8; do go $c; done & for c in 2 5 9; do go $c; done & for c in 3 6 10; do go $c; done; wait
./p -c "
from PIL import Image
L=[Image.open(f'shots/h{c}.png').convert('RGB') for c in (1,2,3,4,5,6,8,9,10)]; w,h=L[0].size
M=Image.new('RGB',(w*2,h*5))
for i,m in enumerate(L): M.paste(m,(i%2*w,i//2*h))
M.save('shots/a.png')"
