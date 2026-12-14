// SPDX-License-Identifier: MIT
#include <mmio.h>
#include <stdint.h>
#include <stdio.h>
static volatile uint32_t cell = 9;
int main(void)
{
    for (int device = 0; device < 2; device++) {
        volatile uint32_t *dst =
            device ? (volatile uint32_t *) (VGA_BASE + VGA_PALETTE) : &cell;
        printf("perf: region %s\n", device ? "palette" : "ram");
        bench_mark_start();
        __asm__ volatile(
            "li t0,32\nli t1,7\n1: sw t1,0(%0)\naddi t0,t0,-1\nbnez t0,1b"
            :
            : "r"(dst)
            : "t0", "t1", "memory");
        bench_mark_stop();
    }
    return 0;
}
