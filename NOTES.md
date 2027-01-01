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
- **0.2.0's trial kit for macOS, made by GitHub from 59f58e1** (run 52101990760, zip 7a5e99ef..., audit OK, 4,590 files, 62 MB), 2026-12-27, everything by clicks in the launcher:
  - Set up: Mac mini M4, 121 s for disc 1, 85 s for disc 2 added to it; MacBook M1, 261 s for disc 1. `player_build.sh` OK on the three programs.
  - Mac mini: one click on the HD switch, 1,464 s to the end of the pack with PLAY at once after it (10,734 pictures, 680 MB, 10,777 files and folders under `mods`), a race in the same launcher (90.3 % HD), then closed, opened again, PLAY
    and a second race (90.1 %). 7 of 7 cars in the pack each time, 0 unknown code, 0 sound gap (silent test device), 1.2 GB at the highest. The AI program came from this computer's copy: **its first download was not tested**, nor the button Cancel.
  - Memory while the pictures are made, by that click: 6,631 MB at the highest, all the programs of the job added together (4 processes, the AI, the launcher). The 5.2 GB written below come from a pack made by hand in two runs, without the launcher.
  - That pack against work/hd-9, with which the 30 courses, the four races and the night race were measured: the same 10,734 names and sizes, Hashes.ini the same, 1,992 car pictures not the same to the byte (hdtool 6838abb against 3fa7aae); in 80 of
    them compared, 0.01 % of the values at most. So the share of HD, the speed and the memory of those runs hold for this pack; they were not measured again with it.
  - Every car picture of that pack against the game's own (`tools/run/skincheck.py`, outside the game): 2,220 skins (day and night) in 2,036 pictures, 0 square far from the original, 0 speck. The pack holds every skin of both discs.
  - Disc 2 with that pack: car bought, licence B-1 (silver), a Sunday Cup race of 346 s on Tahiti Road, 88.2 % of 12,406,435 shapes in HD, 49.75 pictures a second, saved, closed, loaded again with its car and its 3,677 credits. 0 unknown code, 0 gap.
  - The picture of the README (`docs/screenshots/hd-pair.jpg`): `film.py` with `NOSOUND=1`, 502 pictures of one race at 4x with the disc's textures, then the same buttons with this pack: the cars end at the same places. Picture 320.
  - Pause menu and messages read by eye on both discs, HD on: Continue / Exit (continue and exit both work), Save Game?, Begin Saving?, Save? Yes / No, Saving Complete, Change Slot / Exit, Do you want to buy it? All whole and in place, in English;
    not compared with a picture of a console.
  - **Speed and sound on the M1**, alone on the computer, real sound device at volume 0, HD, 4x, 30 s on each of six courses (six pictures looked at): Special Stage Route 5 49.76 (89.0 % HD), Clubman Stage Route 5 49.77 (86.3), Rome Night 49.78
    (87.5), Red Rock Valley 49.78 (89.8), Tahiti Maze 49.76 (93.2), Smokey Mountain North 49.79 (94.4). 0 sound gap, all the sound taken, 0 unknown code, 1,117 MB at the highest.
  - Windows and Linux kits: start test on GitHub's machines without a disc (run 52103202499), all steps passed. The game was not built or played there.
  - The launcher waits for the screen: with the screen asleep nothing is drawn and no scripted click is made (`caffeinate -u` first). `--hidden-window` skips the launcher: `PSX_HIDDEN_WINDOW=1` hides the game and keeps it.

