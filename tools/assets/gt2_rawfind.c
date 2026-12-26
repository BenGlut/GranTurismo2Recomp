/* gt2_rawfind: which files hold a picture that has no header? stdin: "n\n", n lines "crc length", then for each file "name length\n" and its bytes.
 * The CRC-32 of a window of a fixed length is moved on byte by byte, so every position of every file is tried. Prints: crc length name offset. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint32_t T[256];
static uint32_t zeros(uint32_t r, size_t n) { while (n--) r = T[r & 255] ^ (r >> 8); return r; }
int main(void) {
    for (uint32_t i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320u ^ (c >> 1) : c >> 1; T[i] = c; }
    int n; if (scanf("%d", &n) != 1) return 2;
    uint32_t *crc = calloc(n, 4), *len = calloc(n, 4); int groups = 0;
    for (int i = 0; i < n; i++) if (scanf("%x %u", &crc[i], &len[i]) != 2) return 2;             /* sorted by length */
    static uint32_t out[256][256], end[256]; static int from[257]; uint32_t L[256];
    for (int i = 0; i < n; i++) if (!i || len[i] != len[i - 1]) {
        if (groups == 256) return 3;
        L[groups] = len[i]; from[groups] = i;
        /* register after L bytes from 0 = xor of what each byte leaves; from FFFFFFFF it differs by end[] */
        for (int b = 0; b < 256; b++) out[groups][b] = zeros(T[b], len[i] - 1);
        end[groups] = zeros(0xFFFFFFFFu, len[i]) ^ 0xFFFFFFFFu; groups++;
    }
    from[groups] = n; char name[512]; size_t size;
    while (scanf(" %511s %zu", name, &size) == 2) {
        getchar(); uint8_t *d = malloc(size + 1); if (fread(d, 1, size, stdin) != size) return 4;
        for (int g = 0; g < groups; g++) {
            if (size < L[g]) continue;
            uint32_t r = 0, e = end[g]; size_t l = L[g]; int a = from[g], z = from[g + 1];
            for (size_t i = 0; i < size; i++) {
                /* r: register of the last l bytes, started at 0 */
                r = T[(r ^ d[i]) & 255] ^ (r >> 8);
                if (i + 1 >= l) { uint32_t c = r ^ e; for (int k = a; k < z; k++) if (c == crc[k]) printf("%08x %zu %s %zu\n", c, l, name, i + 1 - l); }
                if (i + 1 >= l) r ^= out[g][d[i + 1 - l]];                                       /* the oldest byte leaves before the next one comes */
            }
        }
        free(d);
    }
    return 0;
}
