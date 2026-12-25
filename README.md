# MT2 Milestones

> 🛟 **Need help or found a bug?** Get support at [support.doodesch.de/mmorpgtycoon2-milestones](https://support.doodesch.de/mmorpgtycoon2-milestones).

Trophies for MMORPG Tycoon 2. Earn 18 of them as your MMO grows.

![The trophy shelf](docs/milestones.png)

**[Download on Nexus Mods](https://www.nexusmods.com/mmorpgtycoon2/mods/33)** | **[GitHub releases](https://github.com/DooDesch-Mods/MMORPGTycoon2-Milestones/releases)** | **[Changelog](CHANGELOG.md)**

## The trophies

| Trophy | Goals |
|---|---|
| Players online | 10, 50, 100, 250, 500, 1,000 |
| Cash | 250,000, 500,000, 1 million, 2.5 million, 5 million, 10 million |
| Best day | 1,000, 5,000, 10,000, 25,000, 50,000, 100,000 earned in one day |

When you reach a goal, a short message tells you. Your new trophy is celebrated when you open the shelf. The ring around the next trophy fills up as you get closer. Trophies belong to the world and stay when the number drops again. In a world you already played, the trophies you deserve are there from the start. A day counts when it ends, starting with the first full day after you add the mod.

Trophies are only for show. Milestones reads your world and does not change it.

## Requirements

- Windows x64 and MMORPG Tycoon 2 game build 26719430 on Steam.
- [MT2 Mod Framework 0.7.0 or newer](https://www.nexusmods.com/mmorpgtycoon2/mods/25). 0.7.4 is recommended: it keeps your trophies in the save while the mod is off or removed.

## Install

1. Close the game. Install the framework runtime and the [MMORPG Tycoon 2 Vortex Extension](https://www.nexusmods.com/site/mods/2465).
2. Import the Milestones ZIP into Vortex, enable it and deploy.
3. Start the game through Steam and load a world.

For manual installation, extract the ZIP's `doodesch.milestones` folder into `<profile>/mods/`. The profile path is in `mt2fw.json` beside the game executable.

To see your trophies, open **Mods...**, select **MT2 Milestones** and open its window there.

## Settings

Under **Mods...** > **MT2 Milestones** > **Settings** you can switch off the message and the animations.

## Remove

Close the game, then disable and remove the mod in Vortex and deploy. For a manual installation, remove `mods/doodesch.milestones` from the active profile.

## Build

The mod is a single Lua file. `python tools/package.py` writes the ZIP to `dist/`. `python tools/make_assets.py` redraws the images and needs Pillow.

## License

[MIT](LICENSE), copyright 2026 DooDesch. The trophy icons are based on [Lucide](https://lucide.dev), [ISC License](LICENSE-Lucide.txt). MMORPG Tycoon 2 is by VectorStorm. This is an independent community project.
