#!/usr/bin/env python3
"""joints.py <disc.cue> <pack> <course>: do the course's pictures of a pack still meet at their borders? Study of gt2_hdpack.py, prints figures only.
Two things are measured, in levels of 0 to 255. "border": how far the colour of each border texel (the average of its 4 x 4 pixels) has moved from the disc's. A border that moved differs from its
neighbour's, whichever that is. "repeat": the step between the last and the first column (row) of one picture, for those that the disc drew to be laid side by side, before and after."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gt2_hdpack as p, gt2_vol as g
from dualpass import read_png, c16
items = [(n, t) for n, t, _ in p.collect(g.Disc(sys.argv[1]), [sys.argv[3]])]; own = {t.data for t in g.pictures(g.Disc(sys.argv[1]).read('crsobj/%s.trp.gz' % sys.argv[3]))}
moved = []; steps = []
for name, t in items:
    if t.data not in own: continue
    W, H, c, b = read_png(os.path.join(sys.argv[2], p.IMAGES, name)); w, h = t.w * 4, t.h; px = [c16(t.pal[v]) for q in t.data for v in (q & 15, q >> 4)]
    if not all(v[3] for v in px) or W != w * 4: continue                                 # with holes: a tree, a fence, which has no neighbour
    def texel(x, y, B=b, W=W, c=c): return [sum(B[((y * 4 + j) * W + x * 4 + i) * c + k] for j in range(4) for i in range(4)) / 16 for k in range(3)]
    def pixel(x, y): return b[(y * W + x) * c:(y * W + x) * c + 3]
    d = lambda p, q: sum(abs(m - n) for m, n in zip(p, q)) / 3
    lines = [[(0, y) for y in range(h)], [(w - 1, y) for y in range(h)], [(x, 0) for x in range(w)], [(x, h - 1) for x in range(w)]]
    m = [sum(d(texel(*q), px[q[1] * w + q[0]]) for q in l) / len(l) for l in lines]
    shift = [max(abs(sum(texel(*q)[k] - px[q[1] * w + q[0]][k] for q in l) / len(l)) for k in range(3)) for l in lines]
    moved.append((max(shift), max(m), name, w, h))
    for side, n in (('across', h), ('down', w)):
        at = (lambda i, j: px[i * w + j]) if side == 'across' else (lambda i, j: px[j * w + i]); L = w if side == 'across' else h
        joint = sum(d(at(i, L - 1), at(i, 0)) for i in range(n)) / n; usual = sum(d(at(i, j), at(i, j + 1)) for i in range(n) for j in range(L - 1)) / n / (L - 1)
        if joint < 1.3 * usual + 1:                                                       # its two ends fit as well as any two texels inside: drawn to repeat
            get = (lambda i, j: pixel(j, i)) if side == 'across' else (lambda i, j: pixel(i, j)); N = n * 4; Q = (L - 1 if joint < .3 * usual else L) * 4      # the last line, when it is the first one again, is not shown
            after = sum(d(get(i, Q - 1), get(i, 0)) for i in range(N)) / N; inside = sum(d(get(i, j), get(i, j + 1)) for i in range(N) for j in range(0, Q - 1, 3)) / N / len(range(0, Q - 1, 3))
            steps.append((after / max(inside, .5), joint, usual, after, inside, name, side))
moved.sort(reverse=True); steps.sort(reverse=True); mid = lambda l: sorted(l)[len(l) // 2]
print(len(moved), 'full pictures. Average colour of a whole border moved by: middle %.1f, worst %.1f' % (mid([m[0] for m in moved]), moved[0][0])); print('one border texel moved by: middle %.1f, worst %.1f' % (mid([m[1] for m in moved]), max(m[1] for m in moved)))
print('worst borders:', *['%s %dx%d %.1f' % (m[2], m[3], m[4], m[0]) for m in moved[:6]], sep='\n   ')
if steps: print(len(steps), 'repeats. Step at the joint against the usual step beside it: on the disc %.1f / %.1f, in the pack %.1f / %.1f (middle values)' % tuple(mid([s[k] for s in steps]) for k in (1, 2, 3, 4))); print('worst repeats:', *['%s %s: disc %.1f / %.1f, pack %.1f / %.1f' % (s[5], s[6], *s[1:5]) for s in steps[:6]], sep='\n   ')
# two different pictures of the same height that lie side by side: the step where the second follows the first
arts = {n: a for n, _, a in p.collect(g.Disc(sys.argv[1]), [sys.argv[3]])}; col = lambda a, x: a.px[x::a.w]; out = []; pic = {n: read_png(os.path.join(sys.argv[2], p.IMAGES, n)) for n, t in items if t.data in own}
for n in pic:
    a = arts[n]
    for m in pic:
        b = arts[m]; k = a.near[1]
        if m == n or b.h != a.h or not k or b.w < 3 or all(c for c in a.px) is False: continue
        cut = 1 if k[0] == col(b, 1) else 0 if k[0] == col(b, 0) else None
        if cut is None: continue
        (W, H, c, x), (V, _, e, y) = pic[n], pic[m]; q = W - 4 * cut - 1; at = lambda B, W, c, i, r: B[(r * W + i) * c:(r * W + i) * c + 3]
        d = lambda u, v: sum(abs(i - j) for i, j in zip(u, v)) / 3
        out.append((sum(d(at(x, W, c, q, r), at(y, V, e, 0, r)) for r in range(H)) / H, sum(d(at(x, W, c, i, r), at(x, W, c, i + 1, r)) for r in range(H) for i in range(q - 8, q)) / H / 8, n, m))
out.sort(reverse=True)
for o in out[:12]: print('step at the joint %.1f, usual beside it %.1f: %s then %s' % o)
