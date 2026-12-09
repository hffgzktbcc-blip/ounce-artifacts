/* sigaltstack parity break test: SS_ONSTACK, SS_AUTODISARM, EPERM, ENOMEM, EINVAL, EFAULT, nested signals on the
   alt stack. Uses the raw syscall (musl's wrapper rejects flags other than SS_DISABLE). Output is deterministic. */
#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <ucontext.h>
#include <unistd.h>

#ifndef SS_AUTODISARM
#define SS_AUTODISARM (1U << 31)
#endif
#define ALT_SZ 65536

static char *alt, *alt2;

static long sas(const stack_t *ss, stack_t *oss, int *e) {
    errno = 0;
    long r = syscall(SYS_sigaltstack, ss, oss);
    *e = errno;
    return r;
}

/* sigaltstack(NULL, oss) issued with sp set to `sp`, to probe the edges of the "on the alt stack" range. */
static long sas_at_sp(uintptr_t sp, stack_t *oss) {
    register long x0 __asm__("x0") = 0;
    register long x1 __asm__("x1") = (long)oss;
    register long x8 __asm__("x8") = SYS_sigaltstack;
    __asm__ volatile("mov x9, sp\n\tmov sp, %[nsp]\n\tsvc #0\n\tmov sp, x9"
                     : "+r"(x0)
                     : [nsp] "r"(sp), "r"(x1), "r"(x8)
                     : "x9", "memory", "cc");
    return x0;
}

static void edges(const char *tag) {
    long offs[] = {-16, -1, 0, 1, 16, ALT_SZ - 16, ALT_SZ - 1, ALT_SZ, ALT_SZ + 1, ALT_SZ + 16};
    for (unsigned i = 0; i < sizeof offs / sizeof *offs; i++) {
        stack_t o;
        memset(&o, 0xAA, sizeof o);
        long r = sas_at_sp((uintptr_t)alt + offs[i], &o);
        printf("edge %-8s off=%ld r=%ld flags=0x%x\n", tag, offs[i], r, (unsigned)o.ss_flags);
    }
}

static const char *where(void *p) {
    return p == NULL ? "null" : p == alt ? "alt" : p == alt2 ? "alt2" : "other";
}

static void query(const char *tag) {
    stack_t cur;
    int e;
    memset(&cur, 0xAA, sizeof cur);
    long r = sas(NULL, &cur, &e);
    printf("q %-12s r=%ld:%d sp=%s flags=0x%x size=%zu\n", tag, r, e, where(cur.ss_sp), (unsigned)cur.ss_flags,
           cur.ss_size);
}

struct rec {
    int sig, in_alt, nested, e_chg, e_dis, uc_alt;
    unsigned flags, flags_after, uc_flags;
    long r_chg, r_dis;
    size_t size, uc_size;
    uintptr_t sp;
    int cur_alt;
};
static struct rec recs[8];
static int nrec, phase_try_change, phase_reset;

static void handler(int sig, siginfo_t *si, void *uc) {
    (void)si;
    struct rec *r = &recs[nrec++];
    char probe;
    uintptr_t sp = (uintptr_t)&probe;
    r->sig = sig;
    r->sp = sp;
    r->in_alt = sp >= (uintptr_t)alt && sp < (uintptr_t)alt + ALT_SZ;
    stack_t cur;
    int e;
    memset(&cur, 0, sizeof cur);
    sas(NULL, &cur, &e);
    r->flags = cur.ss_flags;
    r->size = cur.ss_size;
    r->cur_alt = cur.ss_sp == alt;
    ucontext_t *u = uc;
    r->uc_flags = u->uc_stack.ss_flags;
    r->uc_size = u->uc_stack.ss_size;
    r->uc_alt = u->uc_stack.ss_sp == alt;
    if (phase_try_change) {
        stack_t chg = {.ss_sp = alt2, .ss_flags = 0, .ss_size = ALT_SZ};
        r->r_chg = sas(&chg, NULL, &e);
        r->e_chg = e;
        stack_t dis;
        memset(&dis, 0, sizeof dis);
        dis.ss_flags = SS_DISABLE;
        r->r_dis = sas(&dis, NULL, &e);
        r->e_dis = e;
    }
    if (phase_reset) { /* set a different stack from inside; sigreturn must put the saved one back */
        stack_t chg = {.ss_sp = alt2, .ss_flags = 0, .ss_size = ALT_SZ};
        r->r_chg = sas(&chg, NULL, &e);
        r->e_chg = e;
    }
    if (sig == SIGUSR1) {
        r->nested = 1;
        kill(getpid(), SIGUSR2);
        stack_t cur2;
        memset(&cur2, 0, sizeof cur2);
        sas(NULL, &cur2, &e);
        r->flags_after = cur2.ss_flags;
    }
}

static void dump(const char *tag) {
    printf("handlers %s n=%d\n", tag, nrec);
    for (int i = 0; i < nrec; i++) {
        struct rec *r = &recs[i];
        printf(" [%d] sig=%d in_alt=%d flags=0x%x cur_alt=%d size=%zu uc=(alt=%d fl=0x%x sz=%zu) chg=%ld:%d dis=%ld:%d after=0x%x\n",
               i, r->sig, r->in_alt, r->flags, r->cur_alt, r->size, r->uc_alt, r->uc_flags, r->uc_size, r->r_chg,
               r->e_chg, r->r_dis, r->e_dis, r->flags_after);
    }
    /* only meaningful when both ran on the same stack (mmap address order differs between hosts) */
    if (nrec >= 2 && recs[0].in_alt && recs[1].in_alt)
        printf(" nested_sp_below_outer=%d\n", recs[1].sp < recs[0].sp);
    memset(recs, 0, sizeof recs);
    nrec = 0;
}

