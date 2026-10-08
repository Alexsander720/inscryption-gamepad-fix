Inscryption Gamepad Fix (unofficial)
====================================

Supported game: Steam build 8988081.
Close the game and back up your saves before installing.

Steam Deck: use the native Linux version. In Desktop Mode, extract this
archive and open a terminal in the extracted folder. Run:
  sh install_deck.sh
Then choose a gamepad layout in Steam Input with the right trackpad set
to act as a mouse. Keyboard-and-mouse-only layouts will not activate
gamepad mode.

Windows: Python 3 required. Extract this archive and run install.bat.
Use a gamepad layout in Steam Input.

Remove from the extracted folder:
  Steam Deck: sh install_deck.sh --restore
  Windows:    install.bat --restore
Restore from backups before updating the game: they belong to the version
you patched. Steam's Verify integrity of game files can restore the current
game files and may also remove changes made by other mods.

The installer checks game-file checksums before applying the patch and
stops if they differ. It backs up modified game files, not your saves.

Main playtesting: Kaycee's Mod on Steam Deck. Story acts and the finale
have not been fully tested; Windows playtesting has been limited.

Full instructions: GUIDE_en.md / GUIDE_ru.md / GUIDE_uk.md.
Source code and current guides:
https://github.com/Alexsander720/inscryption-gamepad-fix

Unofficial community patch. Not affiliated with Daniel Mullins Games or
Devolver Digital. Use at your own risk.
