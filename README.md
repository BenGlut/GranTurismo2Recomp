# Gran Turismo 2 Recompiled

Gran Turismo 2 for the PlayStation (Europe (PAL), two discs: Arcade Mode SCES-02380 and Gran Turismo Mode SCES-12380), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**Early work: there is nothing to download yet. The Arcade disc starts and reaches its menus and races; no race was finished yet.** [NOTES.md](NOTES.md) says what is known.

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with its `.bin` file.

## Build from source (not tested yet)

```bash
git clone --recursive <this repository>
# Arcade Mode disc
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/disc 1.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Gran_Turismo_2_Arcade
# Gran Turismo Mode disc
python3 psxrecomp/psxrecomp_cli.py generate --config Gran_Turismo_2_GT_Mode.game.toml --project-root . --disc "path/to/disc 2.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config Gran_Turismo_2_GT_Mode.game.toml --project-root . --build-dir build-release --target psx-runtime-gt-mode --exe-basename Gran_Turismo_2_GT_Mode
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer.

Unofficial fan project. Gran Turismo 2 belongs to its owners. Licence: [LICENSE](LICENSE).
