#define _GNU_SOURCE
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

static void sk(const char *tag, int fd, long long off, int wh) {
    off_t before = lseek(fd, 0, SEEK_CUR);
    errno = 0;
    off_t r = lseek(fd, (off_t)off, wh);
    int e = r < 0 ? errno : 0;
    off_t after = lseek(fd, 0, SEEK_CUR);
    printf("%s %s(%lld)=%lld e=%d cur %lld->%lld\n", tag, wh == SEEK_DATA ? "DATA" : "HOLE", off, (long long)r, e,
           (long long)before, (long long)after);
}
static void probe(const char *tag, int fd, long long len) {
    long long offs[] = {0, len / 2, len - 1, len, len + 1, len + 4096, -1, -4096, 1LL << 40};
    for (unsigned i = 0; i < sizeof offs / sizeof *offs; i++) {
        if (len == 0 && (offs[i] == len - 1)) continue;
        sk(tag, fd, offs[i], SEEK_DATA);
        sk(tag, fd, offs[i], SEEK_HOLE);
    }
}
static void regular(const char *tag, size_t n) {
    char p[] = "/tmp/bXXXXXX";
    int fd = mkstemp(p);
    unlink(p);
    char b[9000];
    memset(b, 'z', sizeof b);
    if (n && write(fd, b, n) != (ssize_t)n) puts("short write");
    printf("== %s len=%lld\n", tag, (long long)lseek(fd, 0, SEEK_END));
    probe(tag, fd, (long long)n);
    /* a read after SEEK_DATA / SEEK_HOLE continues from the new offset */
    if (n > 4) {
        lseek(fd, 2, SEEK_DATA);
        char c[4];
        ssize_t got = read(fd, c, 4);
        printf("%s read-after-DATA=%zd cur=%lld\n", tag, got, (long long)lseek(fd, 0, SEEK_CUR));
        lseek(fd, 0, SEEK_HOLE);
        got = read(fd, c, 4);
        printf("%s read-after-HOLE=%zd\n", tag, got);
    }
    close(fd);
}
int main(void) {
    regular("empty", 0);
    regular("one", 1);
    regular("18", 18);
    regular("4095", 4095);
    regular("4096", 4096);
    regular("4097", 4097);
    regular("9000", 9000);

    int pf[2];
    pipe(pf);
    printf("== pipe\n");
    sk("pipe-r", pf[0], 0, SEEK_DATA);
    sk("pipe-w", pf[1], 0, SEEK_HOLE);

    printf("== chardevs\n");
    int fd = open("/dev/urandom", O_RDONLY);
    sk("urandom", fd, 0, SEEK_DATA);
    sk("urandom", fd, 7, SEEK_HOLE);
    close(fd);
    fd = open("/dev/null", O_RDWR);
    sk("null", fd, 0, SEEK_DATA);
    sk("null", fd, 7, SEEK_HOLE);
    close(fd);

    printf("== misc\n");
    errno = 0;
    printf("badfd=%lld e=%d\n", (long long)lseek(99, 0, SEEK_DATA), errno);
    fd = open("/dev/null", O_RDWR);
    errno = 0;
    printf("whence5=%lld e=%d\n", (long long)lseek(fd, 0, 5), errno);
    close(fd);
    fd = open("/tmp", O_RDONLY | O_DIRECTORY);
    sk("tmpdir", fd, 0, SEEK_DATA);
    sk("tmpdir", fd, 0, SEEK_HOLE);
    close(fd);
    fd = open("/dev", O_RDONLY | O_DIRECTORY);
    printf("open(/dev,O_DIRECTORY) ok=%d\n", fd >= 0);
    sk("devdir", fd, 0, SEEK_DATA);
    struct stat st;
    printf("fstat(/dev) isdir=%d perm=%o\n", fstat(fd, &st) == 0 && S_ISDIR(st.st_mode), st.st_mode & 07777);
    close(fd);
    printf("stat(/dev) rc=%d isdir=%d perm=%o\n", stat("/dev", &st), S_ISDIR(st.st_mode), st.st_mode & 07777);
    errno = 0;
    printf("open(/dev,O_RDWR)=%d e=%d\n", open("/dev", O_RDWR), errno);

    printf("== /dev listing\n");
    DIR *d = opendir("/dev");
    int dot = 0, dotdot = 0, null = 0, urandom = 0;
    unsigned char t_null = 0, t_urandom = 0, t_dot = 0;
    struct dirent *e;
    while (d && (e = readdir(d))) {
        if (!strcmp(e->d_name, ".")) dot++, t_dot = e->d_type;
        if (!strcmp(e->d_name, "..")) dotdot++;
        if (!strcmp(e->d_name, "null")) null++, t_null = e->d_type;
        if (!strcmp(e->d_name, "urandom")) urandom++, t_urandom = e->d_type;
    }
    printf("dot=%d dotdot=%d null=%d urandom=%d types dot=%d null=%d urandom=%d\n", dot, dotdot, null, urandom, t_dot,
           t_null, t_urandom);
    /* open every entry the listing named, from the directory fd */
    if (d) {
        int dfd = dirfd(d);
        int u = openat(dfd, "urandom", O_RDONLY), n = openat(dfd, "null", O_WRONLY);
        char buf[8];
        printf("openat(dirfd,urandom) ok=%d read=%zd\n", u >= 0, read(u, buf, 8));
        printf("openat(dirfd,null) ok=%d write=%zd\n", n >= 0, write(n, "abc", 3));
        closedir(d);
    }
    return 0;
}
