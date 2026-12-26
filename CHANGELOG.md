# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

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
