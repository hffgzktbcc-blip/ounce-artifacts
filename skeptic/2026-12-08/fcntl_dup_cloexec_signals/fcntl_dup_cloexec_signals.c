#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t q_val = -1;
static volatile sig_atomic_t q_code = 0;

static void rt_h(int sig, siginfo_t *si, void *uc) {
    (void)sig;
    (void)uc;
    q_code = si ? si->si_code : 0;
    q_val = si ? si->si_value.sival_int : -99;
}

int main(void) {
    // 1. fcntl F_DUPFD_CLOEXEC + F_GETFD + F_SETFD
    int p[2] = {-1, -1};
    int prc = pipe2(p, O_CLOEXEC);
    int fd_flags = (prc == 0) ? fcntl(p[0], F_GETFD) : -1;
    int dfd = (prc == 0) ? fcntl(p[0], F_DUPFD_CLOEXEC, 50) : -1;
    int dfd_flags = (dfd >= 0) ? fcntl(dfd, F_GETFD) : -1;
    if (dfd >= 0) {
        write(p[1], "Z", 1);
        char ch = 0;
        ssize_t r = read(dfd, &ch, 1);
        if (r != 1 || ch != 'Z') dfd_flags = -99;
        close(dfd);
    }
    if (prc == 0) { close(p[0]); close(p[1]); }

    // 2. sigqueue + SA_SIGINFO payload delivery (if supported vs -ENOSYS)
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = rt_h;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGRTMIN + 1, &sa, NULL);
    union sigval sv;
    sv.sival_int = 123456;
    errno = 0;
    int sq = sigqueue(getpid(), SIGRTMIN + 1, sv);
    int sq_e = (sq < 0) ? errno : 0;

    // 3. clock_getres MONOTONIC / REALTIME
    struct timespec r1 = {0, 0}, r2 = {0, 0};
    int c1 = clock_getres(CLOCK_MONOTONIC, &r1);
    int c2 = clock_getres(CLOCK_REALTIME, &r2);

    printf("pipe=%d fdfl=%d dfd=%d dfdfl=%d sq=%d:%d q=%d:%d clk=%d:%ld,%d:%ld\n",
           prc, fd_flags, (dfd >= 50) ? 1 : 0, dfd_flags,
           sq, sq_e, (int)q_val, (int)q_code,
           c1, r1.tv_nsec, c2, r2.tv_nsec);
    return 0;
}
