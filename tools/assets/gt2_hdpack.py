#!/usr/bin/env python3
"""gt2_hdpack.py - make an HD texture pack for Gran Turismo 2 (PS1, Europe) from your own disc, Arcade Mode or Gran Turismo Mode. Python 3, standard library only.

  gt2_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

Every picture is made 4 times larger, with its own colours. Keep the pack on your machine: it is made from the game's artwork. This tool
contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + gt2-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the picture that the game uploads.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette).
  T-index.png     red = palette index: one picture follows every palette. For the cars (up to 30 colours each), and for pictures that the disc gives
                  without a palette: of these, only the figures and the panel of a race have pass 2."""
import argparse, array, functools, os, re, shutil, struct, sys, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d, gt2_cars as cars, gt2_survey as s, gt2_vol as g
VERSION = 5      # raise it when the pictures change: the launcher then makes the pack again
SQUARE = 256     # a larger picture is cut in squares, each with what lies around it: the AI's page holds 488 at most
APART = tuple(1 + (n * 7 & 31 | (n * 13 + 5 & 31) << 5 | (n * 19 + 11 & 31) << 10) % 32767 for n in range(256))   # no palette known: colours that never look alike

def lines(w, h, px, side):
    """a picture's lines seen from one side, the outermost first"""
    if side < 2: return [px[x::w] for x in (range(w) if side == 0 else range(w - 1, -1, -1))]
    return [px[y * w:(y + 1) * w] for y in (range(h) if side == 2 else range(h - 1, -1, -1))]
def step(p, q): return sum(abs((a & 31) - (b & 31)) + abs((a >> 5 & 31) - (b >> 5 & 31)) + abs((a >> 10 & 31) - (b >> 10 & 31)) + 99 * ((a == 0) != (b == 0)) for a, b in zip(p, q)) / len(p)
def neighbours(pics, alone=False):
    """The pictures of one course, (w, h, colours) -> for each, what lies on its four sides: the one of this course, often itself, whose opposite line fits as well as any two lines
    inside. alone: a board stands beside itself or nothing. The road's two halves have the same line at their common border and the game's shapes stop before the last one: what follows
    is then the neighbour's second line."""
    seen = [[lines(*q, side) for side in range(4)] for q in pics]; out = []
    for n in range(len(pics)):
        near = []
        for side in range(4):
            own = seen[n][side]
            if len(set(own[0])) < 3: near.append(None); continue                          # one plain colour: the frame of a sign, which fits everything and goes on with nothing
            usual = sum(map(step, own, own[1:])) / max(len(own) - 1, 1); best = None
            for m in [n] + [m for m in range(len(pics)) if m != n and not alone]:
                q = seen[m][side ^ 1]
                if len(q[0]) == len(own[0]) and len(q) > 2:
                    v = step(own[0], q[0])
                    if best is None or v < best[0]: best = v, q
            v, q = best if best else (1e9, None)
            if v > 1.3 * usual + .4: near.append(None); continue
            q = q[1 if v < .3 * usual else 0:]; near.append([q[k % len(q)] for k in range(d.REACH)])
        out.append(near)
    return out

class Pack:
    def __init__(self): self.arts = []; self.known = {}; self.sheets = {}
    def art(self, w, h, px, pal, around=None):
        k = w, h, px, pal
        if k not in self.known: self.known[k] = len(self.arts); self.arts.append(d.Art(w, h, px, pal, around, flat=not (around and any(around)), small=pal is APART))
        return self.known[k]
    def sheet(self, w, h, data): return self.sheets.setdefault(zlib.crc32(data), dict(w=w, h=h, data=data, put={}, index=None))
    def whole(self, w, h, data, mode, pal, around=None, top=0, tall=None):
        """a picture of w words x h lines, as the game uploads it. pal: its palette, or None. The strips of a tall picture: data is all of it, the upload is `tall` lines from `top` on"""
        W = w * (2 if mode else 4); all_px = data if mode else bytes(v for b in data for v in (b & 15, b >> 4)); n = tall or h; part = data[top * w * 2:(top + n) * w * 2]
        if not any(part): return
        sh = self.sheet(w, n, part); look = pal or APART[:256 if mode else 16]; look = APART if pal is None else look; key = mode, pal
        if key in sh['put'] or pal is None and sh['index']: return
        put = {}
        if W <= 2 * SQUARE - 24 and n == h: put[0, 0, W, n] = self.art(W, n, tuple(all_px), look, around)
        else:
            col = [look[v] for v in all_px]
            for y in range(top, top + n, SQUARE):
                for x in range(0, W, SQUARE):
                    a, b = min(SQUARE, W - x), min(SQUARE, top + n - y); R = range(d.REACH)
                    beside = [[[col[r * W + x - 1 - k] for r in range(y, y + b)] for k in R] if x >= d.REACH else None, [[col[r * W + x + a + k] for r in range(y, y + b)] for k in R] if x + a + d.REACH <= W else None,
                              [col[(y - 1 - k) * W + x:(y - 1 - k) * W + x + a] for k in R] if y >= d.REACH else None, [col[(y + b + k) * W + x:(y + b + k) * W + x + a] for k in R] if y + b + d.REACH <= h else None]
                    put[x, y - top, a, b] = self.art(a, b, tuple(v for r in range(y, y + b) for v in all_px[r * W + x:r * W + x + a]), look, beside)
        if pal is None: sh['index'] = mode, put
        else:
            sh['put'][key] = put
            if not sh['index']: sh['index'] = mode, put                                   # any other palette (a fade, a page that shades it): pass 1 follows it

