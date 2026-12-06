/* SPDX-License-Identifier: GPL-2.0 */
#ifndef KCPU_WEEK9_CONTRACT_H
#define KCPU_WEEK9_CONTRACT_H
#define P0_MS 1000000ULL
#define P0_QUANTUM (4 * P0_MS)
#define P0_WINDOW (20 * P0_MS)
#define P0_BUDGET (8 * P0_MS)
#define P0_AGING (20 * P0_MS)
#define P0_INTERACTIVE 0
#define P0_BACKGROUND 1
#define P0_EMPTY -1
#define P0_NONE (~0ULL)

enum p0_metric {
	P0_IN_I, P0_IN_B, P0_RUN_I, P0_RUN_B, P0_AGE_I, P0_AGE_B,
	P0_PREFER_I, P0_BUDGET_B, P0_ONLY_I, P0_ONLY_B, P0_CHARGED_NS,
	P0_METRICS
};

static inline unsigned long long p0_available(unsigned long long charged)
{
	return charged >= P0_BUDGET ? 0 : P0_BUDGET - charged;
}

/* Clip an observed running interval to the currently active window. */
static inline unsigned long long p0_overlap(unsigned long long start,
					     unsigned long long stop)
{
	unsigned long long left = stop - stop % P0_WINDOW;
	if (start >= stop)
		return 0;
	return stop - (start > left ? start : left);
}

/* Heads are FIFO per class. Equal timestamps use stable interactive tie. */
static inline int p0_pick(unsigned long long waiting_i,
			  unsigned long long waiting_b,
			  unsigned long long charged, int *reason)
{
	if (waiting_i == P0_NONE && waiting_b == P0_NONE)
		return P0_EMPTY;
	if (waiting_i == P0_NONE) {
		*reason = P0_ONLY_B;
		return P0_BACKGROUND;
	}
	if (waiting_b == P0_NONE) {
		*reason = P0_ONLY_I;
		return P0_INTERACTIVE;
	}
	if (waiting_i >= P0_AGING || waiting_b >= P0_AGING) {
		if (waiting_i >= waiting_b) {
			*reason = P0_AGE_I;
			return P0_INTERACTIVE;
		}
		*reason = P0_AGE_B;
		return P0_BACKGROUND;
	}
	if (p0_available(charged)) {
		*reason = P0_PREFER_I;
		return P0_INTERACTIVE;
	}
	*reason = P0_BUDGET_B;
	return P0_BACKGROUND;
}
#endif
