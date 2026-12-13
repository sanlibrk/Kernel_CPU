/* SPDX-License-Identifier: GPL-2.0 */
#define _GNU_SOURCE
#include <errno.h>
#include <inttypes.h>
#include <sched.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <unistd.h>

struct arm { const char *name, *state; int policy, ext; };
static const struct arm phases[]={
    {"before_other","disabled\n",0,0}, {"before_ext","disabled\n",7,0},
    {"attached_other","enabled\n",0,0}, {"attached_ext","enabled\n",7,1},
    {"after_ext","disabled\n",7,0}
};
static bool has(const char *name,const char *needle) {
    FILE *f=fopen(name,"r"); char line[1024]; bool ok=false;
    if(!f) return false;
    while(fgets(line,sizeof line,f)) if(strstr(line,needle)){ok=true; break;}
    fclose(f); return ok;
}
static int member(void) {
    FILE *f=fopen("/proc/self/sched","r"); char line[512]; int x=-1;
    if(!f) return -1;
    while(fgets(line,sizeof line,f)) if(!strncmp(line,"ext.enabled",11)&&strchr(line,':')){
        if(sscanf(strchr(line,':')+1,"%d",&x)!=1) x=-1;
        break;
    }
    fclose(f); return x;
}
int main(int argc,char **argv) {
    if(argc!=3) return 64;
    if(getuid()!=0||!has("/proc/cmdline","kernel_week9_lab=isolated-single-vcpu")
       ||!has("/sys/class/dmi/id/product_name","Q35")||!has("/sys/devices/system/cpu/possible","0\n")) return 78;
    unsigned k=0;
    while(k<sizeof phases/sizeof *phases&&strcmp(phases[k].name,argv[1])) ++k;
    if(k==sizeof phases/sizeof *phases) return 64;
    const struct arm *a=&phases[k];
    const int choices[]={-5,0,1,5,19};
    int nice=99; char *end;
    errno=0;
    long parsed=strtol(argv[2],&end,10);
    if(errno||end==argv[2]||*end) return 64;
    for(unsigned j=0;j<sizeof choices/sizeof *choices;j++) if(parsed==choices[j]) nice=choices[j];
    if(nice==99) return 64;
    const char *state="/sys/kernel/sched_ext/state";
    if(!has(state,a->state)||(a->state[0]=='e'&&!has("/sys/kernel/sched_ext/root/ops","kernel_cpu_p0\n"))) return 2;
    struct sched_param p={0};
    if(setpriority(PRIO_PROCESS,0,nice)||sched_setscheduler(0,a->policy,&p)) return 3;
    errno=0;const int observed=getpriority(PRIO_PROCESS,0);
    const int before=member();
    if(errno||observed!=nice||before!=a->ext||sched_getscheduler(0)!=a->policy) return 4;
    volatile uint32_t sum=(k+1u)*100u+(unsigned)(nice+20);
    for(unsigned i=0;i<1000000;i++) sum=sum*UINT32_C(1664525)+UINT32_C(1013904223);
    const int after=member(), policy=sched_getscheduler(0);
    if(after!=a->ext||policy!=a->policy||!has(state,a->state)) return 5;
    printf("W14_CASE phase=%s nice=%d policy=%d before=%d after=%d steps=1000000 checksum=%" PRIu32 "\n",
           a->name,nice,policy,before,after,sum);
    return fflush(stdout)!=0;
}
