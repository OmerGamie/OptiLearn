#include <stddef.h>
#include <stdint.h>

void levels_original(uint32_t *levels, const uint32_t *lift, size_t n) {
    for (size_t k = n; k > 0; --k)
        levels[k - 1] += *lift;
}

void levels_candidate(uint32_t *levels, const uint32_t *lift, size_t n) {
    if (n == 0) return;
    const uint32_t saved = *lift;
    for (size_t k = n; k > 0; --k)
        levels[k - 1] += saved;
}
