"""gt2_vol.py: reads the player's own disc of Gran Turismo 2 (PS1, Europe): the archive GT2.VOL and the course pictures in it. Python 3, standard library only.
GT2.VOL: "GTFS", the number of offsets (16 bits), the number of names (16 bits), then the offsets; the low 11 bits of an offset are what to cut from the end of the file before.
Names are 32 bytes: time (4), number of the offset (2), kind (1: bit 0 = folder, bit 7 = last of its folder), name (25). Files that end in .gz are gzip."""
import collections, os, struct, zlib
Tim = collections.namedtuple('Tim', 'x y w h data pal at')      # its place in the video memory, w in 16-bit words; pal: 16 colours, and their place

class Disc:
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            with open(path, encoding='utf-8', errors='replace') as f: name = next(l.split('"')[1] for l in f if l.strip().upper().startswith('FILE'))
            path = os.path.join(os.path.dirname(path), name)
        self.f = open(path, 'rb'); root = self.sectors(16, 2048)[156:190]
        if self.sectors(16, 8)[1:6] != b'CD001': raise ValueError('not a disc image with sectors of 2352 bytes: ' + path)
        d = self.sectors(*struct.unpack_from('<I4xI', root, 2)); i = 0; self.at = None
        while i < len(d):
            if not d[i]: i = (i // 2048 + 1) * 2048; continue
            e = d[i:i + d[i]]; i += d[i]
            if e[33:33 + e[32]].startswith(b'GT2.VOL'): self.at, self.size = struct.unpack_from('<I4xI', e, 2)
        if self.at is None or self.vol(0, 4) != b'GTFS': raise ValueError('no GT2.VOL on this disc: is it Gran Turismo 2 (Europe)?')
        n, names = struct.unpack('<HH', self.vol(8, 4)); t = struct.unpack('<%dI' % n, self.vol(16, 4 * n)); start = lambda k: t[k] & ~0x7ff
        e = [struct.unpack_from('<IHB25s', b, 32 * i) for b in [self.vol(start(1), names * 32)] for i in range(names)]
        self.files = {}; todo = [(0, '')]; seen = set()
        while todo:
            i, folder = todo.pop()
            if i in seen: continue
            seen.add(i)
            while i < names:
                _, k, kind, name = e[i]; name = name.split(b'\0')[0].decode('latin1').strip(); i += 1
                if kind & 1:
                    if name != '..': todo.append((k, folder + name + '/'))
                else: self.files[folder + name] = start(k), (start(k + 1) if k + 1 < n else self.size) - start(k) - (t[k] & 0x7ff)
                if kind & 0x80: break
    def sectors(self, at, size):
        out = bytearray()
        for i in range((size + 2047) // 2048): self.f.seek((at + i) * 2352 + 24); out += self.f.read(2048)
        return bytes(out[:size])
    def vol(self, at, size): return self.sectors(self.at + at // 2048, at % 2048 + size)[at % 2048:]
    def read(self, name):
        b = self.vol(*self.files[name]); return zlib.decompressobj(31).decompress(b) if name.endswith('.gz') else b

def picture(b, o):
    """the TIM picture of 16 colours at o -> it, and where it ends"""
    magic, kind = struct.unpack_from('<II', b, o)
    if magic != 0x10 or kind != 8: raise ValueError('a picture that this tool does not know: %x %x' % (magic, kind))
    o += 8; size, px, py, _, _ = struct.unpack_from('<IHHHH', b, o); pal = struct.unpack_from('<16H', b, o + 12); o += size
    size, x, y, w, h = struct.unpack_from('<IHHHH', b, o); return Tim(x, y, w, h, b[o + 12:o + 12 + 2 * w * h], pal, (px, py)), o + size
def pictures(b):
    """a .trp or .bsp file: how many, then the pictures, each with a palette. Several palettes go to the same place in the video memory: the last one stays, and all these pictures are shown with it"""
    out = []; o = 4
    for _ in range(struct.unpack_from('<I', b)[0]): t, o = picture(b, o); out.append(t)
    last = {t.at: t.pal for t in out}; return [t._replace(pal=last[t.at]) for t in out]
def boards(b):
    """.crstims.tsd: the advertising boards. The game draws some of them by lot for each race, over the course's own ones"""
    out = []; o = b.find(b'\x10\0\0\0\x08\0\0\0')
    while o >= 0: t, o = picture(b, o); out.append(t); o = b.find(b'\x10\0\0\0\x08\0\0\0', o)
    return out
GTZIP = b'@(#)GT-ZIP\0\0'
def gtzip(b, o=0):
    """the game's own packed form at o: 12 bytes of name, the size, then groups of 8: a flag byte, low bit first; 0 = one byte, 1 = length - 3, distance - 1 (from 128 on: two bytes, high one first with bit 7 set) back in what is there"""
    n = struct.unpack_from('<I', b, o + 12)[0]; o += 16; out = bytearray()
    while len(out) < n:
        f = b[o] | 256; o += 1
        while f > 1 and len(out) < n:
            if f & 1:
                l, d = b[o] + 3, b[o + 1]; o += 2
                if d & 128: d = (d & 127) << 8 | b[o]; o += 1
                d += 1
                if d > len(out): raise ValueError('not GT-ZIP data')
                for _ in range(l): out.append(out[-d])
            else: out.append(b[o]); o += 1
            f >>= 1
    return bytes(out[:n])
