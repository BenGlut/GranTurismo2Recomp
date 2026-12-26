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
