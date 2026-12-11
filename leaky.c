#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(void) {
    int mb = 0;
    while (1) {
        if (mb < 150) {
            char *p = malloc(1024 * 1024);
            if (p) { memset(p, 1, 1024 * 1024); mb++; }
        }
        usleep(200000);
    }
    return 0;
}