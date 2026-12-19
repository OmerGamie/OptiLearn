/* Correctness checks only. Link the same sensor.c shown in the lab. */
#include <inttypes.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

typedef void loop_fn(uint32_t *, const uint32_t *, size_t);
extern loop_fn original, candidate;

enum { LIMIT = 8 };

struct memory {
    uint32_t out[LIMIT];
    uint32_t separate;
};

struct input {
    struct memory initial;
    bool shared;
    size_t n;
};

/* Canonical decimal, 0..99. Reject signs, padding and trailing bytes. */
static bool number(const char *s, uint32_t *value) {
    if (s[0] < '0' || s[0] > '9') return false;
    *value = (uint32_t)(s[0] - '0');
    if (!s[1]) return true;
    if (!*value || s[1] < '0' || s[1] > '9' || s[2]) return false;
    *value = *value * 10 + (uint32_t)(s[1] - '0');
    return true;
}

static bool parse(int argc, char **argv, struct input *input) {
    uint32_t n;
    if (argc < 3 || !number(argv[2], &n) || n > LIMIT) return false;
    input->n = n;
    input->shared = strcmp(argv[1], "B") == 0;
    if (!input->shared && strcmp(argv[1], "A") != 0) return false;
    int start = input->shared ? 3 : 4;
    if (argc != start + (int)n) return false;
    if (!input->shared && !number(argv[3], &input->initial.separate)) return false;
    for (size_t i = 0; i < n; ++i)
        if (!number(argv[start + (int)i], &input->initial.out[i])) return false;
    return true;
}

static void array(const struct memory *state, size_t n) {
    for (size_t i = 0; i < n; ++i) printf(" %" PRIu32, state->out[i]);
}

static const uint32_t *factor(const struct input *input, const struct memory *state) {
    return input->shared ? &state->out[0] : &state->separate;
}

/* n only controls the loop bound and the empty guard. Replaying each
   prefix from scratch exposes every state without editing either loop. */
static void run(const struct input *input, loop_fn *loop, struct memory *state) {
    const bool caching = loop == candidate;
    *state = input->initial;
    loop(state->out, factor(input, state), 0);
    uint32_t cached = 0;
    printf("%s ", caching ? "candidate" : "original");
    if (caching && input->n) {
        cached = *factor(input, state);
        printf("%" PRIu32 "\n", cached);
    } else {
        puts("-");
    }
    for (size_t i = 0; i < input->n; ++i) {
        uint32_t addend = caching ? cached : *factor(input, state);
        printf("%zu %s %" PRIu32, i, caching ? "cached" : "*factor", addend);
        array(state, input->n);
        *state = input->initial;
        loop(state->out, factor(input, state), i + 1);
        array(state, input->n);
        putchar('\n');
    }
    printf("output");
    array(state, input->n);
    putchar('\n');
}

int main(int argc, char **argv) {
    struct input input = {0};
    if (!parse(argc, argv, &input)) {
        fputs("Expected A n factor [readings...] or B n [readings...], "
              "n = 0..8 and values = 0..99.\n", stderr);
        return 2;
    }
    struct memory left, right;
    run(&input, original, &left);
    run(&input, candidate, &right);
    for (size_t i = 0; i < input.n; ++i) {
        if (left.out[i] != right.out[i]) {
            printf("first %zu\n", i);
            return 0;
        }
    }
    puts("first -");
    return 0;
}
