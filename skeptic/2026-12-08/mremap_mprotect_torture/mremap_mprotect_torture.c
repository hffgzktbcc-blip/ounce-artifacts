#define _GNU_SOURCE
#include <errno.h>
#include <setjmp.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static sigjmp_buf jb;
static volatile uintptr_t fault_addr = 0;

static void segv_h(int sig, siginfo_t *si, void *uctx) {
    (void)sig; (void)uctx;
    fault_addr = (uintptr_t)si->si_addr;
    siglongjmp(jb, 1);
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = segv_h;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, NULL);

    // 1. mremap MREMAP_MAYMOVE grow + shrink
    uint8_t *p = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (p == MAP_FAILED) return 1;
    for (int i = 0; i < 4096; i++) p[i] = (uint8_t)(i ^ 0xA5);

    uint8_t *p2 = mremap(p, 4096, 16384, MREMAP_MAYMOVE);
    int mr_grow_ok = (p2 != MAP_FAILED && p2[0] == 0xA5 && p2[4095] == (uint8_t)(4095 ^ 0xA5));
    if (p2 != MAP_FAILED) {
        p2[12000] = 0x77;
        uint8_t *p3 = mremap(p2, 16384, 8192, 0);
        int mr_shrink_ok = (p3 != MAP_FAILED && p3[4095] == (uint8_t)(4095 ^ 0xA5));

        // 2. MAP_FIXED_NOREPLACE -> EEXIST (17)
        errno = 0;
        void *nr = mmap(p3, 4096, PROT_READ | PROT_WRITE,
                        MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
        int nr_err = (nr == MAP_FAILED) ? errno : 0;

        // 3. mprotect PROT_NONE read + write si_addr
        mprotect(p3 + 4096, 4096, PROT_NONE);
        uintptr_t r_off = 0, w_off = 0;
        if (sigsetjmp(jb, 1) == 0) {
            volatile uint8_t x = p3[4096 + 0x456];
            (void)x;
        } else {
            r_off = fault_addr - (uintptr_t)p3;
        }
        if (sigsetjmp(jb, 1) == 0) {
            volatile uint8_t *wp = (volatile uint8_t *)(p3 + 4096 + 0x789);
            *wp = 1;
        } else {
            w_off = fault_addr - (uintptr_t)p3;
        }
        munmap(p3, 8192);
        printf("mremap=(%d,%d) fixed_noreplace_err=%d prot_none=(%tx,%tx)\n",
               mr_grow_ok, mr_shrink_ok, nr_err, (ptrdiff_t)r_off, (ptrdiff_t)w_off);
    } else {
        printf("mremap_fail errno=%d\n", errno);
    }
    return 0;
}
