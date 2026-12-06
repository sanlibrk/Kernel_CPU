/* SPDX-License-Identifier: GPL-2.0 */
#include <assert.h>
#include <stdio.h>
#include "p0_contract.h"

int main(void)
{
	int why = -99;

	assert(p0_pick(P0_NONE, P0_NONE, 0, &why) == P0_EMPTY);
	assert(p0_pick(2, P0_NONE, P0_BUDGET, &why) == P0_INTERACTIVE && why == P0_ONLY_I);
	assert(p0_pick(P0_NONE, 2, 0, &why) == P0_BACKGROUND && why == P0_ONLY_B);
	assert(p0_pick(1, 2, P0_BUDGET - 1, &why) == P0_INTERACTIVE && why == P0_PREFER_I);
	assert(p0_pick(3, 1, P0_BUDGET, &why) == P0_BACKGROUND && why == P0_BUDGET_B);
	assert(p0_pick(3, P0_AGING, 0, &why) == P0_BACKGROUND && why == P0_AGE_B);
	assert(p0_pick(P0_AGING + 1, P0_AGING, P0_BUDGET, &why) == P0_INTERACTIVE && why == P0_AGE_I);
	assert(p0_pick(P0_AGING, P0_AGING, P0_BUDGET, &why) == P0_INTERACTIVE && why == P0_AGE_I);
	assert(p0_available(P0_BUDGET + 1) == 0);
	assert(p0_overlap(P0_WINDOW - 10, P0_WINDOW + 8) == 8);
	assert(p0_overlap(P0_WINDOW - 10, P0_WINDOW) == 0);
	assert(p0_overlap(P0_WINDOW + 9, P0_WINDOW + 12) == 3);
	assert(p0_overlap(100, 99) == 0);
	puts("P0 pure-C contract: 13 assertions passed");
	return 0;
}
