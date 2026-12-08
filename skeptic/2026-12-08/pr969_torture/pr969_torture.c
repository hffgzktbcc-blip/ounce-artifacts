#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <unistd.h>

static int sp_fds[2];
static void *writer_fn(void *arg) {
    (void)arg;
    usleep(30000);
    const char *msg = "THREAD_SOCK_OK";
    ssize_t w = write(sp_fds[1], msg, strlen(msg));
    (void)w;
    return NULL;
}

int main(void) {
    // 1. socketpair basic + poll + EOF after close
    int sv[2] = {-1, -1};
    int r = socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    printf("socketpair=%d errno=%d\n", r, r < 0 ? errno : 0);
    if (r == 0) {
        write(sv[0], "AB", 2);
        struct pollfd p = {sv[1], POLLIN, 0};
        int pr = poll(&p, 1, 100);
        char b[8] = {0};
        ssize_t n1 = read(sv[1], b, sizeof(b));
        close(sv[0]);
        struct pollfd p2 = {sv[1], POLLIN, 0};
        int pr2 = poll(&p2, 1, 100);
        ssize_t n2 = read(sv[1], b, sizeof(b));
        close(sv[1]);
        printf("sock_rw: poll=%d revents=%d n1=%zd(%s) eof_poll=%d eof_rev=%d n2=%zd\n",
               pr, (p.revents & POLLIN) ? 1 : 0, n1, b, pr2, (p2.revents & POLLHUP) ? 1 : 0, n2);
    }

    // 2. socketpair invalid domain / type / nonblock
    int bad[2];
    errno = 0;
    int r_dom = socketpair(AF_INET, SOCK_STREAM, 0, bad);
    int e_dom = errno;
    errno = 0;
    int r_dgram = socketpair(AF_UNIX, SOCK_DGRAM, 0, bad);
    int e_dgram = errno;
    printf("sock_err: inet=(%d,%d) dgram=(%d,%d)\n", r_dom, e_dom, r_dgram, e_dgram);

    // 3. socketpair blocking read across threads
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, sp_fds) == 0) {
        pthread_t th;
        pthread_create(&th, NULL, writer_fn, NULL);
        char tb[32] = {0};
        errno = 0;
        ssize_t rn = read(sp_fds[0], tb, sizeof(tb) - 1);
        int re = errno;
        pthread_join(th, NULL);
        close(sp_fds[0]);
        close(sp_fds[1]);
        printf("sock_thread_block: rn=%zd err=%d msg=%s\n", rn, re, tb);
    }

    // 4. /dev/urandom open + read + fstat
    int ufd = open("/dev/urandom", O_RDONLY);
    unsigned char u1[16] = {0}, u2[16] = {0};
    struct stat ust;
    memset(&ust, 0, sizeof(ust));
    int ufs = (ufd >= 0) ? fstat(ufd, &ust) : -1;
    ssize_t ur1 = (ufd >= 0) ? read(ufd, u1, 16) : -1;
    ssize_t ur2 = (ufd >= 0) ? read(ufd, u2, 16) : -1;
    int diff_u = memcmp(u1, u2, 16) != 0;
    if (ufd >= 0) close(ufd);
    printf("urandom: fd>=0=%d fstat=%d ischr=%d r1=%zd r2=%zd distinct=%d\n",
           ufd >= 0, ufs, S_ISCHR(ust.st_mode), ur1, ur2, diff_u);

    // 5. /proc/self/exe readlink truncation + openat + lstat
    char shortbuf[4];
    ssize_t rl_short = readlink("/proc/self/exe", shortbuf, 4);
    char fullbuf[256] = {0};
    ssize_t rl_full = readlink("/proc/self/exe", fullbuf, sizeof(fullbuf) - 1);
    errno = 0;
    int efd = open("/proc/self/exe", O_RDONLY);
    int efd_err = errno;
    unsigned char hdr[4] = {0};
    ssize_t eh = (efd >= 0) ? read(efd, hdr, 4) : -1;
    if (efd >= 0) close(efd);
    struct stat est;
    errno = 0;
    int lst = lstat("/proc/self/exe", &est);
    int lst_err = errno;
    printf("proc_exe: rl_short=%zd rl_full>0=%d open_elf=(%d,%d,rd=%zd,%02x%02x%02x%02x) lstat=(%d,%d)\n",
           rl_short, rl_full > 0, efd >= 0, efd_err, eh, hdr[0], hdr[1], hdr[2], hdr[3], lst, lst_err);

    return 0;
}
