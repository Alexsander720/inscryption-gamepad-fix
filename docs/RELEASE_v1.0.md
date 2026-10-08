## Inscryption Gamepad Fix v1.0

Unofficial patch that enables the console-style gamepad controls included in Inscryption's PC build and adds navigation for menus and objects that lack gamepad support.

**Download `InscryptionGamepadFix_v1.0.zip` below.** The Source code archives are for development and do not include the complete release installer.

- **Supported game:** Steam build **8988081**. The installer checks file checksums before applying the patch and stops if they do not match.
- **Steam Deck:** use the native Linux version. Close the game, extract the archive and run `sh install_deck.sh` in Desktop Mode. In Steam Input, use a gamepad layout with the right trackpad set to mouse.
- **Windows:** Python 3 required. Close the game, extract the archive and run `install.bat`. Use a gamepad layout in Steam Input.
- **Remove:** `sh install_deck.sh --restore` on Deck or `install.bat --restore` on Windows. Restore from backups before updating the game. Steam's file verification can restore the current game files and may remove changes from other mods too.
- **Guides:** [English](https://github.com/Alexsander720/inscryption-gamepad-fix/blob/main/docs/GUIDE_en.md) · [Русский](https://github.com/Alexsander720/inscryption-gamepad-fix/blob/main/docs/GUIDE_ru.md) · [Українська](https://github.com/Alexsander720/inscryption-gamepad-fix/blob/main/docs/GUIDE_uk.md). Copies are included in the archive.

Main playtesting was on Steam Deck in Kaycee's Mod. The story acts and finale have not been fully tested; Windows playtesting has been limited. Other-mod compatibility has not been verified. The trackpad remains available for objects that are awkward to select with buttons.

No original game files are distributed. The installer modifies your installed copy and backs up changed game files; it does not back up your saves. Keep a save backup before installing.

Unofficial community patch. Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk.
