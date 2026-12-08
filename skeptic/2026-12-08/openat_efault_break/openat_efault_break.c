#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <setjmp.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static sigjmp_buf g_jmp;
static volatile sig_atomic_t g_got_sig = 0;
static volatile sig_atomic_t g_si_code = 0;
static volatile uintptr_t g_si_addr = 0;

static void segv_handler(int sig, siginfo_t *si, void *uctx) {
    (void)uctx;
    g_got_sig = sig;
    g_si_code = si ? si->si_code : -1;
    g_si_addr = si ? (uintptr_t)si->si_addr : 0;
    siglongjmp(g_jmp, 1);
}

/* uint32_t fn(uint32_t x) { return x + 7; } */
static const uint32_t k_fn_add7[2] = {
    0x11001c00u, /* add w0, w0, #7 */
    0xd65f03c0u, /* ret */
};

typedef uint32_t (*fn_t)(uint32_t);

static int probe_read_u8(volatile const uint8_t *p, uintptr_t base) {
    g_got_sig = 0; g_si_code = 0; g_si_addr = 0;
    if (sigsetjmp(g_jmp, 1) == 0) {
        volatile uint8_t v = *p;
        (void)v;
        return 0;
    }
    return (g_got_sig == SIGSEGV && g_si_code == SEGV_ACCERR && g_si_addr == (uintptr_t)p) ? 1 : -1;
}

static int probe_read_u32(volatile const uint32_t *p) {
    g_got_sig = 0; g_si_code = 0; g_si_addr = 0;
    if (sigsetjmp(g_jmp, 1) == 0) {
        volatile uint32_t v = *p;
        (void)v;
        return 0;
    }
    return (g_got_sig == SIGSEGV && g_si_code == SEGV_ACCERR && g_si_addr == (uintptr_t)p) ? 1 : -1;
}

static int probe_read_u64(volatile const uint64_t *p) {
    g_got_sig = 0; g_si_code = 0; g_si_addr = 0;
    if (sigsetjmp(g_jmp, 1) == 0) {
        volatile uint64_t v = *p;
        (void)v;
        return 0;
    }
    return (g_got_sig == SIGSEGV && g_si_code == SEGV_ACCERR && g_si_addr == (uintptr_t)p) ? 1 : -1;
}

static int probe_exec(fn_t fn, uint32_t arg, uint32_t *out) {
    g_got_sig = 0; g_si_code = 0; g_si_addr = 0;
    if (sigsetjmp(g_jmp, 1) == 0) {
        *out = fn(arg);
        return 0;
    }
    return (g_got_sig == SIGSEGV && g_si_code == SEGV_ACCERR && g_si_addr == (uintptr_t)fn) ? 1 : -1;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = segv_handler;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, NULL);

    /* Allocate 2 contiguous pages: page0 (RO) + page1 (exec-only) */
    uint8_t *region = mmap(NULL, 8192, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (region == MAP_FAILED) { perror("mmap"); return 1; }
    memset(region, 0xaa, 8192);
    memcpy(region + 4096, k_fn_add7, sizeof(k_fn_add7));
    __builtin___clear_cache((char *)(region + 4096), (char *)(region + 4096 + sizeof(k_fn_add7)));

    if (mprotect(region, 4096, PROT_READ) != 0) { perror("mprotect ro"); return 1; }
    if (mprotect(region + 4096, 4096, PROT_EXEC) != 0) { perror("mprotect xonly"); return 1; }

    uint8_t *xpage = region + 4096;
    fn_t fn = (fn_t)xpage;

    /* 1. Hot 500x execution in PROT_EXEC-only page */
    uint32_t sum = 0;
    for (uint32_t i = 0; i < 500; i++) {
        uint32_t res = 0;
        int rc = probe_exec(fn, i, &res);
        if (rc != 0) {
            printf("hot_exec_fail iter=%u rc=%d\n", i, rc);
            return 2;
        }
        sum += res;
    }

    /* 2. u8, u32, u64 data reads from PROT_EXEC-only page */
    int r8 = probe_read_u8((const uint8_t *)xpage, (uintptr_t)xpage);
    int r32 = probe_read_u32((const uint32_t *)xpage);
    int r64 = probe_read_u64((const uint64_t *)xpage);

    /* 3. Cross-page unaligned u32 read straddling ro_page+4094 -> xpage */
    g_got_sig = 0; g_si_code = 0; g_si_addr = 0;
    int cross_ok = 0;
    uintptr_t cross_delta = 0;
    if (sigsetjmp(g_jmp, 1) == 0) {
        volatile uint32_t v = *(volatile const uint32_t *)(region + 4094);
        (void)v;
        cross_ok = 0;
    } else {
        cross_ok = (g_got_sig == SIGSEGV && g_si_code == SEGV_ACCERR) ? 1 : -1;
        cross_delta = g_si_addr - (uintptr_t)(region + 4094);
    }

    /* 4. Syscall guest-reads from PROT_EXEC-only page */
    int pfd[2];
    if (pipe(pfd) != 0) { perror("pipe"); return 3; }
    errno = 0;
    ssize_t wr = write(pfd[1], xpage, 4);
    int wr_err = errno;
    errno = 0;
    int op = open((const char *)xpage, O_RDONLY);
    int op_err = errno;
    close(pfd[0]);
    close(pfd[1]);

    /* 5. mprotect state machine under hot JIT calls: X -> RW -> X */
    if (mprotect(xpage, 4096, PROT_READ | PROT_WRITE) != 0) { perror("mprotect rw"); return 4; }
    uint32_t rw_word = *(volatile const uint32_t *)xpage;
    uint32_t dummy = 0;
    int nx_fault = probe_exec(fn, 1, &dummy);

    if (mprotect(xpage, 4096, PROT_EXEC) != 0) { perror("mprotect x2"); return 5; }
    uint32_t x2_sum = 0;
    for (uint32_t i = 0; i < 500; i++) {
        uint32_t res = 0;
        if (probe_exec(fn, i, &res) != 0) { printf("x2_exec_fail\n"); return 6; }
        x2_sum += res;
    }
    int x2_read_fault = probe_read_u32((const uint32_t *)xpage);

    /* 6. PROT_READ | PROT_EXEC page: both exec and read succeed */
    if (mprotect(xpage, 4096, PROT_READ | PROT_EXEC) != 0) { perror("mprotect rx"); return 7; }
    uint32_t rx_out = 0;
    int rx_exec = probe_exec(fn, 100, &rx_out);
    uint32_t rx_word = *(volatile const uint32_t *)xpage;

    printf("hot_sum=%u r8=%d r32=%d r64=%d cross=%d:%lu wr=%zd:%d op=%d:%d rw=%x:nx=%d x2=%u:%d rx=%d:%u:%x\n",
           sum, r8, r32, r64, cross_ok, (unsigned long)cross_delta,
           wr, wr_err, op, op_err, rw_word, nx_fault, x2_sum, x2_read_fault,
           rx_exec, rx_out, rx_word);
    return 0;
}
