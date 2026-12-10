#include <stdio.h>
#include <stdint.h>
static uint64_t buf[512];
int main(void){
    register uint64_t *x1 __asm__("x1") = buf + 128;
    puts("before"); fflush(stdout);
    __asm__ volatile(".inst WORD" : "+r"(x1) :: "x2", "x3", "memory");
    puts("the word ran"); return 0;
}
