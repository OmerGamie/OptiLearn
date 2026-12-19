#include <stddef.h>
#include <stdint.h>

void prices_original(uint32_t *prices, const uint32_t *fee, size_t n) {
    size_t i = 0;
    while (i < n) {
        prices[i] += *fee;
        ++i;
    }
}

void prices_candidate(uint32_t *prices, const uint32_t *fee, size_t n) {
    if (n == 0) return;
    const uint32_t saved = *fee;
    size_t i = 0;
    while (i < n) {
        prices[i] += saved;
        ++i;
    }
}
