#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <setjmp.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/eventfd.h>
#include <sys/mman.h>
#include <sys/uio.h>
#include <unistd.h>

static sigjmp_buf jb;
static volatile sig_atomic_t segv_code = 0;
static volatile uintptr_t segv_addr = 0;

static void segv_h(int sig, siginfo_t *si, void *uc) {
    (void)sig;
    (void)uc;
    segv_code = si ? si->si_code : -1;
    segv_addr = si ? (uintptr_t)si->si_addr : 0;
    siglongjmp(jb, 1);
}

static void *efd_writer(void *p) {
    int fd = *(int *)p;
    usleep(20000);
    uint64_t v = 9;
    write(fd, &v, sizeof(v));
    return NULL;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = segv_h;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, NULL);

    // 1. Hot RWX -> run 500x (warms JIT cache) -> drop PROT_EXEC (PROT_READ) -> must SEGV_ACCERR
    uint32_t *pg = mmap(NULL, 4096, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    int rwx_val = 0, nx_after_hot = 0, xo_val = 0, xo_read_segv = 0, none_segv = 0;
    if (pg != MAP_FAILED) {
        pg[0] = 0xd28009a0; // mov x0, #77
        pg[1] = 0xd65f03c0; // ret
        __builtin___clear_cache((char *)pg, (char *)(pg + 2));
        int (*fn)(void) = (int (*)(void))pg;
        for (int i = 0; i < 500; i++) rwx_val = fn();

        mprotect(pg, 4096, PROT_READ);
        segv_code = 0; segv_addr = 0;
        if (sigsetjmp(jb, 1) == 0) {
            (void)fn();
        } else {
            nx_after_hot = (segv_code == SEGV_ACCERR && segv_addr == (uintptr_t)pg) ? 1 : 0;
        }

        // Execute-only (PROT_EXEC without PROT_READ)
        mprotect(pg, 4096, PROT_EXEC);
        if (sigsetjmp(jb, 1) == 0) {
            xo_val = fn();
        }
        segv_code = 0; segv_addr = 0;
        if (sigsetjmp(jb, 1) == 0) {
            volatile uint32_t x = *(volatile uint32_t *)pg;
            (void)x;
        } else {
            xo_read_segv = (segv_code == SEGV_ACCERR && segv_addr == (uintptr_t)pg) ? 1 : 0;
        }

        // PROT_NONE exec
        mprotect(pg, 4096, PROT_NONE);
        segv_code = 0; segv_addr = 0;
        if (sigsetjmp(jb, 1) == 0) {
            (void)fn();
        } else {
            none_segv = (segv_code == SEGV_ACCERR && segv_addr == (uintptr_t)pg) ? 1 : 0;
        }
        munmap(pg, 4096);
    }

    // 2. eventfd2 EFD_SEMAPHORE + EFD_NONBLOCK + EAGAIN + blocking thread wake
    int semfd = eventfd(2, EFD_SEMAPHORE | EFD_NONBLOCK | EFD_CLOEXEC);
    uint64_t sv1 = 0, sv2 = 0, sv3 = 0;
    ssize_t sr1 = (semfd >= 0) ? read(semfd, &sv1, 8) : -1;
    ssize_t sr2 = (semfd >= 0) ? read(semfd, &sv2, 8) : -1;
    errno = 0;
    ssize_t sr3 = (semfd >= 0) ? read(semfd, &sv3, 8) : -1;
    int sr3_e = (sr3 < 0) ? errno : 0;
    if (semfd >= 0) close(semfd);

    int blkfd = eventfd(0, EFD_CLOEXEC);
    uint64_t bv = 0;
    ssize_t br = -1;
    if (blkfd >= 0) {
        pthread_t th;
        pthread_create(&th, NULL, efd_writer, &blkfd);
        br = read(blkfd, &bv, 8);
        pthread_join(th, NULL);
        close(blkfd);
    }

    // 3. pwritev / preadv preserve file offset
    int fd = open("/tmp/nx_iov_break.bin", O_CREAT | O_RDWR | O_TRUNC, 0600);
    off_t cur0 = -1, cur1 = -1;
    ssize_t pw = -1, pr = -1;
    char w1[3] = {'X','Y','Z'}, w2[3] = {'1','2','3'}, r1[3] = {0}, r2[3] = {0};
    if (fd >= 0) {
        write(fd, "hdr!", 4);
        cur0 = lseek(fd, 0, SEEK_CUR);
        struct iovec wv[2] = { {w1, 3}, {w2, 3} };
        pw = pwritev(fd, wv, 2, 10);
        struct iovec rv[2] = { {r1, 3}, {r2, 3} };
        pr = preadv(fd, rv, 2, 10);
        cur1 = lseek(fd, 0, SEEK_CUR);
        close(fd);
        unlink("/tmp/nx_iov_break.bin");
    }

    printf("nx=%d,%d xo=%d,%d none=%d sem=%zd:%llu,%zd:%llu,%d blk=%zd:%llu iov=%ld/%ld:%zd/%zd:%c%c\n",
           rwx_val, nx_after_hot, xo_val, xo_read_segv, none_segv,
           sr1, (unsigned long long)sv1, sr2, (unsigned long long)sv2, sr3_e,
           br, (unsigned long long)bv,
           (long)cur0, (long)cur1, pw, pr, r1[0], r2[2]);
    return 0;
}
