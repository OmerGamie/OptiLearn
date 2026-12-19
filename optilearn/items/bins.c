#include <stddef.h>
#include <stdint.h>

void bins_original(uint32_t *bins, const uint32_t *extra, size_t n) {
    for (size_t k = 1; k <= n; ++k)
        bins[k - 1] += *extra;
}

void bins_candidate(uint32_t *bins, const uint32_t *extra, size_t n) {
    if (n == 0) return;
    const uint32_t saved = *extra;
    for (size_t k = 1; k <= n; ++k)
        bins[k - 1] += saved;
}
