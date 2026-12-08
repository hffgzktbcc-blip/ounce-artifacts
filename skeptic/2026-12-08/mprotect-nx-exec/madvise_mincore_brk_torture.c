#define _GNU_SOURCE
#include <errno.h>
#include <setjmp.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static sigjmp_buf jb;
static volatile sig_atomic_t segv_code = 0;
static volatile uintptr_t segv_addr = 0;

static void segv_handler(int sig, siginfo_t *si, void *uc) {
    (void)sig;
    (void)uc;
    segv_code = si ? si->si_code : -1;
    segv_addr = si ? (uintptr_t)si->si_addr : 0;
    siglongjmp(jb, 1);
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = segv_handler;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, NULL);

    // 1. 3-page anonymous mapping, split middle page with munmap, probe surviving flanking pages
    char *p = mmap(NULL, 3 * 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    int map_ok = (p != MAP_FAILED);
    int mid_segv = 0, flanks_ok = 0;
    if (map_ok) {
        p[0] = 'A';
        p[4096] = 'B';
        p[2 * 4096] = 'C';
        int ur = munmap(p + 4096, 4096);
        flanks_ok = (ur == 0 && p[0] == 'A' && p[2 * 4096] == 'C');
        segv_code = 0;
        if (sigsetjmp(jb, 1) == 0) {
            volatile char x = *(volatile char *)(p + 4096);
            (void)x;
        } else {
            mid_segv = (segv_code == SEGV_MAPERR && segv_addr == (uintptr_t)(p + 4096));
        }
        munmap(p, 4096);
        munmap(p + 2 * 4096, 4096);
    }

    // 2. Non-executable PROT_READ page execution -> SIGSEGV SEGV_ACCERR
    int nx_segv = 0;
    uint32_t *code = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (code != MAP_FAILED) {
        code[0] = 0xd2800fe0; // mov x0, #127
        code[1] = 0xd65f03c0; // ret
        __builtin___clear_cache((char *)code, (char *)(code + 2));
        mprotect(code, 4096, PROT_READ); // drop PROT_EXEC and PROT_WRITE
        segv_code = 0;
        if (sigsetjmp(jb, 1) == 0) {
            int (*fn)(void) = (int (*)(void))code;
            (void)fn();
        } else {
            nx_segv = (segv_code == SEGV_ACCERR && segv_addr == (uintptr_t)code);
        }
        munmap(code, 4096);
    }

    // 3. sbrk grow & shrink
    void *b0 = sbrk(0);
    void *b1 = sbrk(8192);
    void *b2 = sbrk(-8192);
    void *b3 = sbrk(0);
    int brk_ok = (b0 != (void *)-1 && b1 == b0 && b2 != (void *)-1 && b3 == b0);

    printf("map=%d flanks=%d mid_segv=%d nx_segv=%d brk=%d\n",
           map_ok, flanks_ok, mid_segv, nx_segv, brk_ok);
    return 0;
}
