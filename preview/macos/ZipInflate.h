#include <stdint.h>
#include <stddef.h>
int boncuk_inflate(const uint8_t *src, size_t src_count, uint8_t *dst, size_t dst_count);
uint32_t boncuk_crc(const uint8_t *src, size_t count);

double boncuk_cpu_seconds(void);
uint64_t boncuk_peak_rss(void);
