Gran Turismo 2 Recompiled 0.4.1: a cleaner picture, and with HD on, small letters keep their shapes. For the two European discs, Arcade Mode (SCES-02380) and Gran Turismo Mode (SCES-12380).

**Updating:** close the game, unzip this kit over the same folder and replace the files, then open the program of your disc and click **Generate & rebuild**, once in
each program that you use. The whole game is compiled again, about 2 minutes for each disc on a Mac mini M6. Your saves, settings and mods stay, also for a folder that you moved
or renamed. With HD on, the first PLAY makes the pictures again, and the first PLAY of Gran Turismo Mode then adds its menus: see the times below.

**New in 0.4.1:**
- A checker of large dots covered the sky, the walls and the road: the console's dithering, 4 dots wide at four times its resolution. It is off now, with HD or
  without, and the picture is drawn in true colour. **F10** (Back + L3 on a controller) opens the game's menu, where **Dithering** brings it back.

With HD on:
- In a race, "Lap" read "LaD", and the small f and t looked like arrows. The small signs of the race font now keep their shapes; the large figures are redrawn by the AI as before.
- The words on the licence badges and the timekeeper's name on the dashboard had pierced letters: the first pass alone draws them now.

**HD textures, made on your computer from your own disc.** In the launcher, open **MODS** and turn on **HD Textures (from your disc)**; it is off by
default. The pictures become 4 times larger, in two passes: a clean-up that rounds the outlines, then an AI, Real-ESRGAN, that the launcher downloads once.
- **In a race:** 98.9 to 100 % of the shapes drawn use an HD picture on 30 courses, 99 to 100 % on the 23 courses in reverse, 99.3 % in a race for two players.
- **In the menus:** 99.8 % of the shapes of the Arcade menus have both passes; the maps, logos, car cards and drawn screens of the Gran Turismo menus are in HD.
- **Still original:** the texts of the Gran Turismo menus, because the AI breaks their letters, and the opening film. The small letters of a few screens have the first pass only.
- **To make the pictures, once:** 13 to 15 minutes on a Mac mini M6; the first PLAY of Gran Turismo Mode then adds its menus, 7 to 10 minutes. About 820 MB of disk and up to
  5.6 GB of memory: a computer with 8 GB may be too small for that.
- **To play with them:** OpenGL and four times the console's resolution, the kit's own settings.

**Speed with HD on:** the console sends 49.75 pictures a second to the screen. With the 0.4.0 engine, by script on a Mac mini M6: 49.7 to 49.9 on the courses in reverse, no gap in the
sound. Races show 25 new pictures a second, as on the console.

**Install:** one kit serves both discs. Unpack it, start the program of your disc, choose your own `.cue` in the setup window, then "Generate & rebuild". Do the same with the other
program for the other disc; one disc is enough to play its own mode. No game data and no PlayStation BIOS is included or needed (OpenBIOS is bundled).

**Tried by test scripts on a Mac mini M6:** a 0.4.0 folder with both discs updated to this version (memory card, settings, switches and save states kept, the old
states load, the saved Gran Turismo game loads, the first PLAY with HD makes the pictures again), a race in Arcade Mode with HD, five minutes of races at 49.79 pictures
a second without a gap in the sound, the HD counted again on 30 courses, and the three dithering settings compared in a menu, on three courses and in the pause. With
0.4.0, on the same engine: 30 minutes of races at 49.77 pictures a second without a gap, the 23 courses in reverse and a race for two players.

**Not tested:** play by a person, a real controller, another pressing of a disc, choosing **Dithering** in the game's menu (by script the menu opens; nothing was chosen in it).
The Windows and Linux kits of this version are not played. The 0.4.0 kit was built on a Windows 11 PC with disc 1: menus, choice of the car and the start of a race,
without a measure of speed or sound; the 0.2.1 kit was installed on a fresh Ubuntu 24.04 (x86-64), where the Arcade program starts.
