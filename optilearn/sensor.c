#include <stddef.h>
#include <stdint.h>

void original(uint32_t *out, const uint32_t *factor, size_t n) {
    for (size_t i = 0; i < n; ++i)
        out[i] = out[i] + *factor;
}

void candidate(uint32_t *out, const uint32_t *factor, size_t n) {
    if (n == 0) return;
    const uint32_t cached = *factor;
    for (size_t i = 0; i < n; ++i)
        out[i] = out[i] + cached;
}