- **0.2.1's trial kit for macOS, made by GitHub from c27a1e3** (run 52175507353, zip dda48fb1..., audit OK, engine 95c5969d; after it only texts and `tools/run` changed), Mac mini M6 unless said, silent test device:
  - Unzipped over a 0.2.0 that was set up for both discs and held a save, the HD switch and its pictures: each program names the version it found, its button compiles (106 and 86 s), the second start goes straight to the game. Card,
    switch and pictures unchanged; volume, language and fast forward kept (a window width that is not in the launcher's list goes to the first of the list, the dead zone is rounded to a whole per cent: the same code as in 0.2.0).
  - **Was the new program really compiled?** ninja goes by the dates of the files: over a game installed after the kit was made (2026-12-27 22:45) nothing would be. Here the 0.2.0 was older. Both updated programs have the same code size
    (30,073,104 and 30,091,732 bytes of `__text`) and the same symbols as programs set up from the same zip in a new folder, and not those of 0.2.0. Hence the sentence about 27 December in the README; the repair is for the next version.
  - Played after the update, HD off: a race of three laps to its end and back to the menu; on the Gran Turismo disc a used car bought, licence B-1, a race of three laps (49.75 pictures a second), saved with 3,677 credits, loaded again
    after a new start. 0 unknown code, 0 sound gap.
  - **Cancel** at sheet 282 of 773 of the AI: "Preparation canceled.", no program left, no half-made pack, the 283 finished sheets kept, the switch stays on. PLAY again went on from them: 10,768 pictures, 680 MB, 949 s with a first race
    (other jobs beside), 98.7 % of the shapes of a race on Tahiti Road in HD, 1.2 GB at the highest; the same after a new start.
  - **30 minutes of races with HD, 4x** (that kit set up in a new folder, Mac mini M4, 2026-12-28), alone on the computer: 49.77 pictures a second, slowest half minute 49.72, 0 sound gap, 0 unknown code, 98.9 % of 62,936,062 shapes in HD, 1.2 GB.
    The first try, beside other jobs (load 17 at its start), had 2 sound gaps in its first half minute (23:56:20 to 23:56:50 on 27 December) and none after: 49.76 pictures a second, slowest 49.42, 1.3 GB. Not explained: macOS checked no new
    code file then (`stalls.py`). Both runs have a late picture of about 0.9 s when the title gives way to the Arcade menu; only the first lost sound. Reading the memory with `vmmap` cost no gap this time.
  - **Speed against 0.2.0** (our own builds, engines 309fed69 and 95c5969d, each with its own pictures, 4x, alone on a Mac mini M4, first 90 s of a race on Tahiti Road, twice each, in turn; `cost.py 90`): 8.58 and 8.58 ms of processor for a
    picture before, 8.49 and 8.51 now, of 20 ms; 49.75 to 49.76 pictures a second, 0 sound gap; memory 1,298 and 1,346 MB before, 1,384 and 1,383 now; 89.7 % of the shapes in HD before, 98.8 % now.
  - **The pictures of 0.2.0 are renewed**: with the switch on and that pack in place, PLAY alone made the new one (Hashes.ini from version 2 to 3, 10,768 pictures), 1,080 s from the start of the launcher to the end of a first race
    (others beside), 98.7 % in HD, 0 sound gap.
  - Windows: the kit's program starts on a clean Windows without a disc (run 52177280924). The game was not built or played there.
  - Linux (2026-12-28): the public 0.2.1 kit installed from its zip on a fresh Ubuntu 24.04 (x86-64, in Docker, no graphics card) with the README's packages: set-up done, the Arcade program starts and shows the opening film.
  - Save states across versions (2026-12-28, Mac mini M6, disc 1): two states made by the public 0.2.1 kit set up as a player does, one in the Arcade menu and one in a race, both loaded by the 0.3.0 build and the game went on in the same scene. Nothing else was tried (disc 2, Windows, Linux).
  - **0.3.0 over the public 0.2.1** (2026-12-28, Mac mini M6, macOS kit of the 0.3.0 commit built on our own Macs, by script): 0.2.1 set up for both discs, a race saved, two save states, HD on; the new zip over the folder.
    Generate & rebuild updated each program (95 and 110 s); the memory card, the switches, the pack and the states were untouched, and the only change in `settings.toml` is the path of the last disc started. PLAY made the
    pictures again (10,768, version 4; with the race 1,023 s from the click), then the first PLAY of Gran Turismo Mode added its menus (19,373 in all, 535 s). Both old states loaded; an Arcade race, then a car, licence
    B-1, a Sunday Cup race, saved and loaded again; 5 minutes of races with HD: 49.79 pictures a second (49.75 expected), slowest half minute 49.73, 0 sound gap (silent test device), 1.1 GB.
    Then 30 minutes of races with HD on that updated kit: 49.77 pictures a second, slowest half minute 49.72, 0 sound gap, 0 unknown code.
    Speed, sound, a graphics card and disc 2 were not tested. The small yellow piece at the right of the film in those pictures is in the disc's own film (frames 697 to 700, outside the filmed part).
- **Engine 64014b5e (0.2.0), no HD, 4x, Mac mini M4, 2026-12-27**, our own build, silent test device: disc 1, six races of three laps on one course in 40 minutes: 289.9 MB after the first, 300.6 after each of the
  five others, highest moment 363.0 MB. Four races on three courses (`tools/run/memory_tour.py 4 36`, normal speed): 298.3, 304.0, 316.8, 305.0 MB, highest moment 393.4 MB. No unknown code, no sound gap in either.
  Before them one race of disc 1 and disc 2's way (licence, race, prize, save) were played to the end: no unknown code, no sound gap.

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

## Pictures of the courses, for an HD pack: study (disc 1, 2026-12-26)

- `GT2.VOL` holds, for each course, `crsobj/<course>.trp.gz`: small pictures with 16 colours, each with its own palette and its place in the video memory. The names of the cars' pictures are `carobj/<car>.cdp.gz`
  (day) and `.cnp.gz` (night).
- **They reach the video memory as they are on the disc.** Read back during the race: Tahiti Road 97 of its 113 pictures, byte for byte, 96 at the place the file gives; Tahiti Dirt Route 3, 112 of 121, 109 in place.
  The missing ones are all in one zone (x 640 to 706, y 0 to 256), which something else writes over: not explained yet.
- **Palettes: one for each picture.** Of the shapes in the game's drawing lists, Tahiti Road used 43 pictures, 40 of them with one palette and 3 with two; the dirt course 48 of 49 with one. Not compared yet with the engine's own
  texture counters.
- **First pack, in the game:** `tools/assets/gt2_hdpack.py` (the two passes of the shared `dualpass.py`; a study, in no kit) made Tahiti Road and every sky, 707 pictures and 41 MB, in 30 seconds on a Mac mini.
  With the engine's own mod "HD Texture Packs" and four times the resolution, 8,565 of the 61,108 shapes looked up in one second on the grid took a picture of the pack (cars and figures on the screen are in that total);
  the crowd, the trees and the barriers are visibly finer. `GAME_HD=<pack> IR=4x tools/run/run.sh <build> tools/run/hd.py` takes the pair. The debug command that turns the pack off forgets which pictures
  the game has sent: on again, nothing matches until the next loading. So one pair for each start. Not looked at yet: joints between neighbours, moving pictures, speed.
- **A palette is not its picture's own.** Several pictures of a course load their palette at the same place (113 pictures, 74 places on Tahiti Road): the last one loaded stays, and all of them are shown with it. Checked
  against the video memory at every place of two courses, those of the boards aside. 17 of the 113 pictures, the near road and its verge among them, had another palette in the file: the first pack named them
  after it, and the engine did not know them. The tool now takes the one that stays.
- **The 16 pictures that were "missing"** (x 640 to 706, y 0 to 256) are advertising boards, drawn by lot for each race from one file of 95, `.crstims.tsd.gz`, over the course's own. All 33 seen in two races are in it or in
  the course's file. They are in the pack since then.
- **Every file of both discs** (`tools/assets/gt2_survey.py`, counts only): 11,298 files on disc 1, 11,583 on disc 2; 3,873 on each hold pictures in the console's usual form (TIM), packed parts opened. The pack tool reads 161
  of them: courses (126 files), skies (34), boards (1). Not read yet, TIM: names of the cars `carlogo` (3,346), wheels `carwheel` (192), small maps `crsmap` (120), Arcade menus `arcade` (52), `crstim.arc`, the program (2 inside).
  The large maps of the course page, `arcade/course_map` (78, 51 different), are packed in a form of the game's own, "GT-ZIP", now read by `gt2_vol.gtzip`; checked against a map the game drew. Without a header: cars
  `carobj/*.cdp` and `*.cnp` (2,220), `font/racefont.dat`; on disc 2 the menus: `gtmenu/commonpic.dat` (45 MB, strips of 8 lines), `gtmenudat.dat` and `iconimg.dat.gz` of each language.
  The full-screen picture inside the program has a header; the game sends it without its last line. To be looked at: `dirt` (81), `license` (180), `arcade/*.gmr` (5), films in `STREAM.DAT`.
- **From the drawn pictures back to the disc** (`gt2_missing.py`, `gt2_rawfind.c`: the CRC-32 of each picture the engine names, tried at every byte of the 6,622 different files and unpacked parts of disc 1, 485 MB; music
  and `FAULTY.PSX` left out). Disc 1 in English, start to a race on Tahiti Road: 79 uploads that were not in the pack. 20 have a header (menus, `crstim.arc`, name of the car, map). Without a header: 14 of the cars (`carobj/*.cdp`:
  palettes at 32 + 576 n, the picture of 256x224 dots in 4 bits at 17312), 7 of the race's figures (`font/racefont.dat`, 8 strips of 8 lines, one of them empty), 4 palettes of the sky, 1 of a car's name, 1 picture in `crstim.arc`; 4 are empty areas; 25
  are strips of a film (24 words wide, 232 lines). Three of 16x96 words are one small view of the
  course in direct colour (48x96 dots, looked at in captures of Tahiti Road and of the dirt route), cut in strips 16 wide as the console's film decoder gives them: so also from a film. All 79 are explained. In the four
  other languages 36 more uploads appear, all found on the disc: their own menu pages (`topmenu_panels`, `arc_panels`, `arc_goodies`), six more of cars, 18 strips of films. No header-less picture after a normal one was drawn on this way.
  A place found by CRC-32 alone can be chance (about once in 9 for one picture): only places that are a multiple of 4 count.
- **Share of the shapes with a picture of the pack, scene by scene** (Mac mini, build-dev, disc 1, pack of courses, skies and boards): start, title, options, Arcade menu, choice of the car: 0 of 4,116, 7,156, 184,930, 26,388
  and 332,866 in English, 0 too in the four other languages. Tahiti Road: 62.9 % on the grid with the cars in view, 79.0 % and 81.3 % over 40 s of race (two runs). A first count of a "second course" was Tahiti Road
  again: the script was one page early.
- **Second course and disc 2** (same machine): Midfield Raceway (`parma`, its pictures in the pack, 952 in all): 72.0 % on the grid, 80.0 % over 40 s, 0 of 347,289 on the page where the course is chosen. Disc 2 in English on
  the player's build: 0 on the start, the title, the map of the town and the licence page. All 41 uploads seen there are found on the disc, 28 of them pictures without a header; all of the Midfield run too (its course page
  shows a small film, 128x96). Other pages of disc 2 and its four other languages were not opened.
