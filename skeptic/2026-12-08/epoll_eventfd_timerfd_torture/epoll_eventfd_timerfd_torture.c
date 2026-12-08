#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/eventfd.h>
#include <sys/timerfd.h>
#include <sys/uio.h>
#include <unistd.h>

int main(void) {
    // 1. eventfd2 + poll + read/write counter accumulation
    int efd = eventfd(3, EFD_NONBLOCK | EFD_CLOEXEC);
    int efd_err = (efd < 0) ? errno : 0;
    uint64_t val = 0, add = 7;
    ssize_t ew = (efd >= 0) ? write(efd, &add, sizeof(add)) : -1;
    struct pollfd pfd = { .fd = efd, .events = POLLIN, .revents = 0 };
    int pr = (efd >= 0) ? poll(&pfd, 1, 0) : -1;
    ssize_t er = (efd >= 0) ? read(efd, &val, sizeof(val)) : -1;
    uint64_t val2 = 0;
    errno = 0;
    ssize_t er2 = (efd >= 0) ? read(efd, &val2, sizeof(val2)) : -1;
    int er2_err = (er2 < 0) ? errno : 0;
    if (efd >= 0) close(efd);

    // 2. epoll_create1 + pipe2 + dup3 + edge/level + CTL_DEL
    int ep = epoll_create1(EPOLL_CLOEXEC);
    int ep_err = (ep < 0) ? errno : 0;
    int pp[2] = {-1, -1};
    int p2 = pipe2(pp, O_NONBLOCK | O_CLOEXEC);
    int dupfd = -1, dup_err = 0;
    if (p2 == 0) {
        dupfd = dup3(pp[0], 40, O_CLOEXEC);
        if (dupfd < 0) dup_err = errno;
        errno = 0;
        int self_dup = dup3(pp[0], pp[0], 0);
        int self_dup_err = (self_dup < 0) ? errno : 0;
        if (dup_err == 0 && self_dup_err != EINVAL) dup_err = 999;
    }
    int n_ev = -1;
    uint32_t ev_mask = 0;
    if (ep >= 0 && dupfd >= 0) {
        struct epoll_event ev = { .events = EPOLLIN, .data = { .u64 = 0xdeadbeefULL } };
        epoll_ctl(ep, EPOLL_CTL_ADD, dupfd, &ev);
        const char msg[] = "hello";
        write(pp[1], msg, 5);
        struct epoll_event out[4];
        n_ev = epoll_wait(ep, out, 4, 0);
        if (n_ev > 0) ev_mask = out[0].events;
        epoll_ctl(ep, EPOLL_CTL_DEL, dupfd, NULL);
    }
    if (dupfd >= 0) close(dupfd);
    if (pp[0] >= 0) { close(pp[0]); close(pp[1]); }
    if (ep >= 0) close(ep);

    // 3. pwritev / preadv on a memfd or temp file
    int tfd = open("/tmp/ept_iov_test.bin", O_CREAT | O_RDWR | O_TRUNC, 0600);
    ssize_t pwv = -1, prv = -1;
    char a[4] = {'A','B','C','D'}, b[4] = {'W','X','Y','Z'};
    char r1[4] = {0}, r2[4] = {0};
    if (tfd >= 0) {
        struct iovec wiov[2] = { {a, 4}, {b, 4} };
        pwv = pwritev(tfd, wiov, 2, 16);
        struct iovec riov[2] = { {r1, 4}, {r2, 4} };
        prv = preadv(tfd, riov, 2, 16);
        close(tfd);
        unlink("/tmp/ept_iov_test.bin");
    }

    // 4. timerfd_create (non-blocking tiny 1ms interval)
    int tmr = timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK | TFD_CLOEXEC);
    int tmr_err = (tmr < 0) ? errno : 0;
    if (tmr >= 0) close(tmr);

    printf("efd=%d/%zd/%d/%llu/%d ep=%d/%d/%u iov=%zd/%zd/%c%c tmr=%d\n",
           efd_err, ew, pr, (unsigned long long)val, er2_err,
           ep_err, n_ev, ev_mask, pwv, prv, r1[0], r2[3], tmr_err);
    return 0;
}
