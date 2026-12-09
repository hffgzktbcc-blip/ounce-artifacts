/* sig_ign_pending_break: rt_sigaction(SIG_IGN, or SIG_DFL with an ignore default) drops what is already pending.
 * Linux: kernel/signal.c do_sigaction(). Build: zig cc -target aarch64-linux-musl -O2 -static */
#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t hits;
static volatile sig_atomic_t last_val;

static void h(int sig) { (void)sig; hits++; }
static void hinfo(int sig, siginfo_t *si, void *uc) {
    (void)sig; (void)uc;
    hits++;
    last_val = si->si_value.sival_int;
}

static int pend(int sig) {
    sigset_t s;
    sigemptyset(&s);
    sigpending(&s);
    return sigismember(&s, sig);
}
static void block(int sig) {
    sigset_t s;
    sigemptyset(&s);
    sigaddset(&s, sig);
    sigprocmask(SIG_BLOCK, &s, NULL);
}
static void unblock(int sig) {
    sigset_t s;
    sigemptyset(&s);
    sigaddset(&s, sig);
    sigprocmask(SIG_UNBLOCK, &s, NULL);
}
static void act(int sig, void (*fn)(int)) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = fn;
    sigaction(sig, &sa, NULL);
}
static void actinfo(int sig) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = hinfo;
    sa.sa_flags = SA_SIGINFO;
    sigaction(sig, &sa, NULL);
}

/* handler installed; block; raise; SIG_IGN; restore handler; unblock */
static void ign_case(const char *name, int sig) {
    hits = 0;
    act(sig, h);
    block(sig);
    raise(sig);
    int before = pend(sig);
    act(sig, SIG_IGN);
    int after = pend(sig);
    act(sig, h);
    unblock(sig);
    printf("%s: pend=%d->%d hits=%d\n", name, before, after, (int)hits);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 1024);

    ign_case("SIGUSR1 SIG_IGN", SIGUSR1);

    /* SIGUSR2: after SIG_IGN, SIG_DFL (terminates) + unblock must not kill us */
    {
        act(SIGUSR2, h);
        block(SIGUSR2);
        raise(SIGUSR2);
        int before = pend(SIGUSR2);
        act(SIGUSR2, SIG_IGN);
        int after = pend(SIGUSR2);
        act(SIGUSR2, SIG_DFL);
        unblock(SIGUSR2);
        printf("SIGUSR2 SIG_IGN then SIG_DFL: pend=%d->%d survived\n", before, after);
    }

    /* SIGCHLD / SIGURG / SIGWINCH: SIG_DFL ignores by default, so setting it drops the pending signal */
    {
        int sigs[3] = {SIGCHLD, SIGURG, SIGWINCH};
        const char *names[3] = {"SIGCHLD", "SIGURG", "SIGWINCH"};
        for (int i = 0; i < 3; i++) {
            hits = 0;
            act(sigs[i], h);
            block(sigs[i]);
            raise(sigs[i]);
            int before = pend(sigs[i]);
            act(sigs[i], SIG_DFL);
            int after = pend(sigs[i]);
            act(sigs[i], h);
            unblock(sigs[i]);
            printf("%s SIG_DFL: pend=%d->%d hits=%d\n", names[i], before, after, (int)hits);
        }
    }

    /* query only (act == NULL) with the default in force: a blocked signal stays pending */
    {
        hits = 0;
        act(SIGURG, SIG_DFL);
        block(SIGURG);
        raise(SIGURG);
        int before = pend(SIGURG);
        struct sigaction old;
        sigaction(SIGURG, NULL, &old);
        int after = pend(SIGURG);
        act(SIGURG, h);
        unblock(SIGURG);
        printf("SIGURG query only: pend=%d->%d hits=%d\n", before, after, (int)hits);
    }

    /* control: a new handler keeps the pending signal */
    {
        hits = 0;
        act(SIGUSR1, h);
        block(SIGUSR1);
        raise(SIGUSR1);
        int before = pend(SIGUSR1);
        act(SIGUSR1, h);
        int after = pend(SIGUSR1);
        unblock(SIGUSR1);
        printf("SIGUSR1 handler kept: pend=%d->%d hits=%d\n", before, after, (int)hits);
    }

    /* queued real-time signal: three sigqueue, SIG_IGN, restore, unblock */
    {
        int rt = SIGRTMIN + 1;
        hits = 0;
        last_val = 0;
        actinfo(rt);
        block(rt);
        int q[3];
        for (int i = 0; i < 3; i++) {
            union sigval v;
            v.sival_int = 100 + i;
            q[i] = sigqueue(getpid(), rt, v);
        }
        int before = pend(rt);
        act(rt, SIG_IGN);
        int after = pend(rt);
        actinfo(rt);
        unblock(rt);
        printf("SIGRTMIN+1 sigqueue x3 (%d,%d,%d) SIG_IGN: pend=%d->%d hits=%d val=%d\n", q[0], q[1], q[2],
               before, after, (int)hits, (int)last_val);
    }

    /* queued RT signals of another number survive */
    {
        int a = SIGRTMIN + 1, b = SIGRTMIN + 2;
        hits = 0;
        actinfo(a);
        actinfo(b);
        block(a);
        block(b);
        union sigval v;
        v.sival_int = 7;
        sigqueue(getpid(), a, v);
        v.sival_int = 8;
        sigqueue(getpid(), b, v);
        act(a, SIG_IGN);
        int pa = pend(a), pb = pend(b);
        unblock(b);
        printf("RT other number: pend a=%d b=%d hits=%d val=%d\n", pa, pb, (int)hits, (int)last_val);
    }

    /* SIG_IGN with the signal unblocked: raised signal is dropped, nothing pending, no handler */
    {
        hits = 0;
        act(SIGUSR1, SIG_IGN);
        raise(SIGUSR1);
        int p = pend(SIGUSR1);
        act(SIGUSR1, h);
        printf("SIGUSR1 unblocked SIG_IGN: pend=%d hits=%d\n", p, (int)hits);
    }

    /* SIGKILL and SIGSTOP cannot be ignored */
    {
        struct sigaction sa;
        memset(&sa, 0, sizeof sa);
        sa.sa_handler = SIG_IGN;
        errno = 0;
        int r1 = sigaction(SIGKILL, &sa, NULL);
        int e1 = errno;
        errno = 0;
        int r2 = sigaction(SIGSTOP, &sa, NULL);
        int e2 = errno;
        printf("SIGKILL ign=%d errno=%d, SIGSTOP ign=%d errno=%d\n", r1, e1, r2, e2);
    }

    fflush(stdout);
    return 3;
}
