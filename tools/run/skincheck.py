#!/usr/bin/env python3
"""skincheck.py <disc 1 .cue> <pack> [car,...]: every car picture of a pack against the game's own, outside the game: in the colours of the car (two paints), the middle of every dot must keep a near colour.
Counts the squares of 16 x 16 dots where half of the dots are far off (80 levels in one colour), and stops with 1 if there is one. On 2026-12-27 it found the lamps of the night cars covered by the drawing of the day.
And counts the specks: dots with a colour where the game has none at all around, and the reverse (day and night, first paint); more than 3 in one picture is a fault too. Only where a shape of the car shows the picture: some cars keep an unused ground beside a lamp;
and not the few texels to which two cars with one picture give two palettes (tspnr and tsprr, 20 of 57,344): the picture follows the first."""
import os, struct, sys, zlib
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import dualpass as d, gt2_cars as c, gt2_vol as g
W, H = c.W, c.H; P = os.path.join(sys.argv[2], 'gt2-texture-replacements'); have = {f.lower(): f for f in os.listdir(P)}; only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
I = lambda b: int.from_bytes(b, 'little'); wide = lambda r, z: b''.join(bytes((v,)) * z for v in r)
def specks(px, part, pal, w, h, ch, hd, shown):
    """dots of the pack that are empty (or not) where no texel around is, in the texels that a shape of the car shows"""
    z = w // W; t = bytes(not v for v in pal[:256]); own = bytes(q << 4 | v for q, v in zip(part, px)).translate(t); n = 0
    for flip in (0, 1):
        e = own.translate(bytes((1, 0)) + bytes(254)) if flip else own; row = [b'\0' + e[y * W:(y + 1) * W] + b'\0' for y in range(H)]
        for y in range(1, H - 1):
            m = I(row[y - 1]) & I(row[y]) & I(row[y + 1]); m = (m & m << 8 & m >> 8).to_bytes(W + 3, 'little')[1:W + 1]
            m = bytes(v and s for v, s in zip(m, shown[y * W:(y + 1) * W]))
            if 1 not in m: continue
            m = I(wide(m, z)); p = I(wide(bytes(q << 4 for q in part[y * W:(y + 1) * W]), z))
            for k in range(z):
                s = (y * z + k) * w * ch; d2 = (p | I(hd[s:s + w * ch:ch])).to_bytes(w, 'little').translate(t); n += bin(m & (I(d2) if flip else I(d2) ^ I(b'\1' * w))).count('1')
    return n
disc = g.Disc(sys.argv[1]); seen = {}; first = {}; done = set(); bad = []; dots = []; files = 0
for e, m in (('.cdp.gz', '.cdo.gz'), ('.cnp.gz', '.cno.gz')):
    for f in sorted(disc.files):
        if not f.endswith(e) or only and f[7:-7] not in only: continue
        b = disc.read(f); data = b[c.SKIN:c.SKIN + W * H // 2]; name = '%08x-index.png' % zlib.crc32(data)
        if name not in have: continue
        if name not in seen: seen = {name: d.read_png(os.path.join(P, have[name]))} if len(seen) > 40 else {**seen, name: d.read_png(os.path.join(P, have[name]))}
        done.add(name); files += 1; w, h, ch, hd = seen[name]; z = w // W; model = disc.read(f[:-7] + m); part = c.parts(model); shown = bytes(v != 255 and p == q for v, p, q in zip(c.parts(model, True), part, first.setdefault(name, part))); px = [v for x in data for v in (x & 15, x >> 4)]; far = Counter()
        pals = [[d.c16(v) for v in struct.unpack_from('<256H', b, c.COLOURS + c.STEP * k)] for k in range(min(2, struct.unpack_from('<H', b)[0]))]
        n = specks(px, part, struct.unpack_from('<256H', b, c.COLOURS), w, h, ch, hd, shown); dots += [(n, f)] if n > 3 else []
        for y in range(H):
            for x in range(W):
                q = part[y * W + x] * 16; i = q + px[y * W + x]; at = [((y * z + z // 2 - k) * w + x * z + z // 2 - k) * ch for k in (0, 1)]
                if min(max(abs(s - t) for p in pals for s, t in zip(p[i], p[q + hd[o]])) for o in at) >= 80: far[x // 16 * 16, y // 16 * 16] += 1
        bad += [(n, f, name[:8], xy) for xy, n in far.items() if n >= 128]
print(files, 'skins of', len(done), 'car pictures checked;', len(bad), 'squares far from the original, in', len({q[2] for q in bad}), 'of them')
for q in sorted(bad, reverse=True)[:40]: print(*q)
print(sum(n for n, _ in dots), 'specks, in', len(dots), 'skins:', *sorted(dots, reverse=True)[:12])
sys.exit(1 if bad or dots or not done else 0)
