"""gt2_cars.py - the skins of the cars: which of its 16 palettes each dot takes, and which skins are nearly the same drawing. Used by gt2_hdpack.py. Contains no game data.

carobj/NAME.cdp.gz (day) and .cnp.gz (night): number of colours, then at 32 + 576 * n the 16 palettes of 16 colours of each, and at 17312 the skin, 256 x 224 dots of 4 bits.
carobj/NAME.cdo.gz and .cno.gz: the models. Each textured shape names its corners on the skin and its palette, so the model says which palette each dot of the skin takes."""
import collections, struct
W, H, SKIN, COLOURS, STEP = 256, 224, 17312, 32, 576
SQUARE = 16      # skins are compared in squares of 16 dots: 224 of them
SHARE = 28       # a skin with at most 28 squares of its own is an earlier skin and these squares

def shapes(b):
    """model -> (palette 0 to 15, corners on the skin) of every textured shape, for every level of detail"""
    n = struct.unpack_from('<H', b, 0x868)[0]; at = 0x884
    for _ in range(n):
        t, q = struct.unpack_from('<2H', b, at + 12); off = struct.unpack_from('<9I', b, at + 0x14)
        for start, count, four in ((off[7], t, 0), (off[8], q, 1)):
            for i in range(count):
                r = b[at + start + 28 * i + 16:at + start + 28 * i + 28]; c = r[2] | r[3] << 8; yield (c >> 6 & 3) * 4 + (c & 3), ((r[0], r[1]), (r[4], r[5]), (r[8], r[9])) + (((r[10], r[11]),) if four else ())
        at += off[8] + 28 * q

def parts(b):
    """model -> for each dot of the skin, its palette. A dot that no shape shows takes the one of a dot beside it"""
    row = [bytearray(b'\xff' * W) for _ in range(H)]
    for c, p in shapes(b):
        ys = [y for _, y in p]
        for y in range(min(ys), min(max(ys) + 1, H)):
            xs = []
            for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
                if y0 == y1: xs += [x0, x1] if y == y0 else []
                elif min(y0, y1) <= y <= max(y0, y1): xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            a, z = int(min(xs)), min(int(-(-max(xs) // 1)) + 1, W); old = row[y][a:z]; row[y][a:z] = bytes(c if v == 255 else v for v in old) if any(v != 255 for v in old) else bytes([c]) * (z - a)
    for r in row:                                                         # along the line, then from the line beside
        k = next((v for v in r if v != 255), 255)
        for x in range(W):
            if r[x] == 255: r[x] = k
            else: k = r[x]
    for order in (range(1, H), range(H - 2, -1, -1)):
        for y in order:
            if row[y][0] == 255: row[y][:] = row[y - 1 if order.step > 0 else y + 1]
    return b''.join(bytes(0 if v == 255 else v for v in r) for r in row)

def clear(pal, use, memo):
    """how well the colours that a skin uses can be told apart in this set of palettes: higher is better"""
    s = 0
    for q, mask in use:
        own = pal[q * 16:q * 16 + 16]; k = own, mask
        if k not in memo:
            rgb = [(c & 31, c >> 5 & 31, c >> 10 & 31) for i, c in enumerate(own) if mask >> i & 1 and c]
            memo[k] = sum(min(abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]), 4) for i, a in enumerate(rgb) for b in rgb[:i])
        s += memo[k]
    return s

def skins(disc, names, say=lambda n, of: None):
    """-> bases [(dots = part * 16 + entry, palettes)], skins [(what the game uploads, base, {(x, y, w, h) that differ: dots of the whole skin, palettes})]"""
    bases = []; out = []; seen = set(); where = {}; memo = {}; maps = {}; n = W // SQUARE * (H // SQUARE)
    todo = [(a, d, m) for d, m in (('.cdp.gz', '.cdo.gz'), ('.cnp.gz', '.cno.gz')) for a in names]
    for i, (name, d, m) in enumerate(todo):
        if not i % 100: say(i, len(todo))
        if name + d not in disc.files: continue
        b = disc.read(name + d); data = b[SKIN:SKIN + W * H // 2]
        if data in seen: continue
        seen.add(data); model = disc.read(name + m)
        if model not in maps: maps = dict(list(maps.items())[-1:] if d == '.cdp.gz' else {}); maps[model] = parts(model)
        px = bytes(p << 4 | v for p, v in zip(maps[model], (v for c in data for v in (c & 15, c >> 4))))
        cut = [b''.join(px[(y + r) * W + x:(y + r) * W + x + SQUARE] for r in range(SQUARE)) for y in range(0, H, SQUARE) for x in range(0, W, SQUARE)]
        pals = [struct.unpack_from('<256H', b, COLOURS + STEP * k) for k in range(struct.unpack_from('<H', b)[0])]; mask = collections.Counter()
        for v in set(px): mask[v >> 4] |= 1 << (v & 15)
        use = tuple(sorted(mask.items())); pal = max(pals, key=lambda p: clear(p, use, memo))
        best = collections.Counter(k for q in enumerate(cut) for k in where.get(q, ())).most_common(1)
        if best and n - best[0][1] <= SHARE:
            k = best[0][0]; old = bases[k][0]; diff = [j for j, q in enumerate(cut) if any(q[r * SQUARE:(r + 1) * SQUARE] != old[(j // 16 * SQUARE + r) * W + j % 16 * SQUARE:(j // 16 * SQUARE + r) * W + (j % 16 + 1) * SQUARE] for r in range(SQUARE))]
            out.append((data, k, boxes(diff), px, pal))
        else:
            for q in enumerate(cut): where.setdefault(q, []).append(len(bases))
            out.append((data, len(bases), [], px, pal)); bases.append((px, pal))
    return bases, out

def boxes(squares):
    """numbers of squares -> rectangles (x, y, w, h) in dots that cover them and nothing else"""
    left = set(squares); out = []; per = W // SQUARE
    for s in sorted(squares):
        if s not in left: continue
        a = 1
        while (s + a) % per and s + a in left: a += 1
        b = 1
        while all(s + b * per + k in left for k in range(a)): b += 1
        left -= {s + r * per + k for r in range(b) for k in range(a)}; out.append((s % per * SQUARE, s // per * SQUARE, a * SQUARE, b * SQUARE))
    return out
