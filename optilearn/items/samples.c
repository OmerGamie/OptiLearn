#include <stddef.h>
#include <stdint.h>

void samples_original(uint32_t *samples, const uint32_t *trim, size_t n) {
    for (size_t i = 0; i < n; ++i)
        samples[i] += *trim + 1;
}

void samples_candidate(uint32_t *samples, const uint32_t *trim, size_t n) {
    if (n == 0) return;
    const uint32_t saved = *trim;
    for (size_t i = 0; i < n; ++i)
        samples[i] += saved + 1;
}
