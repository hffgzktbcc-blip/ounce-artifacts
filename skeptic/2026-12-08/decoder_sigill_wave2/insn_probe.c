#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>
#include <sys/mman.h>

// In-process differential AArch64 instruction probe using sigaction + sigsetjmp.
// Generates deterministic instruction words across major ARM64 encoding groups,
// executes each with controlled register state inside a 2-instruction stub, and records
// either the output register hash or the exact signal raised (SIGILL=4, SIGBUS=7, SIGSEGV=11, SIGTRAP=5).
static sigjmp_buf jb;
static volatile int got_sig = 0;

static void handler(int sig) {
    got_sig = sig;
    siglongjmp(jb, 1);
}

typedef uint64_t (*probe_fn)(uint64_t x0, uint64_t x1, uint64_t x2);

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = handler;
    sigaction(SIGILL, &sa, NULL);
    sigaction(SIGBUS, &sa, NULL);
    sigaction(SIGSEGV, &sa, NULL);
    sigaction(SIGTRAP, &sa, NULL);

    uint32_t *stub = mmap(NULL, 4096, PROT_READ | PROT_WRITE | PROT_EXEC,
                          MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (stub == MAP_FAILED) return 1;

    // Curated tricky ARM64 instruction words (avoiding branches, sp/pc writes, syscalls, loads/stores)
    // Focus: DP-reg (x0 = op(x1, x2)), DP-imm, SIMD/FP, bitfields, system-reg reads, undefined slots!
    uint32_t rng = 0xCAFEBABEu;
    int ok_cnt = 0, sig_cnt[32] = {0};
    uint64_t hash = 14695981039346656037ULL;

    for (int i = 0; i < 200; i++) {
        rng = rng * 1664525u + 1013904223u;
        uint32_t insn;
        int kind = i % 5;
        if (kind == 0) {
            // Data-processing 2/3-src register space (0x1b000000..0x9bffffff): rd=x0, rn=x1, rm=x2, ra=x3
            uint32_t op31_21 = (rng & 0x7ffu);
            insn = 0x1b000000u | ((op31_21 & 0x700u) << 21) | ((op31_21 & 0xfe0u) << 15)
                 | (2u << 16) | ((rng & 0x3fu) << 10) | (1u << 5) | 0u;
            // Force bits 28..24 = 11011 (DP 3-source) or 11010 (DP 2-source/1-source)
            if (i & 1) insn = (0x9b000000u | ((rng & 0x3fu) << 21) | (2u << 16) | ((rng >> 8 & 0x3fu) << 10) | (1u << 5));
            else       insn = (0x9ac00000u | (2u << 16) | ((rng & 0x3fu) << 10) | (1u << 5));
        } else if (kind == 1) {
            // Bitfield / Extract: rd=x0, rn=x1, rm=x2
            insn = 0x93000000u | ((rng & 3u) << 29) | ((rng & 1u) << 22) | (2u << 16) | ((rng >> 4 & 0x3fu) << 10) | (1u << 5);
        } else if (kind == 2) {
            // Logical / Add-sub shifted register: rd=x0, rn=x1, rm=x2 (keep shift <=63)
            insn = 0x8a000000u | ((rng & 7u) << 29) | ((rng >> 3 & 3u) << 22) | ((rng >> 5 & 1u) << 21)
                 | (2u << 16) | ((rng >> 6 & 0x3fu) << 10) | (1u << 5);
        } else if (kind == 3) {
            // Conditional select / add-carry: rd=x0, rn=x1, rm=x2
            insn = 0x9a800000u | ((rng & 1u) << 30) | ((rng >> 1 & 1u) << 29) | (2u << 16)
                 | ((rng >> 2 & 0xfu) << 12) | ((rng >> 6 & 3u) << 10) | (1u << 5);
        } else {
            // Unallocated / reserved bits in bit 28..25 = 0000 or 0001 (SME/SVE/unalloc)
            insn = (0x00000000u | ((rng & 0x1ffu) << 16) | (1u << 5));
        }

        stub[0] = insn;
        stub[1] = 0xd65f03c0u; // ret
        __asm__ volatile("dc cvau, %0\n\tdsb ish\n\tic ivau, %0\n\tdsb ish\n\tisb" :: "r"(stub) : "memory");

        got_sig = 0;
        if (sigsetjmp(jb, 1) == 0) {
            uint64_t res = ((probe_fn)stub)(0x1111222233334444ULL, 0xfedcba9876543210ULL, 0x0000000700000013ULL);
            ok_cnt++;
            hash = (hash ^ res) * 1099511628211ULL;
        } else {
            if (got_sig > 0 && got_sig < 32) sig_cnt[got_sig]++;
            hash = (hash ^ (uint64_t)(got_sig * 1000003 + i)) * 1099511628211ULL;
        }
    }
    munmap(stub, 4096);
    printf("ok=%d sigill=%d sigsegv=%d sigbus=%d sigtrap=%d hash=%016llx\n",
           ok_cnt, sig_cnt[SIGILL], sig_cnt[SIGSEGV], sig_cnt[SIGBUS], sig_cnt[SIGTRAP],
           (unsigned long long)hash);
    return 0;
}