def scenery(pack, disc, courses):
    """courses, skies, advertising boards: each picture with the palette that stays in the video memory"""
    names = [n for n in sorted(disc.files) if n.startswith('crsobj/') and n.endswith('.trp.gz') and (not courses or n[7:-7] in courses)] + [n for n in sorted(disc.files) if n.startswith('bgsobj/') and n.endswith('.bsp.gz')] + ['.crstims.tsd.gz']
    for n in names:
        boards = 'crstims' in n; ts = (g.boards if boards else g.pictures)(disc.read(n)); key = [(zlib.crc32(t.data), (0, t.pal)) for t in ts]
        if all(c in pack.sheets and p in pack.sheets[c]['put'] for c, p in key): continue
        for t, near in zip(ts, neighbours([(t.w * 4, t.h, [t.pal[v] for b in t.data for v in (b & 15, b >> 4)]) for t in ts], boards)): pack.whole(t.w, t.h, t.data, 0, t.pal, near)

def framed(pack, b):
    """every picture in the console's own form inside a file -> how many in direct colour were left"""
    left = 0
    for o, kind, x, y, w, h in s.tims(b):
        q = o + 8; pals = []
        if kind & 8: n, _, _, pw, ph = struct.unpack_from('<IHHHH', b, q); c = 256 if kind & 1 else 16; v = struct.unpack_from('<%dH' % (pw * ph), b, q + 12); pals = [v[i:i + c] for r in range(ph) for i in range(r * pw, r * pw + pw - c + 1, c)]; q += n
        if kind & 3 > 1: left += 1; continue
        for pal in pals[:16] or [None]: pack.whole(w, h, b[q + 12:q + 12 + 2 * w * h], kind & 1, pal and tuple(pal))
    return left

def glow(pack, b):
    """the round light of the lamps (crstim.arc), 64 x 64 dots: its place in the video memory goes past the right edge, so it is not found as the others are"""
    o = b.find(struct.pack('<5I', 16, 8, 44, 508 << 16 | 544, 1 << 16 | 16)); q = o + 52
    if o < 0 or struct.unpack_from('<I4xHH', b, q) != (2060, 16, 64): return
    pal = struct.unpack_from('<16H', b, o + 20); data = b[q + 12:q + 2060]; pack.whole(16, 64, data, 0, pal)
    for put in pack.sheets[zlib.crc32(data)]['put'].values():
        for n in put.values(): pack.arts[n].more = 'glow'

