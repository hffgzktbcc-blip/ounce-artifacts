#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>

static sigjmp_buf jb;
static void bus_handler(int sig) { siglongjmp(jb, sig); }

int main(void) {
    char path[] = "/tmp/oz_eof_XXXXXX";
    int fd = mkstemp(path);
    if (fd < 0) return 1;
    // Write 100 bytes (< 1 page); mapping 8192 bytes means page 2 (offset 4096) is past EOF -> SIGBUS on Linux!
    write(fd, "ABCD", 4);
    uint8_t *p = mmap(NULL, 8192, PROT_READ, MAP_SHARED, fd, 0);
    if (p == MAP_FAILED) { unlink(path); close(fd); return 2; }

    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = bus_handler;
    sigaction(SIGBUS, &sa, NULL);

    int r = sigsetjmp(jb, 1);
    uint8_t v = 0;
    if (r == 0) {
        v = *(volatile uint8_t *)(p + 4096);
    }
    munmap(p, 8192);
    close(fd);
    unlink(path);
    printf("sigbus=%d val=%u\n", r, v);
    return 0;
}
