#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>

static volatile sig_atomic_t g_log_idx = 0;
static volatile int g_sigs[16];
static volatile int g_vals[16];
static volatile int g_codes[16];
static volatile int g_on_alt[16];

static stack_t g_alt;

static void rt_handler(int sig, siginfo_t *si, void *uc) {
    (void)uc;
    int idx = g_log_idx;
    if (idx < 16) {
        g_sigs[idx] = sig;
        g_vals[idx] = si ? si->si_value.sival_int : -1;
        g_codes[idx] = si ? si->si_code : -1;
        stack_t cur;
        sigaltstack(NULL, &cur);
        g_on_alt[idx] = (cur.ss_flags & SS_ONSTACK) ? 1 : 0;
        g_log_idx = idx + 1;
    }
}

static long raw_rt_sigqueueinfo(pid_t pid, int sig, siginfo_t *uinfo) {
    return syscall(SYS_rt_sigqueueinfo, (long)pid, (long)sig, uinfo);
}

int main(void) {
    void *alt_mem = mmap(NULL, 65536, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    g_alt.ss_sp = alt_mem;
    g_alt.ss_size = 65536;
    g_alt.ss_flags = 0;
    sigaltstack(&g_alt, NULL);

    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = rt_handler;
    sa.sa_flags = SA_SIGINFO | SA_ONSTACK;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGRTMIN + 1, &sa, NULL);
    sigaction(SIGRTMIN + 2, &sa, NULL);
    sigaction(SIGUSR1, &sa, NULL);

    /* 1. Errno probes via raw syscall */
    siginfo_t info;
    memset(&info, 0, sizeof(info));
    info.si_code = SI_QUEUE;
    info.si_value.sival_int = 42;

    /* EFAULT on NULL & PROT_EXEC */
    void *xonly = mmap(NULL, 4096, PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    errno = 0;
    long r_null = raw_rt_sigqueueinfo(getpid(), SIGRTMIN + 1, NULL);
    int e_null = errno;
    errno = 0;
    long r_xonly = raw_rt_sigqueueinfo(getpid(), SIGRTMIN + 1, (siginfo_t *)xonly);
    int e_xonly = errno;

    /* si_code >= 0 (SI_USER=0 / SI_KERNEL=128) to self -> EPERM? Note on Linux si_code >= 0 && != SI_TKILL gives EPERM */
    siginfo_t bad_code;
    memset(&bad_code, 0, sizeof(bad_code));
    bad_code.si_code = 1;
    errno = 0;
    long r_perm = raw_rt_sigqueueinfo(getpid(), SIGRTMIN + 1, &bad_code);
    int e_perm = errno;

    /* pid=0 and dead pid -> ESRCH */
    errno = 0;
    long r_p0 = raw_rt_sigqueueinfo(0, SIGRTMIN + 1, &info);
    int e_p0 = errno;
    errno = 0;
    long r_dead = raw_rt_sigqueueinfo(999999, SIGRTMIN + 1, &info);
    int e_dead = errno;

    /* signo=99 -> EINVAL */
    errno = 0;
    long r_inv = raw_rt_sigqueueinfo(getpid(), 99, &info);
    int e_inv = errno;

    /* signo=0 -> probe existence (0 on M3) */
    errno = 0;
    long r_s0 = raw_rt_sigqueueinfo(getpid(), 0, &info);
    int e_s0 = errno;

    /* 2. Block SIGRTMIN+1, SIGRTMIN+2, SIGUSR1; queue multiple RT + standard; check sigpending; unblock */
    sigset_t blk, old, pend;
    sigemptyset(&blk);
    sigaddset(&blk, SIGRTMIN + 1);
    sigaddset(&blk, SIGRTMIN + 2);
    sigaddset(&blk, SIGUSR1);
    sigprocmask(SIG_BLOCK, &blk, &old);

    union sigval sv;
    sv.sival_int = 101; sigqueue(getpid(), SIGRTMIN + 1, sv);
    sv.sival_int = 102; sigqueue(getpid(), SIGRTMIN + 1, sv);
    sv.sival_int = 201; sigqueue(getpid(), SIGRTMIN + 2, sv);
    sv.sival_int = 301; sigqueue(getpid(), SIGUSR1, sv);
    sv.sival_int = 302; sigqueue(getpid(), SIGUSR1, sv); /* std signal should keep first (301) */

    sigpending(&pend);
    int p1 = sigismember(&pend, SIGRTMIN + 1);
    int p2 = sigismember(&pend, SIGRTMIN + 2);
    int pu = sigismember(&pend, SIGUSR1);

    sigprocmask(SIG_SETMASK, &old, NULL);

    printf("err=%ld:%d,%ld:%d,%ld:%d,%ld:%d,%ld:%d,%ld:%d,%ld:%d pend=%d%d%d n=%d",
           r_null, e_null, r_xonly, e_xonly, r_perm, e_perm,
           r_p0, e_p0, r_dead, e_dead, r_inv, e_inv, r_s0, e_s0,
           p1, p2, pu, (int)g_log_idx);
    for (int i = 0; i < g_log_idx; i++) {
        printf(" [%d:%d:%d:%d]", g_sigs[i] - SIGRTMIN, g_vals[i], g_codes[i], g_on_alt[i]);
    }
    printf("\n");
    return 0;
}
