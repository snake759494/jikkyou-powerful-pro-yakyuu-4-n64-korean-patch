"""한글 출력 엔진 (RAM 0x80289800 상주)"""
CAVE=0x80289800; CAVE_SZ=0x2000; CAVE_ROM=0xC00000; GLY_ROM=0xC10000   # 음절 11172*128
DYN0=0x781; NDYN=63
SRC=r'''
magic: .word 0x4B4F5234
# ---- 문자 넣기 a0=레이어 a1=코드
put:
 addiu sp,sp,-0x38
 sw ra,0x34(sp)
 sw s0,0x10(sp)
 sw s1,0x14(sp)
 sw s2,0x18(sp)
 sw s3,0x1c(sp)
 sw s4,0x20(sp)
 move s0,a0
 jal resolve ;;move a0,a1
 move s1,v0              # 글꼴 번호
 bnez v0,pt0
 addiu s1,zero,0x44
pt0:
 move s2,v1              # 폭(px)
 lw t0,0x2c(s0)
 lhu t1,0x3a(s0)
 sll s3,t0,3
 andi t1,t1,1
 sll t1,t1,2
 addu s3,s3,t1           # px
 lh s4,0x20(s0)          # 한계 칸
 addiu t0,s1,-0x40
 sltiu t1,t0,9
 beqz t1,glyph
# ---- 빈칸
 bnez s3,sp1
 slti t0,s2,9
 beqz t0,sp1
 lh t0,0x22(s0)
 bnez t0,pdone           # 대화창 줄머리 빈칸은 버림
sp1: beqz s4,spw
 lw t4,0x28(s0)
 addu t5,s3,s2           # 다음 낱말 끝 px
la1: lhu a0,0(t4)
 srl t0,a0,12
 addiu t1,zero,1
 beq t0,t1,la2
 addiu t1,zero,2
 beq t0,t1,la2
 addiu t1,t0,-3
 sltiu t1,t1,3
 bnez t1,la3
 sltiu t1,t0,15
 beqz t1,la3
 sltiu t1,t0,6
 beqz t1,la12
 andi t1,a0,0x800
 bnez t1,la8
 addiu t1,a0,-0x40
 sltiu t1,t1,9
 bnez t1,la3
 la t1,wtab
 addu t1,t1,a0
 lbu t1,0(t1)
 andi t1,t1,15
 sll t1,t1,2
 b la2 ;;addu t5,t5,t1
la8: b la2 ;;addiu t5,t5,8
la12: addiu t5,t5,12
la2: b la1 ;;addiu t4,t4,2
la3: addiu t1,a0,-0x40
 sltiu t1,t1,9
 bnez t1,la4            # 태그·끝에서 멈췄으면 뒤에 올 문장부호 몫(8px)을 남긴다
 addiu t5,t5,8
la4: addiu t0,s4,1
 sll t0,t0,3
 slt t0,t0,t5
 bnez t0,pnl
spw: addiu t0,s3,7
 srl t0,t0,3
 b clr
glyph:
 beqz s4,gl1
 addiu t0,s4,1
 sll t0,t0,3
 addu t1,s3,s2
 slt t0,t0,t1
 beqz t0,gl1
 move a0,s0
 jal 0x8001ae14 ;;sh zero,0x3a(s0)
 lw t0,0x2c(s0)
 sll s3,t0,3
gl1:
 li t0,CURF
 lbu t1,3(t0)
 sb t1,2(t0)              # 마지막 글자 정보
 srl a1,s3,3
 move a0,s0
 jal 0x8001af04 ;;lw a2,0x30(s0)
 lhu t0,0x38(s0)
 andi t0,t0,7
 sll t0,t0,12
 or t0,t0,s1
 ori t0,t0,0x8000
 andi t1,s3,4
 sll t1,t1,9              # 4<<9=0x800
 or t0,t0,t1
 sh t0,0(v0)
 li t1,CURF
 sw v0,4(t1)
 sh s1,0(t1)
 srl t0,s3,3
 addiu t0,t0,1
clr:                      # t0칸부터 (px+w+7)>>3 전까지 비움
 sw t0,0x24(sp)
 addu t1,s3,s2
 addiu t1,t1,7
 srl t1,t1,3
 slt t2,t0,t1
 beqz t2,adv
 move a0,s0
 move a1,t0
 jal 0x8001af04 ;;lw a2,0x30(s0)
 addiu t1,zero,0x800
 sh t1,0(v0)
 lw t0,0x24(sp)
 b clr ;;addiu t0,t0,1
adv: addu s3,s3,s2
 srl t0,s3,3
 sw t0,0x2c(s0)
 srl t0,s3,2
 andi t0,t0,1
 sh t0,0x3a(s0)
 b pdone
pnl: move a0,s0
 jal 0x8001ae14 ;;sh zero,0x3a(s0)
pdone:
 lw ra,0x34(sp)
 lw s0,0x10(sp)
 lw s1,0x14(sp)
 lw s2,0x18(sp)
 lw s3,0x1c(sp)
 lw s4,0x20(sp)
 jr ra ;;addiu sp,sp,0x38
# ---- 코드 -> v0=글꼴번호 v1=폭
resolve:
 srl t0,a0,12
 sltiu t1,t0,6
 beqz t1,rdyn
 andi t1,a0,0x800
 bnez t1,rhalf
 la t1,wtab
 addu t1,t1,a0
 lbu t1,0(t1)
 li t2,CURF
 sb t1,3(t2)
 andi v1,t1,15
 sll v1,v1,2
 jr ra ;;move v0,a0
rhalf: andi v0,a0,0x7ff
 beqz v0,rhsp
 addiu v0,v0,0x580
 la t1,wtab
 addu t1,t1,v0
 lbu t1,0(t1)
 li t2,CURF
 sb t1,3(t2)
 jr ra ;;addiu v1,zero,8
rhsp: addiu v0,zero,0x42   # 반칸
 jr ra ;;addiu v1,zero,8
rdyn:                      # 0x6000+음절
 addiu sp,sp,-0x20
 sw ra,0x1c(sp)
 addiu a0,a0,-0x6000
 andi a0,a0,0xffff
 addiu t0,zero,28
 divu a0,t0
 mfhi t1
 addiu t2,zero,3
 beqz t1,rd1
 addiu t2,t2,16
 addiu t3,zero,8
 bne t1,t3,rd1
 addiu t2,t2,32
rd1: li t3,CURF
 sb t2,3(t3)
 la t4,dtab
 addiu t5,zero,0
 addiu t7,a0,1
rd2: lhu t6,0(t4)
 beq t6,t7,rd4
 addiu t4,t4,2
 addiu t5,t5,1
 sltiu t6,t5,NDYN
 bnez t6,rd2
 lhu t5,8(t3)              # 고리 다음 자리
 addiu t6,t5,1
 sltiu t4,t6,NDYN
 bnez t4,rd3
 addiu t6,zero,0
rd3: sh t6,8(t3)
 la t4,dtab
 sll t6,t5,1
 addu t4,t4,t6
 sh t7,0(t4)
 sw t5,0x18(sp)
 sll a0,a0,7
 li t0,GLY_ROM
 addu a0,a0,t0
 sll a1,t5,7
 li t0,DYNRAM
 addu a1,a1,t0
 jal 0x8000154c ;;addiu a2,zero,0x80
 lw t5,0x18(sp)
rd4: addiu v0,t5,DYN0
 lw ra,0x1c(sp)
 addiu v1,zero,12
 jr ra ;;addiu sp,sp,0x20
# ---- 특수 코드 (엔진 루프에서 j)
special:
 srl t0,a1,12
 addiu t1,t0,-6
 sltiu t1,t1,3
 beqz t1,sp_j
 jal put ;;move a0,s0
 j 0x8001aa1c
sp_j: addiu t1,zero,14
 bne t0,t1,sp_x
 andi t0,a1,15
 li t2,CURF
 lbu t3,2(t2)
 addiu t1,zero,7
 bne t0,t1,sj1
 lhu t4,0(t2)
 la t5,pron
sj0: lhu t6,0(t5)
 beqz t6,sj00
 beq t6,t4,sjr
 b sj0 ;;addiu t5,t5,4
sjr: lhu t6,2(t5)
 lw t7,4(t2)
 lhu t8,0(t7)
 andi t8,t8,0xf800
 or t8,t8,t6
 sh t8,0(t7)
sj00: addiu t0,zero,1
sj1: la t5,josa
 sll t0,t0,3
 addu t5,t5,t0
 andi t4,t3,16
 beqz t4,sj2
 addiu t1,zero,32
 bne t0,t1,sj3
 andi t4,t3,32
 beqz t4,sj3
sj2: addiu t5,t5,-4
sj3: lhu a1,4(t5)
 sw t5,0x3c(sp)
 beqz a1,sp_x
 jal put ;;move a0,s0
 lw t5,0x3c(sp)
 lhu a1,6(t5)
 beqz a1,sj4
 jal put ;;move a0,s0
sj4: j 0x8001aa1c
sp_x: j 0x8001a9a0 ;;lhu v0,0x36(s0)
# ---- 위치 지정 a0=레이어번호 a1=x a2=y
setpos:
 addiu t0,zero,0xcc
 multu a0,t0
 lui t1,0x8013
 lw t1,-0x2c40(t1)
 li t2,0x49660
 addu t1,t1,t2
 mflo t0
 addu t1,t1,t0
 lw t2,0x2c(t1)
 lw t3,0x30(t1)
 bne t2,a1,ps1
 beq t3,a2,ps2
ps1: sh zero,0x3a(t1)
ps2: sw a1,0x2c(t1)
 jr ra ;;sw a2,0x30(t1)
# ---- 화면 그리기: t6=칸 값
render:
 srl t7,t6,12
 andi t0,t6,0x8000
 bnez t0,rn1
 andi v0,t6,0xfff
 sw v0,0(s2)
 sh t7,0(s4)
 andi t0,v0,0x7ff
 beqz t0,rnx
 addiu sp,sp,-0x18
 sw ra,0x14(sp)
 jal 0x8001a590
 lw ra,0x14(sp)
 addiu sp,sp,0x18
 b rnx ;;lw v0,0(s2)
rn1: andi t7,t7,7
 sh t7,0(s4)
 andi v0,t6,0x7ff
 sw v0,0(s2)
 addiu sp,sp,-0x18
 sw ra,0x14(sp)
 lui v1,0x8014
 lw v1,0xd04(v1)
 lw t0,0(s1)
 sw t0,0x10(sp)
 andi t1,t6,0x800
 beqz t1,rn2
 sra v1,v1,1
 addu t0,t0,v1
 sw t0,0(s1)
rn2: jal 0x8001a590
 lw t0,0x10(sp)
 sw t0,0(s1)
 lw ra,0x14(sp)
 addiu sp,sp,0x18
 addiu v0,zero,0x800
rnx: lui v1,0x8014
 jr ra ;;lw v1,0xd04(v1)
# ---- 이름표 합성: a1=문자열 a2=48x16 4bpp(위아래 뒤집힘) -> v1=8px 단위 폭
label:
 addiu sp,sp,-0x38
 sw s0,0x10(sp)
 sw s1,0x14(sp)
 sw s2,0x18(sp)
 sw s3,0x1c(sp)
 sw ra,0x20(sp)
 move s0,a1
 move s1,a2
 addiu s2,zero,0          # px
 addiu s3,zero,0          # 마지막 글자 끝
lb1: lhu a0,0(s0)
 ori t0,zero,0xffff
 beq a0,t0,lb9
 jal resolve ;;addiu s0,s0,2
 beqz v0,lb8
 addiu t0,v0,-0x40
 sltiu t0,t0,9
 bnez t0,lb8
 slti t0,s2,48
 beqz t0,lb9
 sll t1,v0,7
 lui t0,0x8025
 addiu t0,t0,-0x4800
 addu t1,t1,t0
 srl t2,s2,1
 addu t3,s1,t2
 addiu t3,t3,0x168
 addiu t4,zero,16
lb2: addiu t5,zero,8
 move t6,t2
lb3: sltiu t7,t6,0x18
 beqz t7,lb4
 subu t7,t6,t2
 addu t8,t1,t7
 lbu t8,0(t8)
 addu t7,t3,t7
 lbu t9,0(t7)
 or t8,t8,t9
 sb t8,0(t7)
lb4: addiu t5,t5,-1
 bnez t5,lb3 ;;addiu t6,t6,1
 addiu t4,t4,-1
 addiu t1,t1,8
 bnez t4,lb2 ;;addiu t3,t3,-0x18
 addu s3,s2,v1
lb7: b lb1 ;;addu s2,s2,v1
lb8: b lb1
lb9: addiu v1,s3,7
 srl v1,v1,3
 slti t0,v1,7
 bnez t0,lba
 addiu v1,zero,6
lba: lw s0,0x10(sp)
 lw s1,0x14(sp)
 lw s2,0x18(sp)
 lw s3,0x1c(sp)
 lw ra,0x20(sp)
 addiu sp,sp,0x38
 j 0x800183c8 ;;nop

# ==== 이름 스프라이트 (0x800066ac 고리)
spr1:
 beqz a1,s1n
 addiu t6,zero,0x800
 beq a1,t6,s1n
 addiu t6,a1,-0x40
 sltiu t6,t6,9
 bnez t6,s1n
 srl t6,a1,12
 sltiu t6,t6,6
 bnez t6,s1y
 addiu sp,sp,-0x60
 sw a0,0x10(sp)
 sw a2,0x14(sp)
 sw a3,0x18(sp)
 sw t0,0x1c(sp)
 sw t1,0x20(sp)
 sw t2,0x24(sp)
 sw t3,0x28(sp)
 sw t4,0x2c(sp)
 sw t5,0x30(sp)
 sw t9,0x34(sp)
 sw ra,0x38(sp)
 sw v0,0x3c(sp)
 sw v1,0x40(sp)
 swc1 f12,0x44(sp)
 swc1 f14,0x48(sp)
 swc1 f16,0x4c(sp)
 swc1 f2,0x50(sp)
 jal resolve ;;move a0,a1
 move a1,v0
 lw a0,0x10(sp)
 lw a2,0x14(sp)
 lw a3,0x18(sp)
 lw t0,0x1c(sp)
 lw t1,0x20(sp)
 lw t2,0x24(sp)
 lw t3,0x28(sp)
 lw t4,0x2c(sp)
 lw t5,0x30(sp)
 lw t9,0x34(sp)
 lw ra,0x38(sp)
 lw v0,0x3c(sp)
 lw v1,0x40(sp)
 lwc1 f12,0x44(sp)
 lwc1 f14,0x48(sp)
 lwc1 f16,0x4c(sp)
 lwc1 f2,0x50(sp)
 addiu sp,sp,0x60
s1y: j 0x80006b74
s1n: j 0x80006f44
spr2:                      # v0=칸 크기 a1=원래 코드
 beqz a1,s2f
 srl t6,a1,12
 sltiu t6,t6,6
 beqz t6,s2k
 andi t6,a1,0x800
 bnez t6,s2h
 la t6,wtab
 addu t6,t6,a1
 lbu t6,0(t6)
 andi t6,t6,15
 b s2m ;;sll t6,t6,2
s2h: b s2m ;;addiu t6,zero,8
s2f: b s2m ;;addiu t6,zero,16
s2k: addiu t6,zero,12
s2m: multu t6,v0
 mflo t6
 sra t6,t6,4
 addu s6,s6,t6
 sll s6,s6,16
 j 0x80006f80 ;;sra s6,s6,16
# ==== 배치: a0=코드열 a1=글자수 a2=대상(u16*6)
layout:
 la t0,LAY
 sll t1,a1,3
 addu t0,t0,t1
 sll t1,a1,2
 addu t0,t0,t1            # 12바이트씩
 addiu t2,zero,6
lay1: lhu t3,0(t0)
 ori t4,zero,0xffff
 bne t3,t4,lay2
 lhu t3,0(a0)
 addiu a0,a0,2
lay2: sh t3,0(a2)
 addiu a2,a2,2
 addiu t2,t2,-1
 bnez t2,lay1 ;;addiu t0,t0,2
 jr ra
# ==== 저장/비밀번호용 이름 묶기: a0=바이트열(이름은 +5부터 12바이트)
packn:
 addiu t0,a0,5
 lbu t1,0(t0)
 addiu t2,zero,0xff
 beq t1,t2,pkx
 addiu t3,zero,6
 move t4,t0
pk1: lbu t1,0(t4)
 sltiu t1,t1,0x60
 beqz t1,pk2
 addiu t3,t3,-1
 bnez t3,pk1 ;;addiu t4,t4,2
pkx: j 0x800989d0
pk2: addiu t3,zero,6       # 읽기 수
 move t4,t0               # 읽기
 li t8,KBS                # 임시 u16*6
 addiu t9,zero,0          # 글자수
 addiu t7,zero,0          # 상위비트
pk3: lbu t1,0(t4)
 lbu t2,1(t4)
 sll t1,t1,8
 or t1,t1,t2
 beqz t1,pk5
 addiu t2,t1,-0x40
 sltiu t2,t2,9
 bnez t2,pk5
 sltiu t2,t9,4
 beqz t2,pk5
 li t2,0x6000
 sltu t2,t1,t2
 bnez t2,pk4
 b pk6 ;;addiu t1,t1,-0x6000
pk4: addiu t1,t1,11172
pk6: andi t2,t1,0xfff
 sh t2,2(t8)
 srl t2,t1,12
 andi t2,t2,3
 sll t7,t7,2
 or t7,t7,t2
 addiu t8,t8,2
 addiu t9,t9,1
pk5: addiu t3,t3,-1
 bnez t3,pk3 ;;addiu t4,t4,2
 move t1,t9
pk7: sltiu t2,t1,4
 beqz t2,pk8
 sh zero,2(t8)
 addiu t8,t8,2
 sll t7,t7,2
 b pk7 ;;addiu t1,t1,1
pk8: li t8,KBS
 sh t7,10(t8)
 ori t1,t9,0xe00
 sh t1,0(t8)
 addiu t3,zero,12
pk9: lbu t1,0(t8)
 sb t1,0(t0)
 addiu t8,t8,1
 addiu t3,t3,-1
 bnez t3,pk9 ;;addiu t0,t0,1
 b pkx
unpackn:
 addiu sp,sp,-0x28
 sw ra,0x24(sp)
 jal 0x80098aa8 ;;sw a1,0x18(sp)
 sw v0,0x20(sp)
 lw t0,0x18(sp)
 addiu t0,t0,5
 lbu t1,0(t0)
 addiu t2,zero,0x0e
 bne t1,t2,upx
 lbu a1,1(t0)
 sltiu t1,a1,5
 beqz t1,upx
 lbu t7,11(t0)            # 상위비트 8
 li t8,KBS
 move t4,t0
 addiu t3,zero,4
up1: lbu t1,2(t4)
 lbu t2,3(t4)
 sll t1,t1,8
 or t1,t1,t2
 sll t2,t7,6
 andi t2,t2,0x3000
 or t1,t1,t2
 sll t7,t7,2
 sltiu t2,t1,11172
 bnez t2,up2
 b up3 ;;addiu t1,t1,-11172
up2: addiu t1,t1,0x6000
up3: sh t1,0(t8)
 addiu t8,t8,2
 addiu t3,t3,-1
 bnez t3,up1 ;;addiu t4,t4,2
 sw t0,0x1c(sp)
 li a0,KBS
 jal layout ;;addiu a2,a0,8
 lw t0,0x1c(sp)
 li t8,KBS
 addiu t8,t8,8
 addiu t3,zero,12
up4: lbu t1,0(t8)
 sb t1,0(t0)
 addiu t8,t8,1
 addiu t3,t3,-1
 bnez t3,up4 ;;addiu t0,t0,1
upx: lw v0,0x20(sp)
 lw ra,0x24(sp)
 jr ra ;;addiu sp,sp,0x28
# ==== 자판
kbreset:                   # t8,t9 만 사용
 li t9,KBC
 sw zero,8(t9)
 sw zero,12(t9)
 ori t8,zero,0xffff
 sh t8,16(t9)
 li t9,0x801422d8
 sh t8,12(t9)
 addiu t8,zero,0x800
 sh t8,0(t9)
 sh t8,2(t9)
 sh t8,4(t9)
 sh t8,6(t9)
 sh t8,8(t9)
 sh t8,10(t9)
 jr ra ;;sb zero,0x294(t9)
kbfin:
 li t0,KBC
 li t1,0x801422e8
 lbu t2,8(t0)
kf1: blez t2,kf2
 lhu t3,0(t0)
 sh t3,0(t1)
 addiu t0,t0,2
 addiu t1,t1,2
 b kf1 ;;addiu t2,t2,-1
kf2: ori t3,zero,0xffff
 jr ra ;;sh t3,0(t1)
kbdraw:
 addiu sp,sp,-0x28
 sw ra,0x24(sp)
 sw s0,0x20(sp)
 sw s1,0x1c(sp)
 lui t0,0x8014
 lbu t0,0x2522(t0)
 sll t1,t0,2
 addu t1,t1,t0
 sll t1,t1,2
 la s1,KR
 addu s1,s1,t1
 addiu s0,zero,0
kd1: move a2,s0
 addiu a0,zero,1
 jal 0x8001ac90 ;;addiu a1,zero,0
 lw a1,0(s1)
 jal 0x8001aab8 ;;addiu a0,zero,1
 jal 0x8001a910 ;;addiu a0,zero,1
 addiu s0,s0,1
 slti t0,s0,5
 bnez t0,kd1 ;;addiu s1,s1,4
 lw s1,0x1c(sp)
 lw s0,0x20(sp)
 lw ra,0x24(sp)
 jr ra ;;addiu sp,sp,0x28
kbpress:
 addiu sp,sp,-0x20
 sw ra,0x1c(sp)
 lui t9,0x8014
 lbu t0,0x2522(t9)
 lb t1,0x2558(t9)
 lb t2,0x2560(t9)
 sll t3,t0,2
 addu t3,t3,t0
 addu t3,t3,t2             # 줄 = 탭*5+y
 sll t2,t3,1
 addu t3,t3,t2
 sll t3,t3,2               # *12
 addu t3,t3,t1
 sll t3,t3,1
 la t2,KT
 addu t2,t2,t3
 lhu a0,0(t2)
 beqz a0,kbx
 li t9,KBC
 lbu t0,8(t9)              # 글자수
 lbu t1,9(t9)              # 닫힘
 lbu t2,10(t9)             # 초성+1
 lbu t3,11(t9)             # 중성+1
 lbu t4,12(t9)             # 종성
 beqz t1,kp0
 addiu t2,zero,0
kp0: srl t5,a0,8
 andi a1,a0,0xff           # 번호+1
 addiu t6,zero,1
 beq t5,t6,kcons
 addiu t6,zero,2
 beq t5,t6,kvow
# 그대로 넣기
 slti t6,t0,4
 beqz t6,kfail
 andi a0,a0,0xfff
 sll t6,t0,1
 addu t6,t6,t9
 sh a0,0(t6)
 addiu t0,t0,1
 sb t0,8(t9)
 addiu t6,zero,1
 sb t6,9(t9)
 b kref
kcons:
 beqz t2,knewc
 beqz t3,kc1
 bnez t4,kc2
 la t6,C2J
 addu t6,t6,a1
 lbu t4,0(t6)
 beqz t4,knewc
 b kcom
kc1: b kcom ;;move t2,a1
kc2: la t6,JC
kc3: lbu t7,0(t6)
 beqz t7,knewc
 bne t7,t4,kc4
 lbu t7,1(t6)
 bne t7,a1,kc4
 lbu t4,2(t6)
 b kcom
kc4: b kc3 ;;addiu t6,t6,3
knewc: slti t6,t0,4
 beqz t6,kfail
 addiu t0,t0,1
 move t2,a1
 addiu t3,zero,0
 b kcom ;;addiu t4,zero,0
kvow: addiu a2,zero,12
 beqz t2,knewv
 beqz t3,kv1
 bnez t4,kv5
 la t6,VC
kv3: lbu t7,0(t6)
 beqz t7,knewv
 bne t7,t3,kv4
 lbu t7,1(t6)
 bne t7,a1,kv4
 lbu t3,2(t6)
 b kcom
kv4: b kv3 ;;addiu t6,t6,3
kv1: b kcom ;;move t3,a1
kv5: slti t6,t0,4
 beqz t6,kfail
 la t6,JS
 sll t7,t4,1
 addu t6,t6,t7
 lbu t4,0(t6)
 lbu a2,1(t6)
 jal kcode
knewv: slti t6,t0,4
 beqz t6,kfail
 addiu t0,t0,1
 move t2,a2
 move t3,a1
 addiu t4,zero,0
kcom: jal kcode
 sb t0,8(t9)
 sb zero,9(t9)
 sb t2,10(t9)
 sb t3,11(t9)
 sb t4,12(t9)
kref: jal krefresh
kbx: lw ra,0x1c(sp)
 jr ra ;;addiu sp,sp,0x20
kfail: jal 0x800a5774 ;;addiu a0,zero,0x104
 b kbx
kcode:                     # t0번째 글자 = t2,t3,t4
 sll t5,t0,1
 addu t5,t5,t9
 bnez t3,kco1
 la t6,JI
 sll t7,t2,1
 addu t6,t6,t7
 lhu t6,0(t6)
 jr ra ;;sh t6,-2(t5)
kco1: addiu t6,t2,-1
 addiu t7,zero,21
 multu t6,t7
 mflo t6
 addu t6,t6,t3
 addiu t6,t6,-1
 addiu t7,zero,28
 multu t6,t7
 mflo t6
 addu t6,t6,t4
 addiu t6,t6,0x6000
 jr ra ;;sh t6,-2(t5)
kbdel:
 addiu sp,sp,-0x20
 sw ra,0x1c(sp)
 li t9,KBC
 lbu t0,8(t9)
 beqz t0,kbx
 lbu t1,9(t9)
 lbu t2,10(t9)
 lbu t3,11(t9)
 lbu t4,12(t9)
 bnez t1,kdr
 beqz t2,kdr
 beqz t4,kdv
 la t6,JS
 sll t7,t4,1
 addu t6,t6,t7
 lbu t4,0(t6)
 b kcom
kdv: beqz t3,kdr
 la t6,VS
 addu t6,t6,t3
 lbu t3,0(t6)
 b kcom
kdr: addiu t0,t0,-1
 sb t0,8(t9)
 addiu t1,zero,1
 sb t1,9(t9)
 b kref
krefresh:
 addiu sp,sp,-0x20
 sw ra,0x1c(sp)
 li t9,KBC
 lbu a1,8(t9)
 move t0,a1
 move t1,t9
kr1: blez t0,kr2
 lhu t2,0(t1)
 sh t2,16(t1)
 addiu t1,t1,2
 b kr1 ;;addiu t0,t0,-1
kr2: ori t2,zero,0xffff
 sh t2,16(t1)
 lbu t1,9(t9)
 bnez t1,kr3 ;;move t0,a1
 beqz t0,kr3
 addiu t0,t0,-1
kr3: slti t1,t0,4
 bnez t1,kr4
 addiu t0,zero,3
kr4: sll t1,t0,1
 addu t0,t0,t1
 lui t1,0x8014
 sb t0,0x256c(t1)
 move a0,t9
 li a2,0x801422d8
 jal layout
 lw ra,0x1c(sp)
 jr ra ;;addiu sp,sp,0x20
.align 4
LAY: .half 0x800,0x800,0x800,0x800,0x800,0x800
 .half 0x44,0xffff,0,0,0,0
 .half 0x41,0xffff,0x44,0xffff,0,0
 .half 0xffff,0x41,0xffff,0x41,0xffff,0
 .half 0xffff,0xffff,0xffff,0xffff,0,0
'''
# 원본 자리의 연결부 (주소: 코드)
STUB=r'''
# 0x8001ad50 (원래 put 자리, 0xC4바이트)
 j put
ensure:
 addiu sp,sp,-0x28
 sw ra,0x24(sp)
 sw a0,0x10(sp)
 sw a1,0x14(sp)
 sw a2,0x18(sp)
 li t0,CAVE
 lw t1,0(t0)
 li t2,0x4B4F5234
 beq t1,t2,en1
 li a0,CAVE_ROM
 move a1,t0
 jal 0x8000154c ;;addiu a2,zero,CAVE_SZ
en1: lw a0,0x10(sp)
 lw a1,0x14(sp)
 lw a2,0x18(sp)
 lw ra,0x24(sp)
 jr ra ;;addiu sp,sp,0x28
layinit:
 addiu sp,sp,-0x18
 sw ra,0x14(sp)
 jal ensure
 jal 0x8001aba4
 lw ra,0x14(sp)
 jr ra ;;addiu sp,sp,0x18
'''
