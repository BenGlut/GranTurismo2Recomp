#!/usr/bin/env python3
"""make_icon.py: draws assets/psxrecomp.png and .ico (needs Pillow). Our own drawing: the figure 2 as a road seen from above, inside the arc of a rev counter.
Nothing in it comes from the game or its logo. The runtime looks for these two file names."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets'); N = 2048
def shade(top, bottom):
    g = Image.new('RGB', (1, N)); [g.putpixel((0, y), tuple(int(a + (b - a) * y / N) for a, b in zip(top, bottom))) for y in range(N)]
    return g.resize((N, N))
def mask(draw):
    m = Image.new('L', (N, N), 0); draw(ImageDraw.Draw(m)); return m
def road():                                                                                     # the middle line of the 2, one point about every 4 dots
    p = []; cx, cy, r = 1024, 790, 270
    for a in range(-168, 38): p.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    x0, y0 = p[-1]; x1, y1 = 790, 1450                                                          # the slope, then the foot
    p += [(x0 + (x1 - x0) * t / 100, y0 + (y1 - y0) * t / 100) for t in range(1, 101)]
    return p + [(x1 + (1310 - x1) * t / 100, y1) for t in range(1, 101)]
def stroke(d, p, w, **k): d.line(p, width=w, joint='curve', **k); [d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), **k) for x, y in p]
P = road(); im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); tile = mask(lambda d: d.rounded_rectangle((90, 90, N - 90, N - 90), 420, fill=255))
im.paste(shade((20, 60, 58), (10, 26, 34)), (0, 0), tile); d = ImageDraw.Draw(im)
for k in range(11):                                                                             # the rev counter: eleven marks, the last three red
    a = math.radians(-215 + k * 25); r0, r1 = 700, 800
    d.line([(1024 + r * math.cos(a), 1060 + r * math.sin(a)) for r in (r0, r1)], fill=(236, 84, 60) if k > 7 else (150, 214, 190), width=46)
low = mask(lambda q: stroke(q, P, 300, fill=255)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * 6 // 10)
dark = Image.new('RGBA', (N, N), (0, 8, 10, 0)); dark.putalpha(low); im.alpha_composite(dark, (0, 36))
stroke(d, P, 284, fill=(247, 240, 222)); stroke(d, P, 236, fill=(58, 64, 72))                   # white edges, asphalt
s = 0; last = P[0]; dash = [last]
for q in P[1:]:                                                                                 # the dashes of the middle line
    s += math.dist(last, q); last = q
    if s % 190 < 84: dash.append(q)
    elif dash: stroke(d, dash, 34, fill=(255, 196, 64)); dash = []
if dash: stroke(d, dash, 34, fill=(255, 196, 64))
im.resize((512, 512), Image.LANCZOS).save(f'{W}/psxrecomp.png', optimize=True)
im.resize((256, 256), Image.LANCZOS).save(f'{W}/psxrecomp.ico', sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
