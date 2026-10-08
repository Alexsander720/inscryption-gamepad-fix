# Inscryption: gamepad controls on Steam Deck and PC

## What the patch does

Inscryption's PC build contains console-style gamepad controls, but they are disabled. This unofficial patch enables them and adds navigation for menus and objects that lack gamepad support.

You can select and play cards, browse menus and end your turn with a gamepad. The trackpad still works as a mouse when you need it.

**Download:** [InscryptionGamepadFix_v1.0.zip](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest) from GitHub Releases. Use the release archive, rather than GitHub's Source code download.

## Before you install

- Supported game version: **Steam build 8988081**. The installer checks the game files against checksums for this build before applying the patch.
- On Steam Deck, use the **native Linux version**. These instructions do not cover running the Windows version through Proton.
- Close Inscryption before installing or removing the patch.
- Back up your saves, including `SaveFile.gwsave`. The installer backs up modified game files, not your saves.

## Install on Steam Deck

1. Switch to Desktop Mode: **Steam → Power → Switch to Desktop**.
2. Download [InscryptionGamepadFix_v1.0.zip](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest) and extract it, for example into Downloads.
3. Open a terminal in the extracted folder: **right click → Open Terminal Here**. Run:

   ```sh
   sh install_deck.sh
   ```
4. Wait for the installer to finish successfully, then return to Gaming Mode. If it reports an error, see Troubleshooting below.
5. Open Inscryption in your library and select the **controller icon → Controller Settings**. Choose a gamepad layout and set the **right trackpad to act as a mouse**. A layout that sends only keyboard and mouse input will not activate gamepad mode.
6. Launch the game and press a gamepad button. Check that the D-pad moves between menu items and A selects one.

## Install on Windows

1. Install [Python 3](https://www.python.org/downloads/). Enable the Python launcher or add Python to PATH so the installer can find it.
2. Download [InscryptionGamepadFix_v1.0.zip](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest), extract it and close the game.
3. Run `install.bat` from the extracted folder and wait for the success message.
4. Connect your controller and use a gamepad layout in Steam Input. For PlayStation controllers, configure Steam Input to send gamepad input.
5. Launch the game and check the main menu controls. Windows playtesting has been limited; see Tested coverage and limitations.

## Controls

| Button | Action |
|---|---|
| **D-pad / left stick** | Move between cards, board slots and menu items; move around the cabin where supported |
| **A** | Confirm, select an object or play a card |
| **B** | Cancel; go back in Kaycee's Mod menus |
| **X** | Show information about the selected card's abilities; press again to cycle through its available icons |
| **RT / LT** | End your turn and start the attack phase |
| **LB / RB** | Cycle through selectable objects, including those the D-pad cannot reach |
| **Right stick** | Look around; turn pages in the rulebook |
| **Start / Menu** | Open the pause menu |

Button names follow the Xbox / Steam Deck layout. On PlayStation controllers, use the corresponding buttons in your Steam Input layout.

**If the D-pad cannot reach an object:** select it with LB / RB, then press A. This also helps when the D-pad is being used for movement.

Using the trackpad as a mouse switches the game to mouse mode. Press a gamepad button to return to gamepad mode.

## Tested coverage and limitations

- The author's main playtesting was on **Steam Deck, native Linux version, build 8988081**: several complete Kaycee's Mod runs.
- Reported working: the main menu, pause menu, Kaycee's Mod menus, card selection and play, items, and interactions in the cabin, including the clock, totems and safe.
- The individual story acts and finale have not been fully tested. Windows installation and launch were checked, but playtesting there has been limited.
- Navigation uses objects' positions on screen. Selection can occasionally move to an unexpected object; try LB / RB or the trackpad.
- Compatibility with other mods has not been verified. Mods that change the same files may prevent installation or affect controls.

## Troubleshooting

### The installer cannot find the game.

In Steam, open **Inscryption → Properties → Installed Files → Browse** to locate the game folder. From a terminal in the extracted patch folder, specify that path:

Steam Deck:

```sh
sh install_deck.sh --game "/path/to/Inscryption"
```

Windows:

```bat
install.bat --game "C:\path\to\Inscryption"
```

Replace the example with your actual path, keeping the quotes.

### The game files do not match the supported version.

Possible causes include a different game build, files changed by another mod, or a damaged installation. The installer stops before applying the patch. Check your version and mods first. If you use Steam's **Verify integrity of game files**, it restores modified game files and may remove other mods too. If your build differs from 8988081, wait for a compatible patch release.

### The patch is installed, but the buttons do nothing.

Check that Steam Input sends gamepad input. A keyboard-and-mouse layout will not activate these controls. On Steam Deck, also check that you are using the native Linux version. Press a gamepad button after using the trackpad.

### Installation stopped with a partial-installation error.

Close the game and use the removal commands below to restore the backed-up files. Keep the error message when reporting the problem on GitHub.

### The controls disappeared after an update or file verification.

Steam may have restored the original files. Run the installer again; it will check compatibility before applying the patch. If the game files no longer match, wait for a compatible patch release.

### Does the patch change saves or achievements?

The installer modifies game files and adds a navigation library. It does not edit saves or achievement data. This is not a guarantee against every possible in-game issue; keep a save backup.

## Remove the patch

Close Inscryption. From a terminal in the extracted patch folder, run the command for your platform:

**Steam Deck:**

```sh
sh install_deck.sh --restore
```

**Windows:**

```bat
install.bat --restore
```

The installer restores files from backups named `*.gamepad_bak` beside the modified game files and removes the navigation library. If you specified `--game` when installing, include the same path when restoring. Use this method before updating the game; backups belong to the version you patched.

Alternatively, use **Steam → Inscryption → Properties → Installed Files → Verify integrity of game files** to restore Steam's current game files. This may also remove changes made by other mods.

## How it works and useful links

The patch enables the existing gamepad layout in seven asset files, modifies `Assembly-CSharp.dll` and adds `InscryptionGamepadNav.dll` for extra navigation.

No original game files are distributed. The installer modifies your installed copy; its code and the navigation source are available on GitHub.

- [Download the patch](https://github.com/Alexsander720/inscryption-gamepad-fix/releases/latest)
- [Source code](https://github.com/Alexsander720/inscryption-gamepad-fix)
- [Report a problem](https://github.com/Alexsander720/inscryption-gamepad-fix/issues)

*Unofficial community patch. Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk.*
