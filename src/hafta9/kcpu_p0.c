/* SPDX-License-Identifier: GPL-2.0 */
#include <bpf/bpf.h>
#include <scx/common.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "p0_contract.h"
#include "kcpu_p0.bpf.skel.h"

static volatile sig_atomic_t stop;
static void terminate(int signum)
{
	(void)signum;
	stop = 1;
}

static bool contains(const char *path, const char *needle)
{
	char line[1024];
	FILE *f = fopen(path, "r");
	bool match = f && fgets(line, sizeof(line), f) && strstr(line, needle);
	if (f)
		fclose(f);
	return match;
}

static int guest_only(void)
{
	return contains("/sys/devices/system/cpu/possible", "0\n") &&
	       contains("/proc/cmdline", "kernel_week9_lab=isolated-single-vcpu") &&
	       contains("/sys/class/dmi/id/product_name", "Q35");
}

int main(void)
{
	struct kcpu_p0 *skel;
	struct bpf_link *link;
	const char *names[P0_METRICS] = {
		"enq_i", "enq_b", "run_i", "run_b", "age_i", "age_b", "pref_i",
		"budget_b", "only_i", "only_b", "charged_ns"
	};
	__u64 stats[P0_METRICS], ecode;

	if (!guest_only()) {
		fprintf(stderr, "W9_REFUSED: dedicated one-vCPU QEMU guest required\n");
		return 78;
	}
	if (signal(SIGTERM, terminate) == SIG_ERR || signal(SIGINT, terminate) == SIG_ERR)
		return 1;
	skel = SCX_OPS_OPEN(kcpu_ops, kcpu_p0);
	SCX_OPS_LOAD(skel, kcpu_ops, kcpu_p0, uei);
	link = SCX_OPS_ATTACH(skel, kcpu_ops, kcpu_p0);

	while (!stop && !UEI_EXITED(skel, uei))
		usleep(20000);
	for (__u32 k = 0; k < P0_METRICS; ++k) {
		if (bpf_map_lookup_elem(bpf_map__fd(skel->maps.stats), &k, &stats[k])) {
			bpf_link__destroy(link);
			kcpu_p0__destroy(skel);
			return 1;
		}
	}
	bpf_link__destroy(link);
	ecode = UEI_REPORT(skel, uei);
	kcpu_p0__destroy(skel);
	if (!stop || ecode)
		return 1;
	printf("W9_STATS");
	for (__u32 k = 0; k < P0_METRICS; ++k)
		printf(" %s=%llu", names[k], stats[k]);
	putchar('\n');
	return 0;
}
