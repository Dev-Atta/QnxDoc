#include <stdio.h>
#include <unistd.h>
int main(void) {
    printf("crasher: running\n");
    fflush(stdout);
    sleep(5);
    int *p = 0;
    *p = 42;
    return 0;
}