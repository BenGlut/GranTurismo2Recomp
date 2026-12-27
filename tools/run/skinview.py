#!/usr/bin/env python3
"""skinview.py <disc 1 .cue> <out.png> <car,...> <pack> [<pack>...]: to look at with your own eyes. One line for each car by day, then by night: the skin in its first paint as the game holds it, then from each pack.
The two are the same size. Contains no game data; what it writes does: keep it on this computer."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import dualpass as d, gt2_cars as c, gt2_vol as g
W, H, Z = c.W, c.H, 2; disc = g.Disc(sys.argv[1]); lines = []; BACK = bytes((90, 0, 90, 255))
def show(pal, part, entry): return b''.join(BACK if not pal[part[i] * 16 + e] else d.c16(pal[part[i] * 16 + e]) for i, e in entry)
for car in sys.argv[3].split(','):
    for e, m in (('.cdp.gz', '.cdo.gz'), ('.cnp.gz', '.cno.gz')):
        b = disc.read('carobj/' + car + e); data = b[c.SKIN:c.SKIN + W * H // 2]; part = c.parts(disc.read('carobj/' + car + m)); px = [v for x in data for v in (x & 15, x >> 4)]; pal = struct.unpack_from('<256H', b, c.COLOURS)
        views = [[show(pal, part, ((y * W + x // Z, px[y * W + x // Z]) for x in range(W * Z))) for y in range(H) for _ in range(Z)]]
        for pack in sys.argv[4:]:
            w, h, ch, hd = d.read_png(os.path.join(pack, 'gt2-texture-replacements', '%08x-index.png' % zlib.crc32(data))); s = w // (W * Z)
            views.append([show(pal, part, ((y // Z * W + x // Z, hd[(y * s * w + x * s) * ch]) for x in range(W * Z))) for y in range(H * Z)])
        lines += [b''.join(v) for v in zip(*views)]
d.png(sys.argv[2], W * Z * len(sys.argv[4:]) + W * Z, len(lines), b''.join(lines))
