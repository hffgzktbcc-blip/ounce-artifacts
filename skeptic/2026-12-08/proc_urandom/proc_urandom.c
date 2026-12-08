#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/random.h>

int main(void) {
    uint8_t buf[16] = {0};
    ssize_t gr = getrandom(buf, sizeof(buf), 0);
    int ufd = open("/dev/urandom", O_RDONLY);
    uint8_t ubuf[16] = {0};
    ssize_t ur = (ufd >= 0) ? read(ufd, ubuf, sizeof(ubuf)) : -1;
    if (ufd >= 0) close(ufd);

    char exe[256] = {0};
    ssize_t rl = readlink("/proc/self/exe", exe, sizeof(exe) - 1);

    printf("getrandom=%zd urandom=%zd readlink_exe=%zd\n", gr, ur, rl);
    return (gr == 16 && ur == 16 && rl > 0) ? 0 : 1;
}
