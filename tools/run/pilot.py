"""pilot.py: drives the player's car with the pad only, for the routes that must finish a race. Nothing is written in the game's memory.
It reads where the cars are, keeps the way and the speed of each opponent, and follows the way of one that is ahead.
Race part of the code (scene.py): six cars of 0xB40 bytes at 0x800A9530, the player first; in a car: 0x9D8, 0x9DC, 0x9E0 = place (x, height, z),
0x9C4 = its turn matrix, nine signed halves of 4096; forward = minus the third column; 0x7BC = its lap (0 before the line, 3 once a race of two laps is done). Read in the running game, disc 1."""
import math, os, struct, time
from steps import call, ram, u32, put, press, frame, say, W
CARS, SIZE, N = 0x800A9530, 0xB40, 6
BRAKE = 6.0                                 # metres a second lost each second when it slows down
SIDE = 'LEFT', 'RIGHT'                      # RIGHT makes the angle atan2(forward z, forward x) grow: seen in the first races
def cars():
    d = ram(CARS, SIZE * N); out = []
    for k in range(N):
        o = k * SIZE; x, y, z = struct.unpack_from('<iii', d, o + 0x9D8); m = struct.unpack_from('<9h', d, o + 0x9C4)
        out.append((x / 65536, z / 65536, -m[2] / 4096, -m[8] / 4096))                      # x, z, forward x, forward z
    return out, d
COURSE = 0x800B4A84                         # the loaded course: where its outline is
def outline(grip=8.0, side=0.0):
    """The middle of the road for one lap, a point every metre: [(x, z, 0, speed)], as a way in drive(). The game keeps it as straights and arcs of ten words: kind, x, -z (4096 a metre),
    height, ?, metres from the line (65536), radius (4096, its sign is the side it turns to). grip = metres a second a second a bend allows; side = metres to the left or the right."""
    a = next(p for p in struct.unpack('<6I', ram(u32(COURSE) + 12, 24)) if p); n = u32(a); d = ram(a + 4, 40 * n)
    p = [(v[1] / 4096, -v[2] / 4096, v[6] / 4096) for v in struct.iter_unpack('<10i', d)]; out = []
    for (x, z, r), (x1, z1, _) in zip(p, p[1:] + p[:1]):
        dx, dz = x1 - x, z1 - z; c = math.hypot(dx, dz)
        if not r: out += [(x + dx * i / c + side * dz / c, z + dz * i / c - side * dx / c, 0, 60.0) for i in range(max(1, round(c)))]; continue
        s = 1 if r > 0 else -1; r = abs(r); h = math.sqrt(max(0, r * r - c * c / 4)); ox, oz = x + dx / 2 + s * h * dz / c, z + dz / 2 - s * h * dx / c
        a0 = math.atan2(z - oz, x - ox); w = (math.atan2(z1 - oz, x1 - ox) - a0 + math.pi) % (2 * math.pi) - math.pi; k = max(1, round(abs(w) * r)); q = r - s * side
        out += [(ox + q * math.cos(a0 + w * i / k), oz + q * math.sin(a0 + w * i / k), 0, math.sqrt(grip * q)) for i in range(k)]
    return out
def placed():
    """The player's car stands on the course. On the grid of Tahiti Road its x is almost 0: both numbers count."""
    x, z = cars()[0][0][:2]; return abs(x) + abs(z) > 1
def laps(): return [struct.unpack_from('<H', d, k * SIZE + 0x7BC)[0] for d in [ram(CARS, SIZE * N)] for k in range(N)]
def way_speed(w, t):
    """The speed now of the car that left the way w."""
    o = next((q for q in reversed(w) if t - q[2] >= 0.3), w[0]); return math.dist(o[:2], w[-1][:2]) / max(t - o[2], 0.1)
def advance(to):
    """Wait for this picture of the game. film.py puts its own in place, which makes the pictures one by one."""
    while (f := frame()) < to: time.sleep(0.002)
    return f
def pages(lines):
    """After an Arcade race, its Results on the screen: the replay is left, then RESULTS, then the menu Replay / Try Again / Save Replay / Exit. lines = 1: again; 3: out."""
    for key, rest in [('CROSS', 700), ('START', 100), ('DOWN', 40), ('CROSS', 700), ('CROSS', 500)] + [('DOWN', 40)] * lines + [('CROSS', 200)]: press(key, after=rest)