- **After both corrections (Mac mini, build-dev, disc 1):** 787 pictures, 47 MB, 0 damaged. At two places of Tahiti Road 38,379 of 42,129 and 37,617 of 41,367 shapes looked up in a second used the pack (91 %);
  it was 33 % and 55 %. The rest was not looked into; cars and the figures on the screen are not in the pack.
- **Does the engine miss pictures that are in the pack?** (from the runs above, no new one) Found but not drawn: none, `applied_draws` is equal to `matched_draws` in all four readings (10,617, 5,354, and 38,379 and 37,617 in a
  second). Not found: at the two standing places, 1,100 m apart, exactly 3,750 shapes a second have no picture (42,129 - 38,379 and 41,367 - 37,617), 150 for each of the 25 pictures the game draws, while the scenery changes.
  So what is left there looks like things that do not depend on the place (own car, figures on the screen), not scenery; this is deduced, the shapes were not named one by one. While driving (79 to 81 %) the totals
  cannot tell a missed picture from another car in view. `MaxVRAMWriteSplits` does nothing here: only packs in the hashed form (`config.yaml`) read it, and a pack in our form keeps the untouched parts of a rewritten picture without limit.
- **In movement:** the same buttons from the same save state, 502 pictures at 4x, without and with the pack, both ended at the same place. Mean change from one picture to the next: 5.2 without and 5.0 with on the
  road, 8.9 and 9.0 on the trees, so no added flicker by this figure. By eye on pictures of it: no joint that the disc's pictures do not show; the thin line along the road is there without the pack too. Letters
  of a board seen from very near have a grey edge. 12 sound gaps were counted with the pack in this run, which steps picture by picture: to be looked at in the speed runs.
