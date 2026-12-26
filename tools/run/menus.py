#!/usr/bin/env python3
"""menus.py: either disc, from the start to the first menu after the title (disc 1: the arcade menu, disc 2: the map). The short check after a build."""
from steps import *
from scene import scene
reach('title', lambda: scene() == 'title', keys='START CROSS'); frames(150); shot('title-settled')
reach('menu', lambda: scene() in ('arcademenu', 'gtmenu'), keys='CROSS'); frames(400); shot(f'menu-{scene()}'); say('menu:', scene()); report()
