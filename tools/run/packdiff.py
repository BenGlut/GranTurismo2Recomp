#!/usr/bin/env python3
"""packdiff.py <disc .cue> <old pack> <new pack>: which pictures are not the same in two HD packs, the car skins apart from everything else. Fails when anything but a car differs."""
import os, re, sys, zlib
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')]
import gt2_cars as c, gt2_vol as g
disc = g.Disc(sys.argv[1]); cars = {'%08x' % zlib.crc32(disc.read(f)[c.SKIN:c.SKIN + 256 * 224 // 2]) for f in disc.files if re.match(r'carobj/.*[.]c[dn]p[.]gz$', f)}
a, b = (os.path.join(p, 'gt2-texture-replacements') for p in sys.argv[2:4]); x, y = set(os.listdir(a)), set(os.listdir(b)); r = lambda *p: open(os.path.join(*p), 'rb').read(); wrong = 0
for name, mine in (('cars', lambda f: f[:8] in cars), ('all the rest', lambda f: f[:8] not in cars)):
    old, new = {f for f in x if mine(f)}, {f for f in y if mine(f)}; other = sorted(f for f in old & new if r(a, f) != r(b, f))
    print('%s: %d pictures in both, %d not the same; only in the old %d, only in the new %d' % (name, len(old & new), len(other), len(old - new), len(new - old)), *other[:8]); wrong = len(other) + len(old ^ new)
sys.exit(1 if wrong or not x or not y else 0)