- **Joints (Tahiti Road, figures from the pack, `tools/assets/joints.py`):** the game's shapes stop before the last texel of a picture, and the two halves of the road (64x64 each, at x 912 and 928, y 336) follow each
  other both ways. Each picture is now enlarged beside its best neighbour of the same course, often itself; a plain border (the frame of a sign) is left alone. The worst steps where one picture follows another
  fall from 39, 37, 26, 26 levels (of 255) to 24, 16, 18, 16; the average colour of a border moves by 2.5 (middle value), 11.1 at worst. To be judged by eye in the game.
- All courses and skies together: 2,320 different pictures, 5.8 million points. Cars: 2,036 different pictures with up to 16 colours each, about 9,250 sets of colours: another idea is needed for them.
- **0.2.0, the cars** (hdtool c65e8a1, `tools/assets/gt2_cars.py`). A skin (256 x 224 dots, 4 bits) is drawn with 16 palettes at once; the model names the palette of every shape, and no dot is claimed by two (30
  cars tried of 1,110). One picture for each skin, `T-index.png`, holds palette entries and so follows every colour. 2,036 different skins: 921 whole drawings and 3,137 small ones laid over a drawing that another
  skin shares. Mac mini, build-next, disc 1, 4x, six cars on Tahiti Road, Easy, 40 s of race, a pack of 2,090 pictures: every skin found (7 of 7 and 6 of 6), 91.0 % and 90.9 % of the shapes; 585 MB, 626 at the highest.
- **The figures of the race stay original** (until 0.2.0; see "for 0.2.1" below). `font/racefont.dat` goes up in strips of 8 lines and its figures are taller: the engine takes a picture only for a shape that lies inside one upload.
- **The 24 pictures in direct colour** (`arcade/arc_topmenu*`) are the title page of another edition ("Arcade Mode, Gran Turismo, Replay Theater"); none was seen in the video memory in the five languages.
- **Whole pack of disc 1 without the cars** (Mac mini M4, 4 processes): 8,730 pictures, 484 MB, 7 min 37 s.
- **Whole pack of disc 1 on an M1: about 52 minutes, an estimate** (MacBook M1, 4 processes, 2026-12-27). Two samples were measured and multiplied by their share of the disc's dots: 20 cars, 53 s, x 43.9; two courses with
  the skies and the menus, 651 s, x 1.2. Reading the disc 0.9 min, Python before the AI 6.3, the AI 16.6, Python after it 28.0. Other programs may have run beside (load 9 to 14). The second sample took 1.08 GB of temporary files.
- **Scene by scene, the pack of disc 1 without the cars** (Mac mini M4, build-next, 4x, `tools/run/hdscenes.py`, 2026-12-27; `docs/hd/hdscenes-*.json`): title, options and Arcade menu 100 % in the five languages; the race on
  Midfield Raceway 92.8 % (1,580,322 of 1,702,677 shapes). In that race three kinds of pictures were not in the pack: the cars (made since), and a soft round spot of 64 x 64 dots (`crstim.arc`, the
  glow of the lamps: its edge is stepped at 4x, a smooth one would be better; for 0.2.1). The figures of the race are in the pack but are drawn over two uploads. In the menus: the opening film, the small moving view of a course (16 x 96 words, seven or eight at a time, not on the disc as such).
- **Memory with a large pack** (Mac mini M4, build-next, 4x, six cars, 8,751 pictures): 1,102 MB in the first menu, 1,265 MB in the race. With 2,090 pictures it was 489 and 585. The engine reads the pack in advance, up to
  512 MB of pictures, so a bigger pack should not add to it.
- **What is left without HD in a race, by name** (Mac mini M4, 4x, one day race on Tahiti Road with seven skins, the pack of 8,751 pictures, the engine with `docs/hd/engine-why.patch`; from the start of the game, menus
  included, 2,818,048 lookups of which 159,522 found no picture): 83 % are the figures of the race (`font/racefont.dat`, strips of 8 lines), 14 % a picture that is entirely empty (4,096 bytes at zero: nothing to redraw),
  3 % the pictures of menus and films before the race. No shape of a car or of the course among them. The study says "other palette" for the figures: their picture follows every palette, so what fails is
  that the shape does not lie inside one upload.
  The same with the full pack of 0.2.0 (work/hd-9, engine 309fed69 with the study patch, 4x, 2026-12-27; menus included). A night race on Tahiti Road, 3,014,656 lookups, 207,096 without a picture: 87 % the figures of the race,
  11 % the empty picture, 2 % menus and films. Races on Rome Night, Smokey Mountain North and Seattle in one session, 4,915,200 lookups, 326,226 without: 78 % the figures, 21 % (66,976, on Rome Night only) shapes with the palette of the
  soft round spot of `crstim.arc` (64 x 64 dots, 16 greys: the glow of the lamps), under 2 % menus and films. Then one course at a time: Red Rock Valley 148,614 without of 1,900,544 (56 % figures, 40 % glow), Special Stage Route 5
  176,224 of 1,835,008 (47 % figures, 50 % glow), Green Forest 94,994 of 1,703,936 (91 % figures, 4 % shapes whose palette is all zeros: they draw nothing). No shape of a car or of a course among them on these seven courses; the
  others were not named shape by shape. On the wall of Red Rock the letters SUBARU show dots when the car touches the wall: that is the HD picture, 128 dots wide on the disc and 512 in the pack, seen very near.
