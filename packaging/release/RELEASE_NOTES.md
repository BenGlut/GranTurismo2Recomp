Gran Turismo 2 Recompiled 0.2.0: HD textures, for the two European discs, Arcade Mode (SCES-02380) and Gran Turismo Mode (SCES-12380).

**Updating: unzip into a new folder; over the old one, the old game would still start.** Then copy your memory cards from the old one: they are in
`saves` or in `build-release/saves`.

**New: HD textures, made on your computer from your own disc.** In the launcher, open **MODS** and turn on **HD Textures (from your disc)**; it is off by
default. The pictures become 4 times larger, in two passes: a clean-up that rounds the outlines, then an AI, Real-ESRGAN, that the launcher downloads once.
One set serves both discs.
- **In HD:** the races, on both discs, and all the menus of the Arcade disc. In a race 85 to 95 % of the shapes drawn use an HD picture, depending on the course.
- **Original in this version:** the menus of the Gran Turismo disc, the figures shown during a race, the glow of the lamps by night and the opening film.
- **To make the pictures, once:** 20 to 25 minutes on a Mac mini M4 (about 50 expected on an M1: an estimate), 700 MB of disk and up to 6.6 GB of memory. A computer
  with 8 GB may be too small for that.
- **To play with them:** 1.4 GB of memory at the highest, over four whole races. With HD off, 393 MB. It needs OpenGL and four times the console's resolution,
  the kit's own settings.

**Speed with HD on:** the console sends 49.75 pictures a second to the screen. On a Mac mini M4, 15 seconds on each of 30 courses: 49.7 to 49.8. On a MacBook M1,
30 seconds on each of six courses (Special Stage Route 5, Clubman Stage Route 5, Rome Night, Red Rock Valley, Smokey Mountain North, Tahiti Maze): 49.8, no gap in the
sound. Races show 25 new pictures a second, as on the console.

**Also changed:** "Playable Replays" of the launcher is now off by default; it recorded every session. The files already in `saves/replays` are yours.

**Install:** one kit serves both discs. Unpack it, start the program of your disc, choose your own `.cue` in the setup window, then "Generate & rebuild": about
2 minutes on an M4 Mac, 4 to 5 on an M1. Do the same with the other program for the other disc; one disc is enough to play its own mode. No game data and no
PlayStation BIOS is included or needed (OpenBIOS is bundled).

**Played with this kit by test scripts, on a Mac:** Arcade races, and on the Gran Turismo disc a used car bought, licence test B-1, a Sunday Cup race, the game saved
and loaded again.

**Not tested:** play by a person, a real controller, the first download of the AI (the tests used a copy already on the computer), the button Cancel while the pictures are
made, the courses in reverse, HD with two players. The Windows and Linux kits passed a start test without a disc; the game was not built or played there.
