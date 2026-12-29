mov [0xEFE0], r4
push PSW
push r4
push r5
movb rl4, [0xEFA7]
addb rl4, #1
andb rl4, #3
movb [0xEFA7], rl4
cmpb rl4, #2
jmpa cc_EQ, frame2
cmpb rl4, #0
jmpa cc_NE, done
mov r4, [0xEF00]
and r4, #0x8001
jmpa cc_NE, done
mov r4, [0xEF80]
and r4, #0x30C0
cmp r4, #0x1080
jmpa cc_NE, done
mov r4, #0xFAFF
mov [0xEF80], r4
mov r4, [0xFC9C]
and r4, #0x03FF
shr r4, #2
movb [0xEF87], rl4
movbz r4, [0xFAB7]
mov r5, r4
shl r4, #8
sub r4, r5
sub r4, r5
sub r4, r5
sub r4, r5
sub r4, r5
add r4, #0x0080
shr r4, #8
movb [0xEF88], rl4
mov r4, [0xFC9E]
and r4, #0x03FF
shr r4, #2
movb [0xEF89], rl4
movb rl4, [0xC422]
movb [0xEF8A], rl4
movb rl4, [0xC425]
movb [0xEF8B], rl4
mov r5, #0x0080
movb rl4, [0xC464]
cmpb rl4, #0
jmpr cc_EQ, kr0
cmpb rl4, #0x80
jmpr cc_UGT, kr0
cmpb rl4, rl5
jmpr cc_UGE, kr0
movb rl5, rl4
kr0:
movb rl4, [0xC465]
cmpb rl4, #0
jmpr cc_EQ, kr1
cmpb rl4, #0x80
jmpr cc_UGT, kr1
cmpb rl4, rl5
jmpr cc_UGE, kr1
movb rl5, rl4
kr1:
movb rl4, [0xC466]
cmpb rl4, #0
jmpr cc_EQ, kr2
cmpb rl4, #0x80
jmpr cc_UGT, kr2
cmpb rl4, rl5
jmpr cc_UGE, kr2
movb rl5, rl4
kr2:
movb rl4, [0xC467]
cmpb rl4, #0
jmpr cc_EQ, kr3
cmpb rl4, #0x80
jmpr cc_UGT, kr3
cmpb rl4, rl5
jmpr cc_UGE, kr3
movb rl5, rl4
kr3:
movb rl4, [0xC468]
cmpb rl4, #0
jmpr cc_EQ, kr4
cmpb rl4, #0x80
jmpr cc_UGT, kr4
cmpb rl4, rl5
jmpr cc_UGE, kr4
movb rl5, rl4
kr4:
movb rl4, [0xC469]
cmpb rl4, #0
jmpr cc_EQ, kr5
cmpb rl4, #0x80
jmpr cc_UGT, kr5
cmpb rl4, rl5
jmpr cc_UGE, kr5
movb rl5, rl4
kr5:
mov r4, #0x0080
sub r4, r5
movb [0xEF8C], rl4
mov r5, #0x0704
movbz r4, [0xE53D]
sub r5, r4
movbz r4, [0xE53E]
sub r5, r4
movbz r4, [0xE53F]
sub r5, r4
movbz r4, [0xE540]
sub r5, r4
movbz r4, [0xE541]
sub r5, r4
movbz r4, [0xE542]
sub r5, r4
shr r5, #3
movb [0xEF8D], rl5
mov r4, [0xE39E]
mov r5, #0x00FF
cmp r4, #0x18DB
jmpa cc_UGE, ti_store
add r4, #0x000C
mov r5, #0
cmp r4, #0x0C80
jmpr cc_ULT, ti7
sub r4, #0x0C80
add r5, #0x0080
ti7:
cmp r4, #0x0640
jmpr cc_ULT, ti6
sub r4, #0x0640
add r5, #0x0040
ti6:
cmp r4, #0x0320
jmpr cc_ULT, ti5
sub r4, #0x0320
add r5, #0x0020
ti5:
cmp r4, #0x0190
jmpr cc_ULT, ti4
sub r4, #0x0190
add r5, #0x0010
ti4:
cmp r4, #0x00C8
jmpr cc_ULT, ti3
sub r4, #0x00C8
add r5, #0x0008
ti3:
cmp r4, #0x0064
jmpr cc_ULT, ti2
sub r4, #0x0064
add r5, #0x0004
ti2:
cmp r4, #0x0032
jmpr cc_ULT, ti1
sub r4, #0x0032
add r5, #0x0002
ti1:
cmp r4, #0x0019
jmpr cc_ULT, ti0
sub r4, #0x0019
add r5, #0x0001
ti0:
ti_store:
movb [0xEF8E], rl5
mov r4, #0xE7FF
mov [0xEF80], r4
jmpa cc_UC, done
frame2:
mov r4, [0xEF00]
and r4, #0x8001
jmpa cc_NE, done
mov r4, [0xEF90]
and r4, #0x30C0
cmp r4, #0x1080
jmpa cc_NE, done
mov r4, #0xFAFF
mov [0xEF90], r4
movb rl4, [0xE341]
movb [0xEF97], rl4
movb rl4, [0xE42B]
movb [0xEF98], rl4
movb rl4, [0xD090]
movb [0xEF99], rl4
movb rl4, [0xD1FE]
movb [0xEF9A], rl4
mov r4, [0xFA26]
movb [0xEF9B], rl4
movb [0xEF9C], rh4
mov r4, [0xFA28]
movb [0xEF9D], rl4
movb [0xEF9E], rh4
mov r4, #0xE7FF
mov [0xEF90], r4
jmpa cc_UC, done
done:
pop r5
pop r4
pop PSW
rets