- **White under the bridge of Green Forest**: the sky of that course (`bgsobj/mskyX_2`), pale grey-blue on one side and white towards the sun. The same with HD off, and with the engine's software drawing (`--renderer software`, console's resolution, HD off).
- **The figures of the race, for 0.2.1** (`letters()` in `gt2_hdpack.py`). The engine finds a picture for a shape over several uploads since kit-common 1888fbaa (the same change as our 29118e2d; it is in kit-common-next 95c5969d,
  not in 309fed69 of 0.2.0). `font/racefont.dat` is ONE picture of 512 x 256 dots in 4 bits, sent in 32 strips of 8 lines. Our first try read it as four columns side by side: each strip was drawn beside strips that do not touch it, and that
  made the dark dots and the notches in the letters; the letters themselves have an empty line around them. Four alphabets: three with levels up to 14 or 15, the smallest stops at 3 and is drawn with its own scale. The AI's drawing is put
  back to the 16 levels, so one picture follows every palette. Looked at by eye outside the game: no dot, no notch, no joint. Seen in the game at 4x (Apple M6, engine 95c5969d, disc 1, 2026-12-27).
- **The panel of the race, for 0.2.1** (`panel()`): the rev counters, the speed, the gear, the place and km/h are another picture, 256 x 234 dots in 4 bits (`arcade/game_status_files.gz`, CRC 3e2cf20b, the same on both discs), without a
  palette on the disc. 0.2.0 had it by pass 1 only: large steps at 4x, and two orange corners above "km/h" that came in from the cell above. The counter could not show it: a picture of pass 1 counts as HD. Now each of its 32 cells is drawn
  alone and put back to the 16 levels; places, km/h, mph and SEIKO are written the other way round (0 the letter, 15 see-through). Seen in the game at 4x on Red Rock Valley and Rome Night: smooth, the corners are gone.
- **What the two together change** (30 s on each course, 4x, Apple M6, the same program with the pack of 0.2.0 and with the new one, shapes drawn in HD): Special Stage Route 5 86.4 -> 100.0 %, Red Rock Valley 89.1 -> 100.0 %, Rome Night
  88.0 -> 100.0 %, rounded to one decimal. 1,192 MB at the highest. No gap in the sound (silent test output). The speed on a slower Mac is measured apart.
- **The glow of the lamps, for 0.2.1** (`glow()`, `soft()`): 0.2.0 has NO picture for it. Its header in `crstim.arc` places it past the right edge of the video memory (x 1016, 16 words), so the search for headers left it out. 64 x 64 dots,
  16 greys from half to full: its lowest level is half of the brightest, so its edge is a hard step on the console too. The new picture goes down to nothing over about two dots. Seen in the game at 4x on Special Stage Route 5 and Rome Night: no step, no dark fringe.
- **Pictures without the AI** (`tools/run/passes.py`, the pack of 0.2.1 beside one made without the AI, 2026-12-27): of 10,768 pictures 4,282 have pass 1 only. 4,244 of them are only the spare drawing of a picture that has the AI's too, for a
  palette that is not on the disc (a fade, a page that shades it). 38 pictures have no other: the panels, texts and cursors of the Arcade menus (`arcade/arc_panels*`, `topmenu_panels*`, `arc_goodies*`, `gt_cur*`, `title_item`, `setting`,
  `langsel` and others): the disc gives them without the palette that the menu uses. The engine's counters count them as HD: the "100 %" of the menus says that they are enlarged and cleaned, not that the AI drew them. The way of `panel()`
  (levels, one drawing for every palette) may serve there too: next version. In the panel of the race, 13 % of the squares are still by pass 1: the arrows and small drawings beside the figures.
- **The menus of the Gran Turismo disc, a study for 0.3.0** (2026-12-27, `work/menu`, not in the kit). `gtmenu/commonpic.dat`: 458 screens, `commonpic.idx` gives the places. A screen: "GTMP", 2,016 entries of 32 bits (32 x 63 tiles of 16 x 8
  dots; bits 0-4 column, 8-13 row, bit 7 = one plain colour, held in the high half; else bits 16-27 number of the tile, 28-31 palette), 16 palettes of 256 at 8068, the tiles at 16384, 32 side by side: the game sends them as they are, in
  strips of 512 x 8 dots. The tiles lie in no order, so a screen is drawn whole and then cut. The texts: `gtmenudat.dat` of each language, about 3,380 gzip parts (the low two bits of a place are not part of it), a list "GMLL" of the same
  entries, 1,024 bytes of palettes, then one picture of 512 dots in 4 bits, sent whole. Checked: the pictures that the game sent for its home menu are strips of screen 443. The common pictures: 8,600 different strips, 349 pages of the AI
  (the whole pack of 0.2.0: 769). The texts: about 3,095 different pictures in each language, about 5,000 pages each: too long for the AI. The home menu, a list of cars and a list of races made with both passes and looked at outside
  the game: no joint between tiles. All 458 screens, both passes, Mac mini M4, 3 processes, other jobs beside: 838 s, 8,600 pictures, 139 MB on disk, 7,272 MB of memory at the highest (to be brought down before it goes in a kit).
