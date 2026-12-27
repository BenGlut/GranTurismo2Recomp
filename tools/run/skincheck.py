#!/usr/bin/env python3
"""skincheck.py <disc 1 .cue> <pack> [car,...]: every car picture of a pack against the game's own, outside the game: in the colours of the car (two paints), the middle of every dot must keep a near colour.
Counts the squares of 16 x 16 dots where half of the dots are far off (80 levels in one colour), and stops with 1 if there is one. On 2026-12-27 it found the lamps of the night cars covered by the drawing of the day."""
import os, struct, sys, zlib
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import dualpass as d, gt2_cars as c, gt2_vol as g
W, H = c.W, c.H; P = os.path.join(sys.argv[2], 'gt2-texture-replacements'); have = {f.lower(): f for f in os.listdir(P)}; only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
disc = g.Disc(sys.argv[1]); done = set(); bad = []
for e, m in (('.cdp.gz', '.cdo.gz'), ('.cnp.gz', '.cno.gz')):
    for f in sorted(disc.files):
        if not f.endswith(e) or only and f[7:-7] not in only: continue
        b = disc.read(f); data = b[c.SKIN:c.SKIN + W * H // 2]; name = '%08x-index.png' % zlib.crc32(data)
        if name not in have or name in done: continue
        done.add(name); w, h, ch, hd = d.read_png(os.path.join(P, have[name])); z = w // W; part = c.parts(disc.read(f[:-7] + m)); px = [v for x in data for v in (x & 15, x >> 4)]; far = Counter()
        pals = [[d.c16(v) for v in struct.unpack_from('<256H', b, c.COLOURS + c.STEP * k)] for k in range(min(2, struct.unpack_from('<H', b)[0]))]
        for y in range(H):
            for x in range(W):
                q = part[y * W + x] * 16; i = q + px[y * W + x]; at = [((y * z + z // 2 - k) * w + x * z + z // 2 - k) * ch for k in (0, 1)]
                if min(max(abs(s - t) for p in pals for s, t in zip(p[i], p[q + hd[o]])) for o in at) >= 80: far[x // 16 * 16, y // 16 * 16] += 1
        bad += [(n, f, name[:8], xy) for xy, n in far.items() if n >= 128]
print(len(done), 'car pictures checked;', len(bad), 'squares far from the original, in', len({q[2] for q in bad}), 'of them')
for q in sorted(bad, reverse=True)[:40]: print(*q)
sys.exit(1 if bad or not done else 0)
