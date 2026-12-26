#!/usr/bin/env python3
"""buttons.py: disc 1, in an Arcade race: which button does what? Each one is pressed alone while the car rolls: a picture while it is held, one after."""
from steps import *
from scene import scene
import pilot
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=200); x = pilot.cars()[0][0]
while abs(pilot.cars()[0][0][0] - x[0]) + abs(pilot.cars()[0][0][1] - x[1]) < 3: put(1, 'CROSS'); frames(10)
for b in 'SELECT L1 R1 L2 R2 CIRCLE UP DOWN'.split(): put(1, b); frames(8); shot(b + '-held'); frames(6); put(1); frames(24); shot(b + '-after')
report()