- **The menus of the Gran Turismo disc, in the kit (0.3.0)** (`screens()`, `tiles()`, `icons()` in `gt2_hdpack.py`). The screens are drawn whole by the AI and cut back into the game's tiles (`follow=1`: each tile takes its own 256 colours
  again, so no joint between them). The texts stay original (15,361 different pictures in the five languages): the AI breaks their letters (a sheet), pass 1 alone changes almost nothing there and would add about 1.5 GB and an hour. Small letters that
  the AI also draws wrong keep pass 1 (`SMALL_LETTERS`: boxes by screen): the credits under the city map and the subtitle of the logo (holes), the histories of the makers (false accents, lines that run into each other, lost crossbars: Nissan,
  Shelby) and, so that they read alike, the legal notices. A mask computed from the drawings (distance per dot, mean per block, density of edges) was tried and dropped: none keeps the AI on the map's thin streets and pass 1 on the letters.
  The pointer, the drivetrain drawings, the badges and parts of Gran Turismo Mode and the Arcade menu panels have the AI: their palettes lie in their own last lines (`PANELS`).
- **The sheet of letters of Gran Turismo Mode** (`arcade/gtmode_font.tim`) keeps the first pass alone (`SHARP` in `gt2_hdpack.py`): seen on a sheet (original, pass 1, both passes), the AI bends the accents and
  pierces the joined letters. It is drawn in the home menu and the menus after it (0.3 % of the shapes counted there: it was missing from the count
  without the first-pass pictures); the headings and the lists seen there stay as on the disc.
- **Making the menus**: the whole screens' surroundings are held as 16-bit arrays (read phase peak 1.1 GB). Measured on a Mac mini M6 (12 cores, 6 programs at once, 2026-12-28): disc 1 with the AI 746 and 880 s, then the
  menus added from disc 2 424 to 579 s; most memory of all the programs together 5.6 GB (disc 1, last step) and 4.7 GB (the add, 3.9 GB with 4 programs at once, 540 s against 441). Before `gt2_hdpack.py` dropped the fourth
  channel of the AI's answers itself, the add took 9.4 GB: the common tool drops it with one object a dot.
- **Drawn in HD, or only in the pack?** Up to 0.2.0 our counts read `matched_draws` (the pack has a picture for the shape); since 2026-12-27 they read `applied_draws` (it was drawn with it). Both go up once at most for a shape. The pack of
  0.2.0 counted again with both (Mac mini M4, 4x, build-64, disc 1 in English, 40 s of each race, other jobs beside): Tahiti Road 91.6 % drawn in HD, Red Rock Valley 90.4 %, Rome Night (night) 87.8 %; in the races at least 99.99 % of the shapes with
  a picture were drawn with it. Options and Arcade menu 100 %, choice of the car 99.95 %. The gap passes 1 % in two places: loading before a race (99,229 of 100,874) and the start (486 of 558). In the engine a shape with a picture stays
  original while that picture is still being read from the disk; that this is the reason here was not measured. So the "85 to 95 % of the shapes" of 0.2.0 holds on these three courses; the other 27 were not counted again.
