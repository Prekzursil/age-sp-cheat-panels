# Age of Mythology: Retold engine notes

Rules SP Cheat Panel Myth depends on, for build 100.19.18883 (December 2026). They are the reason the generator
(`src/spcheat/aom`) looks the way it does, so check here before changing it.

Sources and labels:

* **gx:N** is line N of the text export of the official *AoM: Retold Comprehensive Core Data Guide (Extended)*
  (`BANG_Documentation\Data documentation\AoMRT_Comprehensive_Core_Data_Guide_Extended.docx` in the game folder).
* **proto.xml:N, techtree.xml:N, tactics/X** are the base game's `game\data\Data.bar` entries decoded to XML
  (`gameplay\proto.xml`, `gameplay\techtree.xml`, `gameplay\tactics\*.tactics`).
* **VERIFIED** = stated by the guide or shown by base data. **COMMUNITY** = used by working community mods.
  **UNVERIFIED** = needs an in-game test. Nothing in this file has been tested in game yet; see
  [In-game checks](#in-game-checks).

## What the mod adds

Three files, all additive (the community mods' layout and formats):

| File | Content |
|---|---|
| `game/data/gameplay/proto_mods.xml` (`<protomods>`) | `mergeMode="add"` tech entries on `TownCenter`, `VillageCenter` and `CitadelCenter`; the new units `SPCPHerald`, `SPCPSanctum`, `SPCPAvatar` |
| `game/data/gameplay/techtree_mods.xml` (`<techtreemods>`) | 41 new techs, all named `SPCP...` |
| `game/data/strings/English/stringmods.txt` | 132 strings `STR_SPCP_...`, `ID = "..."   ;   Str = "..."`, UTF-8 without BOM, CRLF |

The XML files start with their root element (no XML declaration), like every file of the four community mods.

Flow: the Town Center button **SP Cheat Panel** (`SPCPOpen`, row 1, column 5) creates an invulnerable **SP Herald** at
the clicker's Town Center; the Herald builds the **SP Sanctum** (one per player); the Sanctum holds the panel and
trains the **SP Avatar**, which summons the Titans. After the first click the same Town Center cell shows
**Send another Herald** (`SPCPSendHerald`).

| Sanctum | column 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| row 0 | +Food | +Wood | +Gold | +Favor | +All four | Amount 1,000 > 10,000 > 100,000 |
| row 1 | Gather rate normal > x2 > x5 > x10 | Money Rain | Fast Mode | Population Boost | Endless Resources | Free Age-Ups |
| row 2 | God Mode | War Mode | Divine Powers | Reveal Map | SP Avatar | - |

Row 3 keeps the Temple's Delete command (column 5) and is otherwise left to the game.

## Techs and buttons

| Rule | Source | Consequence in the mod |
|---|---|---|
| Tech status and Data effects belong to the researching player: "Grants the current player ...", "Sets the age for the current player". Exceptions: `TeamTech` (whole team), `all="true"`, a few global subtypes such as `MarketReset` ("for all players"). | gx:1603, gx:1677, gx:1686, gx:1908; base `ClassicalAgeAthena` enables the Minotaur only for Athena players | Only `SPCPOpen` starts OBTAINABLE; it makes the other 40 techs obtainable for the player who clicked it. VERIFIED |
| Research points 0 make the engine research an obtainable tech by itself; `NeverAutoResearch` prevents it, also for an advanced start age and in Deathmatch, where `DeathMatchGeneral` sets every tech's research points to 0. | gx:1628; techtree.xml:496-502 | Every tech has `researchpoints 0.1` and `NeverAutoResearch` (0.1 s is Serpens66's tested value). VERIFIED |
| `InfiniteTech`: "Self-explanatory". Base data uses it only on techs re-activated by `SetOnTechResearchedTech`. | gx:1608; techtree.xml:6647, 6725 | Every repeatable button is an `InfiniteTech` (all but Reveal Map). COMMUNITY: Serpens66's revert button is an `InfiniteTech` clicked again and again. UNVERIFIED for these buttons |
| `CommandAdd` / `CommandRemove` add or remove one train, tech or command entry (`proto=`, `tech=` or `command=`, plus `row`, `column`) on one protounit, for this player. | gx:1953-1960; techtree.xml:9793 (`SonsOfTheSun` removes the Oracle from the Temple), 4031 (`ArchaicAgeSet` adds the Animals of Set to the Pharaoh) | Each cell shows one button per player: a click removes the clicked tech from the Sanctum and adds the next one to the same cell. The `tech=` form is COMMUNITY (Serpens66) |
| `DoNotQueue` lets a tech skip the queue; `NoTextMessage` drops the "researched" notification but keeps TextOutput. | gx:1607, gx:1611; techtree.xml:19348 uses `NoTextMessage` | Every tech has both. `DoNotQueue` has no base use (documented only) |
| `TextOutput` without `all` notifies the researching player only. | gx:1675 | Every button prints one `STR_SPCP_MSG_...` line |
| A grid has rows 0-3 and columns 0-5; `row="255" column="255"` keeps an entry off the grid. Several entries may share a cell; the grid shows the one available to the player. | gx:183-190; proto.xml:1655 (walls), 27191-27267 (the Temple's cell (0, 1) lists 23 myth units of seven pantheons) | Static entries list only the default button of each cell. VERIFIED layout, display rule COMMUNITY |
| Town Center cell (1, 5) is free on `TownCenter`, `VillageCenter` and `CitadelCenter` for all seven cultures, and no base tech changes their grids. | proto.xml:25757, 26043, 30653; the reference stores every host's free cells | `SPCPOpen` and `SPCPSendHerald` sit there. Serpens66's cheat mod uses (2, 3), so both can be enabled. VERIFIED |
| A new protounit starts disabled for every player unless it has `StartEnabled` (no base unit has it). | gx:321 | `SPCPOpen` enables the three units and the Avatar's summons for the clicker. VERIFIED |
| `CreateUnit` with `generator="AbstractTownCenter"` creates the unit at the player's first Town Center. | gx:1739-1750; techtree.xml:5838 (`PharaohFirstSpawn`) | The Herald comes out of the clicker's Town Center. VERIFIED form |
| String IDs are symbolic; a mod adds them in `strings\<language>\stringmods.txt`. | base string table (24,291 symbolic IDs); the Overlord mod's stringmods.txt | `STR_SPCP_*`, English only |

## Stat changes

Relativity (gx:1682): Assign replaces, Absolute adds, Percent multiplies, BasePercent adds `base x (amount - 1)` ("using
the original unaltered attribute value as base"). The exact inverses the toggles use: BasePercent `a` then `2 - a`,
Percent `k` then `1 / k`, Absolute `+x` then `-x`. No toggle uses Assign or x0 (neither can be undone); `validate()`
refuses both, and the tests check every OFF half against its ON half.

| Button | Effects (this player only) | Base precedent | Status |
|---|---|---|---|
| +Food / Wood / Gold / Favor / All | `Resource` Absolute on Player | techtree.xml:16399; gx:1776 | VERIFIED form. The game caps Favor, so large amounts only fill it (cap value UNVERIFIED) |
| Amount | swaps the five resource buttons (CommandRemove / CommandAdd) | see above | VERIFIED form |
| Gather rate | `WorkRate` BasePercent, `action="Gather"`, on `EconomicUpgraded` (every villager) for each target of `StoryModeGeneral` (WoodResource, AbstractFarm, Huntable, Herdable, NonConvertableHerdable, WildCrops, GoldResource, AbstractTemple) and on `AbstractFishingShip` for `FishResource`; steps 2.0, 4.0, 6.0, -8.0 (normal > x2 > x5 > x10 > normal) | techtree.xml:735-756, 12516 | VERIFIED form |
| Money Rain | `ResourceTrickleRate` +100 Food, Wood, Gold and +1 Favor per second | techtree.xml:1676 | VERIFIED form. No base tech or civilization sets `MaximumResourceTrickleRate` (gx:1799), so the toggle does not raise a cap. UNVERIFIED: AoE3 caps trickles near 10/s; if AoM does too, the rate will stay low |
| Fast Mode | `TrainPoints` Percent on Unit, `BuildPoints` Percent on Building, `ResearchPoints` Percent on `techAll` with `ignoreageups` and `excludetypes="HeroPromotion\|ResearchableCommand"`; 0.02 / 50 | techtree.xml:960, 4680, 502; gx:1758-1759 | VERIFIED form. Age-ups are left to Free Age-Ups |
| Population Boost | `PopulationCapAddition` +100 on TownCenter, CitadelCenter, House, Manor; `PopulationLimit` +1000 on Player | techtree.xml:540-543, 17769; gx:1903 | `PopulationCapAddition` VERIFIED. `PopulationLimit` has no base use and two documented defaults (gx:1903 says 200, `major_gods.xml` `defaultpoplimit` 1000): UNVERIFIED. VillageCenter is left out: base data gives it no population and no base tech changes it |
| Endless Resources | `Yield` BasePercent 1000 / -998, `action="Gather"`, for the same gatherers and targets as the gather rate | gx:1844 | **UNVERIFIED**: no base tech uses `Yield` |
| Free Age-Ups | `ResearchPoints` and `Cost` (Food, Wood, Gold, Favor) Percent 0.01 / 100 on `techWithFlag` `AgeUpgrade` | techtree.xml:504 | VERIFIED form |
| God Mode | `Hitpoints` BasePercent 100 / -98 on Unit and Building | techtree.xml:117 | VERIFIED form |
| War Mode | `Damage` BasePercent 5 / -3 (`allactions="1"`) on Unit and Building, `MaximumVelocity` BasePercent 1.5 / 0.5 on Unit, `LOS` +10 / -10 on Unit | techtree.xml:69, 358, 940 | VERIFIED form |
| Divine Powers | `GodPowerCostFactor` and `GodPowerROFFactor` Percent 0.01 / 100 on Player | techtree.xml:13807, 20765-20768; gx:2005-2006 | VERIFIED form. Single-use powers stay single-use |
| Reveal Map | `SharedLOS all="true"`, once: you see what every other player sees | techtree.xml:18502 (`Omniscience`); gx:1686 | VERIFIED. There is no "unshare", so it is a one-click button |

## The new units

Every new unit is a copy of a current base unit, re-cloned from the reference on each build so it never drifts from
the game data (the Overlord and Beyonders mods' hand copies did).

**SP Herald** from `VillagerGreek` (proto.xml:1573): invulnerable (`Invulnerable`, the flag of base `PlentyVault`,
gx:418), free, population 0 (base `VillagerChineseClay` has `populationcount 0`), trains only the Sanctum and keeps
only its `Build` protoaction (rate 5 for the Sanctum). Removed so it is not treated as a villager: `AbstractVillager`,
`EconomicUnit`, `EconomicUpgraded` (gather upgrades), `CountsTowardEconomicScore`, `ValidIdleVillager` (idle-villager
button), `AffectedByTownBell`, `LogicalTypeVillagerNotHero`, `BuildLimitSharedGreek` and `UseSharedBuildLimit` (it
would count against the Greek villager limit), `LogicalTypeNeededForVictory`, `LogicalTypeValidSPCUnitsDeadCondition`,
`LogicalTypeConvertsHerds`, the attack and god-power target types (`LogicalType...Attack`, `LogicalTypeValid...Target`,
so enemies, Traitor and Meteor ignore it), `AutoTrainable`, `HasDefaultAttack`, its commands, costs and carry capacity.

**SP Sanctum** from `Temple` (proto.xml:27129, art for all seven cultures): invulnerable, free, build limit 1, build
points 5, no population. All Temple train, tech and command entries are removed except Delete (row 3, column 5), so a
misplaced Sanctum can be removed (Send another Herald builds a new one). Removed so base logic does not treat it as a
temple or military building: `AbstractTemple` (villagers would pray there; temple techs target it),
`MilitaryBuilding`, `LogicalTypeMilitaryProductionBuilding`, `CountsTowardMilitaryScore`,
`LogicalTypeMinimapFilterMilitary`, `LogicalTypeNeededForVictory` (an invulnerable building would keep a beaten
player alive), `LogicalTypeMinorDevotionBuilding` (Aztec devotion), `LogicalTypeDroppedFavorCollector`,
`LogicalTypeBuildingThatConvertsConvertibles`, `LogicalTypeTartarianGateValidOverlapPlacement`, the attack and target
types, the flags `PrayableTo`, `HideResourceInventory`, `UnlimitedSupply`, `CanAutoHeal`, `KeepGarrisonTimeshift`, the
Favor inventory, relic garrison (`contain`, `maxcontained`), partisans, the temple hotkeys, tactics and area heals.

**SP Avatar** from `SonOfOsiris` (proto.xml:10812, a Hero with the chain-lightning `LightningAttack`): 25,000
hitpoints (420), armor 0.90 / 0.90 / 0.99 (0.30 / 0.50 / 0.99), speed 7 (3.6), LOS 40 (20), `unitregen` 50 (a base
field, 92 uses), lightning 350 Divine damage every 1.5 s, range 24, 8 bounces (35 every 3 s, range 18, 4 bounces),
build limit 1, population 0, free, trained in 10 s at the Sanctum only. It stays typed `Hero` (and keeps
`MythUnitRanged`, as base) and never `MythUnit`, `HumanSoldier` or `AbstractArcher`. Removed: `AbstractPharaoh` (it
is not the Egyptian Pharaoh; the AI's Pharaoh logic and Pharaoh techs look for that type) and
`LogicalTypeNeededForVictory`. Added: `ForceBuildingData`, the flag of base `Pharaoh` (proto.xml:10568), the one base
unit that trains units without being a building (gx:402).

*Area heal (own units only).* `SPCPOpen` gives the Avatar the Town Center's `AreaHeal` with `ProtoActionAdd`
(gx:1863; base `EyesInTheForest`, techtree.xml:6878, copies an action the same way), switches it on with
`ActionEnable` and raises it with `ModifyRate` +49 (the base `Daktyloi` pattern, techtree.xml:9994-10009). The
source action is defined in `tactics/town_center.tactics` without `IncludeAlly`, and `IncludeAlly` is what makes an
`AutoRangedModify` action reach allies (gx:1050), so it heals only the owner's units (base `FeastsOfRenown`,
techtree.xml:7944, switches the same action on for Town Centers). The reference stores the action's tactics facts and
`validate()` refuses a heal source with `includeally`. UNVERIFIED: that the copy keeps the Town Center's
`modifyamount` 1 and `maxrange` 20 (it did in AoE3), giving 50 hitpoints per second within 20.

*Summons.* The Avatar's grid lists the seven playable Titans, the `AbstractTitan` protos that belong to a culture
(`TitanCerberus` proto.xml:6368, `TitanBird` 12769, `TitanYmir` 19149, `TitanAtlantean` 24969, `TitanXingTian` 59387,
`TitanYamataNoOrochi` 74520, `TitanCipactli` 86628; gates, previews, the campaign Titans Kronos, Gaia and Prometheus and
the bosses have no culture), then the Guardian (33990), Nidhogg (18567) and Osiris (33928). Only `SPCPOpen` enables
them, for the clicker. UNVERIFIED: these units have no `trainpoints` and no cost in base data (every base trainable
unit has `trainpoints`), so the train time, and whether a train button without train points works, must be tested;
Titans cost 10 population.

## Keeping the AI out

From the stock AI scripts (`game\ai\core`) and the official syscall docs:

1. **Research.** The AI researches only through `kbTechTreeGetAllObtainableTechnologies` filtered by tech flags:
   `militaryUpgradeManager` and `dockUpgradeManager` need `CountsTowardMilitaryScore` (any `MythTech` is then picked at
   random), `economyUpgradeManager` needs `CountsTowardEconomicScore` plus a villager, fishing-ship or trickle effect;
   every other research uses fixed tech constants (techs.xs 393-550, 1388-1713). No mod tech has
   `CountsTowardMilitaryScore`, `CountsTowardEconomicScore`, `MythTech`, `AgeUpgrade`, `TeamTech`, `Volatile` or
   `Persistent`, so no picker selects one. The AI cannot click a button, so `SPCPOpen` stays unresearched for it, and
   every other mod tech stays UNOBTAINABLE for it. `NeverAutoResearch` stops the engine from researching them itself.
2. **Units.** The AI trains myth units with `MythUnit` that its Temple can train, land soldiers with `HumanSoldier` or
   `AbstractArcher`, and heroes, siege and villagers from hard-coded lists (military_units.xs 1136-1361, 1612-2306,
   utilities.xs 555-589). The new units carry none of these types, are disabled for every player until `SPCPOpen`
   enables them for the clicker, and are trained only at the clicker's own Sanctum and Avatar.
3. **Effects.** Every effect targets the Player or ProtoUnit types, which are per player. Nothing uses `TeamTech`,
   `TextOutputAll`, `MarketReset`, `ConsoleCommand`, `CreatePower`, `includeally` or a god power relation other than
   Player; the only `all="true"` is Reveal Map's `SharedLOS`, which changes what the researching player sees.
4. **Base data.** The only base-unit edits are the two `mergeMode="add"` tech entries per Town Center proto. They show
   for a player only while the tech is obtainable, which only `SPCPOpen` (and then `SPCPSendHerald`) ever is.
5. **Edge case.** A Japanese AI's New Moon takes the three most expensive techs available at one building, and the AI
   casts it only where they are worth at least 400 (godpowers_japanese.xs 11, 284-330). `SPCPOpen` costs nothing, so it
   could only be taken if fewer than three priced techs were available at that Town Center; the AI would then get an
   idle Herald and could research nothing else, since it never builds a Sanctum.

## What `validate()` refuses

Every build runs `spcheat.aom.build.validate()`, which fails on: a name without the `SPCP` prefix or a duplicate name;
a TechStatus, CommandAdd, CommandRemove, Enable, CreateUnit or train target that is neither a mod name nor a base name
proven by the reference; any tech but `SPCPOpen` starting OBTAINABLE; a tech without `NeverAutoResearch`, with research
points below 0.1, with a forbidden or unknown flag, or a panel button without `InfiniteTech`; `all=` anywhere but
Reveal Map's `SharedLOS`; `includeally`, a non-Player power relation, `MarketReset`, `ConsoleCommand`, `CreatePower`,
`TextOutputAll`; a `ProtoActionAdd` of an action the reference does not prove own-units-only; `ProtoActionAdd`,
`ActionEnable` or `ModifyRate` on a base unit; Assign on a stat, Percent 0; a cell outside rows 0-2 / columns 0-5, two
default entries in one cell, a click that does not refill exactly the cells it empties, a hidden button that nothing
ever adds; a Town Center cell base data uses; an opener that does not unlock every button; a toggle whose OFF half is
not the exact inverse; a new unit with `StartEnabled`, `MythUnit`, `HumanSoldier` or `AbstractArcher`, an unknown
flag, icon or string; a missing string or a non-base icon on any tech.

## Credits

Ideas only; no file or XML of these mods is copied, every unit and tech is generated from the current base data:

* Frovoc, "2X Resources cheat tech" (Steam Workshop 297698): resource and population cheats.
* toto2379, "Infinite wood and gold" (297786): endless resources.
* shadekic, "Super unit (Overlord)" (309483): the super unit and its summons, the paged panel.
* blacklightmercer, "Beyonders Game - Overpowered Unit" (351604): the stronger super unit, Chinese summons.
* Serpens66: the per-player toggle button (InfiniteTech with CommandRemove / CommandAdd), cheat-mod patterns and the
  AoM modding documentation.
* CryShana: the CryBar modding guide (additive files and merge modes).

## In-game checks

Enable only this mod, start a skirmish against one AI of each pantheon, and check:

1. `MythLog.txt` lists the mod under "Enabled Mods" and shows no data errors; the three Town Center protos show
   **SP Cheat Panel** at row 2, column 6 (row 1, column 5 counted from 0) for every pantheon, with all base buttons
   still there.
2. Clicking it creates one SP Herald at the Town Center, prints the opening message, and the cell then shows **Send
   another Herald** (clicking that creates another Herald).
3. The Herald is invulnerable, costs no population, is not counted as an idle villager, and can only build the
   Sanctum; the Sanctum builds in about a second, is invulnerable, and a second one cannot be placed.
4. Every Sanctum button stays clickable after a click (InfiniteTech) and swaps to its partner in the same cell; the
   Amount button swaps all five resource buttons; nothing is ever queued.
5. +Favor: how much Favor you end up with (the game's Favor cap).
6. Money Rain: about +6,000 Food, Wood and Gold per minute; if it is near +600, the engine caps trickles and the toggle
   must raise `MaximumResourceTrickleRate`.
7. Each toggle ON then OFF restores the exact values (train/build/research times, population, hitpoints, damage,
   speed, LOS, gather rate, god power cost and recharge). Gather rate x2 / x5 / x10 / normal.
8. Endless Resources: a tree or gold mine lasts much longer for your villagers (the `Yield` effect is unverified).
9. Population Boost: +100 per Town Center, Citadel Center, House and Manor, and you can go past the usual limit.
10. Free Age-Ups: the next age costs 1% and takes 1% of the time; the minor god choice still appears.
11. Reveal Map shows every other player's vision; the button disappears after the click.
12. The SP Avatar trains in 10 s at the Sanctum, one at a time; it heals your own units around it but not an ally's;
    it does not keep you alive when everything else is destroyed.
13. The Avatar's buttons show the seven Titans, the Guardian, Nidhogg and Osiris: does each one train, how long does
    it take (no train points in base data), and do Titans need 10 free population.
14. The AI: it never gets a Herald, a Sanctum, an Avatar or a Titan from the Avatar, and its `aiDebug` research lines
    never mention `SPCP`. Repeat with a Deathmatch game and a game that starts in the Mythic Age: `SPCPOpen` must not
    research itself for anyone.
15. Save with several toggles ON, load, and turn them OFF.

## Rebuilding

From the repository root:

```
python -m spcheat aom extract-reference --data <decoded game\data\gameplay folder> --game-build 100.19.18883
python -m spcheat aom build
python -m spcheat check-package mods/aomr/SPCheatPanelMyth --game aom
```

`extract-reference` reads `proto.xml`, `techtree.xml` and `tactics\` from a folder decoded from the game's `Data.bar`
and writes `data/aomr/reference.xml`: the three template units, the Town Center grids' free cells, the playable
Titans, the `StoryModeGeneral` gather targets, the population of the boosted buildings, the area-heal source action,
and every base name and icon the mod uses (it fails if one is missing). After a game update, re-extract, rebuild, and
let the tests show what changed. `check-package` reports the missing `thumbnail.png` until one is added.
