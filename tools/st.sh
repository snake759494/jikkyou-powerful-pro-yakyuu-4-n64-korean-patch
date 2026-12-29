# 시작 상태 만들기: k_menu → k_suc(석세스 이름 자판) → k_nm(이름 확정) → j3(입단 직후 대사 중)
bash tools/mk.sh; K="./p tools/play.py -r out/ko.z64"
$K -l k_menu -s k_suc -o shots/k3.png down:6 w20 a w150 a w100 a w100 a w100 a w60 up:4 up:4 up:4 up:4 up:4 up:4 w10 S
$K -l k_suc -s k_nm -o shots/k4.png $(./p tools/kbt.py ${1:-김철수}) w60 a w100 S
A=""; for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do A="$A a w50"; done
$K -l k_nm -s j3 -o shots/k5.png a w60 down a w60 a w60 a w60 a w60 a w60 a w60 $A S