static void try_set(const char *tag, void *sp, int flags, size_t size) {
    stack_t ss = {.ss_sp = sp, .ss_flags = flags, .ss_size = size};
    int e;
    long r = sas(&ss, NULL, &e);
    printf("set %-14s flags=0x%x size=%zu -> %ld:%d\n", tag, (unsigned)flags, size, r, e);
}

int main(void) {
    alt = mmap(NULL, ALT_SZ, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    alt2 = mmap(NULL, ALT_SZ, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    void *noacc = mmap(NULL, 4096, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = handler;
    sa.sa_flags = SA_SIGINFO | SA_ONSTACK;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGUSR1, &sa, NULL);
    sigaction(SIGUSR2, &sa, NULL);

    /* 1. initial state, and the enable flag spellings */
    query("initial");
    try_set("onstack", alt, SS_ONSTACK, ALT_SZ);
    query("after-onstack");
    try_set("disable", alt, SS_DISABLE, 12345);
    query("after-disable");
    try_set("zero", alt, 0, ALT_SZ);
    query("after-zero");

    /* 2. mode validation and size limits */
    int modes[] = {3, 4, 8, 0x100, 0x4000, (int)SS_AUTODISARM | 3, (int)SS_AUTODISARM | 4};
    for (unsigned i = 0; i < sizeof modes / sizeof *modes; i++) try_set("bad-mode", alt, modes[i], ALT_SZ);
    query("after-bad-mode");
    size_t sizes[] = {0, 1, 2047, 2048, 4096, 5119, 5120, 8192};
    for (unsigned i = 0; i < sizeof sizes / sizeof *sizes; i++) try_set("size", alt, 0, sizes[i]);
    try_set("small+disable", alt, SS_DISABLE, 16);
    query("after-small-dis");
    try_set("small+onstack", alt, SS_ONSTACK, 16);
    try_set("sp=NULL", NULL, 0, ALT_SZ);
    query("sp-null");
    try_set("unaligned", alt + 3, 0, ALT_SZ);
    query("unaligned");

    /* 3. EFAULT and the order of effects */
    int e;
    stack_t ss = {.ss_sp = alt, .ss_flags = 0, .ss_size = ALT_SZ};
    stack_t old;
    long r = sas(&ss, (stack_t *)1, &e);
    printf("oss=1 -> %ld:%d\n", r, e);
    query("after-oss-bad");
    r = sas(&ss, (stack_t *)noacc, &e);
    printf("oss=PROT_NONE -> %ld:%d\n", r, e);
    r = sas((stack_t *)noacc, NULL, &e);
    printf("ss=PROT_NONE -> %ld:%d\n", r, e);
    r = sas((stack_t *)(uintptr_t)-8, NULL, &e);
    printf("ss=top -> %ld:%d\n", r, e);
    try_set("alt2", alt2, 0, ALT_SZ);
    r = sas((stack_t *)noacc, (stack_t *)1, &e);
    printf("both-bad -> %ld:%d\n", r, e);
    query("after-both-bad");
    /* a failing call leaves oss untouched */
    stack_t badss = {.ss_sp = alt, .ss_flags = 3, .ss_size = ALT_SZ};
    memset(&old, 0x5A, sizeof old);
    r = sas(&badss, &old, &e);
    printf("einval-oss -> %ld:%d oss_sp=%s flags=0x%x size=0x%zx\n", r, e, where(old.ss_sp), (unsigned)old.ss_flags,
           old.ss_size);
    stack_t smallss = {.ss_sp = alt, .ss_flags = 0, .ss_size = 100};
    memset(&old, 0x5A, sizeof old);
    r = sas(&smallss, &old, &e);
    printf("enomem-oss -> %ld:%d oss_sp=%s flags=0x%x size=0x%zx\n", r, e, where(old.ss_sp), (unsigned)old.ss_flags,
           old.ss_size);
    /* the same ss and oss pointers */
    stack_t both = {.ss_sp = alt, .ss_flags = 0, .ss_size = ALT_SZ};
    r = sas(&both, &both, &e);
    printf("ss==oss -> %ld:%d oss_sp=%s flags=0x%x size=%zu\n", r, e, where(both.ss_sp), (unsigned)both.ss_flags,
           both.ss_size);

    try_set("alt", alt, 0, ALT_SZ);
    edges("plain");

    /* 4. signals on the alt stack: report ONSTACK, nested signals, EPERM on change */
    try_set("alt", alt, 0, ALT_SZ);
    phase_try_change = 1;
    kill(getpid(), SIGUSR1);
    phase_try_change = 0;
    dump("plain");
    query("after-plain");

    /* 5. SS_ONSTACK as the enabling flag works the same */
    try_set("alt-onstack", alt, SS_ONSTACK, ALT_SZ);
    kill(getpid(), SIGUSR1);
    dump("onstack-flag");
    query("after-onstack");

    /* 6. SS_AUTODISARM: disarmed during the handler, restored by sigreturn */
    try_set("alt-autodisarm", alt, (int)SS_AUTODISARM, ALT_SZ);
    query("autodisarm");
    edges("autodisarm");
    kill(getpid(), SIGUSR1);
    dump("autodisarm");
    query("after-autodisarm");
    phase_reset = 1;
    kill(getpid(), SIGUSR1);
    phase_reset = 0;
    dump("autodisarm-reset");
    query("after-ad-reset");
    try_set("ad+disable", alt, (int)SS_AUTODISARM | SS_DISABLE, 0);
    query("ad-disabled");
    try_set("off", alt, SS_DISABLE, 0);
    query("off");
    kill(getpid(), SIGUSR2); /* SA_ONSTACK with no alt stack: runs on the main stack */
    dump("no-alt");
    return 0;
}
