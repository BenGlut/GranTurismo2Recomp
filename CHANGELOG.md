# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.4.1 - 2026-12-29

With HD on, small letters keep their shapes. The picture is no longer covered by a checker of large dots.

- The console's dithering is off: its 4 x 4 pattern stayed on the console's own grid, 4 dots wide at four times the console's resolution, over the sky, the walls
  and the road. The picture is drawn in true colour, with HD or without. F10 opens the game's menu, where Dithering brings it back.
- In a race, "Lap" read "LaD": both passes filled the corner between a small letter and its tail of one dot, and the f and the t looked like arrows. The small
  signs of the race font are now enlarged with their own shapes; the large figures keep the AI.
- The words on the licence badges and the timekeeper's name on the dashboard are drawn by the first pass only: the AI pierced their letters.
- With HD on, the first PLAY makes the pictures again, and the first PLAY of Gran Turismo Mode then adds its menus.

## 0.4.0 - 2026-12-28

Engine brought up to date.

- Another pressing of a disc with the same game program is accepted (not tried: we have one pressing of each disc).
- With HD on, the engine has less to do each time the game changes its video memory.
- Checked with HD, by script: the 23 courses in reverse (99 to 100 % of the shapes use an HD picture) and a race for two players.
- From 0.3.0, the HD pictures already made are kept.

## 0.3.0 - 2026-12-28

HD for the menus of the Gran Turismo disc, and the AI for the drawings of the Arcade menus that had the clean-up only.

- The menus of the Gran Turismo disc are in HD: maps, logos, car cards and the other drawn screens. Its texts stay original: the AI breaks their letters. The
  small letters of some screens (the histories of the makers, the legal notices, the names under the map of the town and under the logo) have the clean-up only,
  like one sheet of letters of Gran Turismo Mode.
- In the Arcade menus, the panels, the pointer and the drawings of Gran Turismo Mode now have the AI as well as the clean-up: 99.8 % of the shapes drawn there have
  both (88 % in 0.2.1). In the menus seen on the Gran Turismo disc 62 % have both, the rest being mostly its texts. In a race 98.9 to 100 % of the shapes use an HD picture,
  on 30 courses (by script, on a Mac mini M6).
- With HD on, the first PLAY makes the pictures again; the first PLAY of Gran Turismo Mode then adds its menus, once.
- **An update may be unzipped over the old folder again**, whatever the day the older version was installed, and also after the folder was moved or renamed: the update
  compiles the whole game again (some minutes).
- Engine brought up to date: a code file made while you play is loaded once before the game uses it (macOS), which removes one cause of a short gap in the sound;
  two text functions of OpenBIOS corrected; the setup downloads also with a Python that has no certificates.

## 0.2.1 - 2026-12-28

HD textures for what was left in a race.

- The words, laps and times shown during a race are in HD too. The place, the gear, the speed and the rev counter were only enlarged: the AI now
  redraws them as well, their steps are gone.
- The light around the lamps, by night, is smooth: its edge had visible steps.
- Said too shortly in 0.2.0: the panels and texts of the Arcade menus have the clean-up pass only, not the AI: 12 % of the shapes drawn in
  these menus, 0.1 % in the races. This has not changed.
- In a race 98.8 to 100 % of the shapes drawn use an HD picture, on 30 courses (85 to 95 % in 0.2.0). The speed is the
  same: 8.5 ms of processor for a picture, of the 20 there are (Mac mini M4); the game takes about 60 MB of memory more.
- With HD on, the first PLAY makes the pictures again: the launcher sees that they come from an older version.
- The button **Cancel** while the pictures are made was tried, on a Mac: the launcher comes back with "Preparation canceled.", no program is left at
  work, and the pictures that the AI had finished are kept for the next time.
- A new version unpacked over the old folder now asks for "Generate & rebuild": before, the old game started again without a word. Each of the two
  programs asks for its own update. Tried from 0.2.0, on a Mac: saves, settings and the HD choice stay. If you moved or renamed the folder after
  the installation, unzip into a new one.
