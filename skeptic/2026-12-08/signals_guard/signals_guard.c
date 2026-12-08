#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>
#include <sys/mman.h>
#include <unistd.h>

static volatile sig_atomic_t usr1_hits = 0;
static volatile sig_atomic_t segv_hits = 0;
static void *guard_page = NULL;
static sigjmp_buf ill_jmp;

static void usr1_handler(int sig) {
    (void)sig;
    usr1_hits++;
}

static void segv_handler(int sig, siginfo_t *si, void *uc) {
    (void)sig; (void)uc;
    if (si && si->si_addr == guard_page) {
        segv_hits++;
        mprotect(guard_page, 4096, PROT_READ | PROT_WRITE);
        return;
    }
    _exit(99);
}

static void ill_handler(int sig) {
    (void)sig;
    siglongjmp(ill_jmp, 42);
}

int main(void) {
    // 1. Alternate signal stack + SIGUSR1 mask/unmask
    uint8_t *alt = malloc(65536);
    stack_t ss = { .ss_sp = alt, .ss_size = 65536, .ss_flags = 0 };
    if (sigaltstack(&ss, NULL) != 0) { perror("sigaltstack"); return 1; }

    struct sigaction sa1;
    memset(&sa1, 0, sizeof(sa1));
    sa1.sa_handler = usr1_handler;
    sa1.sa_flags = SA_ONSTACK;
    sigaction(SIGUSR1, &sa1, NULL);

    sigset_t blk, old;
    sigemptyset(&blk);
    sigaddset(&blk, SIGUSR1);
    sigprocmask(SIG_BLOCK, &blk, &old);
    raise(SIGUSR1);
    int before_unblock = usr1_hits;
    sigprocmask(SIG_SETMASK, &old, NULL);
    int after_unblock = usr1_hits;

    // 2. Guard-page SIGSEGV recovery with mprotect
    guard_page = mmap(NULL, 4096, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (guard_page == MAP_FAILED) { perror("mmap"); return 1; }

    struct sigaction sa_segv;
    memset(&sa_segv, 0, sizeof(sa_segv));
    sa_segv.sa_sigaction = segv_handler;
    sa_segv.sa_flags = SA_SIGINFO | SA_ONSTACK;
    sigaction(SIGSEGV, &sa_segv, NULL);

    volatile uint32_t *gp = (volatile uint32_t *)guard_page;
    *gp = 0x12345678u;
    uint32_t readback = *gp;

    // 3. Catching SIGILL via sigsetjmp/siglongjmp
    struct sigaction sa_ill;
    memset(&sa_ill, 0, sizeof(sa_ill));
    sa_ill.sa_handler = ill_handler;
    sigaction(SIGILL, &sa_ill, NULL);
    int ill_res = 0;
    int r = sigsetjmp(ill_jmp, 1);
    if (r == 0) {
        __asm__ volatile("udf #0");
    } else {
        ill_res = r;
    }

    printf("usr1=%d->%d segv=%d val=%08x ill=%d\n",
           before_unblock, after_unblock, (int)segv_hits, readback, ill_res);
    munmap(guard_page, 4096);
    free(alt);
    return 0;
}
