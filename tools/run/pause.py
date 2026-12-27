#!/usr/bin/env python3
"""pause.py: disc 1: every page of words that opens over a race (rule C54: words added after the picture was sent would be missing without an error): pause, exit, the pages after a race left early.
The pictures are read by eye beside the texts of the disc (.text/data-race.txd)."""
from steps import *
from scene import scene
import pilot
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=200); first = pilot.cars()[0]; k = 0
while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3 and k < 400: put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
put(1, 'CROSS'); frames(300); put(1); shot('racing')
press('START', after=100); shot('pause'); at = pilot.cars()[0]; frames(100); now = pilot.cars()[0]; print('the race stands still:', at == now)
press('DOWN', after=40); shot('pause-exit'); press('UP', after=40); press('CROSS', after=200); shot('continued'); print('and goes on:', pilot.cars()[0] != now)
press('START', after=100); press('DOWN', after=40); press('CROSS', after=600); shot('left')
for n in range(6): press('DOWN', after=40); shot(f'page-down-{n + 1}')
report()
