#define _GNU_SOURCE

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <string.h>

#define ITERATIONS 10000
#define WORK 1000

volatile uint64_t sink = 0;

uint64_t get_time_ns(void) {
    struct timespec ts;

    clock_gettime(CLOCK_MONOTONIC_RAW, &ts);

    return (uint64_t)ts.tv_sec * 1000000000ULL
         + (uint64_t)ts.tv_nsec;
}

void do_work(unsigned int count) {
    uint64_t value = 1;

    for (unsigned int i = 0; i < count; i++) {
        value = value * 1664525ULL + 1013904223ULL;
    }

    sink ^= value;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <leaky|control> <seed>\n", argv[0]);
        return 1;
    }

    int leaky;

    if (strcmp(argv[1], "leaky") == 0) {
        leaky = 1;
    } else if (strcmp(argv[1], "control") == 0) {
        leaky = 0;
    } else {
        fprintf(stderr, "Mode must be leaky or control\n");
        return 1;
    }

    char *endptr;
    unsigned long seed = strtoul(argv[2], &endptr, 10);

    if (*argv[2] == '\0' || *endptr != '\0' || seed > 4294967295UL) {
        fprintf(stderr, "Invalid seed\n");
        return 1;
    }

    srand((unsigned int)seed);

    fprintf(stderr, "Mode: %s | Seed: %lu\n", argv[1], seed);

    for (int i = 0; i < ITERATIONS; i++) {
        int secret_class = rand() % 2;

        uint64_t start = get_time_ns();

        if (leaky) {
            do_work(WORK);

            if (secret_class == 1) {
                do_work(WORK);
            }
        } else {
            do_work(WORK);
            do_work(WORK);
        }

        uint64_t end = get_time_ns();

        printf("%d,%llu\n",
               secret_class,
               (unsigned long long)(end - start));
    }

    return 0;
}

