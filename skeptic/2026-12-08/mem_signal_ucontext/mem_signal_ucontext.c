#define _GNU_SOURCE
#include <errno.h>
#include <setjmp.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <ucontext.h>

static volatile sig_atomic_t segv_cnt = 0;
static volatile uintptr_t last_si_addr = 0;
static volatile uint64_t ill_pc_before = 0, ill_pc_after = 0;

static void segv_handler(int sig, siginfo_t *si, void *uctx) {
    (void)sig;
    segv_cnt++;
    last_si_addr = (uintptr_t)si->si_addr;
    // Unblock page so execution can continue cleanly
    uintptr_t page = last_si_addr & ~4095ULL;
    mprotect((void *)page, 4096, PROT_READ | PROT_WRITE);
    (void)uctx;
}

static void ill_advance_handler(int sig, siginfo_t *si, void *uctx) {
    (void)sig;
    (void)si;
    ucontext_t *uc = (ucontext_t *)uctx;
    ill_pc_before = uc->uc_mcontext.pc;
    // Advance PC past 4-byte udf #0 and set x0 = 0xCAFE
    uc->uc_mcontext.pc += 4;
    uc->uc_mcontext.regs[0] = 0xCAFEULL;
    ill_pc_after = uc->uc_mcontext.pc;
}

int main(void) {
    // 1. PROT_NONE fault si_addr precision + mprotect recovery
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = segv_handler;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, NULL);

    uint8_t *p = mmap(NULL, 8192, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (p == MAP_FAILED) return 1;
    volatile uint8_t *target = p + 4096 + 0x123;
    *target = 0x5A;
    uint8_t readback = *target;
    printf("segv_si_addr_off=%tx cnt=%d val=%02x\n",
           (ptrdiff_t)(last_si_addr - (uintptr_t)p), (int)segv_cnt, readback);

    // 2. ucontext_t PC inspection & skip inside SIGILL handler
    struct sigaction sa_ill;
    memset(&sa_ill, 0, sizeof(sa_ill));
    sa_ill.sa_sigaction = ill_advance_handler;
    sa_ill.sa_flags = SA_SIGINFO;
    sigaction(SIGILL, &sa_ill, NULL);

    uint64_t x0_out = 0;
    __asm__ volatile(
        "mov x0, #1\n"
        "udf #0\n"
        "mov %0, x0\n"
        : "=r"(x0_out)
        :
        : "x0"
    );
    printf("ill_uctx: delta=%llu x0=%llx\n",
           (unsigned long long)(ill_pc_after - ill_pc_before),
           (unsigned long long)x0_out);

    // 3. MAP_FIXED overwrite + 256MB sparse mmap + MADV_DONTNEED
    uint8_t *fixed = mmap(p + 4096, 4096, PROT_READ | PROT_WRITE,
                          MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0);
    int fixed_ok = (fixed == p + 4096 && fixed[0x123] == 0);
    munmap(p, 8192);

    size_t big_sz = 256ULL * 1024 * 1024;
    uint8_t *big = mmap(NULL, big_sz, PROT_READ | PROT_WRITE,
                        MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    int big_ok = 0;
    if (big != MAP_FAILED) {
        big[0] = 0x11;
        big[big_sz - 4096] = 0x22;
        int md = madvise(big, big_sz, MADV_DONTNEED);
        big_ok = (md == 0 && big[0] == 0 && big[big_sz - 4096] == 0);
        munmap(big, big_sz);
    }

    // 4. sigprocmask + sigpending + sigwait-like unmask delivery
    sigset_t blk, old, pend;
    sigemptyset(&blk);
    sigaddset(&blk, SIGUSR2);
    sigprocmask(SIG_BLOCK, &blk, &old);
    raise(SIGUSR2); // wait: single-threaded raise with handler? No, default SIGUSR2 without handler would terminate!
    // Check sigpending while blocked, then install handler before unblocking!
    sigemptyset(&pend);
    sigpending(&pend);
    int was_pend = sigismember(&pend, SIGUSR2);
    struct sigaction sa_u2;
    memset(&sa_u2, 0, sizeof(sa_u2));
    sa_u2.sa_handler = SIG_IGN;
    sigaction(SIGUSR2, &sa_u2, NULL);
    sigprocmask(SIG_SETMASK, &old, NULL);

    printf("fixed=%d big256=%d pend=%d\n", fixed_ok, big_ok, was_pend);
    return 0;
}
