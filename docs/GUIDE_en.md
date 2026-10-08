# Inscryption: Gamepad controls for Steam Deck and PC (no mouse needed)

The console versions of Inscryption have proper gamepad controls. The PC build contains that code too, but it is switched off, so on Steam Deck you end up steering a cursor with the trackpad for every single action.

This patch turns the console controls on and adds navigation in the places the game never built it for. The trackpad keeps working as a mouse, so you can still use it whenever something is awkward.

## What has been tested

- Steam Deck (the native Linux version of the game), Steam build 8988081.
- Played mostly in Kaycee's Mod: several full runs, including Leshy's surrender at the end.
- Other modes (the three main-game acts played separately, the finale) were not tested one by one. See the limitations below.

## Controls

| Button | Action |
|---|---|
| **D-pad / left stick** | Move between cards, slots and menu items |
| **A** | Select / play a card / press |
| **B** | Cancel; "back" in the Kaycee's Mod menus |
| **X** | Ability info of the selected card (press again for the next ability, again to close the rulebook) |
| **RT (or LT)** | End your turn, i.e. start the attack step |
| **LB / RB** | Cycle through the available targets. Use it when the D-pad is busy (walking around, the game's own navigation) or the thing you need is not reachable with it, e.g. Leshy's olive branch when he surrenders |
| **Right stick** | Camera; turn the rulebook pages |
| **Start** | Pause / menu |

Touch the trackpad and the game switches to mouse mode. Press any gamepad button to switch back.

## Install on Steam Deck

1. Switch to Desktop Mode (Steam button → Power → Switch to Desktop).
2. Download the archive InscryptionGamepadFix_v1.0.zip from the Releases page and extract it (for example into Downloads).
3. Close Inscryption. Open a terminal in the extracted folder (right click → Open Terminal Here) and run: sh install_deck.sh
4. The installer checks your game version first and tells you what it did. Then return to Game Mode.
5. Open Inscryption's page → the gamepad icon (Controller Settings) → choose the template with gamepad on the sticks and the right trackpad as mouse (file name controller_neptune_gamepad+mouse). Layouts that emulate keyboard and mouse will not work: the game never sees a gamepad.

## Install on PC (Windows)

1. Python 3 is required (python.org).
2. Close the game, extract the archive and run install.bat.
3. Use a normal gamepad (Xbox / PlayStation through Steam Input both work).

## Uninstall

- Run the installer again with --restore (Deck: sh install_deck.sh --restore, PC: install.bat --restore).
- Or use Steam: Properties → Installed Files → Verify integrity of game files. Backups of everything touched are kept next to the originals as *.gamepad_bak.

## What works

- Main menu, pause menu and the whole of Kaycee's Mod menus.
- The table: hand, board, card choice, items.
- Walking around the cabin (look with the right stick, LB/RB cycles through objects), the clock, totems, the safe.
- Leshy's olive branch when he surrenders (LB/RB to select it, then A).

## What does not work / is awkward

- This is an add-on on top of the game, not a rework: it guesses the neighbouring target from its position on screen. The cursor sometimes stops at an odd place; use LB/RB or the trackpad in those spots.
- Not tested separately: the individual acts of the main game, the finale, PC with a gamepad (it installs and runs, but has been played very little).
- A game update or "Verify integrity of game files" removes the patch; just run the installer again. If the game has been updated, the installer says so and changes nothing: the patch is built for Steam build 8988081.
- Saves and achievements are not touched, but it is wise to back up SaveFile.gwsave before you install anything.

## How it works (short)

The game's assets contain a ready console gamepad layout and the component that switches into gamepad mode; both are disabled. The installer enables them (a few bytes in 7 game files) and adds a small library, InscryptionGamepadNav.dll, which the game then calls every frame to handle screens that have no gamepad navigation of their own.

No game files are distributed: the installer edits your own copy, after checking checksums of the originals. Everything is open source.

## FAQ

**Is it safe for my save and achievements?**  
Yes, the patch touches only the game's code and input settings. The installer makes backups; saves are never modified.

**Will Steam overwrite it?**  
Steam restores the original files on an update or integrity check. Run the installer again after that.

**It says my game version does not match.**  
The patch only supports build 8988081. If Steam updated the game, wait for a new patch version on the GitHub page.

**Can I use it with other mods?**  
Probably, as long as they do not modify the same files. If the installer refuses because files differ, another mod changed them.

## Links

- [Download (GitHub Releases)](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest)
- [Source code and issues](https://github.com/Alexsander720/inscryption-gamepad-fix)

*Unofficial community patch. Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk.*
