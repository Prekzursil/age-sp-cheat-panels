# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [semantic versioning](https://semver.org/).

## [3.1.0] - 2026-12-08

### Added

- **SP Cheat Panel Myth** for Age of Mythology: Retold, for all seven pantheons and for your faction only. A Town
  Center button sends an invulnerable SP Herald, which builds the SP Sanctum:
  - +Food, +Wood, +Gold, +Favor and +all four (1,000 / 10,000 / 100,000 per click), gather rate x2 / x5 / x10;
  - toggles: Money Rain (+100 Food, Wood and Gold and +10 Favor per second), Fast Mode, Population Boost, Endless
    Resources, Free Age-Ups, God Mode, War Mode, Divine Powers; Reveal Map;
  - the SP Avatar, a 25,000-hitpoint hero whose buttons summon the Titans of all seven pantheons, the Guardian,
    Nidhogg and Osiris.

  It re-implements the ideas of four community mods (*2X Resources cheat tech*, *Infinite wood and gold*,
  *Super unit (Overlord)*, *Beyonders Game - Overpowered Unit*) without their global edits; see `docs/aomr.md`.
- `spcheat aom build` and `aom extract-reference`, `check-package --game aom`, and `docs/aomr-engine-notes.md` with
  the engine rules the generator relies on, measured in game.

## [3.0.0] - 2026-12-08

### Added

- **SP Cheat Panel v3** for Age of Empires III: DE, a third row of buttons on the SP Cheat Treasury:
  - gather rate x2 / x5 / x10 for villagers and fishing boats;
  - Endless Resources: mines, trees, bushes, animals and fish last 1,000 times longer for your gatherers;
  - Free Age-Ups: advancing costs 1% and takes 1% of the time, for every civilization's way of aging up;
  - War Mode: 5x damage, +50% speed, +10 line of sight;
  - Reveal Map: explores the map and shows what every other player sees;
  - the SP Overlord: a trainable 25,000-hitpoint hero with armor, regeneration and a healing aura for your units.
- `spcheat` command line: `aoe3 build`, `aoe3 extract-reference`, `aoe3 check-dump`, `check-package`.
- CI on Linux and Windows, the quality-zero-platform lean gate, CodeQL, Dependabot and the repository's governance
  files.

### Changed

- Money Rain now pays 100 per second (was 10). The engine caps this kind of income at the player's
  `MaximumResourceTrickleRate`; the toggle raises that cap for you while it is ON.
- The AoE3 mod folder holds only game files and a 16:9 thumbnail, so the in-game publish works (see below).

### Fixed

- In-game publishing failed with "Unable to publish mod - error code: 5": the mod folder also held the Python build
  tools and a README, which the game uploads and the mod service rejects. The tools now live in this repository and
  `check-package` guards the folder.

## [2.0.0] - 2026-12-07

### Added

- SP Cheat Panel v2 for AoE3 DE: Town Center opener, SP Cheat Wagon, SP Cheat Treasury with +resource buttons
  (1,000 / 10,000 / 100,000), Free Population, Fast Mode, God Mode and Money Rain.

### Fixed

- v1's buttons were used up before anyone saw them: a technology with research time 0 is researched by the engine
  itself at game start, for every player. Every button now takes 0.5 seconds.

## [1.0.0] - 2026-12-07

- First version (Town Center buttons with research time 0; superseded by 2.0.0).
