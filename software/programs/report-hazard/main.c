// SPDX-License-Identifier: MIT
#include <mmio.h>
#include <stdint.h>
#include <stdio.h>
static volatile uint32_t cell = 9;
int main(void)
{
    bench_mark_start();
    __asm__ volatile(
        "mv t2,%0\nli t1,7\nli t0,32\n.globl report_loop\nreport_loop:\nlw "
        "a1,0(t2)\nnop\nnop\nadd s0,a1,t1\naddi t0,t0,-1\nbnez t0,report_loop\n"
        :
        : "r"(&cell)
        : "t0", "t1", "t2", "a1", "s0", "memory");
    bench_mark_stop();
    return 0;
}
