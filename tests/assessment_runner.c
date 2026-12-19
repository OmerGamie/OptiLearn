/* Developer-only harness. Compile the exact listings used in the item bank. */
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

#include "../optilearn/items/bins.c"
#include "../optilearn/items/frames.c"
#include "../optilearn/items/levels.c"
#include "../optilearn/items/points.c"
#include "../optilearn/items/prices.c"
#include "../optilearn/items/samples.c"

enum { LIMIT = 8 };
enum source { SEPARATE, FIRST, LAST };
typedef void loop(uint32_t *, const uint32_t *, size_t);

struct task {
    const char *id;
    enum source cell;
    loop *original, *candidate;
};

static const struct task bank[] = {
    {"points-37-v1", SEPARATE, points_original, points_candidate},
    {"points-62-v1", FIRST, points_original, points_candidate},
    {"samples-18-v1", FIRST, samples_original, samples_candidate},
    {"samples-54-v1", SEPARATE, samples_original, samples_candidate},
    {"prices-v1", LAST, prices_original, prices_candidate},
    {"frames-v1", LAST, frames_original, frames_candidate},
    {"bins-v1", FIRST, bins_original, bins_candidate},
    {"levels-v1", FIRST, levels_original, levels_candidate},
};

struct memory {
    uint32_t array[LIMIT];
    uint32_t separate;
};

/* Pass storage by value and bind the source only inside this copy. */
static void run(loop *fn, enum source cell, struct memory state, size_t n) {
    const uint32_t *value = &state.separate;
    if (cell != SEPARATE)
        value = &state.array[cell == LAST && n > 0 ? n - 1 : 0];
    fn(state.array, value, n);
    for (size_t i = 0; i < n; ++i) {
        if (i > 0) putchar(' ');
        printf("%" PRIu32, state.array[i]);
    }
    putchar('\n');
}

static int number(const char *s, uint32_t *out) {
    size_t len = strlen(s);
    if (len < 1 || len > 2 || (len > 1 && s[0] == '0')) return 0;
    if (strspn(s, "0123456789") != len) return 0;
    *out = (uint32_t)(s[0] - '0');
    if (len == 2) *out = 10 * *out + (uint32_t)(s[1] - '0');
    return 1;
}

/* ID, separate scalar only when required, then 0..8 array elements. */
int main(int argc, char **argv) {
    if (argc < 2) return 2;
    const struct task *item = NULL;
    for (size_t i = 0; i < sizeof bank / sizeof bank[0]; ++i)
        if (strcmp(argv[1], bank[i].id) == 0) item = &bank[i];
    if (!item) return 2;

    struct memory initial = {0};
    int start = item->cell == SEPARATE ? 3 : 2;
    if (argc < start || argc > start + LIMIT) return 2;
    if (item->cell == SEPARATE && !number(argv[2], &initial.separate)) return 2;
    size_t n = (size_t)(argc - start);
    for (size_t i = 0; i < n; ++i)
        if (!number(argv[(size_t)start + i], &initial.array[i])) return 2;

    run(item->original, item->cell, initial, n);
    run(item->candidate, item->cell, initial, n);
    return 0;
}
