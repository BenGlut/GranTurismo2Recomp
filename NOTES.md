# Gran Turismo 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- Two discs, one track each, no CD audio. Disc 1 is Arcade, disc 2 (SCES-12380, `SCES_123.80`, facts in `disc-facts-2.json`) Gran Turismo Mode. Below: disc 1.
- Track 1: 667,965,648 bytes, MD5 fb8bb09bd8d8bb1eaf517ee8587305c1, SHA-1 a04cec5a45c4b3e4667e08df895f0018b83cb2d2, CRC-32 e894a117.
- Serial SCES-02380, volume GRANTURISMO2. Program SCES_023.80: load 0x80010000, entry 0x8005D640, size 0x99000.

## Code

Read on both discs; an address without a disc number is the same on both. How: `tools/study/xref.py` and `mipsdis.py` on the programs.

- **Resident code** 0x8005D640 to 0x800A9000. Below it, 0x80010000 to 0x80011D00 is the start-up code, used once, then packed pictures.
- **Six code parts** in `GT2.OVL`: a table of six {offset, packed size}, then six gzip members. The loader (0x8005DB18) unpacks one at a time at
  0x80010000 and calls the entry found in the table at 0x800911B4. `tools/study/make_overlay_recipe.py 1` and `2` write the recipes in `aot/`.
  Part 1 is the race (787 functions). Parts 3 and 6 hold the film player. Part 2 differs most between the discs.
- **Video standard**: 0x8007D134 sends GP1(08h) with the PAL bit always set. Nothing reads the region letter of the BIOS (0xBFC7FF52), so OpenBIOS is no obstacle.
- **Memory card**: both discs use the names `BESCES-02380GAME` and `BESCES-02380REPLAY`: one save for the two. Part 2 also names `BESCES-00984GT`, the save of the first game.
- **Copy protection**: no LibCrypt sign read: no use of the cop0 debug registers, no CdlGetlocP (11h) among the constant commands. To be confirmed by playing.
- **Sound**: no CD audio track; `MUSIC.DAT` is streamed.
- To be measured in the running game: steps for one picture in the menus and in a race.

## Who studied this game before

Licences read on 2026-12-26. Nothing below was copied into this repository.

