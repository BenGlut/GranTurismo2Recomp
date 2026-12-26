# Gran Turismo 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 667,965,648 bytes, MD5 fb8bb09bd8d8bb1eaf517ee8587305c1, SHA-1 a04cec5a45c4b3e4667e08df895f0018b83cb2d2, CRC-32 e894a117.
- Serial SCES-02380, volume GRANTURISMO2. Program SCES_023.80: load 0x80010000, entry 0x8005D640, size 0x99000.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x800A9000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4376. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh gt2-gen tools/run/generate.sh
tools/heavy_lock.sh gt2-build tools/run/build.sh
tools/heavy_lock.sh gt2-first tools/run/run.sh build-release tools/run/first_run.py
```
