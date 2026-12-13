/* SPDX-License-Identifier: GPL-2.0 */
/* User-space test adapter, not sched_ext or a BPF program. */
#include <stdint.h>
#include <p0_contract.h>

_Static_assert(UINT64_MAX == P0_NONE, "64-bit contract required");

uint64_t week12_available(uint64_t charged) { return p0_available(charged); }
uint64_t week12_overlap(uint64_t start, uint64_t stop) { return p0_overlap(start, stop); }

int week12_pick(uint64_t interactive, uint64_t background, uint64_t charged,
		int *reason)
{
	return p0_pick(interactive, background, charged, reason);
}
