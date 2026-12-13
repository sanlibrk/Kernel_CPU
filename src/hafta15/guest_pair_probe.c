/* SPDX-License-Identifier: GPL-2.0 */
#define _GNU_SOURCE
#include <errno.h>
#include <inttypes.h>
#include <sched.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define KCPU_SCHED_EXT 7
#define JOBS 30
#define WORKERS 2
#define WINDOW_NS INT64_C(600000000)
#define PERIOD_NS INT64_C(20000000)
#define PHASE_NS INT64_C(10000000)

struct worker {
    _Atomic int ready;
    uint64_t units;
    uint32_t checksum;
    int ext_before, ext_after, policy_before, policy_after, nice;
};
struct shared {
    _Atomic int start;
    int64_t t0;
    struct worker workers[WORKERS];
};
struct job {
    int64_t due, begun, done;
    uint32_t checksum;
};
static void die(const char *message) {
    fprintf(stderr, "W15_ERROR %s errno=%d\n", message, errno);
    exit(1);
}
static bool contains(const char *path, const char *needle) {
    FILE *f = fopen(path, "r");
    char line[1024];
    bool found = false;
    if (!f) return false;
    while (fgets(line, sizeof line, f)) {
        if (strstr(line, needle)) {found = true; break;}
    }
    fclose(f);
    return found;
}
static int membership(void) {
    FILE *f = fopen("/proc/self/sched", "r");
    char line[512];
    int value = -1;
    if (!f) return -1;
    while (fgets(line, sizeof line, f)) {
        if (!strncmp(line,"ext.enabled",11) && strchr(line, ':')) {
            if (sscanf(strchr(line, ':')+1, "%d", &value) != 1) value=-1;
            break;
        }
    }
    fclose(f);
    return value;
}
static int64_t now(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) die("clock");
    return (int64_t)t.tv_sec * INT64_C(1000000000) + t.tv_nsec;
}
static void sleep_until(int64_t t) {
    const struct timespec ts = {.tv_sec=t/INT64_C(1000000000), .tv_nsec=t%INT64_C(1000000000)};
    int rc;
    do rc=clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&ts,NULL); while (rc==EINTR);
    if (rc) die("clock_nanosleep");
}
static uint32_t burn(uint32_t x, unsigned n) {
    for (unsigned i=0;i<n;i++) x=x*UINT32_C(1664525)+UINT32_C(1013904223);
    return x;
}
static void become(int policy, int nice) {
    struct sched_param sp={0};
    if (setpriority(PRIO_PROCESS,0,nice)) die("nice");
    if (sched_setscheduler(0,policy,&sp)) die("setscheduler");
    if (sched_getscheduler(0)!=policy) die("scheduler mismatch");
}
static void worker_main(struct shared *s, int id, int policy, int ext) {
    struct worker *w=&s->workers[id];
    become(policy,5);
    w->policy_before=sched_getscheduler(0);
    w->ext_before=membership();
    errno=0;
    w->nice=getpriority(PRIO_PROCESS,0);
    if (errno || w->nice!=5 || w->ext_before!=ext) die("worker opt-in");
    atomic_store(&w->ready,1);
    const int64_t wait_end=now()+INT64_C(1500000000);
    while (!atomic_load(&s->start)) {
        if (now()>wait_end) die("worker barrier");
        sleep_until(now()+INT64_C(1000000));
    }
    sleep_until(s->t0);
    const int64_t end=s->t0+WINDOW_NS;
    uint32_t sum=(uint32_t)(id+1);
    uint64_t units=0;
    while (now()<end) {
        const uint32_t next=burn(sum,16000);
        __asm__ __volatile__("" : : "r"(next) : "memory");
        if (now()>=end) break;
        sum=next;
        ++units;
    }
    w->units=units;
    w->checksum=sum;
    w->policy_after=sched_getscheduler(0);
    w->ext_after=membership();
    _exit(w->ext_after==ext && w->policy_after==policy ? 0 : 2);
}
int main(int argc, char **argv) {
    if (argc!=2 || (strcmp(argv[1],"A") && strcmp(argv[1],"B"))) return 64;
    if (getuid()!=0 ||
        !contains("/proc/cmdline","kernel_week9_lab=isolated-single-vcpu") ||
        !contains("/sys/class/dmi/id/product_name","Q35") ||
        !contains("/sys/devices/system/cpu/possible","0\n")) return 78;
    const int ext=argv[1][0]=='B';
    const int policy=ext?KCPU_SCHED_EXT:SCHED_OTHER;
    const char *state=ext?"enabled\n":"disabled\n";
    if(!contains("/sys/kernel/sched_ext/state",state) ||
       (ext && !contains("/sys/kernel/sched_ext/root/ops","kernel_cpu_p0\n"))) die("prestate");
    struct shared *s=mmap(NULL,sizeof *s,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);
    if(s==MAP_FAILED) die("mmap");
    memset(s,0,sizeof *s);
    atomic_init(&s->start,0);
    pid_t workers[WORKERS];
    for(int i=0;i<WORKERS;i++) {
        atomic_init(&s->workers[i].ready,0);
        workers[i]=fork();
        if(workers[i]<0) die("fork");
        if(!workers[i]) worker_main(s,i,policy,ext);
    }
    const int64_t deadline=now()+INT64_C(1000000000);
    while(!atomic_load(&s->workers[0].ready)||!atomic_load(&s->workers[1].ready)) {
        if(now()>deadline) die("parent barrier");
        sleep_until(now()+INT64_C(1000000));
    }
    become(policy,0);
    const int parent_before=membership();
    if(parent_before!=ext) die("foreground opt-in");
    struct job rows[JOBS]={{0}};
    s->t0=now()+INT64_C(60000000);
    const int64_t t0=s->t0,end=t0+WINDOW_NS;
    atomic_store(&s->start,1);
    for(int i=0;i<JOBS;i++) {
        const int64_t due=t0+PHASE_NS+i*PERIOD_NS;
        rows[i].due=due;
        sleep_until(due);
        const int64_t begun=now();
        if(begun>=end || begun>=due+PERIOD_NS) continue;
        rows[i].begun=begun;
        rows[i].checksum=burn((uint32_t)i+1,12000);
        __asm__ __volatile__("" : : "r"(rows[i].checksum) : "memory");
        rows[i].done=now();
    }
    sleep_until(end);
    const int parent_after=membership(), policy_after=sched_getscheduler(0);
    if (parent_after!=ext || policy_after!=policy ||
        !contains("/sys/kernel/sched_ext/state",state)) die("poststate");
    for(int i=0;i<WORKERS;i++) {
        int status;
        if(waitpid(workers[i],&status,0)!=workers[i] || !WIFEXITED(status) || WEXITSTATUS(status)) die("worker exit");
    }
    printf("W15_RUN arm=%s t0=%" PRId64 " end=%" PRId64
           " policy=%d ext_before=%d ext_after=%d\n",argv[1],t0,end,policy,parent_before,parent_after);
    for(int i=0;i<JOBS;i++) {
        const struct job *r=&rows[i];
        const char *name=!r->begun?"missed":r->done>=end?"unfinished":"complete";
        printf("W15_JOB id=%d status=%s due=%" PRId64 " begun=%" PRId64
               " done=%" PRId64 " checksum=%" PRIu32 "\n",
               i,name,r->due,r->begun,r->done,r->checksum);
    }
    for(int i=0;i<WORKERS;i++) {
        const struct worker *w=&s->workers[i];
        printf("W15_WORK id=%d units=%" PRIu64 " checksum=%" PRIu32
               " nice=%d policy_before=%d policy_after=%d ext_before=%d ext_after=%d\n",
               i,w->units,w->checksum,w->nice,w->policy_before,w->policy_after,w->ext_before,w->ext_after);
    }
    puts("W15_RUN_OK");
    return 0;
}
