# Inscryption Gamepad Fix

Unofficial patch that turns on the console-style **gamepad controls** that are already inside the PC build of *Inscryption*
(switched off by the developers), and adds D-pad navigation where the game has none. Built for **Steam Deck**, also works on Windows.
No mouse needed; the trackpad still works as a mouse.

**Download:** [latest release](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest)  ·  Supported game: Steam build `8988081`

| Language | Guide |
|---|---|
| English | [docs/GUIDE_en.md](docs/GUIDE_en.md) |
| Русский | [docs/GUIDE_ru.md](docs/GUIDE_ru.md) |
| Українська | [docs/GUIDE_uk.md](docs/GUIDE_uk.md) |

## Quick start
- **Steam Deck (Desktop Mode):** extract the release zip, open a terminal in that folder, run `sh install_deck.sh`, then pick the
  "gamepad with mouse on the right trackpad" Steam Input template for the game.
- **Windows (Python 3 needed):** extract the zip, run `install.bat`.
- **Uninstall:** `--restore` (e.g. `sh install_deck.sh --restore`) or Steam's "Verify integrity of game files".

The installer checks file checksums first and refuses (changing nothing) if your game version is not supported.

## What is in this repository
- `installer/`: the installer (Python standard library only) and per-platform payload: a ~2 KB manifest of byte edits plus our navigator DLL.
  **No game files are distributed**: your own installed copy is edited in place.
- `source/MenuNav/`: the navigator (C#), called by the game every frame; `source/AsmPatcher/`: Mono.Cecil tool that inserts that call into `Assembly-CSharp.dll`.
- `tools/patch_gamepad.py`: the original research script (UnityPy) the byte edits were derived from.
- `docs/`, `steam/`: guides (three languages) and the Steam Community guide texts in BBCode.

## Building a release
The release zip additionally contains self-contained `AsmPatcher` binaries (win-x64 / linux-x64, built with
`dotnet publish -r <rid> --self-contained -p:PublishSingleFile=true -p:PublishTrimmed=true`) placed in `installer/payload/<platform>/`.

## Disclaimer
Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk; back up your saves. MIT licensed (see `LICENSE`).
