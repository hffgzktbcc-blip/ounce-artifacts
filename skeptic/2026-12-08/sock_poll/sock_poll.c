#include <stdio.h>
#include <unistd.h>
#include <poll.h>
#include <sys/socket.h>

int main(void) {
    int sv[2];
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, sv) != 0) { perror("socketpair"); return 2; }
    if (dup2(sv[1], 17) != 17) { perror("dup2"); return 3; }
    write(17, "SOCK_OK", 7);
    struct pollfd pfd = { .fd = sv[0], .events = POLLIN, .revents = 0 };
    int pr = poll(&pfd, 1, 100);
    char sbuf[16] = {0};
    if (pr == 1 && (pfd.revents & POLLIN)) read(sv[0], sbuf, 7);
    close(sv[0]); close(sv[1]); close(17);
    printf("poll=%d s=%s\n", pr, sbuf);
    return 0;
}
