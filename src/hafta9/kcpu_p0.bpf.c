/* SPDX-License-Identifier: GPL-2.0 */
#include <scx/common.bpf.h>
#include "p0_contract.h"

char _license[] SEC("license") = "GPL";
UEI_DEFINE(uei);

#define IDSQ 100
#define BDSQ 101

struct task_data {
	u64 queued_at;
	u64 running_at;
	bool interactive;
};
struct {
	__uint(type, BPF_MAP_TYPE_TASK_STORAGE);
	__uint(map_flags, BPF_F_NO_PREALLOC);
	__type(key, int);
	__type(value, struct task_data);
} task_data_map SEC(".maps");

struct {
	__uint(type, BPF_MAP_TYPE_ARRAY);
	__uint(max_entries, P0_METRICS);
	__type(key, u32);
	__type(value, u64);
} stats SEC(".maps");

/* The loader refuses anything but one configured CPU; no SMP contract. */
static u64 window_idx, charged_ns;

static void add_stat(u32 key, u64 amount)
{
	u64 *counter = bpf_map_lookup_elem(&stats, &key);
	if (counter)
		__sync_fetch_and_add(counter, amount);
}

static void reset_window(u64 now)
{
	u64 idx = now / P0_WINDOW;
	if (idx != window_idx) {
		window_idx = idx;
		charged_ns = 0;
	}
}

static u64 oldest_wait(u64 dsq, u64 now)
{
	struct task_struct *task = scx_bpf_dsq_peek(dsq);
	struct task_data *meta;
	if (!task)
		return P0_NONE;
	meta = bpf_task_storage_get(&task_data_map, task, 0, 0);
	if (!meta || meta->queued_at > now)
		return 0;
	return now - meta->queued_at;
}

s32 BPF_STRUCT_OPS(kcpu_init_task, struct task_struct *p, struct scx_init_task_args *args)
{
	return bpf_task_storage_get(&task_data_map, p, 0, BPF_LOCAL_STORAGE_GET_F_CREATE)
		? 0 : -ENOMEM;
}

void BPF_STRUCT_OPS(kcpu_enqueue, struct task_struct *p, u64 flags)
{
	struct task_data *meta = bpf_task_storage_get(&task_data_map, p, 0, 0);
	bool interactive = p->static_prio <= 120; /* nice <= 0 on target kernel */
	if (meta) {
		meta->queued_at = bpf_ktime_get_ns();
		meta->interactive = interactive;
	}
	add_stat(interactive ? P0_IN_I : P0_IN_B, 1);
	scx_bpf_dsq_insert(p, interactive ? IDSQ : BDSQ, P0_QUANTUM, flags);
}

void BPF_STRUCT_OPS(kcpu_dispatch, s32 cpu, struct task_struct *prev)
{
	u64 now = bpf_ktime_get_ns();
	int reason = 0, selected;
	u64 wait_i = oldest_wait(IDSQ, now);
	u64 wait_b = oldest_wait(BDSQ, now);

	reset_window(now);
	selected = p0_pick(wait_i, wait_b, charged_ns, &reason);
	if (selected != P0_EMPTY &&
	    scx_bpf_dsq_move_to_local(selected == P0_INTERACTIVE ? IDSQ : BDSQ))
		add_stat(reason, 1);
}

void BPF_STRUCT_OPS(kcpu_running, struct task_struct *p)
{
	struct task_data *meta = bpf_task_storage_get(&task_data_map, p, 0, 0);
	if (!meta)
		return;
	meta->interactive = p->static_prio <= 120;
	meta->running_at = bpf_ktime_get_ns();
	add_stat(meta->interactive ? P0_RUN_I : P0_RUN_B, 1);
}

void BPF_STRUCT_OPS(kcpu_stopping, struct task_struct *p, bool runnable)
{
	struct task_data *meta = bpf_task_storage_get(&task_data_map, p, 0, 0);
	u64 now = bpf_ktime_get_ns(), interval;
	if (!meta || !meta->running_at)
		return;
	interval = p0_overlap(meta->running_at, now);
	meta->running_at = 0;
	if (!meta->interactive)
		return;
	reset_window(now);
	charged_ns += interval;
	add_stat(P0_CHARGED_NS, interval);
}

s32 BPF_STRUCT_OPS_SLEEPABLE(kcpu_init)
{
	int ret = scx_bpf_create_dsq(IDSQ, -1);
	return ret ? ret : scx_bpf_create_dsq(BDSQ, -1);
}

void BPF_STRUCT_OPS(kcpu_exit, struct scx_exit_info *ei)
{
	UEI_RECORD(uei, ei);
}

SCX_OPS_DEFINE(kcpu_ops,
	       .enqueue = (void *)kcpu_enqueue,
	       .dispatch = (void *)kcpu_dispatch,
	       .init_task = (void *)kcpu_init_task,
	       .running = (void *)kcpu_running,
	       .stopping = (void *)kcpu_stopping,
	       .init = (void *)kcpu_init,
	       .exit = (void *)kcpu_exit,
	       .timeout_ms = 5000,
	       .flags = SCX_OPS_SWITCH_PARTIAL,
	       .name = "kernel_cpu_p0");