- [ginryuoku/gt2-reversing](https://github.com/ginryuoku/gt2-reversing): study of the USA Simulation disc, CC0-1.0: may be used, with credit.
- [virtualonno/turismo2](https://github.com/virtualonno/turismo2): matching decompilation of all six discs, both European ones included. Its licence (VPL) passes to any work
  that uses its contents, so nothing is taken from it. Its README names the six parts: race, title, arcade menu, car preparation, Gran Turismo menu, film.
- [VuloB1/GranTurismo2Recomp](https://github.com/VuloB1/GranTurismo2Recomp) and [VuloB1/GranTurismo2SimRecomp](https://github.com/VuloB1/GranTurismo2SimRecomp): USA discs on psxrecomp, early, no licence: nothing taken.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4376. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh gt2-gen tools/run/generate.sh          # DISC=2 before a command: the second disc
tools/heavy_lock.sh gt2-build tools/run/build.sh
tools/heavy_lock.sh gt2-first tools/run/run.sh build-release tools/run/first_run.py
```

## Kit (trials of 2026-12-26, version 0.0.1, never given to anyone)

- `tools/run/kit_build.sh <new folder>` makes the macOS kit from a clean clone, `tools/run/kit_audit.py` checks it, `tools/run/player.sh` does what a new player does.
- On the Mac mini M4: kit of 62 MB, audit OK, from the first window to the game's own launcher 136 s for disc 1 and 105 s for disc 2 added to it, 2.1 GB on disk
  with both. macOS's own bash 3.2 is enough to make it.
- Disc 1 played from that kit: two laps against five cars to the results and back to the menu, no unknown code, one sound gap in 8 minutes on a very busy computer
  (load 63). Speed and sound on a quiet computer with a real sound device are not measured.
- Disc 2 played from the same kit: a used car bought, licence B-1 passed, a Sunday Cup race, the game saved; after a new start 3677 credits and the car in the
  garage. No unknown code; one sound gap in 13 minutes, the first of them with load 63.
- The setup window said "1 of 2 located, all discs are required" with the only disc its program needs. Generate worked all the same. The setup host read the whole
  `discs` list and not `program_discs`; corrected in the framework (74feced6; 385bc0d6 registers its test), in our pin since.
  A kit made with it was opened for both programs: each asks for its own disc only.
- The macOS kit GitHub made from 5f36507 (62 MB, audit OK), set up by clicks on the Mac mini: 90 s for disc 1, 71 s for disc 2, 2.1 GB with both. Its disc 1 then played 30 minutes
  of races, four to their end: 49.74 pictures a second, slowest half minute 49.22, no sound gap (test sound device), no unknown code, 619,989 instructions interpreted, most of them
  in the first start. Light jobs of other projects ran on that computer at the same time. Memory as macOS counts it: 643 MB at the start, 861 MB at the end. Disc 2 of GitHub's kit was set up and started, not played: its races and its save were played from the kit made on the Mac mini.
- Real sound device, the game's volume at 0 (`tools/run/sound_job.sh`, same kit, Mac mini, light jobs beside it): 10 minutes of races, 0 gaps, 0 samples dropped, 49.75 pictures a
  second, slowest half minute 49.72. A first run had 2 gaps in its first 30 s, right after `vmmap` had stopped the game to read its memory; without `vmmap` there was none. The samples
  "dropped" in the other runs come from the silent test device: the real one drops none.
- Level of the music (`tools/run/music.py`, `music_check.py`, 6 s of an Arcade race): the same samples as `MUSIC.DAT` decoded again by a second decoder (-19.13 dB both, likeness
  1.0000), and the chip's output within 0.1 dB of voices + music at the game's own volumes. Not compared with a recording of a console.
- 0.1.0's kit on a MacBook with an M1, the computer's real sound device at volume 0, 10 minutes of races: 49.75 pictures a second, 49.72 in the slowest part, no sound gap, nothing dropped. Music against the disc: -22.71 dB
  on both sides, likeness 1.0000, within 0.14 dB.
- **0.1.1's macOS kit, made by GitHub from e80e322** (run 51994613523, 62 MB, audit OK, zip 832cf574...), set up by clicks on the Mac mini, a busy computer: 106 s for disc 1, 86 s for disc 2 added to it,
  2.1 GB with both. Disc 1 then played four races of two laps in one session at the kit's own setting (4x): Tahiti Road, Midfield Raceway twice, High Speed Ring. Memory as macOS counts it: 309.7 MB in the
  menu, then 307.8, 334.9, 337.2 and 334.6 MB after each race; the highest moment 390.6 MB. No unknown code, no sound gap (silent test device), 621,948 instructions interpreted in 28 minutes. 0.1.0's kit went from 643
  to 861 MB in 30 minutes on one course. Disc 2 of this kit was set up and its window opened, not played: its way (car, licence, race, save, load) was played on the same engine and configuration, built on the Mac mini.

## The running race (read in memory, disc 1, Mac mini, 2026-12-26)

- Six cars of 0xB40 bytes at 0x800A9530, the player first. In a car: 0x7BC = lap (0 before the line; opponents reach 2 and 3 at each passage),
  0x7B8 = metres along the course from its line, in 1/65536 (starts near the course's length),
  0x9D8, 0x9DC, 0x9E0 = place in 1/65536, 0x9C4 = turn matrix (nine signed halves, 4096 = 1; forward = minus the third column).
- The race clock runs at real speed at 50 pictures a second: 65.55 s of game for 3277 VBlanks.
- In a race: CROSS throttle, SQUARE brake, TRIANGLE reverse, R1 changes the view (driver or behind the car), L1 looks behind; CIRCLE, SELECT, L2, R2 showed nothing.
- The loaded course: the word at 0x800B4A84 points to its outline block; the first of the six pointers at +12 that is not 0 leads to a count, then ten words a
  piece: kind, x, -z (4096 a metre), height, a word not understood, metres from the line (65536), radius (4096, 0 = straight, its sign = the side it turns to). Rebuilt as a line, no piece's length differs by
  more than 8.3 m from what the game holds (heights left out), and the five opponents drive 3 m from it (Tahiti Road, middle value). On the disc: the end of `crsobj/<course>.tro.gz`.
- `tools/run/pilot.py` drives with the pad only, on the line of an opponent or along that outline (rally, two players); `tools/run/race1.py` goes from the start to the end of an Arcade race.
- The opening film uses two buffers, at x 0 and x 480 (320x256, 24-bit). The game sends the language screen's texture (176x480 at x 384) before it
  leaves 24-bit: psxrecomp took it for a film picture and dropped it. Corrected in the framework, seen right with OpenGL.

- The first start after a build interprets about 615,000 instructions before the first menu (both discs, Mac mini): small pieces of code near 0x2000 and
  0xD000 (the BIOS in memory) and 0x86000 are not in the recipes. The runtime compiles them meanwhile and keeps them in `build-release/cache`: the next
  start interpreted 79 up to the map of disc 2.

- After an Arcade race: Results (wait for the whole list), replay (START: Continue / Exit), RESULTS, then Replay / Try Again / Save Replay / Exit.
- 30 minutes of races (`tools/run/soak.py`, five races to their end, Mac mini M4, test sound device, other jobs running beside it): 49.73 pictures a second for
  49.75 wanted, one slow half minute (48.56, 4 sound gaps) while three games and two builds ran on that computer, no unknown code. Memory 541 MB after 30 s, 565 MB
  at the end. An earlier 13 minutes had no slow half minute and no gap. Not measured on a computer that does nothing else.

## Gran Turismo Mode (disc 2, seen in the running game, Mac mini, 2026-12-26)

- The cars, their places and their laps are at the same addresses as on disc 1. The menus of a licence test and of a single race belong to the race's
  code part (part 1): the fourth word of the slot does not tell them from a race, the places of the cars do.
- 0x801D1598: the player's credits, one word (10,000 at the start).
- The pointer jumps from button to button; it is back on Home each time the map opens. East City, Mazda, used cars: an RX-7 GT-X '90 (202 hp) for
  6,523 on days 1 and 2. The Sunday Cup is open without a licence. A licence test or a race costs a day.
- Licence test B-1: the car starts at x 595; the painted area where it must stop is reached between x -406.8 (too short) and -412.7 (accepted).
  Full throttle to x -339, then brakes: 0:38.660, silver.
- The Sunday Cup's race was driven to its end by the script (Tahiti Road, two laps, 6th in 6:57.702 after a late start): 200 credits won, 3,477 -> 3,677.
  After it: Results, replay (START: Continue / Exit), RESULTS, BONUS (Save / Next), CHAMPIONSHIP (Replay / Save Replay / Continue).
- Save and load are in the menu under the title (Start Game, Replay Theatre, Options, Save Game, Load Game, Data Transfer), not on the map.
- `tools/run/gt1.py` plays all of it. Its whole run: B-1, 6th in the Sunday Cup (6:17.883), saved with 3,677 credits; after a new start of the program, Load Game gave
  back the 3,677 credits, day 3 and the RX-7 in the garage. No unknown code.

## Memory: why 0.1.0 grew (2026-12-26, Mac mini, disc 1, one race after the other, `tools/run/memory.py`)

| What macOS counts, MB | menu | race 1 | race 2 | race 3 | race 4 |
|---|---|---|---|---|---|
| with the engine's diagnostic histories (as in 0.1.0) | 502.7 | 666.3 | 687.7 | 705.0 | not run |
| without them (`PSX_BUILD_MODE release`) | 194.8 | 191.8 | 192.9 | 192.6 | 193.8 |

Not a leak: with the histories, the memory asked for stays level (744.2 to 745.4 MB) while the game's fixed tables, reserved at the start (579 MB more than without), are written little by little: `__DATA` goes from
111 to 236 MB, the large blocks from 248 to 305. macOS counts a page when it is first written. The growth stops at the latest when the tables are full; no run was long enough to see that. Players' programs now leave these tables out.

Longer, on the player's program with engine edd0ae72 (Mac mini, seven races of three laps one after the other, 44 minutes):

| What macOS counts, MB | menu | race 1 | race 2 | race 3 | race 4 | race 5 | race 6 | race 7 |
|---|---|---|---|---|---|---|---|---|
| whole program | 194.2 | 195.7 | 195.6 | 196.1 | 196.8 | 196.9 | 197.0 | 197.2 |
| asked for and held (malloc) | 22.9 | 23.9 | 24.0 | 24.0 | 24.0 | 24.0 | 24.0 | 24.0 |
| number of blocks held | 40,544 | 44,849 | 44,669 | 44,663 | 44,854 | 44,854 | 44,855 | 44,854 |

1.5 MB more from race 1 to race 7, with nothing more held: the same number of blocks from race 4 on. What still grows, 0.1 MB a race, is large blocks (`MALLOC_LARGE`, 0.1 to 0.8 MB) written for the first time. No leak seen.

## Speed: 0.1.0 and the engine of 0.1.1 (this Mac, disc 1, one race on Tahiti Road each, `tools/run/cost.py`, alone on the computer, first round)

| Program | Time of the processor for a picture | Worst 5 seconds | Pictures a second | Sound gaps |
|---|---|---|---|---|
| 0.1.0 | 5.86 ms | 6.74 ms | 49.75 | 1 |
| engine edd0ae72 | 5.90 ms | 6.81 ms | 49.75 | 0 |
| engine edd0ae72, four times the resolution | 5.71 ms | 7.36 ms | 49.75 | 0 |

One race on each, so differences this small say nothing yet: the second round is to come.

## What was driven by script after 0.1.0 (both discs, Mac mini, macOS, 2026-12-26)

| Case (`tools/run/cover.sh`) | Result | Code that nobody translated | Interpreter |
|---|---|---|---|
| `road:2` Midfield Raceway | two laps to the finish, results, back to the menu | 0 | 243 instructions |
| `two:1` 2 Player Battle, Tahiti Road, one car for each pad | two laps to the finish in split screen, "Player 1 wins", results, then the replay | 0 | 179 |
| `rally:1` Tahiti Dirt Route 3 | two whole laps (3:03.5 and 3:02.4), best lap kept; this mode shows no total of laps and no finish came. Leaving by the pause menu was not tried to its end | 0 | 153 |
| `road:3` High Speed Ring | two laps to the finish, results, back to the menu | 0 | 318 |
| `road:4` | the list has three courses at the start and begins again: Tahiti Road, to the finish | not counted | 396 |
| `lang:2` French, `lang:3` Italian, `lang:4` German, `lang:5` Spanish | title, options and menus right up to the choice of the car | 0 | 85 to 88 |
| disc 2 (`tools/run/gt1.py`, then `gt1.py load`) | a used car bought, licence test B-1 passed at the first try, a Sunday Cup race on Tahiti Road to its results (6th, 3,677 credits), saved; after a new start the credits, the day and the car are back | 0 | 616,192, then 49 |

The German level menu says "Nornal": it is one picture of the whole word, so most likely the disc's own; not compared with a console.

"Not counted": a player's program on engine 385bc0d6, whose count always says 0 (corrected in 4fb9550b). `road:2`, `road:3`, `two:1` and `lang:3` to `lang:5` were played again on edd0ae72, with the true count, and disc 2 was played on it. No gap in the sound in any of these. Pictures looked at by eye: nothing wrong seen. The pads were the debug server's, no real controller.

## 50 pictures a second in races: study, no code yet (disc 1, read in memory during a race on Tahiti Road, 2026-12-26)

**What the game does.** A race makes one new picture every 2 VBlanks: 25 a second. Each picture is one step of the race and one drawing, in two separate functions of the same object.
`0x80083470` runs any scene: start, then "one picture" and "end of picture" until the first says stop. The race object is at 0x801FF8C0 (pointer at 0x8002F524), its table of functions at 0x8002EFC8:

| Place in the table | Function | What it is |
|---|---|---|
| +0x14 | 0x80080A6C | one picture: calls +0x20, +0x28, +0x24, +0x2C, +0x30 in this order |
| +0x24 | 0x80015B60 | **the step**: pads (0x80014BB4), picture count +1 (object +0x2E4), cars and opponents (0x8003EBCC), camera of each view (0x800100F4), pause menu (0x8002E580), engine sounds (0x80014E6C) |
| +0x2C | 0x80015ED4 | **the drawing**: 0x8002929C, one view (0x80029728) or two (0x800297F0), then the course and the cars (0x80029938) |
| +0x18 | 0x80080B58 | end of picture: turns the two buffers, `VSync(n)` with n = the object's word at +0x18 = **2**, sends the drawing list |

**What it counts per picture.** The object's own count goes up by 1 at each picture, 1 for 2 VBlanks, in 8 copies of the memory over 177 VBlanks. The word at 0x800A8CA0 counts the VBlanks. The step takes no length
of time as far as it was read: writing 1 in place of 2 would make the whole race twice as fast. Not tried.

**What it means.** The game never computes two steps for one picture, so "draw after every step" cannot work. The second method, the game draws again between two steps, fits well: the step and the drawing are already
two calls with nothing between them. The added picture would call +0x28, +0x2C, +0x30 and the end of picture with n = 1, without +0x24, with the cameras and the cars placed half-way between their last two steps.

**Not known, to answer before any code:** whether the drawing changes something the step reads (copy the memory before and after one drawing); where the wheels, the smoke, the rear mirror and the display's clock get their
places; how much of the 2 VBlanks a full grid of six cars leaves for a second drawing on the emulated processor; two players, who are drawn in two halves with a wait between them; menus and replays, not read.
