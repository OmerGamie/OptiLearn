#include <stddef.h>
#include <stdint.h>

void frames_original(uint32_t *frames, const uint32_t *delay, size_t n) {
    size_t i = n;
    while (i > 0) {
        --i;
        frames[i] += *delay;
    }
}

void frames_candidate(uint32_t *frames, const uint32_t *delay, size_t n) {
    if (n == 0) return;
    const uint32_t saved = *delay;
    size_t i = n;
    while (i > 0) {
        --i;
        frames[i] += saved;
    }
}
