# Inscryption Gamepad Fix

Unofficial patch that enables the console-style **gamepad controls** included in the PC build of *Inscryption* and adds navigation for menus and objects that lack gamepad support.

Made for **Steam Deck**, with a Windows installer also included. The trackpad remains available as a mouse when an object is awkward to select with buttons.

**Download:** [InscryptionGamepadFix_v1.0.zip](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest) from GitHub Releases. Use the release archive, rather than the **Source code** download.

**Supported game:** Steam build `8988081`. Main playtesting: Steam Deck, native Linux version, several complete Kaycee's Mod runs. Story acts and the finale have not been fully tested; Windows playtesting has been limited.

| Language | Guide |
|---|---|
| English | [docs/GUIDE_en.md](docs/GUIDE_en.md) |
| Русский | [docs/GUIDE_ru.md](docs/GUIDE_ru.md) |
| Українська | [docs/GUIDE_uk.md](docs/GUIDE_uk.md) |

## Quick start

Close the game and back up your saves before installing. The installer backs up modified game files, not saves.

- **Steam Deck:** use the native Linux version. In Desktop Mode, extract the release archive, open a terminal in that folder and run `sh install_deck.sh`. In Steam Input, choose a gamepad layout and set the right trackpad to act as a mouse.
- **Windows:** install [Python 3](https://www.python.org/downloads/), extract the release archive and run `install.bat`. Use a gamepad layout in Steam Input.
- **Remove:** from the extracted patch folder, run `sh install_deck.sh --restore` on Deck or `install.bat --restore` on Windows. Restore from backups before updating the game; they belong to the version you patched. Steam's **Verify integrity of game files** can restore the current game version and may remove changes from other mods too.

Before applying the patch, the installer checks file checksums. If files differ from the supported originals or known patched versions, it stops before making changes. A different build, another mod or damaged files can cause a mismatch.

See the language guides above for controls, manual game-path selection and troubleshooting.

## What is in this repository

- `installer/`: the installer (Python standard library only) and per-platform payload: a manifest of byte edits plus the navigation library.
  **No game files are distributed**: your own installed copy is edited in place.
- `source/MenuNav/`: the navigator (C#), called by the game every frame; `source/AsmPatcher/`: Mono.Cecil tool that inserts that call into `Assembly-CSharp.dll`.
- `tools/patch_gamepad.py`: the original research script (UnityPy) the byte edits were derived from.
- `docs/build_guides.py`: the translation source for the three language guides. Run `python docs/build_guides.py` after editing it.
- `steam/`: Steam Community BBCode, localized title and description fields, and separate section files. See [Steam guide setup](steam/README.md).

## Building a release

The release zip additionally contains self-contained `AsmPatcher` binaries (win-x64 / linux-x64, built with
`dotnet publish -r <rid> --self-contained -p:PublishSingleFile=true -p:PublishTrimmed=true`) placed in `installer/payload/<platform>/`.

The archive places `install.py`, `ggpatch.py` and `payload/` alongside the launch scripts. Running the launcher from a source-code checkout without this release layout is not the installation method described above.

## Disclaimer

Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk; back up your saves. MIT licensed (see `LICENSE`).
