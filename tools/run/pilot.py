"""pilot.py: drives the player's car with the pad only, for the routes that must finish a race. Nothing is written in the game's memory.
It reads where the cars are, keeps the way and the speed of each opponent, and follows the way of one that is ahead.
Race part of the code (scene.py): six cars of 0xB40 bytes at 0x800A9530, the player first; in a car: 0x9D8, 0x9DC, 0x9E0 = place (x, height, z),
0x9C4 = its turn matrix, nine signed halves of 4096; forward = minus the third column; 0x7BC = its lap (0 before the line, 3 once a race of two laps is done). Read in the running game, disc 1."""
import math, os, struct, time
from steps import call, ram, put, frame, say, W
CARS, SIZE, N = 0x800A9530, 0xB40, 6
SIDE = 'LEFT', 'RIGHT'
def cars():
    d = ram(CARS, SIZE * N); out = []
    for k in range(N):
        o = k * SIZE; x, y, z = struct.unpack_from('<iii', d, o + 0x9D8); m = struct.unpack_from('<9h', d, o + 0x9C4)
        out.append((x / 65536, z / 65536, -m[2] / 4096, -m[8] / 4096))                      # x, z, forward x, forward z
    return out, d
def laps(): return [struct.unpack_from('<H', d, k * SIZE + 0x7BC)[0] for d in [ram(CARS, SIZE * N)] for k in range(N)]
def drive(over, limit=420, see=None, every=10):
    """Drive until over() says yes. `see(seconds, bytes of the cars)` is called every `every` seconds. Returns the seconds driven, or None."""
    way = [[] for _ in range(N)]; t0 = time.time(); seen = 0; old = None; v = 0.0; at = 0; lead = None; sign = 0; tries = []; stuck = back = 0; n = 0
    while time.time() - t0 < limit:
        c, d = cars(); t = time.time() - t0; n += 1
        for k in range(1, N):
            w = way[k]
            if not w or math.dist(w[-1][:2], c[k][:2]) > 1:
                s = math.dist(w[-1][:2], c[k][:2]) / max(t - w[-1][2], 1e-3) if w and w[0][2] + 12 < t else 99                       # 99: the standing start says nothing about speed
                w.append((c[k][0], c[k][1], t, s))
        x, z, fx, fz = c[0]
        if old: v = 0.7 * v + 0.3 * math.dist(old[:2], (x, z)) / max(t - old[4], 1e-3)
        turn = fx * old[3] - fz * old[2] if old else 0                                      # how the nose turned since the last look
        old = (x, z, fx, fz, t)
        if t - seen > every:
            seen = t
            if see: see(t, d)
        if n % 10 == 0 and over(): put(1); return t
        if lead is None:
            put(1, 'CROSS')
            if min(len(w) for w in way[1:]) > 25: lead = min(range(1, N), key=lambda k: math.dist(way[k][0][:2], (x, z))); say('follows car', lead)
            continue
        w = way[lead]
        at = min(range(max(0, at - 5), min(len(w), at + 60)), key=lambda i: math.dist(w[i][:2], (x, z)))
        far = 6 + 0.45 * v; i = at                                                          # look further when faster
        while i < len(w) - 1 and math.dist(w[i][:2], (x, z)) < far: i += 1
        gx, gz = w[i][0] - x, w[i][1] - z; e = math.atan2(fx * gz - fz * gx, fx * gx + fz * gz)
        j = i
        while j < len(w) - 1 and math.dist(w[j][:2], (x, z)) < 6 + 1.3 * v: j += 1
        want = min(q[3] for q in w[at:j + 1][2:] or w[at:j + 1]) if j > at else 5
        if t < back: put(1, 'TRIANGLE+' + SIDE[e * (sign or 1) < 0]); stuck = t; continue
        if v > 2: stuck = t
        if t - stuck > 3: back = t + 1.5; at = min(range(len(w)), key=lambda i: math.dist(w[i][:2], (x, z))); say('stuck, goes back'); continue
        if not sign:                                                                        # which way does RIGHT turn the nose? asked once
            put(1, 'CROSS+RIGHT' if v > 8 else 'CROSS')
            if v > 8: tries.append(-turn)
            if len(tries) > 12: sign = 1 if sum(tries) > 0 else -1; say('RIGHT turns', sign, round(sum(tries), 3))
            continue
        keys = []
        if v < want * 0.96: keys.append('CROSS')
        elif v > want * 1.05 + 1: keys.append('SQUARE')
        if abs(e) > 0.14 or abs(e) > 0.03 and n % 2: keys.append(SIDE[e * sign > 0])
        put(1, '+'.join(keys))
        if n % 100 == 0: say(f'speed {v:.1f} wanted {want:.1f} angle {e:+.2f} off {math.dist(w[at][:2], (x, z)):.1f} way {at}/{len(w)}')
    put(1); return None
