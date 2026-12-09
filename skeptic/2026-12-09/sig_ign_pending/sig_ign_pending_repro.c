#define _GNU_SOURCE
#include <arm_neon.h>
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static volatile uint64_t g_counter = 0;
static volatile uint32_t g_cas_sum = 0;
static volatile sig_atomic_t g_usr1_hits = 0;
static volatile int g_ss_in_handler = -1;

static void usr1_handler(int sig) {
    (void)sig;
    stack_t cur;
    if (sigaltstack(NULL, &cur) == 0) {
        g_ss_in_handler = (cur.ss_flags & SS_ONSTACK) ? 1 : 0;
    }
    /* Exercise NEON inside signal handler to verify FP/SIMD context save/restore */
    float64x2_t a = {1.5, 2.5};
    float64x2_t b = {4.0, 8.0};
    float64x2_t c = vfmaq_f64(a, b, a);
    if (vgetq_lane_f64(c, 0) == 7.5 && vgetq_lane_f64(c, 1) == 22.5) {
        g_usr1_hits++;
    }
}

static void *worker(void *arg) {
    int id = (int)(intptr_t)arg;
    uint32x4_t acc = vdupq_n_u32(0);
    for (uint32_t i = 1; i <= 50000; i++) {
        __atomic_fetch_add(&g_counter, 1, __ATOMIC_SEQ_CST);
        uint32_t old = __atomic_load_n(&g_cas_sum, __ATOMIC_RELAXED);
        while (!__atomic_compare_exchange_n(&g_cas_sum, &old, old + (uint32_t)(id + 1),
                                            1, __ATOMIC_ACQ_REL, __ATOMIC_RELAXED)) {
        }
        uint32x4_t v = {i, i + 1, i + 2, i + 3};
        acc = vaddq_u32(acc, v);
    }
    uint64_t lane_sum = vaddvq_u32(acc);
    return (void *)(uintptr_t)lane_sum;
}

static uint64_t fib_rec(int n, uint64_t a, uint64_t b) {
    if (n == 0) return a;
    return fib_rec(n - 1, b, a + b);
}

int main(void) {
    /* 1. sigaltstack + NEON inside signal handler */
    static uint8_t alt_mem[65536];
    stack_t ss = {.ss_sp = alt_mem, .ss_size = sizeof(alt_mem), .ss_flags = 0};
    sigaltstack(&ss, NULL);
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = usr1_handler;
    sa.sa_flags = SA_ONSTACK;
    sigaction(SIGUSR1, &sa, NULL);

    /* Keep NEON live across signal */
    float64x2_t live = {3.25, 6.75};
    raise(SIGUSR1);
    float64x2_t live2 = vmulq_n_f64(live, 2.0);

    stack_t after;
    sigaltstack(NULL, &after);
    int ss_after = (after.ss_flags & SS_ONSTACK) ? 1 : 0;

    /* 2. Pending signal + SIG_IGN discard check */
    sigset_t mask, oldmask, pend_before, pend_after;
    sigemptyset(&mask);
    sigaddset(&mask, SIGUSR2);
    sigprocmask(SIG_BLOCK, &mask, &oldmask);
    raise(SIGUSR2);
    sigpending(&pend_before);
    struct sigaction ign;
    memset(&ign, 0, sizeof(ign));
    ign.sa_handler = SIG_IGN;
    sigaction(SIGUSR2, &ign, NULL);
    sigpending(&pend_after);
    sigprocmask(SIG_SETMASK, &oldmask, NULL);

    /* 3. 4 threads: atomics + NEON */
    pthread_t th[4];
    for (int i = 0; i < 4; i++) {
        pthread_create(&th[i], NULL, worker, (void *)(intptr_t)i);
    }
    uint64_t neon_total = 0;
    for (int i = 0; i < 4; i++) {
        void *ret = NULL;
        pthread_join(th[i], &ret);
        neon_total += (uint64_t)(uintptr_t)ret;
    }

    /* 4. Deep recursion (2000 frames) */
    uint64_t rec = fib_rec(2000, 0, 1);

    printf("cnt=%llu cas=%u neon=%llu hits=%d live=%.1f,%.1f ss=%d,%d ign_pend=%d->%d rec=%llu\n",
           (unsigned long long)g_counter, g_cas_sum, (unsigned long long)neon_total,
           (int)g_usr1_hits, vgetq_lane_f64(live2, 0), vgetq_lane_f64(live2, 1),
           g_ss_in_handler, ss_after,
           sigismember(&pend_before, SIGUSR2), sigismember(&pend_after, SIGUSR2),
           (unsigned long long)rec);
    return 0;
}
