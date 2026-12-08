#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>

static int pfds[2];

static void *writer_thread(void *arg) {
    (void)arg;
    // Small sleep via spin so reader definitely calls read() first on empty pipe
    for (volatile int i = 0; i < 2000000; i++) {}
    const char *msg = "BLOCK_PIPE_OK";
    write(pfds[1], msg, strlen(msg));
    close(pfds[1]);
    return NULL;
}

int main(void) {
    if (pipe(pfds) != 0) { perror("pipe"); return 1; }
    pthread_t th;
    pthread_create(&th, NULL, writer_thread, NULL);
    char buf[32] = {0};
    ssize_t n = read(pfds[0], buf, sizeof(buf) - 1);
    pthread_join(th, NULL);
    close(pfds[0]);
    printf("read_n=%zd buf=%s\n", n, buf);
    return (n > 0) ? 0 : 2;
}
