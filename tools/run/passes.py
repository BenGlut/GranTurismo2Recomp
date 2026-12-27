#!/usr/bin/env python3
"""passes.py <pack made with --ai> <pack made without> <new folder>: which pictures of a pack have pass 1 only. The counters of the engine count them as HD like the others.
A picture that is the same, byte for byte, in both packs never had the AI. Writes docs/hd/pass1-only.txt (names: checksums, no game data) and <new folder>, the pack without those pictures, as links:
count the same scenes with it, what is missing then was drawn with pass 1 only (coverage.py --both <folder of those counts>).
A picture of several parts may have some of them by pass 1 only: such pictures are listed apart, with the share of their squares of 32 dots that are the same though something is drawn there."""
import filecmp, os, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, W + '/tools/assets')
import dualpass as d
from multiprocessing import Pool
SUB = 'gt2-texture-replacements'
def look(a):
    """(name, size, squares with something drawn, those that are the same)"""
    x, y, n = a
    if filecmp.cmp(x, y, False): return n, None, 1, 1
    w, h, c, p = d.read_png(x); w2, h2, c2, q = d.read_png(y); some = same = 0
    if (w, h, c) != (w2, h2, c2): return n, (w, h), 1, 0
    for v in range(0, h, 32):
        for u in range(0, w, 32):
            cut = lambda b: [b[(r * w + u) * c:(r * w + min(u + 32, w)) * c] for r in range(v, min(v + 32, h))]
            o = cut(p); s = min(u + 32, w) - u
            if all(line == o[0][:c] * s for line in o): continue          # one plain colour: nothing for the AI to do
            some += 1; same += o == cut(q)
    return n, (w, h), some, same
if __name__ == '__main__':
    ai, one, out = (os.path.abspath(p) for p in sys.argv[1:4]); names = sorted(n for n in os.listdir(f'{ai}/{SUB}') if n.endswith('.png'))
    lost = [n for n in names if not os.path.exists(f'{one}/{SUB}/{n}')]
    if lost: sys.exit(f'{len(lost)} pictures are not in {one}: the two packs come from different tools, {lost[:3]}')
    if os.path.exists(out): sys.exit(out + ' exists')
    with Pool(max(1, (os.cpu_count() or 2) // 2)) as pool: rows = list(pool.imap(look, [(f'{ai}/{SUB}/{n}', f'{one}/{SUB}/{n}', n) for n in names], 32))
    only = [r[0] for r in rows if r[1] is None]; part = [r for r in rows if r[1] and r[2] and r[3] / r[2] > .1]
    os.makedirs(f'{out}/{SUB}'); os.link(ai + '/Hashes.ini', out + '/Hashes.ini')
    for n in set(names) - set(only): os.link(f'{ai}/{SUB}/{n}', f'{out}/{SUB}/{n}')
    kind = lambda n: 'index' if n.endswith('-index.png') else 'palette'
    with open(W + '/docs/hd/pass1-only.txt', 'w') as f:
        print(f'{len(names)} pictures; {len(only)} with pass 1 only: {sum(kind(n) == "index" for n in only)} that follow every palette (T-index), {sum(kind(n) != "index" for n in only)} with their own (T-P)', file=f)
        alone = [n for n in only if kind(n) == 'index' and not any(m.startswith(n[:8]) and m not in only for m in names)]
        print(f'of the first kind, {len(alone)} belong to a picture that has no other drawing in the pack', file=f)
        print('\nwith their own palette, or the only drawing of their picture:', *sorted([n for n in only if kind(n) != 'index'] + alone), sep='\n', file=f)
        print('\npartly pass 1, name, share of the squares:', *(f'{r[0]} {100 * r[3] / r[2]:.0f} %' for r in sorted(part, key=lambda r: -r[3] / r[2])), sep='\n', file=f)
    print(open(W + '/docs/hd/pass1-only.txt').read()[:1500])