class Driver:
    """One car and its pad, along a way: a list of (x, z, seconds, speed), about a metre apart."""
    def __init__(self, car=0, port=1): self.car, self.port, self.mine, self.at, self.stuck, self.back, self.hits, self.v = car, port, [], None, 0, 0, 0, 0
    def look(self, t, c, near):
        """Its speed and its turning, over the last `near` pictures."""
        x, z, fx, fz = c[self.car]; self.mine = [q for q in self.mine if t - q[2] <= 0.5] + [(x, z, t, math.atan2(fz, fx))]
        o = next((q for q in reversed(self.mine) if t - q[2] >= near / 50), self.mine[0]); dt = max(t - o[2], 0.02)
        self.v = math.dist(o[:2], (x, z)) / dt; self.spin = ((self.mine[-1][3] - o[3] + math.pi) % (2 * math.pi) - math.pi) / dt
    def step(self, t, c, w, n, lead=False):
        """The buttons for now. lead: the way ends at the back of a car."""
        x, z, fx, fz = c[self.car]; v, near = self.v, lambda i: math.dist(w[i][:2], (x, z))
        if self.at is None: self.at = 0 if lead else min(range(len(w) // 3), key=near)
        at = self.at = min(range(max(0, self.at - 5), min(len(w), self.at + 60)), key=near)
        far = 6 + 0.45 * v; i = at                                                          # look further when faster
        while i < len(w) - 1 and near(i) < far: i += 1
        gx, gz = w[i][0] - x, w[i][1] - z; e = math.atan2(fx * gz - fz * gx, fx * gx + fz * gz)
        want = min(math.sqrt((0.95 * w[j][3]) ** 2 + 2 * BRAKE * max(0, j - at - 0.2 * v)) for j in range(at, min(len(w), at + 200)))      # a point is about a metre
        if lead and len(w) - at < 200: want = max(5, min(want, math.sqrt(way_speed(w, t) ** 2 + 2 * BRAKE * max(0, len(w) - at - 12))))     # not into its back
        if t < self.back: put(self.port, 'TRIANGLE+' + SIDE[e < 0]); self.stuck = t; return
        if v > 2: self.stuck = t
        if t - self.stuck > 3:
            self.hits = self.hits + 1 if t - self.back < 15 else 1; self.back = t + 1 + self.hits; self.at = min(range(max(0, at - 300), min(len(w), at + 300)), key=near); say('car', self.car, 'stuck, goes back'); return
        keys = []
        if v < want * 0.98: keys.append('CROSS')
        elif v > want * 1.05 + 1: keys.append('SQUARE')
        g = e - 0.25 * self.spin                                                            # the turn already under way counts
        if abs(g) > 0.12 or abs(g) > 0.03 and n % 2: keys.append(SIDE[g > 0])
        put(self.port, '+'.join(keys))
        if n % 125 == 0: say(f'car {self.car} speed {v:.1f} wanted {want:.1f} angle {e:+.2f} spin {self.spin:+.2f} off {near(at):.1f} way {at}/{len(w)}')
def drive(over, limit=420, see=None, every=10, look=2, near=10, ways=None):
    """Drive until over() says yes. `see(seconds, bytes of the cars)` is called every `every` seconds. Returns the seconds driven, or None.
    Without ways: the first car, behind the opponent that starts closest. ways = [one lap for the first car, one for the second...], from outline(): each on its own pad, nobody to follow.
    Time is counted in pictures of the game (50 a second), one look every `look` pictures, speeds over `near` pictures: the cars move at 25 a second."""
    way = [[] for _ in range(N)]; f0 = last = frame(); seen = n = 0; peak = [0] * N; lead = None
    D = [Driver(k, k + 1) for k in range(len(ways) if ways else 1)]; loops = [w * 4 for w in ways or []]
    def stop(t):
        for q in D: put(q.port)
        return t
    while True:
        f = last = advance(last + look); t = (f - f0) / 50; c, d = cars(); n += 1
        if t > limit: return stop(None)
        for k in range(1, N) if not ways else ():
            w = way[k]
            if not w or math.dist(w[-1][:2], c[k][:2]) > 1:
                o = next((q for q in reversed(w[-12:]) if t - q[2] >= near / 50), None)
                s = math.dist(o[:2], c[k][:2]) / (t - o[2]) if o else 0
                if peak[k] is not None:                                                     # until it slows for the first time, its speed is only that of a standing start
                    if s < 0.93 * peak[k] and peak[k] > 8: peak[k] = None
                    else: peak[k] = max(peak[k], s); s = 1.3 * s + 8
                w.append((c[k][0], c[k][1], t, s))
        for q in D: q.look(t, c, near)
        if t - seen > every:
            seen = t
            if see: see(t, d)
        if n % 10 == 0 and over(): return stop(t)
        if ways:
            for q, w in zip(D, loops): q.step(t, c, w, n)
        elif lead is None:
            put(1, 'CROSS')
            if min(len(way[k]) for k in range(1, N)) > 25: lead = min(range(1, N), key=lambda k: math.dist(way[k][0][:2], c[0][:2])); say('follows car', lead)
        else: D[0].step(t, c, way[lead], n, lead=True)
