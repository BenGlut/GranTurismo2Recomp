"""pilot.py: drives the player's car with the pad only, for the routes that must finish a race. Nothing is written in the game's memory.
It reads where the cars are, keeps the way and the speed of each opponent, and follows the way of one that is ahead.
Race part of the code (scene.py): six cars of 0xB40 bytes at 0x800A9530, the player first; in a car: 0x9D8, 0x9DC, 0x9E0 = place (x, height, z),
0x9C4 = its turn matrix, nine signed halves of 4096; forward = minus the third column; 0x7BC = its lap (0 before the line, 3 once a race of two laps is done). Read in the running game, disc 1."""
import math, os, struct, time
from steps import call, ram, put, frame, say, W
CARS, SIZE, N = 0x800A9530, 0xB40, 6
SIDE = 'LEFT', 'RIGHT'                      # RIGHT makes the angle atan2(forward z, forward x) grow: seen in the first races
def cars():
    d = ram(CARS, SIZE * N); out = []
    for k in range(N):
        o = k * SIZE; x, y, z = struct.unpack_from('<iii', d, o + 0x9D8); m = struct.unpack_from('<9h', d, o + 0x9C4)
        out.append((x / 65536, z / 65536, -m[2] / 4096, -m[8] / 4096))                      # x, z, forward x, forward z
    return out, d
def placed():
    """The player's car stands on the course. On the grid of Tahiti Road its x is almost 0: both numbers count."""
    x, z = cars()[0][0][:2]; return abs(x) + abs(z) > 1
def laps(): return [struct.unpack_from('<H', d, k * SIZE + 0x7BC)[0] for d in [ram(CARS, SIZE * N)] for k in range(N)]
def advance(to):
    """Wait for this picture of the game. film.py puts its own in place, which makes the pictures one by one."""
    while (f := frame()) < to: time.sleep(0.002)
    return f
def drive(over, limit=420, see=None, every=10, look=2, near=10):
    """Drive until over() says yes. `see(seconds, bytes of the cars)` is called every `every` seconds. Returns the seconds driven, or None.
    Time is counted in pictures of the game (50 a second), one look every `look` pictures, speeds over `near` pictures: the cars move at 25 a second."""
    way = [[] for _ in range(N)]; f0 = last = frame(); seen = n = at = 0; mine = []; lead = None; sign = 1; stuck = back = hits = 0
    while True:
        f = last = advance(last + look); t = (f - f0) / 50; c, d = cars(); n += 1
        if t > limit: put(1); return None
        for k in range(1, N):
            w = way[k]
            if not w or math.dist(w[-1][:2], c[k][:2]) > 1:
                o = next((q for q in reversed(w[-12:]) if t - q[2] >= near / 50), None)
                s = math.dist(o[:2], c[k][:2]) / (t - o[2]) if o and w[0][2] + 12 < t else 99  # 99: the standing start says nothing about speed
                w.append((c[k][0], c[k][1], t, s))
        x, z, fx, fz = c[0]; mine = [q for q in mine if t - q[2] <= 0.5] + [(x, z, t, math.atan2(fz, fx))]
        o = next((q for q in reversed(mine) if t - q[2] >= near / 50), mine[0]); dt = max(t - o[2], 0.02)
        v = math.dist(o[:2], (x, z)) / dt; spin = (mine[-1][3] - o[3] + math.pi) % (2 * math.pi) - math.pi; spin /= dt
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
        want = 0.93 * min(q[3] for q in w[at:j + 1]) if j < len(w) - 1 else max(5, w[-1][3] * 0.8)
        if t < back: put(1, 'TRIANGLE+' + SIDE[e * (sign or 1) < 0]); stuck = t; continue
        if v > 2: stuck = t
        if t - stuck > 3: hits = hits + 1 if t - back < 15 else 1; back = t + 1 + hits; at = min(range(len(w)), key=lambda i: math.dist(w[i][:2], (x, z))); say('stuck, goes back'); continue
        keys = []
        if v < want * 0.98: keys.append('CROSS')
        elif v > want * 1.05 + 1: keys.append('SQUARE')
        g = e - 0.25 * spin                                                                 # the turn already under way counts
        if abs(g) > 0.12 or abs(g) > 0.03 and n % 2: keys.append(SIDE[g * sign > 0])
        put(1, '+'.join(keys))
        if n % 125 == 0: say(f'speed {v:.1f} wanted {want:.1f} angle {e:+.2f} spin {spin:+.2f} off {math.dist(w[at][:2], (x, z)):.1f} way {at}/{len(w)}')
