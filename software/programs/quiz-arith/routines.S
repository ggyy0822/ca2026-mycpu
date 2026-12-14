// SPDX-License-Identifier: MIT
// RV32I arithmetic, with ilp32 arguments/results and preserved callee registers.
    .text
    .option norvc

    .globl quiz_mulu
    .type quiz_mulu, @function
quiz_mulu:
    // Put the smaller unsigned operand in the shifting multiplier.
    bgeu    a0, a1, .Lmulu_start
    mv      t0, a0
    mv      a0, a1
    mv      a1, t0
.Lmulu_start:
    mv      t0, a0
    li      a0, 0
    beqz    a1, .Lmulu_done
.Lmulu_bit:
    andi    t1, a1, 1
    neg     t1, t1
    and     t1, t1, t0
    add     a0, a0, t1
    slli    t0, t0, 1
    srli    a1, a1, 1
    bnez    a1, .Lmulu_bit
.Lmulu_done:
    ret
    .size quiz_mulu, .-quiz_mulu

    .globl quiz_qmul15
    .type quiz_qmul15, @function
quiz_qmul15:
    addi    sp, sp, -16
    sw      ra, 12(sp)
    xor     t0, a0, a1
    srai    t0, t0, 31
    sw      t0, 8(sp)
    srai    t1, a0, 31
    xor     a0, a0, t1
    sub     a0, a0, t1
    srai    t1, a1, 31
    xor     a1, a1, t1
    sub     a1, a1, t1
    call    quiz_mulu
    li      t0, 0x4000
    add     a0, a0, t0
    srli    a0, a0, 15
    lw      t0, 8(sp)
    xor     a0, a0, t0
    sub     a0, a0, t0
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret
    .size quiz_qmul15, .-quiz_qmul15

    .globl quiz_udivmod
    .type quiz_udivmod, @function
quiz_udivmod:
    // Align the divisor without overflowing: shift only while d <= n >> 1.
    mv      t0, a0
    mv      t1, a1
    li      a0, 0
    bltu    t0, t1, .Ludiv_done
    li      t2, 1
    srli    t3, t0, 1
.Ludiv_align:
    bltu    t3, t1, .Ludiv_bit
    slli    t1, t1, 1
    slli    t2, t2, 1
    j       .Ludiv_align
.Ludiv_bit:
    bltu    t0, t1, .Ludiv_restore
    sub     t0, t0, t1
    or      a0, a0, t2
.Ludiv_restore:
    srli    t1, t1, 1
    srli    t2, t2, 1
    bnez    t2, .Ludiv_bit
.Ludiv_done:
    mv      a1, t0
    ret
    .size quiz_udivmod, .-quiz_udivmod

    .globl quiz_isqrt
    .type quiz_isqrt, @function
quiz_isqrt:
    mv      t0, a0
    li      a0, 0
    li      t1, 0x40000000
.Lsqrt_align:
    bgeu    t0, t1, .Lsqrt_bit
    srli    t1, t1, 2
    j       .Lsqrt_align
.Lsqrt_bit:
    beqz    t1, .Lsqrt_done
    add     t2, a0, t1
    srli    a0, a0, 1
    bltu    t0, t2, .Lsqrt_next
    sub     t0, t0, t2
    add     a0, a0, t1
.Lsqrt_next:
    srli    t1, t1, 2
    j       .Lsqrt_bit
.Lsqrt_done:
    mv      a1, t0
    ret
    .size quiz_isqrt, .-quiz_isqrt

    .globl quiz_smin
    .type quiz_smin, @function
quiz_smin:
    // Select by a signed comparison, without an overflowing subtraction.
    slt     t0, a0, a1
    neg     t0, t0
    xor     a0, a0, a1
    and     a0, a0, t0
    xor     a0, a0, a1
    ret
    .size quiz_smin, .-quiz_smin

    .globl quiz_clz5
    .type quiz_clz5, @function
quiz_clz5:
    mv      t0, a0
    li      a0, 0
    beqz    t0, .Lclz_zero
    srli    t1, t0, 16
    bnez    t1, .Lclz_8
    addi    a0, a0, 16
    slli    t0, t0, 16
.Lclz_8:
    srli    t1, t0, 24
    bnez    t1, .Lclz_4
    addi    a0, a0, 8
    slli    t0, t0, 8
.Lclz_4:
    srli    t1, t0, 28
    bnez    t1, .Lclz_2
    addi    a0, a0, 4
    slli    t0, t0, 4
.Lclz_2:
    srli    t1, t0, 30
    bnez    t1, .Lclz_1
    addi    a0, a0, 2
    slli    t0, t0, 2
.Lclz_1:
    srli    t0, t0, 31
    xori    t0, t0, 1
    add     a0, a0, t0
    ret
.Lclz_zero:
    li      a0, 32
    ret
    .size quiz_clz5, .-quiz_clz5
