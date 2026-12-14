// SPDX-License-Identifier: MIT
#include <mmio.h>
#include <stdint.h>
#include <stdio.h>
int main(void)
{
    for (uint32_t d = 0; d < 2; d++) {
        uint32_t q;
        bench_mark_start();
#ifdef __riscv_div
        __asm__ volatile(
            ".option push\n.option arch,+m\nli t0,1000003\ndivu "
            "%0,t0,%1\n.option pop"
            : "=&r"(q)
            : "r"(d)
            : "t0", "memory");
#else
        q = d ? 1000003u / d : UINT32_MAX;
#endif
        bench_mark_stop();
        printf("perf: divisor=%u quotient=%u\n", (unsigned) d, (unsigned) q);
    }
    return 0;
}
