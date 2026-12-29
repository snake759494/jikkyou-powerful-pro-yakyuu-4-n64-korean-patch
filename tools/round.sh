# round.sh 회차 씨앗 프레임 : 여덟 방식을 셋씩 나눠 자동 진행 → shots/auto/R회차_*.png
N=$3; A="./p tools/auto.py"; T="R$1"
( $A ${T}m k_menu $N $2 a:10 down:2 right:1 up:1 start:1; $A ${T}l v_l $N $2 a:12 down:2 right:2 b:1; $A ${T}d v_d $N $2 a:6 down:2 right:2 b:2 ) &
( $A ${T}p v_p $N $2 a:14 down:2 right:1 b:1; $A ${T}a v_a $N $2 a:10 down:3 right:3 l:1 r:1; $A ${T}u v_s $N $2 a:6 down:3 right:3 b:1 ) &
( $A ${T}s j3 $N $2 a:12 down:3 right:1 up:1; $A ${T}t k_nm $N $(( $2 + 7 )) a:12 down:4 right:1; $A ${T}c v_c $N $2 a:8 down:3 right:3 start:1 ) &
wait; echo 회차 끝
