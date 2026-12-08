#define _GNU_SOURCE
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static uint8_t alt_stack[65536] __attribute__((aligned(16)));
static volatile sig_atomic_t got_sig = 0;
static volatile int on_alt = 0;
static volatile pid_t sig_pid = 0;

static void sig_h(int sig, siginfo_t *si, void *uctx) {
    (void)uctx;
    volatile uint8_t local_var = 1;
    uintptr_t sp = (uintptr_t)&local_var;
    uintptr_t base = (uintptr_t)alt_stack;
    on_alt = (sp >= base && sp < base + sizeof(alt_stack)) ? 1 : 0;
    got_sig = sig;
    sig_pid = si->si_pid;
}

int main(void) {
    stack_t ss = { .ss_sp = alt_stack, .ss_flags = 0, .ss_size = sizeof(alt_stack) };
    if (sigaltstack(&ss, NULL) != 0) return 1;

    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = sig_h;
    sa.sa_flags = SA_SIGINFO | SA_ONSTACK | SA_RESETHAND;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGUSR1, &sa, NULL);

    pid_t me = getpid();
    int kr = kill(me, SIGUSR1);
    printf("kill=%d sig=%d on_alt=%d pid_match=%d\n",
           kr, (int)got_sig, on_alt, (sig_pid == me));
    return 0;
}
