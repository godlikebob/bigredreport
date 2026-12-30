# Big Red Racing on PS5

**English** · [Português](README.pt.md)

An unofficial PS5 build of **[Big Red Report](https://github.com/BigRedReport/bigredreport)**, the fan-made port of
Big Red Racing (Big Red Software, 1995).

> **All the credit for the game goes to the original project, [BigRedReport/bigredreport](https://github.com/BigRedReport/bigredreport).**
> The remake, its graphics, physics, tracks, vehicles, modes, editor, online play and music are its author's work.
> This folder only packages that game for the PS5. Play the official versions on the
> [project's website](https://bigredreport.github.io/bigredreport/), and support it there.
> Problems with this PS5 build are not the original project's: please do not report them there.

> **No warranty, no support, no promise of updates.** This fork is shared as it is. It may stop working with a new version of the
> game, the engine or the console's firmware, and nobody commits to fixing it, updating it or answering questions. Use it at your own risk.

## Tested on

| | |
| --- | --- |
| Console | PS5 Slim, model CFI-2114 |
| Firmware | 13.60, jailbroken |
| Game | Big Red Report 1.8.10 |
| Engine | Parallax Browser 0.7.0 |

No other console model or firmware was tested.

## Credits

| | |
| --- | --- |
| **The game** | [Big Red Report](https://github.com/BigRedReport/bigredreport) by BigRedReport |
| **The original game (1995)** | Big Red Software (developer) and Domark (publisher) |
| **The engine on the PS5** | [Parallax Browser](https://github.com/rikleigh/parallax-browser) by Rik Leigh, GPL-3.0: a WebKit with JIT and WebGL2 on the console's GPU. The credits of its components are in its own repository |
| **1995 game in DOS** | js-dos / DOSBox, as included by Big Red Report |
| **This folder** | PS5 packaging, controller changes and Brazilian Portuguese, by [godlikebob](https://github.com/godlikebob), written with Claude Code |

## What this folder adds

It is not a recompilation. The game is JavaScript + WebGL2, so the PS5 title is the game inside a WebKit, as Electron
does for the PC version. **No file of the original project's game was changed in this repository:** `tools/build.py` changes a
copy, and stops if a new version of the game moved one of the lines it expects.

| | |
| --- | --- |
| `src/ps5.js` | the PS5 side of `window.BRR_NATIVE` (what Electron's preload gives on PC): files, first settings, log |
| `tools/build.py` | makes the title: the Parallax release with same-size changes (start page, own data folder, `file://` access, controller always on, no update check) and the game |
| `tools/ps5ify.py` | the changes to the game's copy: DualSense button names, lists that open with ✕, no screen, quality or keyboard options, 1995 game without mouse or keyboard |
| `tools/art.py` | icon and cover named Big Red Racing (the logo is read from your disc) |
| `tools/add_game.py` | prepares your own copy of the 1995 game |
| `tools/deploy.py` | copies everything to the console over FTP |
| `tools/serve.py` | the built title in the PC's browser, at `http://localhost:8099/game/BigRedRacing.html`: quick checks of texts and menus |
| `lang/pt-BR.json` | Brazilian Portuguese, in the place of the European one |
| `agents/testador-ps5.md` | a Claude Code agent that tests the title on the console (needs a PS5 MCP server) |

## What was removed or changed from the original project

All of this happens in the copy that goes to the console. In this repository `juego/` is the original, untouched; the only original
files edited are `README.md` and `README.pt.md`, with a notice at the top.

**Removed or hidden on the PS5**

- Screen and quality options: resolution, frame rate limit, full screen, detail, shadows and similar.
- Keyboard, steering wheel and touch button options, the wide-screen HUD position and "pause when the window changes".
- What needs a file picker: mods, your own songs, importing maps and replays.
- The Exit button (use the PS button) and the link in the news box.
- In the 1995 game: the on-screen buttons and the notice about the CD image.
- European Portuguese, replaced by Brazilian Portuguese.
- Not copied to the console: the dedicated server, the service worker, the web app manifest and `LEEME.txt`.

**Changed**

- Name, icon and cover: "Big Red Racing" in the place of "Big Red Report".
- Button names of the DualSense (✕ ○ □ △, L1, R1, L2, R2, Touchpad, Options) in all languages.
- Lists open with ✕ in their own window; the pause menu always starts on its first button; ○ leaves the map editor; a button being assigned no longer acts on the menu.
- Fixed picture settings: 1080p with automatic resolution, 60 fps limit, automatic detail. The PS5's GPU counts as a good one, and each race starts again at full resolution.
- The laps chosen for Grand Prix and Kanjo Loop no longer stay for the other modes.
- The menu's chat stays on its last messages, and the right stick scrolls it. The hint about right-clicking your messages is gone: editing them needs a mouse.
- 1995 game: help for the controller, and holding Options goes back to the modern game.
- Some team names, "You" and route names that were not translated.

Physics, tracks, vehicles and game modes were not changed. The online parts (chat, leaderboards, weekly challenge, matches) were not
changed either: they still use the original project's services, so be considerate there.

**Changed in the engine** (Parallax Browser, in your own build): it starts in the game, uses its own title ID and data folder, may read local
files, keeps the controller always with the page and does not look for updates.

## What is not here

- **No data of the 1995 game.** You need your own original copy. (The only text of it here is the tracks' short names and descriptions, as keys of the translation.)
- **No engine binaries and no ready-made title.** Download Parallax Browser from its author.

## Build

Needs a jailbroken PS5 able to run homebrew titles (ShadowMountPlus or similar) with an ELF loader on port 9021, an FTP
server on it, and Python 3 with Pillow.

1. Unpack [Parallax Browser 0.7.0](https://github.com/rikleigh/parallax-browser/releases) into `ps5/dl/parallax`, so that `ps5/dl/parallax/PPSA99207/eboot.bin` exists.
2. In `ps5/`:

```
pip install pillow
python tools/add_game.py "path/to/game.cue"      # or the BIGRED folder
python tools/build.py                            # BRR_LANG=pt for Portuguese at the first start
python tools/deploy.py <PS5 address> --port 2120 --user USER --password PASSWORD
```

The title (`PPSA91995`) goes to `/data/homebrew`, your game data to `/data/bigredrpt/bigred`; saves are in `/data/bigredrpt/users`
and the log in `/data/bigredrpt/ps5browser.log`.

## Known limits

- 58-60 fps at 1080p in the modes measured, except Kanjo Loop (about 47).
- One controller only, so no split screen with several pads.
- Mods, own music and importing files are hidden: there is no file picker.
- Memory use grows with each track; long sessions are not tested. Sound, vibration and online play are not verified.

## Rights

Big Red Report has no open licence: its code belongs to its author, and this fork gives no rights over it. If its author
wants anything here changed or removed, please open an issue. Parallax Browser is GPL-3.0: whoever shares a built title must
follow that licence. Do not share `dist/`: it holds your copy of the 1995 game.

Like the original project, this is a free fan project, not affiliated with Big Red Software, Domark or the current rights
holders, nor with Sony.
