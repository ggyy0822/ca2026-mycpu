// SPDX-License-Identifier: MIT
#include <mmio.h>
#include <stdint.h>
#include <stdio.h>
static volatile uint32_t cell = 9;
int main(void)
{
    bench_mark_start();
    __asm__ volatile(
        "li t0,32\nli s0,0\n.globl report_loop\nreport_loop:\n.option "
        "push\n.option arch,+zicsr\ncsrr a1,mcycle\n.option pop\nxor "
        "s0,s0,a1\naddi t0,t0,-1\nbnez t0,report_loop\n"
        :
        : "r"(&cell)
        : "t0", "a1", "s0", "memory");
    bench_mark_stop();
    return 0;
}