def soft(a):
    """a light in 16 levels -> x4 without steps, going down to nothing at its edge (the lowest level on the disc is half of the brightest). 127 = see-through, where the disc has no dot"""
    w, h = a.w, a.h; v = [d.c16(a.pal[i])[0] for i in a.px]; clamp = lambda i, n: min(max(i, 0), n - 1); pull = []
    for k in range(4):
        f = (k + .5) / 4 - .5; g = [2.718281828 ** (-(i - f) ** 2 / 1.6) for i in range(-3, 4)]; pull.append([x / sum(g) for x in g])
    across = [[sum(p * v[y * w + clamp(x + i - 3, w)] for i, p in enumerate(pull[k])) for x in range(w) for k in range(4)] for y in range(h)]; rows = []
    for y in range(h):
        for k in range(4):
            line = [round(sum(p * across[clamp(y + i - 3, h)][x] for i, p in enumerate(pull[k]))) for x in range(w * 4)]
            rows.append(b''.join(bytes((c, c, c, 255 if a.px[y * w + x // 4] else 127)) if c > 3 else bytes(4) for x, c in enumerate(line)))
    return rows
def blend(arts, hd, say, pool, p0, p1):
    tiles(arts, hd, say, pool, p0, p1)
    for n, a in enumerate(arts):
        if a.more == 'glow' and hd.get(n): hd[n] = soft(a)

# The pictures of the Arcade menus come without a palette in their header: their palettes lie in their own last lines. Which part of a picture the game draws with which of them was read off its
# menus: (x, y, width, height, line of the palette, its first word), the same in every language. What is not listed keeps pass 1.
PANELS = {'arc_panels': [(256 * c, y, 256, h, 255, 16 * k) for k, (c, y, h) in enumerate([(c, 85 * r, 85) for c in (0, 1) for r in range(3)] + [(c, 63 * r, 48 if (c, r) == (4, 3) else 63) for c in (2, 3, 4) for r in range(4)])],
          'topmenu_panels': [(0, 63 * r, 256, 63, 252, 16 * r) for r in range(4)],
          'arc_key_config': [(32 * (k % 8), 24 * (k // 8), 32, 24, 120 + k // 4, 16 * (k % 4)) for k in range(36)],
          'langsel': [(44 * k, 0, 44, 50, 50 + k // 4, 16 * (k % 4)) for k in range(5)],
          'title_item': [(0, 93, 72, 21, 252, 80), (88, 111, 52, 23, 249, 112), (0, 114, 88, 23, 249, 96), (140, 114, 72, 21, 250, 0)],
          'arc_goodies': [(256, 0, 252, 24, 246, 96), (256, 24, 252, 24, 246, 96), (212, 32, 36, 20, 247, 96), (256, 72, 252, 22, 246, 112), (256, 94, 252, 20, 247, 0)],
          'arc_maker': [(256, 42, 92, 42, 246, 224), (632, 42, 108, 32, 247, 240), (0, 74, 164, 32, 246, 64), (0, 180, 60, 42, 246, 144)],
          'arc_other': [(0, 1, 128, 123, 216, 0), (200, 96, 36, 32, 219, 0), (0, 128, 36, 32, 219, 16), (36, 128, 36, 32, 219, 32)],
          # Gran Turismo Mode's: the palette of each drawing is the one of its last lines that shows it (the pointer's was seen in the running game)
          'gtmode_font': [(0, 0, 256, 238, 245, 48)], 'gt_items': [(0, 0, 256, 149, 156, 32)], 'setting': [(0, 0, 256, 228, 229, 0)], 'champtim': [(0, 0, 128, 128, 128, 0)],
          'license_tim': [(x, y, w, h, 168, 16) for x, y, w, h in ((0, 0, 80, 24), (80, 0, 128, 84), (256, 0, 84, 84), (0, 84, 128, 84), (128, 84, 128, 84))]}
PANELS['gt_cursor'] = PANELS['gt_cur'] = [(0, 0, 128, 60, 152, 0), (128, 0, 24, 32, 152, 16), (152, 0, 24, 32, 152, 32), (176, 0, 40, 72, 152, 48), (216, 0, 40, 72, 153, 0), (128, 32, 40, 72, 153, 16),
                                          (168, 72, 40, 72, 153, 32), (208, 72, 40, 72, 153, 48), (128, 104, 24, 24, 154, 0)] + [(x, 128, 24, 24, 154, 32) for x in (0, 24, 48, 72)]
SHARP = {'gtmode_font', 'gt_items'}      # sheets of letters that the AI breaks (seen on sheets): accents, joined letters, the words of the licence badges: the first pass alone
def cells_of(pack, data, w, h, cells, small=False):
    """-> {place: art} for these cells of a picture of 4 bits a dot, w x h 16 bit words, each drawn in the palette that lies at its (line, word) of the same picture, by both passes (small: the first alone) and written back
    as entries: the one picture still follows every palette (a button that lights up, a fade)"""
    W = 4 * w; px = bytes(v for c in data for v in (c & 15, c >> 4)); over = {}
    for x, y, cw, ch, line, at in cells:
        if x + cw > W or y + ch > h or line >= h or at + 16 > w: continue
        pal = struct.unpack_from('<16H', data, 2 * (line * w + at)); part = b''.join(px[r * W + x:r * W + x + cw] for r in range(y, y + ch))
        if len({pal[v] for v in set(part)}) < 2: continue
        over[x, y, cw, ch] = len(pack.arts); pack.arts.append(d.Art(cw, ch, part, pal, small=small, flat=False, follow=16))
    return over

def panels(pack, name, b):
    """the parts of a picture of the Arcade menus that have a palette of their own, over the whole picture by pass 1"""
    base = re.sub(r'(_(uk|us|fr|gr|it|sp|jp))?\.tim(\.gz)?$', '', name.split('/')[1]); cells = PANELS.get(base)
    if not cells: return
    for o, kind, _, _, w, h in s.tims(b):
        data = b[o + 20:o + 20 + 2 * w * h]; sh = pack.sheets.get(zlib.crc32(data))
        if kind & 11 or not sh or not sh['index']: continue
        over = cells_of(pack, data, w, h, cells, base in SHARP)
        if over: sh['index'] = sh['index'][:2] + (over,)

# gtmenu/<language>/iconimg.dat.gz: the pointer and small drawings of the Gran Turismo menus, 256 x 256 dots in 4 bits without a header, the palettes in its own last lines: what the menus draw
ICONS = [(212, 0, 28, 32, 252, 16), (212, 32, 28, 32, 252, 32), (212, 64, 24, 17, 251, 16), (212, 193, 28, 32, 251, 0), (188, 193, 28, 32, 252, 48)]
def icons(pack, disc):
    """the pointer and the small drawings of the Gran Turismo menus; the rest of the picture stays as on the disc"""
    for n in sorted(disc.files):
        if n.startswith('gtmenu/') and n.endswith('/iconimg.dat.gz'):
            data = disc.read(n); over = cells_of(pack, data, 64, 256, ICONS)
            if over: pack.sheet(64, 256, data)['index'] = 0, {}, over

def grey(v): return v << 10 | v << 5 | v
def faint(px, W, H, top):
    """dots of the letters whose highest level is top, with the dark edge around them: a full letter goes up to 14 or 15"""
    pale = bytearray(W * H); seen = bytearray(W * H)
    for at in range(W * H):
        if px[at] < 2 or seen[at]: continue
        seen[at] = 1; one = [at]
        for p in one:
            for q in (p - W, p + W, p - 1, p + 1, p - W - 1, p - W + 1, p + W - 1, p + W + 1):
                if 0 <= q < W * H and px[q] > 1 and not seen[q]: seen[q] = 1; one.append(q)
        if max(px[p] for p in one) == top:
            for p in one: pale[p] = 1
    for at in [p for p in range(W * H) if pale[p]]:       # and the edge around it
        for q in (at - W, at + W, at - 1, at + 1):
            if 0 <= q < W * H and px[q] < 2: pale[q] = 1
    return pale

PANEL = 0x3e2cf20b   # arcade/game_status_files.gz, 256 x 234 dots: the same on both discs
CELLS = [(80 * x, 80 * y, 80, 80, 0) for y in (0, 1) for x in (0, 1, 2)] + [(240, 16 * n, 16, 16, 0) for n in range(10)] + [(16 * n, 160, 16, 16, 0) for n in range(12)] + \
        [(192, 160, 40, 16, 1), (216, 176, 40, 16, 1)] + [(36 * n, 176, 36, 24, 1) for n in range(6)] + [(0, 200, 28, 28, 0), (28, 200, 28, 28, 0), (56, 200, 60, 14, 1), (116, 200, 60, 14, 0)]
LETTERING = {(56, 200), (116, 200)}      # the timekeeper's name and words under it: the AI pierces them, the first pass alone
def panel(pack):
    """the rev counters, the speed, the gear, the place, km/h: one picture without a palette, in levels as the letters below. Each cell is drawn alone, so that nothing of its neighbour comes in.
    Last value 1: written the other way round, 0 the letter, 14 the dark edge, 15 see-through or nothing. The figures of the rev counters stop at 2"""
    sh = pack.sheets.get(PANEL)
    if not sh or (sh['w'], sh['h']) != (64, 234): return
    W, H = 256, 234; px = [v for q in sh['data'] for v in (q & 15, q >> 4)]; pale = faint(px, W, H, 2); over = {}
    up = tuple([0] + [grey(1 + 2 * v) for v in range(1, 16)] + [0, grey(3)] + [grey(31)] * 14); down = tuple([grey(1 + 3 * v // 2) for v in range(15)] + [grey(31)])
    for x, y, w, h, other in CELLS:
        dots = [r * W + c for r in range(y, y + h) for c in range(x, x + w)]
        over[x, y, w, h] = len(pack.arts); pack.arts.append(d.Art(w, h, bytes(px[p] + (0 if other else 16 * pale[p]) for p in dots), down if other else up, small=(x, y) in LETTERING, flat=False, follow=16))
    sh['index'] = sh['index'][:2] + (over,)

SMALL = 20   # lines: a sign of the race font lower than this keeps the disc's shapes. Both passes turn its tails and bars of one dot into slopes ("Lap" read "LaD", f and t were arrows)
def small_signs(px, W, H):
    """-> the dots of the race font that are given the disc's shapes: all but the signs SMALL lines high or more, with the two dots around them. Signs are told apart by their dots of level 6 and more:
    the faint ones of small signs that lie close touch each other"""
    mine = bytearray(b'\1' * (W * H)); seen = bytearray(W * H)
    for at in range(W * H):
        if px[at] < 6 or seen[at]: continue
        seen[at] = 1; one = [at]
        for p in one:
            for q in (p - W - 1, p - W, p - W + 1, p - 1, p + 1, p + W - 1, p + W, p + W + 1):
                if 0 <= q < W * H and abs(q % W - p % W) < 2 and px[q] >= 6 and not seen[q]: seen[q] = 1; one.append(q)
        if (max(one) // W) - (min(one) // W) + 1 >= SMALL:
            for p in one:
                for v in range(max(p // W - 2, 0), min(p // W + 3, H)):
                    for u in range(max(p % W - 2, 0), min(p % W + 3, W)): mine[v * W + u] = 0
    return mine

def true_shapes(px, W, H):
    """a picture of levels, 4 times larger, that keeps the shape of every sign. An outer corner is cut (3 dots of 16; 1 on a dot that stands alone). An inner corner is filled by as much only where it is
    one step of a 45 degree stair: a lone one, as between a letter and its tail, stays. No corner changes where two dots of each kind lie cross-wise: a line one dot wide stays whole -> its 4 H rows"""
    on = lambda x, y: 0 <= x < W and 0 <= y < H and px[y * W + x] > 1
    def corner(x, y, i, j): k = on(x, y); return on(x + i, y) != k and on(x, y + j) != k
    out = [bytearray(v for v in px[y // 4 * W:(y // 4 + 1) * W] for _ in range(4)) for y in range(4 * H)]
    for y in range(H):
        for x in range(W):
            k = on(x, y); alone = not any(on(x + i, y + j) == k for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            for i in (-1, 1):
                for j in (-1, 1):
                    if not corner(x, y, i, j) or on(x + i, y + j) == k: continue
                    if not k and not any(not on(u, v) and corner(u, v, i, j) for u, v in ((x + i, y - j), (x - i, y + j))): continue
                    other = px[y * W + x + i] if 0 <= x + i < W else 0
                    for u, v in ((0, 0),) if k and alone else ((0, 0), (1, 0), (0, 1)):
                        out[4 * y + (3 - v if j > 0 else v)][4 * x + (3 - u if i > 0 else u)] = other
    return out

def redraw(rows, mine, path):
    """an index picture of a strip of the race font, W x 8 dots: the dots in mine take the rows made by true_shapes (the others keep what the passes drew)"""
    w, h, c, raw = d.read_png(path); raw = bytearray(raw); rows = zlib.decompress(rows); W = w // 4
    for at, own in enumerate(mine):
        if not own: continue
        for r in range(at // W * 4, at // W * 4 + 4):
            o = r * w + at % W * 4; raw[o * c:(o + 4) * c:c] = rows[o:o + 4]
    d.png(path, w, h, bytes(raw))

def letters(pack, b):
    """the figures and words of a race (font/racefont.dat): one picture of 512 dots in 4 bits, four alphabets, sent in strips of 8 lines. The entries are levels: 0 nothing, 1 the dark edge,
    15 the letter; the palest alphabet, below on the right, stops at 3. The game colours them with many palettes, so one picture follows them all. Each strip is drawn with the lines above and below it, by both passes; the small signs are then given their own shapes back (true_shapes)"""
    W, tall, half = 512, 8, 256; H = len(b) * 2 // W; px = [v for q in b for v in (q & 15, q >> 4)]; pale = faint(px, W, H, 3)
    pal = tuple([0] + [grey(1 + 2 * v) for v in range(1, 16)] + [0, grey(3), grey(17), grey(31)] + [grey(31)] * 12)
    px = [v + 16 * o for v, o in zip(px, pale)]; col = [pal[v] for v in px]; dot = lambda x, y, x0: col[y * W + x] if x0 <= x < x0 + half and 0 <= y < H else 0; R = range(d.REACH)
    levels = bytes(v % 16 for v in px); mine = small_signs(levels, W, H); shapes = true_shapes(levels, W, H)
    for y in range(0, H, tall):
        part = b[y * W // 2:(y + tall) * W // 2]
        if not any(part): continue
        put = {}
        for x in (0, half):
            near = [None, None, [[dot(q, y - 1 - k, x) for q in range(x, x + half)] for k in R], [[dot(q, y + tall + k, x) for q in range(x, x + half)] for k in R]]
            put[x, 0, half, tall] = len(pack.arts); pack.arts.append(d.Art(half, tall, bytes(v for r in range(y, y + tall) for v in px[r * W + x:r * W + x + half]), pal, near, flat=False, follow=16))
        sh = pack.sheet(W // 4, tall, part); sh['index'] = 0, put
        sh['finish'] = functools.partial(redraw, zlib.compress(b''.join(shapes[4 * y:4 * (y + tall)]), 1), bytes(mine[W * y:W * (y + tall)]))

def areas(cells):
    """the used tiles (column, row) of a screen -> rectangles (x0, y0, x1, y1) of tiles that touch each other, none larger than a page of the AI takes"""
    left = set(cells); out = []; side = d.PAGE // 2 - 2 * d.REACH
    while left:
        one = [left.pop()]
        for c, r in one:
            for q in [(c + i, r + j) for i in (-1, 0, 1) for j in (-2, -1, 0, 1, 2)]:
                if q in left: left.remove(q); one.append(q)
        for x in range(min(c for c, _ in one), max(c for c, _ in one) + 1, side // 16):
            for y in range(min(r for _, r in one), max(r for _, r in one) + 1, side // 8):
                part = [q for q in one if x <= q[0] < x + side // 16 and y <= q[1] < y + side // 8]
                if part: out.append((min(c for c, _ in part), min(r for _, r in part), max(c for c, _ in part) + 1, max(r for _, r in part) + 1))
    return out

# the small letters that the AI draws wrong, seen on sheets: holes in the credits under the city map and in the subtitle of the logo; false accents, lines that run into each
# other and lost crossbars in the histories of the makers (the legal notices keep pass 1 with them, so that all these texts read alike).
# A tile that touches one of these boxes (screen: x0, y0, x1, y1) keeps pass 1; the rest of the screen has the AI
SMALL_LETTERS = {k: [v] for k, v in ((21, (104, 147, 234, 158)), (22, (88, 148, 214, 160)), (24, (26, 180, 200, 194)), (63, (38, 162, 156, 174)), (443, (36, 358, 470, 446)),
    (66, (30, 60, 480, 382)), (138, (28, 58, 490, 366)), (139, (28, 58, 490, 366)), (141, (29, 130, 222, 228)), (154, (30, 138, 248, 252)), (155, (30, 120, 470, 192)), (172, (30, 120, 230, 232)),
    (182, (30, 272, 482, 328)), (196, (32, 128, 236, 244)), (213, (226, 118, 482, 226)), (224, (78, 264, 450, 324)), (232, (60, 256, 456, 334)), (238, (30, 118, 248, 232)),
    (258, (36, 118, 478, 192)), (264, (90, 262, 440, 334)), (270, (28, 118, 240, 258)), (276, (30, 136, 270, 240)), (281, (66, 256, 450, 308)), (286, (30, 114, 244, 236)),
    (297, (66, 284, 446, 336)), (303, (82, 266, 430, 320)), (313, (72, 266, 442, 342)), (319, (30, 160, 224, 282)), (324, (94, 268, 432, 346)), (330, (84, 262, 446, 340)),
    (336, (72, 272, 448, 346)), (344, (82, 272, 438, 324)), (352, (82, 258, 444, 310)), (371, (38, 156, 252, 292)), (382, (88, 260, 438, 330)), (387, (30, 120, 262, 240)),
    (393, (88, 264, 436, 318)), (398, (92, 268, 438, 324)), (407, (74, 260, 446, 338)), (413, (90, 262, 440, 336)), (419, (94, 260, 438, 326)), (425, (84, 264, 440, 342)),
    (431, (100, 260, 456, 340)), (437, (88, 260, 434, 324)), (444, (50, 248, 466, 312)))}

def screens(pack, disc, only, say):
    """Gran Turismo Mode: the pictures of the menus (gtmenu/commonpic.dat, 458 screens of 512 x 504 dots in tiles of 16 x 8, the places in commonpic.idx). The tiles of a screen lie in any order
    in what the game sends, strips of 32 tiles: the AI draws the new part of each screen whole, and blend() cuts each tile out of it and gives it its own palette of 256"""
    c = disc.read('gtmenu/commonpic.dat'); idx = disc.read('gtmenu/commonpic.idx'); at = struct.unpack('<%dI' % (len(idx) // 4), idx)[1:]; M = d.REACH; W = 512 + 2 * M; done = set()
    for k, (a, b) in enumerate(zip(at, at[1:])):
        if only and str(k) not in only: continue
        say(.06 + .05 * k / len(at), 'Reading the menus'); q = c[a:b]; pals = [struct.unpack_from('<256H', q, 8068 + 512 * i) for i in range(16)]; data = q[16384:]
        plane = [0] * (W * (504 + 2 * M)); tiles = {}
        for e in struct.unpack_from('<2016I', q, 4):
            x, y, v = (e & 31) * 16, (e >> 8 & 63) * 8, e >> 16
            if e & 0x80: rows = [[v] * 16] * 8                                                # a tile of one colour: the game draws it without a picture
            else:
                n = v & 0xfff; o = (n >> 5) * 4096 + (n & 31) * 16; px = b''.join(data[o + r * 512:o + r * 512 + 16] for r in range(8)); tiles.setdefault(n, (x, y, v >> 12, px))
                col = [pals[v >> 12][i] for i in px]; rows = [col[r * 16:r * 16 + 16] for r in range(8)]
            for r in range(8): s = (y + M + r) * W + M + x; plane[s:s + 16] = rows[r]
        new = {n: v for n, v in tiles.items() if data[(n >> 5) * 4096:][:4096] not in done}; big = {}
        for x0, y0, x1, y1 in areas({(v[0] // 16, v[1] // 8) for v in new.values()}):
            w, h = (x1 - x0) * 16, (y1 - y0) * 8; X, Y = x0 * 16, y0 * 8; num = len(pack.arts)
            pack.arts.append(d.Art(w, h, bytes(w * h), (0x4210,), array.array('H', [v for y in range(Y, Y + h + 2 * M) for v in plane[y * W + X:y * W + X + w + 2 * M]]), M, flat=False, more='whole'))
            for col in range(x0, x1):
                for row in range(y0, y1): big.setdefault((col * 16, row * 8), (num, col * 16 - X, row * 8 - Y))
        put = {}; dot = lambda u, v: plane[(v + M) * W + u + M]
        for n, (x, y, pal, px) in new.items():
            near = array.array('H', [dot(u, v) for v in range(y - 2, y + 10) for u in range(x - 2, x + 18)])   # two dots around: all that pass 1 looks at
            put.setdefault(n >> 5, {})[(n & 31) * 16, 0, 16, 8] = len(pack.arts)
            letters = any(x < x1 and x + 16 > x0 and y < y1 and y + 8 > y0 for x0, y0, x1, y1 in SMALL_LETTERS.get(k, ()))
            pack.arts.append(d.Art(16, 8, px, pals[pal], near, 2, small=True, flat=False, more=None if letters else big[x, y], follow=1))
        for s, v in put.items(): part = data[4096 * s:][:4096]; done.add(part); pack.sheet(256, 8, part)['index'] = 1, v

def cut(job): return [(n, d.Kept(a, d.back(a, rows))) for n, a, rows in job]
# the pack of a whole disc holds some hundred million dots of the AI's drawings until the end, and pass 1 would draw every screen that is only cut into tiles: without these two the program takes 10 GB
class Rows:
    """the rows of a picture, compressed while they wait"""
    def __init__(self, rows): self.n, self.data = len(rows[0]), zlib.compress(b''.join(rows), 1)
    def __iter__(self):
        b = zlib.decompress(self.data); return (b[i:i + self.n] for i in range(0, len(b), self.n))
plain_, after_ = d.plain, d.after
def plain(a): return [] if a.more == 'whole' else plain_(a)
def after(job):
    rows = after_(job); return rows if job[0].follow else Rows(rows)
d.plain, d.after = plain, after
def tiles(arts, hd, say, pool, p0, p1):
    """the tiles of the Gran Turismo menus, out of the AI's drawings of the screens"""
    by = {}
    for n, a in enumerate(arts):
        if isinstance(a.more, tuple) and hd.get(a.more[0]): by.setdefault(a.more[0], []).append(n)
    def jobs():
        for b, v in by.items():
            big = list(hd[b]); yield [(n, arts[n], [r[arts[n].more[1] * 16:arts[n].more[1] * 16 + 256] for r in big[arts[n].more[2] * 4:arts[n].more[2] * 4 + 32]]) for n in v]
    for part in say.pool(pool.imap_unordered(cut, jobs()), len(by), p0, p1, 'Cutting the tiles'): hd.update(part)
    for n, a in enumerate(arts):
        if a.more == 'whole': hd[n] = None

def bodies(pack, disc, only, say):
    """the skins of the cars, one picture each for all their colours; what two skins share is drawn once"""
    W, H, R = cars.W, cars.H, range(d.REACH); names = [n[:-7] for n in sorted(disc.files) if n.endswith('.cdp.gz') and (not only or n[7:-7] in only)]
    bases, skins = cars.skins(disc, names, lambda i, n: say(.06 + .05 * i / n, 'Reading the cars')); first = len(pack.arts)
    for px, pal, kinds in bases: pack.arts.append(d.Art(W, H, px, pal, follow=16)); pack.arts[-1].kinds = kinds
    for data, k, diff, px, pal, kinds in skins:
        over = {}
        for x, y, w, h in diff:
            box = x, y, w, h, px, pal; cut = lambda x, y, w, h: px[y * W + x:y * W + x + w]
            near = [[[pal[px[r * W + x - 1 - q]] for r in range(y, y + h)] for q in R] if x else None, [[pal[px[r * W + x + w + q]] for r in range(y, y + h)] for q in R] if x + w < W else None,
                    [[pal[v] for v in cut(x, y - 1 - q, w, 1)] for q in R] if y else None, [[pal[v] for v in cut(x, y + h + q, w, 1)] for q in R] if y + h < H else None]
            over[x, y, w, h] = len(pack.arts); pack.arts.append(d.Art(w, h, b''.join(cut(x, r, w, 1) for r in range(y, y + h)), pal, near, follow=16, flat=False)); pack.arts[-1].kinds = kinds
        pack.sheet(W // 4, H, data)['index'] = 0, {(0, 0, W, H): first + k}, over

def read(source, only, say):
    disc = g.Disc(source); pack = Pack(); left = 0
    want = only.split(',') if only else []; few = {v[4:] for v in want if v.startswith('car:')}; shown = {v[7:] for v in want if v.startswith('screen:')}; some = [v for v in want if not v.startswith(('car:', 'screen:')) and v not in ('menus', 'gtmenus', 'race')]
    if not only or some: scenery(pack, disc, some)
    if not only or few: bodies(pack, disc, few, say)
    if not only or 'menus' in want:
        for n in sorted(disc.files):
            if n == 'crstim.arc' or n.startswith(('arcade/', 'carlogo/', 'carwheel/', 'crsmap/')) and (not only or 'menus' in want):
                b = disc.read(n); left += framed(pack, b)
                if n == 'crstim.arc': glow(pack, b)
                if n.startswith(('arcade/', 'crstim')):
                    for q in s.packed(b, 0): left += framed(pack, q); panels(pack, n, q) if n.startswith('arcade/') else None
                if n.startswith('arcade/'): panels(pack, n, b)
    panel(pack)
    if (not only or 'menus' in want or 'gtmenus' in want or shown) and 'gtmenu/commonpic.dat' in disc.files: screens(pack, disc, shown, say); icons(pack, disc)
    if (not only or 'race' in want) and 'font/racefont.dat' in disc.files: letters(pack, disc.read('font/racefont.dat'))
    say(.11, '%d drawings; %d in direct colour are left as they are' % (len(pack.arts), left), True)
    return pack.arts, pack.sheets

# One pack serves both programs, and the launcher gives this tool the disc of the program that is started. The menus of Gran Turismo Mode are on disc 2 only: a pack made from disc 1 gets them, and
# only them, the first time Gran Turismo Mode is started. The line MENUS in Hashes.ini says that a pack has them; mods/plugins/gt2_hd_textures.cpp reads it.
MENUS = 'gtmenus'
def arguments(argv):
    p = argparse.ArgumentParser(add_help=False); p.add_argument('source'); p.add_argument('--out'); p.add_argument('--only'); p.add_argument('--ai', nargs='?', const='download'); p.add_argument('--gpu')
    for v in ('--ai-cache', '--jobs'): p.add_argument(v)
    for v in ('--directml', '--launcher'): p.add_argument(v, action='store_true')
    return p.parse_known_args(argv)[0]

def has_menus_to_add(tool, a):
    """true when the pack of --out is up to date as the plugin reads it (up_to_date there) and lacks only the menus that this disc has"""
    head = d.head(tool, a.out); version, passes = d.info(tool, a.out); gpu = a.gpu or 'auto'; chosen = re.search(r'gpu=(\S+)', head)
    if version != VERSION or MENUS in head: return False
    if a.ai and not (chosen and chosen[1] == gpu and (passes == 2 or 'ai=failed' in head) or passes == 2 and gpu == 'auto'): return False
    try: return 'gtmenu/commonpic.dat' in g.Disc(a.source).files
    except (OSError, ValueError, struct.error): return False

def mark(out):
    path = os.path.join(out, 'Hashes.ini')
    with open(path, encoding='utf-8') as f: head = f.read()
    if MENUS not in head:
        with open(path, 'w', encoding='utf-8') as f: f.write(head + '; %s\n' % MENUS)

def main():
    tool = d.Tool('Gran Turismo 2', 'gt2_hdpack.py', VERSION, 'gt2-texture-replacements', read, __doc__, only=('--only', 'for a test, only these courses (with the skies and boards), cars, the menus, screens of the Gran Turismo menus, the figures of the race: tahiti_t,parma,car:ccrcn,car:t002n,menus,gtmenus,screen:443,race'), blend=blend)
    argv = sys.argv[1:]; a = arguments(argv) if any(not v.startswith('-') for v in argv) else None
    if not a or not a.out or a.only: return d.run(tool)
    began = time.time(); path = os.path.join(a.out, 'Hashes.ini')
    if not has_menus_to_add(tool, a):
        d.run(tool)
        if os.path.getmtime(path) >= began - 2 and 'gtmenu/commonpic.dat' in g.Disc(a.source).files: mark(a.out)
        return
    more = os.path.join(a.out, 'menus-to-add'); rest = list(argv)
    rest[rest.index('--out') + 1] = more
    if a.ai and not a.ai_cache: rest += ['--ai-cache', os.path.join(a.out, 'tools')]
    sys.argv[1:] = rest + ['--only', MENUS]; d.run(tool)
    new, old = os.path.join(more, tool.images), os.path.join(a.out, tool.images)
    for f in os.listdir(new): os.replace(os.path.join(new, f), os.path.join(old, f))
    shutil.rmtree(more, ignore_errors=True)
    with open(path, encoding='utf-8') as f: head = f.read()
    with open(path, 'w', encoding='utf-8') as f: f.write(head + '; %s\n' % MENUS)        # written last: a picture newer than this file would be taken for the player's
    with open(os.path.join(a.out, 'status.txt'), 'w') as f: f.write('%d HD pictures, the menus of Gran Turismo Mode with them\n' % len(os.listdir(old)))

if __name__ == '__main__':
    main()
