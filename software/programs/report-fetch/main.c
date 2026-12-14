// SPDX-License-Identifier: MIT
#include <mmio.h>
int main(void)
{
    bench_mark_start();
    __asm__ volatile(
        ".globl report_fetch_begin\nreport_fetch_begin:\n"
        ".rept 128\nnop\n.endr\n"
        ".globl report_fetch_end\nreport_fetch_end:\n"
        :
        :
        : "memory");
    bench_mark_stop();
    return 0;
}
