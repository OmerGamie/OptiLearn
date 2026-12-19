#include <stddef.h>
#include <stdint.h>

void points_original(uint32_t *points, const uint32_t *bonus, size_t n) {
    for (size_t i = 0; i < n; ++i)
        points[i] += *bonus;
}

void points_candidate(uint32_t *points, const uint32_t *bonus, size_t n) {
    if (n == 0) return;
    const uint32_t saved = *bonus;
    for (size_t i = 0; i < n; ++i)
        points[i] += saved;
}
