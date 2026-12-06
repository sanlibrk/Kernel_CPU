/* SPDX-License-Identifier: GPL-2.0 */
#define _GNU_SOURCE
#include <errno.h>
#include <sched.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
#define SCX_EXPLICIT 7
#define WORK 16000000u

static int ext_enabled(void)
{
	char line[256];
	FILE *f = fopen("/proc/self/sched", "r");
	int value = -1;
	if (!f)
		return -1;
	while (fgets(line, sizeof(line), f)) {
		if (strstr(line, "ext.enabled") && strchr(line, ':')) {
			value = atoi(strchr(line, ':') + 1);
			break;
		}
	}
	fclose(f);
	return value;
}

static int run_unit(int i, int ext)
{
	volatile uint32_t sum = (uint32_t)i + 1u;
	struct sched_param param = {0};
	int policy = ext ? SCX_EXPLICIT : SCHED_OTHER;
	if (i && setpriority(PRIO_PROCESS, 0, 5))
		return 1;
	if (sched_setscheduler(0, policy, &param) || sched_getscheduler(0) != policy || ext_enabled() != ext)
		return 1;
	for (unsigned k = 0; k < WORK; k++)
		sum = sum * 1664525u + 1013904223u;
	printf("W9_PROGRESS mode=%s task=%d policy=%d ext=%d units=%u checksum=%u\n",
	       ext ? "custom" : "default", i, policy, ext, WORK, (unsigned)sum);
	return fflush(stdout) == EOF;
}

static int transition(void)
{
	struct sched_param param = {0};
	sigset_t mask;
	int signal_received;
	volatile uint32_t sum = 9u;

	if (sigemptyset(&mask) || sigaddset(&mask, SIGUSR1) ||
	    sigprocmask(SIG_BLOCK, &mask, 0) ||
	    sched_setscheduler(0, SCX_EXPLICIT, &param))
		return 1;

	for (int phase = 1; phase <= 2; phase++) {
		int expected = phase == 1;
		if (sched_getscheduler(0) != SCX_EXPLICIT || ext_enabled() != expected)
			return 1;
		for (unsigned k = 0; k < WORK; k++)
			sum = sum * 1664525u + 1013904223u;
		printf("W9_TRANSITION phase=%s pid=%ld policy=7 ext=%d units=%u checksum=%u\n",
		       expected ? "attached" : "restored", (long)getpid(), expected,
		       WORK, (unsigned)sum);
		if (fflush(stdout) == EOF)
			return 1;
		if (expected && (sigwait(&mask, &signal_received) || signal_received != SIGUSR1))
			return 1;
	}
	return 0;
}

int main(int argc, char **argv)
{
	pid_t children[3];
	int state, count, failed = 0, ext;
	if (argc != 2)
		return 2;
	if (!strcmp(argv[1], "transition"))
		return transition();
	if (strcmp(argv[1], "custom") && strcmp(argv[1], "default"))
		return 2;
	ext = !strcmp(argv[1], "custom");
	count = ext ? 3 : 1;
	for (int i = 0; i < count; i++) {
		children[i] = fork();
		if (!children[i])
			_exit(run_unit(i, ext));
		if (children[i] < 0)
			return 1;
	}
	for (int i = 0; i < count; i++) {
		if (waitpid(children[i], &state, 0) != children[i] || !WIFEXITED(state) || WEXITSTATUS(state))
			failed = 1;
	}
	return failed;
}
