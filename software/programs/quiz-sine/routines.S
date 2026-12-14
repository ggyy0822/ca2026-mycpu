// SPDX-License-Identifier: MIT
// RV32I fixed-point sine primitives; Q=1024 and Q15 products are floored.
    .text
    .option norvc

    .globl quiz_f32_to_bf16
    .type quiz_f32_to_bf16, @function
quiz_f32_to_bf16:
    srli    t0, a0, 16
    andi    t0, t0, 1
    li      t1, 0x7fff
    add     t0, t0, t1
    add     a0, a0, t0
    srli    a0, a0, 16
    ret
    .size quiz_f32_to_bf16, .-quiz_f32_to_bf16

    .globl quiz_fold
    .type quiz_fold, @function
quiz_fold:
    srli    a1, a0, 11
    andi    a1, a1, 1
    andi    a0, a0, 2047
    li      t0, 1024
    bgeu    t0, a0, .Lfold_done
    li      t0, 2048
    sub     a0, t0, a0
.Lfold_done:
    ret
    .size quiz_fold, .-quiz_fold

    .globl quiz_mulq15
    .type quiz_mulq15, @function
quiz_mulq15:
    bgeu    a0, a1, .Lmulq_start
    mv      t0, a0
    mv      a0, a1
    mv      a1, t0
.Lmulq_start:
    mv      t0, a0
    li      a0, 0
    beqz    a1, .Lmulq_done
.Lmulq_bit:
    andi    t1, a1, 1
    neg     t1, t1
    and     t1, t1, t0
    add     a0, a0, t1
    slli    t0, t0, 1
    srli    a1, a1, 1
    bnez    a1, .Lmulq_bit
.Lmulq_done:
    srli    a0, a0, 15
    ret
    .size quiz_mulq15, .-quiz_mulq15

    .globl quiz_sinq
    .type quiz_sinq, @function
quiz_sinq:
    // A-B+C=32768 and A-3B+5C=0 give B=20922 and C=2269.
    addi    sp, sp, -16
    sw      ra, 12(sp)
    sw      s0, 8(sp)
    sw      s1, 4(sp)
    slli    s0, a0, 5
    mv      a0, s0
    mv      a1, s0
    call    quiz_mulq15
    mv      s1, a0
    li      a0, 2269
    mv      a1, s1
    call    quiz_mulq15
    li      t0, 20922
    sub     a1, t0, a0
    mv      a0, s1
    call    quiz_mulq15
    li      t0, 51421
    sub     a1, t0, a0
    mv      a0, s0
    call    quiz_mulq15
    lw      s1, 4(sp)
    lw      s0, 8(sp)
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret
    .size quiz_sinq, .-quiz_sinq