- **If you installed the older version on 27 December 2026 or later (0.2.0 is from that day), unzip into a new folder instead**, and copy your memory cards
  from the old one: over the old folder, the old program can stay although the window says it is done. The next version repairs this.

## 0.2.0 - 2026-12-27

Updating: **unzip into a new folder; over the old one, the old game would still start.** Then copy your `saves` folder into it.

HD textures, made on your computer from your own disc: the races and all the menus of the Arcade disc. **The menus of the Gran Turismo disc and the
figures shown during a race stay original in this version**; they are next. Measured by test scripts on an Apple M4 and an Apple M1, no person yet.

- A switch in the launcher's **MODS** page, off by default: **HD Textures (from your disc)**. It makes the pictures 4 times
  larger, in two passes: a clean-up that rounds the outlines, then an AI, Real-ESRGAN, that the launcher downloads once.
  Made once, for both discs: 20 to 25 minutes on a Mac mini M4 and 700 MB of disk. It can be stopped: the AI continues where it was.
- While the pictures are made it takes up to 6.6 GB of memory: a computer with 8 GB may be too small for that. The game itself needs far less.
- With HD on the game took 1.4 GB of memory at the highest over four whole races, and 1,236 MB over 15 seconds on each of 30 courses in one
  session, without growing from course to course (four times the console's resolution, silent test sound output). With HD off, 393 MB (four races on three courses).
- In a race 85 to 95 % of the shapes drawn use an HD picture, depending on the course. The rest is mostly the race figures and,
  by night, the glow of the lamps.
- Speed with HD on, 15 seconds on each of 30 courses: 49.7 to 49.8 pictures a second sent to the screen on a Mac mini M4 (the console: 49.75), no gap in
  the sound with a silent test output. The courses in reverse and for two players were not measured.
  On a MacBook M1, 30 seconds on each of six courses (Special Stage Route 5, Clubman Stage Route 5, Rome Night, Red Rock Valley, Smokey Mountain North, Tahiti Maze):
  49.8 pictures a second, no gap with the real sound device, 1,117 MB at the highest.
- "Playable Replays" of the launcher is now off by default: it recorded every session. The files already in `saves/replays` are yours; you may
  delete them.

## 0.1.1 - 2026-12-26

Corrections, and more of the Arcade disc played. By test scripts on an Apple M4, no person yet.

- The memory no longer grows race after race. In the same test, at the console's resolution, 0.1.0 went from 503 MB in the menu to 705 MB after three
  races; this version stays between 194 and 198 MB over seven. 0.1.0 kept the engine's test histories, which filled up little by little.
  The macOS kit, at its own setting of four times the resolution: 310 MB in the menu, 335 MB after four races on three courses, 391 MB at the highest.
- Two more courses driven to the finish, Midfield Raceway and High Speed Ring; two laps of a rally course, Tahiti Dirt Route 3; a race for two players
  on a split screen, to its result.
- French, Italian, German and Spanish: title, options and menus seen up to the choice of the car.

## 0.1.0 - 2026-12-26

First version, for the two European discs (SCES-02380 and SCES-12380): one kit for both.

- Two programs from one project, one per disc: Arcade Mode and Gran Turismo Mode.
- Arcade disc: title, menus and one whole race (two laps of Tahiti Road, six cars) to its results and replay, driven by a script on an
  Apple M4. Gran Turismo disc: a used car bought, licence test B-1, a Sunday Cup race to its prize, the game saved and loaded after a new start.
- 30 minutes of Arcade races from the macOS kit on an Apple M4: 49.74 pictures a second, no sound gap; 10 minutes with a real sound device, no gap.
- An icon of our own.
- Each program builds with only its own disc read.
- Both menus seen and the start of a race filmed on an Apple M1 (MacBook Pro).
- The language screen no longer loses rows and words with OpenGL (a texture sent at the end of the opening film was thrown away).
