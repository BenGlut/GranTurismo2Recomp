Gran Turismo 2 Recompiled 0.1.1: a correction of the memory, for the two European discs, Arcade Mode (SCES-02380) and Gran Turismo Mode (SCES-12380).

**What changes:** the memory no longer grows race after race. In the same test, at the console's resolution, 0.1.0 went from 503 MB in the menu to 705 MB
after three races; 0.1.1 stays between 194 and 198 MB over seven races. The macOS kit, at its own setting of four times the resolution, took 335 MB after four
races on three courses, and 391 MB at the highest moment.

**Install:** one kit serves both discs. Unpack it, start the program of your disc, choose your own `.cue` in the setup window, then "Generate &
rebuild": about 2 minutes on an M4 Mac. Do the same with the other program for the other disc; one disc is enough to play its own mode. No game data
and no PlayStation BIOS is included or needed (OpenBIOS is bundled).

**Coming from 0.1.0:** unpack this version into a new folder, then copy your memory cards from the old one: they are in `saves` or in `build-release/saves`.

**What runs, played by test scripts on a Mac (M4):**
- Arcade Mode: whole races on Tahiti Road, Midfield Raceway and High Speed Ring, two laps of the rally course Tahiti Dirt Route 3, and a race for two players
  on a split screen. Races show 25 new pictures a second, as on the console.
- The five languages: title, options and menus up to the choice of the car. Races were played in English only.
- Gran Turismo Mode: a used car bought, licence test B-1 passed, a Sunday Cup race driven to its prize, the game saved, then loaded after a new start.

**Not tested:** play by a person, a real controller, Windows and Linux (their kits are built, the game was not played there), the other courses,
tuning, the other licence tests and races, and a save moved from one disc to the other.
