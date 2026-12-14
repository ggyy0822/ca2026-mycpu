// SPDX-License-Identifier: MIT
// RV32I instruction formats. Shifts discard sign-extension bits of immediates.
    .text
    .option norvc

    .globl quiz_mk_i
    .type quiz_mk_i, @function
quiz_mk_i:
    slli    a1, a1, 12
    slli    a2, a2, 7
    slli    a3, a3, 15
    slli    a4, a4, 20
    or      a0, a0, a1
    or      a0, a0, a2
    or      a0, a0, a3
    or      a0, a0, a4
    ret
    .size quiz_mk_i, .-quiz_mk_i

    .globl quiz_mk_s
    .type quiz_mk_s, @function
quiz_mk_s:
    slli    a0, a0, 12
    slli    a1, a1, 15
    slli    a2, a2, 20
    andi    t0, a3, 31
    slli    t0, t0, 7
    srli    t1, a3, 5
    slli    t1, t1, 25
    or      a0, a0, a1
    or      a0, a0, a2
    or      a0, a0, t0
    or      a0, a0, t1
    ori     a0, a0, 0x23
    ret
    .size quiz_mk_s, .-quiz_mk_s

    .globl quiz_mk_b
    .type quiz_mk_b, @function
quiz_mk_b:
    slli    a0, a0, 12
    slli    a1, a1, 15
    slli    a2, a2, 20
    or      a0, a0, a1
    or      a0, a0, a2
    srli    t0, a3, 12
    slli    t0, t0, 31
    or      a0, a0, t0
    srli    t0, a3, 5
    andi    t0, t0, 63
    slli    t0, t0, 25
    or      a0, a0, t0
    andi    t0, a3, 30
    slli    t0, t0, 7
    or      a0, a0, t0
    srli    t0, a3, 11
    andi    t0, t0, 1
    slli    t0, t0, 7
    or      a0, a0, t0
    ori     a0, a0, 0x63
    ret
    .size quiz_mk_b, .-quiz_mk_b

    .globl quiz_mk_j
    .type quiz_mk_j, @function
quiz_mk_j:
    slli    a0, a0, 7
    ori     a0, a0, 0x6f
    srli    t0, a1, 20
    slli    t0, t0, 31
    or      a0, a0, t0
    andi    t0, a1, 2046
    slli    t0, t0, 20
    or      a0, a0, t0
    srli    t0, a1, 11
    andi    t0, t0, 1
    slli    t0, t0, 20
    or      a0, a0, t0
    li      t0, 0xff000
    and     t0, a1, t0
    or      a0, a0, t0
    ret
    .size quiz_mk_j, .-quiz_mk_j

    .globl quiz_mk_u
    .type quiz_mk_u, @function
quiz_mk_u:
    slli    a1, a1, 7
    slli    a2, a2, 12
    or      a0, a0, a1
    or      a0, a0, a2
    ret
    .size quiz_mk_u, .-quiz_mk_u
