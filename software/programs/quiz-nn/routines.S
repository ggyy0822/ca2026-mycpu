// SPDX-License-Identifier: MIT
// RV32I state addressing, fixed-point network and recursive DFS.
    .text
    .option norvc

    .globl quiz_rank
    .type quiz_rank, @function
quiz_rank:
    // 1197 = 9 * (128 + 4 + 1).
    slli    t0, a0, 3
    add     t0, t0, a0
    slli    t1, t0, 2
    add     t1, t1, t0
    slli    t0, t0, 7
    add     a0, t0, t1
    add     a0, a0, a1
    ret
    .size quiz_rank, .-quiz_rank

    .globl quiz_slot
    .type quiz_slot, @function
quiz_slot:
    slli    t0, a0, 7
    slli    a0, a0, 1
    add     a0, a0, t0
    .option push
    .option norelax
    lui     t0, %hi(quiz_states)
    addi    t0, t0, %lo(quiz_states)
    .option pop
    add     a0, a0, t0
    ret
    .size quiz_slot, .-quiz_slot

    .globl quiz_state_copy
    .type quiz_state_copy, @function
quiz_state_copy:
    .option push
    .option norelax
    lui     t0, %hi(quiz_states)
    addi    t0, t0, %lo(quiz_states)
    .option pop
    slli    t1, a0, 7
    slli    a0, a0, 1
    add     a0, a0, t1
    add     a0, a0, t0
    slli    t1, a1, 7
    slli    a1, a1, 1
    add     a1, a1, t1
    add     a1, a1, t0
    li      t1, 32
.Lcopy_word:
    lw      t2, 0(a1)
    sw      t2, 0(a0)
    addi    a0, a0, 4
    addi    a1, a1, 4
    addi    t1, t1, -1
    bnez    t1, .Lcopy_word
    lhu     t2, 0(a1)
    sh      t2, 0(a0)
    ret
    .size quiz_state_copy, .-quiz_state_copy

    .globl quiz_mul16
    .type quiz_mul16, @function
quiz_mul16:
    srai    t3, a1, 31
    xor     a1, a1, t3
    sub     a1, a1, t3
    mv      t0, a0
    li      a0, 0
    beqz    a1, .Lmul16_done
.Lmul16_bit:
    andi    t1, a1, 1
    neg     t1, t1
    and     t1, t1, t0
    add     a0, a0, t1
    slli    t0, t0, 1
    srli    a1, a1, 1
    bnez    a1, .Lmul16_bit
.Lmul16_done:
    xor     a0, a0, t3
    sub     a0, a0, t3
    ret
    .size quiz_mul16, .-quiz_mul16

    .globl quiz_net
    .type quiz_net, @function
quiz_net:
    addi    sp, sp, -32
    sw      ra, 28(sp)
    sw      s0, 24(sp)
    sw      s1, 20(sp)
    sw      s2, 16(sp)
    sw      s3, 12(sp)
    sw      s4, 8(sp)
    sw      s5, 4(sp)
    mv      s0, a0
    mv      s1, a1
    lh      s2, 48(s1)
    slli    s2, s2, 12
    addi    s4, s1, 50
    li      s3, 8
.Lnet_neuron:
    lh      a0, 0(s1)
    mv      a1, s0
    call    quiz_mul16
    srai    a0, a0, 12
    lh      t0, 16(s1)
    add     a0, a0, t0
    li      t0, 16384
    add     a0, a0, t0
    bgez    a0, .Lnet_upper
    li      a0, 0
.Lnet_upper:
    li      t0, 32767
    bge     t0, a0, .Lnet_lookup
    mv      a0, t0
.Lnet_lookup:
    srli    t0, a0, 10
    slli    t0, t0, 1
    add     t0, t0, s4
    lh      s5, 0(t0)
    andi    a1, a0, 1023
    lh      a0, 2(t0)
    sub     a0, a0, s5
    call    quiz_mul16
    srai    a0, a0, 10
    add     a1, a0, s5
    lh      a0, 32(s1)
    call    quiz_mul16
    add     s2, s2, a0
    addi    s1, s1, 2
    addi    s3, s3, -1
    bnez    s3, .Lnet_neuron
    srai    a0, s2, 12
    lw      s5, 4(sp)
    lw      s4, 8(sp)
    lw      s3, 12(sp)
    lw      s2, 16(sp)
    lw      s1, 20(sp)
    lw      s0, 24(sp)
    lw      ra, 28(sp)
    addi    sp, sp, 32
    ret
    .size quiz_net, .-quiz_net

    .globl quiz_dfs
    .type quiz_dfs, @function
quiz_dfs:
    beqz    a0, .Ldfs_base
    addi    sp, sp, -16
    sw      ra, 12(sp)
    xor     t0, a0, a1
    sw      t0, 8(sp)
    addi    a0, a0, -1
    call    quiz_dfs
    lw      t0, 8(sp)
    add     a0, a0, t0
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret
.Ldfs_base:
    mv      a0, a1
    ret
    .size quiz_dfs, .-quiz_dfs
