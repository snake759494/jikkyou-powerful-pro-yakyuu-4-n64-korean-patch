# camp.sh : 캠프 네 연습의 '설명 듣기' 창 전부 → shots/a.png
E=""; for i in 1 2 3 4 5 6 7; do E="$E w170 S a w10"; done
g(){ ./p tools/play.py -r out/ko.z64 -l v_c -o shots/m$1.png -c 6 $2 a w200 a w120 a w120 a w${W:-250} start w60 S down w14 down w14 a w20 $E S >/dev/null; }
g 1 "" & g 2 "right w12" & g 3 "down w12" & wait
./p -c "
from PIL import Image
L=[Image.open(f'shots/m{i}.png') for i in (1,2,3)];M=Image.new('RGB',(max(m.width for m in L),sum(m.height for m in L)));y=0
for m in L: M.paste(m,(0,y));y+=m.height
M.save('shots/a.png')"
