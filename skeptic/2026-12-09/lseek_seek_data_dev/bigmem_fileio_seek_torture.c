#define _GNU_SOURCE
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void) {
    /* 1. Big memory: 256 MiB anonymous mmap, sparse touch + madvise MADV_DONTNEED */
    size_t sz = 256UL * 1024 * 1024;
    uint8_t *big = mmap(NULL, sz, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (big == MAP_FAILED) {
        printf("big_mmap_fail=%d\n", errno);
        return 1;
    }
    big[0] = 0xAA;
    big[sz / 2] = 0x55;
    big[sz - 1] = 0x77;
    uint32_t sum1 = big[0] + big[sz / 2] + big[sz - 1];
    madvise(big + sz / 2, 4096, MADV_DONTNEED);
    uint32_t after_z = big[sz / 2];
    munmap(big, sz);

    /* 2. File I/O: open, write, ftruncate, lseek SEEK_END/SEEK_DATA/SEEK_HOLE, dup3, pread */
    char path[] = "/tmp/oz_io_XXXXXX";
    int fd = mkstemp(path);
    if (fd < 0) {
        printf("mkstemp_fail=%d\n", errno);
        return 1;
    }
    unlink(path);

    const char *msg = "OUNCE_CORE_IO_TEST";
    ssize_t wr = write(fd, msg, strlen(msg));
    int ft = ftruncate(fd, 65536);
    off_t end_off = lseek(fd, 0, SEEK_END);

    errno = 0;
    off_t data_off = lseek(fd, 0, SEEK_DATA);
    int data_err = data_off < 0 ? errno : 0;

    errno = 0;
    off_t hole_off = lseek(fd, 0, SEEK_HOLE);
    int hole_err = hole_off < 0 ? errno : 0;

    int fd2 = dup3(fd, 42, O_CLOEXEC);
    int fl = fcntl(fd2, F_GETFD);
    char buf[32] = {0};
    ssize_t pr = pread(fd2, buf, 18, 0);
    close(fd2);
    close(fd);

    /* 3. Directory listing: /dev */
    DIR *d = opendir("/dev");
    int has_urandom = 0;
    if (d) {
        struct dirent *ent;
        while ((ent = readdir(d)) != NULL) {
            if (strcmp(ent->d_name, "urandom") == 0) has_urandom = 1;
        }
        closedir(d);
    }

    printf("big=%u->%u wr=%zd ft=%d end=%lld data=%lld:%d hole=%lld:%d dup=%d clo=%d pread=%zd:%s dev=%d\n",
           sum1, after_z, wr, ft, (long long)end_off,
           (long long)data_off, data_err, (long long)hole_off, hole_err,
           fd2, (fl & FD_CLOEXEC) ? 1 : 0, pr, buf, has_urandom);
    return 0;
}