- **Common tool of 0.2.0: hdtool 6838abb** (`dualpass.py` and `dualpass_dml.py`, both copied as they are, side by side). It lays what a night skin changes over the drawing it shares with the day: the 21 skins tried have
  0 square far from the original, 24 before. `--directml` (Windows, NVIDIA, by Gregware-p's way) was not tried here.
- **Night cars and colours** (same run; Tahiti Road with its night flag set in memory): 7 of 7 night skins found, 92.3 % of the shapes, 0 unknown code, 0 sound gap. The Corvette seen in white, black and red on its page.
  Two black squares on the bonnet of the night Corvette were ours: where a night skin shares the drawing of its day skin, the common tool laid the whole drawing over the small ones, so the lit lamps were
  covered (7 of the 21 skins tried, all of the night). `tools/run/skincheck.py` finds it outside the game: 24 squares before, 0 with the change asked for in the common tool (pass 1 only).
  The first full pack still had 610 wrong squares in 201 of the 2,036 car pictures: by day the palette of a lamp is empty, so the AI drew the shared drawing without the lamp. `lit()` now gives an empty entry
  the colour it has with another skin. Then a dotted outline of the lamp stood on the day car, found by eye: a dot at the border took an entry that has a colour by day too. `kinds()` tells the common tool which
  entries are lit together (`Art.kinds`, in the common tool since 3fa7aae). `skincheck.py` counts those specks as well, and `skinview.py` puts original and pack side by side (its pictures hold game art: never commit them).
  Eight cars, day and night, with the AI (Mac mini M4): 37 squares, then 0 squares and 2,127 specks, then 0 and 0.
- **The whole pack, both passes** (disc 1, hdtool 3fa7aae, Mac mini M4, 4 processes, the AI program already there, 2026-12-27): made in two runs, stopped on purpose at 309 of 769 pages of the AI and continued: 348 s and 966 s. In one go it would
  be about 19 min 20 s (computed: the second run and the AI's part of the first, 192 s). The older tool took 24 min 22 s. 10,734 pictures, 681 MB on disk; 5.2 GB of memory at the highest while it is made. Outside the cars the 8,698
  pictures are the same as in the pack before. 2,220 car skins checked: 0 squares, and 94 specks in 10 skins: a lamp's light over texels that are empty for every skin. Corrected in hdtool 6838abb; the 13 cars that
  the check named, made again: 0 (work/lamp3). The whole pack with 6838abb is made by the click in the kit's launcher.
- **Memory with that pack** (same machine, engine 64014b5e, 4x, four races on three courses in one session, `memory_tour.py 4 36`): 1,031 MB in the menu, then 1,207, 1,301, 1,315 and 1,344 MB after each race, 1.4 GB at the highest; 393 MB at
  the highest without HD. 0 unknown code, 0 sound gap (silent test device).
- **Scene by scene with that pack** (`docs/hd-coverage.json`, written by `tools/run/coverage.py`): title, options, Arcade menu and choice of the car 100 % in the five languages, three races 90.5, 92.2 and 92.5 %; disc 2 up to its first menus: title
  100 %, the menus themselves 0.5 to 1.5 %.
- **30 courses in one session with that pack** (same machine, build-64, 4x, `tools/run/courses.py 1/1 15`, 2026-12-27, `docs/hd/courses-30.json`; 15 s driven on each; 30 pictures looked at: 30 different courses): 49.68 to 49.82 pictures a second
  (full speed is 49.75), 0 sound gap (silent test device, 0.93 to 0.95 of the sound taken), 0 unknown code. Memory after each: 1,089 MB after the first, 1,197 at most, 1,088 after the last; the last ten add nothing (98 MB less); 1,236 MB at
  the highest. HD: 84.6 % (Special Stage Route 5) to 94.8 % (Smokey Mountain North). Not driven then: the same courses in reverse and for two players (below), Max Speed Attack.
- **The courses in reverse and two players** (2026-12-28, Mac mini M6, engine 042dc5e4, the pack of 0.3.0, 4x, by script, silent test device; for 0.4.0, not released). The 23 courses in reverse (Green Forest Roadway has none;
  Pikes Peak Downhill is its own course, driven with the 30): 99.0 to 100 % of the shapes in HD, 49.68 to 49.86 frames a second, 0 sound gap, 0 unknown code, 1,243 MB at the highest. A 2 Player Battle on Tahiti Road to the arrival of
  the first car, both views in HD: 99.3 % of 9,360,831 shapes, 0 sound gap, 0 unknown code. The black and red boxes behind the figures of the race are the game's own (same picture without HD). The texts of the Gran Turismo menus stay
  original in 0.4.0: the sheet made for 0.3.0 shows the AI breaking their letters, and nothing has changed there.
- **0.3.0 updated to 0.4.0** (2026-12-28, Mac mini M6, macOS kit of 7277102 built on our own Macs, by script, silent test device): 0.3.0 (kit of 1da4c09, the released program) set up by clicks for both discs, a race saved, one save
  state in the Arcade menu and one in a race, HD on; the new zip over the folder. Generate & rebuild updated each program (100 and 90 s) and the second start goes straight to the game. Memory card, switches, pack (19,373 pictures)
  and states unchanged; in `settings.toml` only the path of the disc. Both 0.3.0 states loaded by 0.4.0. PLAY with HD on kept the pictures. Then disc 1: a race, 98.7 % in HD; Gran Turismo Mode: a used car bought, licence B-1
  driven, a race of three laps (98.8 % in HD, 49.75 pictures a second), saved with 3,677 credits and loaded again. 0 sound gap, 0 unknown code.
- **The 30 courses and the menus again for 0.4.0** (2026-12-28, Mac mini M6, engine 042dc5e4, the pack of 0.3.0, 4x, by script): `courses.py 1/1 15`: 98.9 to 100 % of the shapes in HD, 49.67 to 49.84 pictures a second, 0 sound
  gap, 0 unknown code, 1,232 MB at the highest. The screens of both discs counted again (`docs/hd-coverage.json`): as for 0.3.0, within the timing of the screens. At the start of the Gran Turismo disc, one run of three drew none of
  its logos in HD, the two others 450 and 468 shapes (0.3.0: 522).
- **30 minutes of races with 0.4.0** (2026-12-28, Mac mini M6, the folder updated from 0.3.0 above, HD on, 4x, `tools/run/player.sh ... soak`, other jobs running on the computer): four races to their end, 49.77 pictures a second,
  slowest half minute 49.72, 0 sound gap (silent test device), 0 unknown code, 98.9 % of 63,332,973 shapes in HD, 1.3 GB at the highest.
- **The texts of the Gran Turismo menus, tried again for 0.5.0** (2026-12-28, not in the game). A scaler that interpolates the letters and pulls their contrast back draws them cleanly on a sheet made from whole screens, but the pack
  would need hours of the pure Python tool (983 million dots) and about 1.5 GB. The engine's `texture_filtering = "xbr"` hardly changes them. The same scaler as a shader (Mac mini M6, menus of the licences) makes them smoother but
  leaves a break at the edge of every 16 x 8 tile: the neighbour on screen is the neighbour in video memory for under 1 % of the tiles. The texts stay original. `tools/run/compare.py` takes `FILTERS=0,3` to photograph the filters.
- **The Sunday Cup to its end and a licence, saved and loaded** (2026-12-28, Mac mini M6, the 0.4.0 build with its HD pack, `tools/run/gt1.py BLCS` then `load`): from an empty card a used car bought, licence B-1
  passed, the three races of the cup to their results (6th each, two laps, 355 s, 270 s and 357 s, 49.75 pictures a second, 98.7 to 100 % of the shapes in HD), saved with 4,177 credits on day 5. After a new start: the same credits and day, the RX-7 in the
  garage, a trophy beside test B-1 in the licence list, 6th against each of the three courses on the cup's page. In memory everything below 0x801D55E0 came back identical; above it lies the last race's data, its prize list first. 0 sound gap (silent test
  device), 0 unknown code. The cup is three separate races: the game's only series with points, the GT World League, asks for the IA licence and was not tried. On Red Rock Valley the script drives behind an opponent: along the middle of the road its car stays
  stuck in a bend before the line.
- **Night race with that pack** (same machine, engine 64014b5e, 4x, Tahiti Road): 7 of 7 night skins, 89.9 % of 1,504,343 shapes, 1,194 MB in the race (305 without HD), 0 unknown code, 0 sound gap (silent test device).
- **"Lap" read "LaD" with HD** (0.4.0, found on a still of 2026-12-28; fixed for 0.4.1). The race font (`font/racefont.dat`, 512 x 256 in 4 bits, sent in strips of 8 lines) holds every alphabet in one picture, and nothing
  was cut or given a wrong neighbour: both passes themselves filled the corner between a small letter and its tail of one dot (the p became a D), and drew the bars of f and t as slopes. A sign lower than 20 lines now keeps
  the disc's shapes, 4 times larger, only its corners cut (`small_signs`, `true_shapes`); the large figures keep both passes. A sheet of every HD letter and digit of both discs beside its original found two more damaged
  places, the words on the licence badges and the timekeeper's name on the dashboard: the first pass alone draws them. Checks: `tools/assets/selftest_gt2_letters.py` (fails 5 ways on the 0.4.0 tool) and
  `selftest_gt2_packversion.py`. The pack's version is 5, and the number in `mods/plugins/gt2_hd_textures.cpp` must follow it: the first update test kept the old pictures because the launcher still expected 4.
- **0.4.0 updated to 0.4.1** (2026-12-29, Mac mini M6, macOS kit of 1771da4 built on our own Macs, by script, silent test device): the 0.4.0 kit set up by clicks for both discs, given the memory cards, settings, save
  states and pack of the folder of the 0.3.0 update above, then the 0.4.1 zip over it. Each program asked for Generate & rebuild and was updated (85 and 65 s) and the second start goes straight to the game. Card, switches
  and states unchanged, in `settings.toml` only the path of the disc; two old states load, the saved Gran Turismo game loads with its 3,677 credits. The first PLAY with HD made the pictures again (about 15 minutes, a race
  98.7 % in HD), the first start of Gran Turismo Mode added its menus (8 minutes, 19,373 pictures). Replayed once more from the race letters that the 0.4.0 tool makes: after PLAY the 32 strips are those of this version and
  the race reads "Lap", "Lap Time", "Best Lap".
- **A picture of another run read as the new one** (2026-12-29): a race photo with the old "D" after that update was a leftover: `tools/run/player.sh` did not empty `logs/shots` before a run, and `cp` gave the old file
  the time of the copy. It empties the folder now, as `run.sh` does.
- **The 30 courses and the menus again for 0.4.1** (2026-12-29, Mac mini M6, engine 042dc5e4, the pack that the update above made, 4x, by script): `courses.py 1/1 15`: 98.9 to 100 % of the shapes in HD, 49.68 to 49.86 pictures
  a second, 0 sound gap (silent test device), 0 unknown code, 1,237 MB at the highest (`docs/hd/courses-30-0.4.1.json`). The screens of both discs counted again (`docs/hd-coverage.json`): as for 0.4.0, except two that move
  with the timing of the screen: loading 96.5 % (0.4.0: 98.2; 0.3.0: 96.8) and the start of the game 42.3 % (0.4.0: about 12). The shares by pass are still those of the 0.3.0 count.
- **5 minutes of races with 0.4.1** (2026-12-29, Mac mini M6, the folder updated from 0.4.0 above, kit of 1771da4, HD on, `tools/run/player.sh ... soak`, nothing else running): 49.79 pictures a second, slowest half
  minute 49.72, 0 sound gap (silent test device), 0 unknown code, 98.8 % of 9,014,720 shapes in HD, 1.2 GB at the highest.
- **Dithering off** (2026-12-29, for 0.4.1; Mac mini M6, 4x, HD on, the debug command `dithering` in one run: the Arcade menu, the grid and the road of Special Stage Route 5 (night), Red Rock Valley and Grindelwald, and the
  pause). With `on`, the engine's default, the 4 x 4 pattern lies on the console's grid: every dot of it is 4 dots wide at 4x and covers sky, walls, road and the rear-view mirror. `fine` leaves a grain of one dot.
  `off` draws in true colour: smooth, no bands seen in these scenes, the pause as it should. Both `game.toml` now say `off`; the player's choice (F10, Dithering) still comes first. Gran Turismo Mode's screens were not
  compared. 0 unknown code, 0 sound gap.
- **The final 0.4.1 kit** (2026-12-29, Mac mini M6, kit of 936efe9 built on our own Macs, by script, silent test device): over a new 0.4.0 installation of both discs with the memory cards, settings and save states of the
  test above, HD off. Both programs asked for Generate & rebuild and were updated (126 and 116 s), then start straight; cards and states unchanged, `dithering = "off"` in both installed `game.toml` and at run time, two
  old states load, the saved Gran Turismo game loads with its 3,677 credits. F10 opens the game's menu (a sample of the process shows its loop drawing the panel). The debug commands get no answer while it is open, so
  nothing was chosen in it and it was not closed by script.
- **30 s pair** (disc 1, Tahiti Road, same buttons, same end position): `work/film-hd/`, original pictures and HD at 4x, with the game's sound; 1,502 pictures. The HD take is made picture by picture: it says nothing of the speed.
