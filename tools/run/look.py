#!/usr/bin/env python3
"""look.py [seconds]: run without a press, then press START and CROSS in turn; says each change of code part (scene.py) with a picture.
For the first look at a disc: which screens come, and how long they take."""
import sys
from steps import *
from scene import scene
end = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 150); old = None; k = 0; last = frame(); print('video:', call('vblank_rate'))
while time.time() < end:
    s = scene()
    if s != old: say('scene', s); shot(f'scene-{s}'); old = s; last = frame()
    elif frame() - last > 400: press(['START', 'CROSS'][k % 2]); k += 1; shot(f'{s}-press{k}'); last = frame()
    frames(10)
report()
