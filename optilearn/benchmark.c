#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef void kernel(uint32_t *, const uint32_t *, size_t);
extern kernel original, candidate;

enum { N = 16384, PAIRS = 20, MAX_CALLS = 65536 };
static uint32_t buffers[2][N];
static kernel *const functions[] = {original, candidate};

struct sample {
    uint64_t ns, checksum;
};

static uint64_t nanoseconds(struct timespec t) {
    return (uint64_t)t.tv_sec * UINT64_C(1000000000) + (uint64_t)t.tv_nsec;
}

static uint64_t now(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t) != 0) exit(1);
    return nanoseconds(t);
}

static uint32_t initial(uint32_t i) {
    return (17u * i + 2u) % 100u;
}

static struct sample batch(int variant, unsigned calls, int timed) {
    kernel *run = functions[variant];
    uint32_t *out = buffers[variant];
    const uint32_t factor = 2;
    for (uint32_t i = 0; i < N; ++i) out[i] = initial(i);

    // External calls in a separate translation unit, with LTO disabled.
    uint64_t start = timed ? now() : 0;
    for (unsigned j = 0; j < calls; ++j) run(out, &factor, N);
    uint64_t end = timed ? now() : 0;

    if (end < start) exit(1);
    uint64_t checksum = 0;
    for (uint32_t i = 0; i < N; ++i) {
        if (out[i] != initial(i) + 2u * calls) exit(1);
        checksum += out[i];
    }
    return (struct sample){end - start, checksum};
}

int main(int argc, char **argv) {
    if (argc != 2 || strcmp(argv[1], "A") != 0) return 2;
    struct timespec resolution;
    if (clock_getres(CLOCK_MONOTONIC, &resolution) != 0) return 1;

    // Check the optimised functions on the entire input before any timing.
    for (int v = 0; v < 2; ++v) batch(v, 1, 0);
    for (int v = 0; v < 2; ++v) batch(v, 256, 0);

    unsigned calls = 256;
    for (;;) {
        uint64_t a = batch(0, calls, 1).ns;
        uint64_t b = batch(1, calls, 1).ns;
        if ((a >= 5000000 && b >= 5000000) || calls == MAX_CALLS) break;
        calls *= 2;
    }

    struct sample pairs[PAIRS][2];
    for (int i = 0; i < PAIRS; ++i) {
        int first = i % 2;
        pairs[i][first] = batch(first, calls, 1);
        pairs[i][1 - first] = batch(1 - first, calls, 1);
    }
    printf("%d %u %" PRIu64 "\n", N, calls, nanoseconds(resolution));
    for (int i = 0; i < PAIRS; ++i) {
        struct sample *p = pairs[i];
        printf("%d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
               i % 2, p[0].ns, p[1].ns, p[0].checksum, p[1].checksum);
    }
    return 0;
}
