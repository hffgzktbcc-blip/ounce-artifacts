#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <dirent.h>
#include <sys/stat.h>
#include <sys/mman.h>

int main(void) {
    char dir[] = "/tmp/oz_io_XXXXXX";
    if (!mkdtemp(dir)) { perror("mkdtemp"); return 1; }

    char p1[256], p2[256];
    snprintf(p1, sizeof(p1), "%s/a.bin", dir);
    snprintf(p2, sizeof(p2), "%s/b.bin", dir);

    int fd = open(p1, O_CREAT | O_RDWR | O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return 2; }
    const char *msg = "HELLO_OUNCE_WORLD";
    if (write(fd, msg, 17) != 17) return 3;
    if (pwrite(fd, "1234", 4, 6) != 4) return 4;
    char buf[32] = {0};
    if (pread(fd, buf, 17, 0) != 17) return 5;

    // mmap MAP_SHARED writeback
    ftruncate(fd, 4096);
    char *mp = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (mp == MAP_FAILED) { perror("mmap"); return 6; }
    mp[17] = '!';
    mp[18] = '\0';
    munmap(mp, 4096);
    close(fd);

    rename(p1, p2);
    struct stat st;
    if (stat(p2, &st) != 0 || st.st_size != 4096) return 7;

    fd = open(p2, O_RDONLY);
    char r2[32] = {0};
    read(fd, r2, 18);
    close(fd);

    // Pipe + dup2 test
    int pfds[2];
    if (pipe(pfds) != 0) return 8;
    write(pfds[1], "PIPE_OK", 7);
    close(pfds[1]);
    char pbuf[16] = {0};
    read(pfds[0], pbuf, 7);
    close(pfds[0]);

    // readdir (getdents64)
    DIR *d = opendir(dir);
    int found_b = 0;
    struct dirent *de;
    while ((de = readdir(d)) != NULL) {
        if (strcmp(de->d_name, "b.bin") == 0) found_b = 1;
    }
    closedir(d);

    unlink(p2);
    rmdir(dir);
    printf("buf=%s r2=%s pipe=%s found_b=%d\n", buf, r2, pbuf, found_b);
    return 0;
}
