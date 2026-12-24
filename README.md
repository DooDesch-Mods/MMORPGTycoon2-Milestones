# MT2 Milestones

> 🛟 **Need help or found a bug?** Get support at [support.doodesch.de/milestones](https://support.doodesch.de/milestones).

A small mod for MMORPG Tycoon 2 that celebrates when your MMO grows.

![The Milestones window](docs/milestones.png)

**[Download on Nexus Mods](https://www.nexusmods.com/mmorpgtycoon2/mods/33)** | **[GitHub releases](https://github.com/DooDesch-Mods/MMORPGTycoon2-Milestones/releases)** | **[Changelog](CHANGELOG.md)**

## What it tracks

| Milestone | Goals |
|---|---|
| Players online | 10, 25, 50, 100, 250, 500 and so on |
| Cash | 10,000, 25,000, 50,000, 100,000 and so on |
| Best income in one day | 1,000, 2,500, 5,000, 10,000 and so on |

The goals have no upper end. When you pass one, a window opens for a few seconds with a burst of confetti. Each goal is celebrated once per world, also when the number drops and climbs back. In a world you already played, the goals behind you are counted without a popup. Income counts when a day ends, starting with the first full day after you add the mod.

Milestones only reads your world and does not change it.

## Requirements

- Windows x64 and MMORPG Tycoon 2 game build 26719430 on Steam.
- [MT2 Mod Framework 0.6.6 or newer](https://www.nexusmods.com/mmorpgtycoon2/mods/25).

## Install

1. Close the game. Install the framework runtime and the [MMORPG Tycoon 2 Vortex Extension](https://www.nexusmods.com/site/mods/2465).
2. Import the Milestones ZIP into Vortex, enable it and deploy.
3. Start the game through Steam and load a world.

For manual installation, extract the ZIP's `doodesch.milestones` folder into `<profile>/mods/`. The profile path is in `mt2fw.json` beside the game executable.

To see your progress at any time, open **Mods...**, select **MT2 Milestones** and open its window there.

## Settings

Under **Mods...** > **MT2 Milestones** > **Settings** you can switch off the popup and the animations.

## Remove

Close the game, then disable and remove the mod in Vortex and deploy. For a manual installation, remove `mods/doodesch.milestones` from the active profile.

## Build

The mod is a single Lua file. `python tools/package.py` writes the ZIP to `dist/`. `python tools/make_assets.py` redraws the images and needs Pillow.

## License

[MIT](LICENSE), copyright 2026 DooDesch. MMORPG Tycoon 2 is by VectorStorm. This is an independent community project.
