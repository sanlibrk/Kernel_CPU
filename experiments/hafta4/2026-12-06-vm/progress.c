#define _GNU_SOURCE
#include <sched.h>
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    volatile uint32_t value = 1u;
    for (unsigned int i = 0; i < 100000u; ++i)
        value = value * 1664525u + 1013904223u;
    int policy = sched_getscheduler(0);
    if (policy != SCHED_OTHER)
        return 1;
    printf("SCHED_OTHER progress=100000 checksum=%u\n", (unsigned)value);
    return 0;
}
