#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>

static sigjmp_buf jb;
static void handler(int sig) {
    siglongjmp(jb, 100 + sig);
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = handler;
    sigaction(SIGILL, &sa, NULL);
    sigaction(SIGTRAP, &sa, NULL);

    int r1 = sigsetjmp(jb, 1);
    if (r1 == 0) __asm__ volatile("udf #0");

    int r2 = sigsetjmp(jb, 1);
    if (r2 == 0) __asm__ volatile("brk #0");

    printf("sigill=%d sigtrap=%d\n", r1, r2);
    return 0;
}
