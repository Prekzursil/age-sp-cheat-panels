# Age of Mythology: Retold engine notes

Rules SP Cheat Panel Myth depends on, for build 100.19.18883 (December 2026). They are the reason the generator
(`src/spcheat/aom`) looks the way it does, so check here before changing it.

Sources and labels:

* **gx:N** is line N of the text export of the official *AoM: Retold Comprehensive Core Data Guide (Extended)*
  (`BANG_Documentation\Data documentation\AoMRT_Comprehensive_Core_Data_Guide_Extended.docx` in the game folder).
* **proto.xml:N, techtree.xml:N, aotg_techtree.techtree:N, tactics/X** are the base game's `game\data\Data.bar`
  entries decoded to XML (`gameplay\proto.xml`, `gameplay\techtree.xml`, `gameplay\aotg_techtree.techtree` for Arena of
  the Gods, `gameplay\tactics\*.tactics`).
* **VERIFIED** = stated by the guide or shown by base data. **COMMUNITY** = used by working community mods.
  **MEASURED** = seen in game on 2026-12-08 (build 100.19.18883, skirmishes as the Atlanteans against one AI, the
  game's merged data dumped with `DebugOutputGameData`). **UNVERIFIED** = still needs an in-game test. See
  [In-game results](#in-game-results).

## What the mod adds

Three files, all additive (the community mods' layout and formats):

| File | Content |
|---|---|
| `game/data/gameplay/proto_mods.xml` (`<protomods>`) | `mergeMode="add"` tech entries on `TownCenter`, `VillageCenter` and `CitadelCenter`; the new units `SPCPHerald`, `SPCPSanctum`, `SPCPAvatar` |
| `game/data/gameplay/techtree_mods.xml` (`<techtreemods>`) | 51 new techs, all named `SPCP...` |
| `game/data/strings/English/stringmods.txt` | 162 strings `STR_SPCP_...`, `ID = "..."   ;   Str = "..."`, UTF-8 without BOM, CRLF |

The XML files start with their root element (no XML declaration), like every file of the four community mods.

Flow: the Town Center button **SP Cheat Panel** (`SPCPOpen`, row 2, column 3) creates an invulnerable **SP Herald** at
the clicker's Town Center; the Herald builds the **SP Sanctum** (one per player); the Sanctum holds the panel and
trains the **SP Avatar**, whose own buttons summon the Titans. After the first click the same Town Center cell shows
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
| `InfiniteTech`: "Self-explanatory": the tech can be researched again and again. | gx:1608; techtree.xml:6647, 6725; aotg_techtree.techtree:5611-5627 (`AOTGGaiaUniqueTech`, an `InfiniteTech` Town Center button that creates 10 Dryads per click) | Every repeatable button is an `InfiniteTech` (all but Reveal Map). The form is VERIFIED by base data (Arena of the Gods). MEASURED: +Food twice gave +10,000 twice, and the summon buttons create a unit on every click |
| `CommandAdd` / `CommandRemove` add or remove one train, tech or command entry (`proto=`, `tech=` or `command=`, plus `row`, `column`) on one protounit, for this player. | gx:1953-1960; techtree.xml:9793 (`SonsOfTheSun` removes the Oracle from the Temple), 4031 (`ArchaicAgeSet` adds the Animals of Set to the Pharaoh); aotg_techtree.techtree:5633 (`AOTGGaiaUnique` adds the `AOTGGaiaUniqueTech` button with `tech=`) | Each cell shows one button per player: a click removes the clicked tech from the Sanctum and adds the next one to the same cell (also Serpens66's pattern). VERIFIED form |
| `DoNotQueue` lets a tech skip the queue; `NoTextMessage` drops the "researched" notification but keeps TextOutput. | gx:1607, gx:1611; techtree.xml:19348 uses `NoTextMessage` | Every tech has both. `DoNotQueue` has no base use (documented only) |
| `TextOutput` without `all` notifies the researching player only. | gx:1675 | Every button prints one `STR_SPCP_MSG_...` line |
| A grid has rows 0-3 and columns 0-5; `row="255" column="255"` keeps an entry off the grid. Several entries may share a cell; the grid shows the one available to the player. | gx:183-190; proto.xml:1655 (walls), 27191-27267 (the Temple's cell (0, 1) lists 23 myth units of seven pantheons) | Static entries list only the default button of each cell. VERIFIED layout, display rule COMMUNITY |
| Town Center cells (1, 5), (2, 3) and (3, 3) are free in proto.xml on `TownCenter`, `VillageCenter` and `CitadelCenter` for all seven cultures, but Arena of the Gods' Gaia blessing ("GaiaUnique", applied to the player who picks it) adds its own button at (1, 5) on `AbstractTownCenter`, which all three protos are. No other base tech adds an entry to these grids. | proto.xml:25757, 26043, 30653; aotg_effects.xml:2586-2606; aotg_techtree.techtree:5629-5636; `extract-reference` subtracts every cell a base `CommandAdd` fills on a host's name or unit types (techtree.xml and `*.techtree`) | `SPCPOpen` and `SPCPSendHerald` sit at (2, 3), the design's fallback cell (row 3 is the Town Center's command row). `validate()` refuses a cell the reference does not list as free. Serpens66's cheat mod also puts its button at Town Center (2, 3), so with both mods enabled the two buttons share that cell. VERIFIED |
| A new protounit starts disabled for every player unless it has `StartEnabled` (no base unit has it). | gx:321 | `SPCPOpen` enables the three units and the Avatar's summons for the clicker. VERIFIED |
| `CreateUnit` with `generator="AbstractTownCenter"` creates the unit at the player's first Town Center; with a unit as generator, next to that unit. | gx:1739-1750; techtree.xml:5838 (`PharaohFirstSpawn`) | The Herald comes out of the clicker's Town Center; each summon appears next to the Avatar (`generator="SPCPAvatar"`). MEASURED both |
| A train entry for a unit that has no `trainpoints` does nothing. | In game: the first build put the Titans, Guardian, Nidhogg and Osiris (none has `trainpoints`; techs and god powers create them) as train entries on the Avatar; clicking one queued nothing, and the Avatar's info panel listed them under "Builds". Units a unit does train have train points: base `ArchaicAgeSet` adds the Animals of Set (3 to 6 s) to the Pharaoh | Each summon is an `InfiniteTech` on the Avatar's grid whose `CreateUnit` creates the unit (a tech on a unit's grid works like base `OxCart`'s economy techs). MEASURED |
| A military unit's grid shows the game's attack-move command (hotkey A) at row 1, column 0, and an entry the mod puts there is hidden. | In game: the Aztec Titan's entry at (1, 0) never showed; base `ArchaicAgeSet` places the Animals of Set in columns 1-4 | The Avatar's summons fill row 0 and then row 1 from column 1; `validate()` refuses a summon at (1, 0). MEASURED |
| String IDs are symbolic; a mod adds them in `strings\<language>\stringmods.txt`. | base string table (24,291 symbolic IDs); the Overlord mod's stringmods.txt | `STR_SPCP_*`, English only |

## Stat changes

Relativity (gx:1682): Assign replaces, Absolute adds, Percent multiplies, BasePercent adds `base x (amount - 1)` ("using
the original unaltered attribute value as base"). The exact inverses the toggles use: BasePercent `a` then `2 - a`,
Percent `k` then `1 / k`, Absolute `+x` then `-x`. No toggle uses Assign or x0 (neither can be undone). `validate()`
follows every cell's click cycle (a toggle's ON and OFF, the gather and amount cycles) through the effects of the techs
it writes and refuses a cycle that changes one stat with two relativities or does not bring each stat back (BasePercent
amounts - 1 add up to 0, Percent amounts multiply to 1, Absolute amounts add up to 0); a test also checks every OFF
tech in the written `techtree_mods.xml` against its ON tech.

This is exact for the toggles on their own. A base technology researched while a toggle is ON that changes the same
stat with the other kind of relativity may leave part of the cheat behind after OFF if the engine applies each change to
the current value: a Percent upgrade during God Mode multiplies the bonus too (base data uses Percent for Hitpoints once,
BasePercent 301 times), a BasePercent train or build time upgrade during Fast Mode is multiplied by 50 when it turns
OFF. UNVERIFIED (see [In-game results](#in-game-results)).

| Button | Effects (this player only) | Base precedent | Status |
|---|---|---|---|
| +Food / Wood / Gold / Favor / All | `Resource` Absolute on Player | techtree.xml:16399; gx:1776 | MEASURED: Food 275 > 10,275 > 20,275 at the default 10,000; +100,000 Favor gave 100,103 Favor, so the stockpile is not capped below that |
| Amount | swaps the five resource buttons (CommandRemove / CommandAdd) | see above | VERIFIED form |
| Gather rate | `WorkRate` BasePercent, `action="Gather"`, on `EconomicUpgraded` (every villager) for each target of `StoryModeGeneral` (WoodResource, AbstractFarm, Huntable, Herdable, NonConvertableHerdable, WildCrops, GoldResource, AbstractTemple) and on `AbstractFishingShip` for `FishResource`; steps 2.0, 4.0, 6.0, -8.0 (normal > x2 > x5 > x10 > normal) | techtree.xml:735-756, 12516 | MEASURED: the labels cycle normal > x2 > x5 > x10, and at x10 two villagers brought about 28 Gold per second |
| Money Rain | `MaximumResourceTrickleRate` +90 and `ResourceTrickleRate` +100 for Food, Wood and Gold; `ResourceTrickleRate` +10 for Favor (per second) | techtree.xml:1676; gx:1799 | MEASURED: a trickle is capped at 10 per second per resource like in AoE3 (the first build's +100 gave exactly +10 Food, Wood and Gold per second). No base data sets the cap, but `MaximumResourceTrickleRate` (Absolute or Assign only) raises it: with +90, Food, Wood and Gold rose by 3,400 and Favor by 345 in 33 s. OFF takes both back |
| Fast Mode | `TrainPoints` Percent on Unit, `BuildPoints` Percent on Building, `ResearchPoints` Percent on `techAll` with `ignoreageups` and `excludetypes="HeroPromotion\|ResearchableCommand"`; 0.02 / 50 | techtree.xml:960, 4680, 502; gx:1758-1759 | MEASURED: the Avatar (10 s) came out at once. Age-ups are left to Free Age-Ups |
| Population Boost | `PopulationCapAddition` +100 on TownCenter, CitadelCenter, House, Manor; `PopulationLimit` +1000 on Player | techtree.xml:540-543, 17769; gx:1903 | `PopulationCapAddition` MEASURED (one Town Center: 7/15 > 7/115); the reference stores the base population of each boosted building (15, 25, 10, 20) and `validate()` refuses a building that has none. `PopulationLimit` has no base use and two documented defaults (gx:1903 says 200, `major_gods.xml` `defaultpoplimit` 1000): UNVERIFIED. VillageCenter is left out: base data gives it no population and no base tech changes it |
| Endless Resources | `Yield` BasePercent 1000 / -998, `action="Gather"`, for the same gatherers and targets as the gather rate | gx:1844 | MEASURED although no base tech uses `Yield`: at x10 a gold mine went from 2,999 to 2,998 while two villagers took about 677 Gold from it |
| Free Age-Ups | `ResearchPoints` and `Cost` (Food, Wood, Gold, Favor) Percent 0.01 / 100 on `techWithFlag` `AgeUpgrade` | techtree.xml:504 | MEASURED: the Classical Age showed "Cost: 4 Food, 1s" (normally 400 Food); the base Temple requirement stays |
| God Mode | `Hitpoints` BasePercent 100 / -98 on Unit and Building | techtree.xml:117 | MEASURED: Sanctum 1,200 > 120,000 > 1,200 and Town Center 2,400 > 240,000 > 2,400 hitpoints (ON, then OFF) |
| War Mode | `Damage` BasePercent 5 / -3 (`allactions="1"`) on Unit and Building, `MaximumVelocity` BasePercent 1.5 / 0.5 on Unit, `LOS` +10 / -10 on Unit | techtree.xml:69, 358, 940 | MEASURED: the Avatar's lightning 350 > 1,750 and speed 7 > 10.5, the Town Center's attack 10 > 50 |
| Divine Powers | `GodPowerCostFactor` and `GodPowerROFFactor` Percent 0.01 / 100 on Player | techtree.xml:13807, 20765-20768; gx:2005-2006 | MEASURED: a second Gaia Forest cost no Favor (its `repeatcost` is 10) and the power could be cast again at once (its cooldown is 120 s). Single-use powers stay single-use |
| Reveal Map | `SharedLOS all="true"`, once: you see what every other player sees | techtree.xml:18502 (`Omniscience`); gx:1686 | MEASURED: the minimap showed the whole map with the AI's buildings. There is no "unshare", so it is a one-click button |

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

*Only Build.* The Herald keeps `villager.tactics`. None of that file's actions is switched off (no `<active>0</active>`),
and an action a tactics file defines works without a protoaction: the Priest has no `Empower` protoaction, and
`ArchaicAgeRa` switches priest.tactics' `Empower` on (techtree.xml:3875). So `SPCPOpen` switches every other action of
`villager.tactics` off for the clicker's Heralds with `ActionEnable` 0 (Repair, RangedAttack, Hunting, Gather, NoWork,
HandAttack, ChopAttack, SmartDropsite), the way base `AOTGOceanusMinorWT` switches villagers' ChopAttack, Hunting and
Gather off (aotg_techtree.techtree:6600-6608). The reference stores the action names of `villager.tactics`, so the list
follows the game data, and `validate()` refuses an opener that leaves one on or switches Build off. MEASURED: sent to a
gold mine, the Herald walks there and stays idle, and it still builds the Sanctum in a few seconds. UNVERIFIED: hunting,
fighting and repairing (switched off the same way); the tactics file's Build rate for `Building` may still let it help
construct its owner's other foundations, which is harmless.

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
`LogicalTypeNeededForVictory`. Added: `ForceBuildingData`, which gives a unit that is not a building the building data
(work rate, queue) that training and research need (gx:402); base `Pharaoh`, `PharaohNewKingdom` and `OxCart` carry it
(proto.xml:10646, 10772, 13904): the Pharaoh trains the Animals of Set and the OxCart's grid holds the economy techs.
MEASURED: 25,000 hitpoints (2,500,000 with God Mode), armor 90 / 90 / 99%, lightning 350, range 24, speed 7.

*Area heal (own units only).* `SPCPOpen` gives the Avatar the Town Center's `AreaHeal` with `ProtoActionAdd`
(gx:1863; base `EyesInTheForest`, techtree.xml:6878, copies an action the same way), switches it on with
`ActionEnable` and raises it with `ModifyRate` +49 (the base `Daktyloi` pattern, techtree.xml:9994-10009). The
source action is defined in `tactics/town_center.tactics` without `IncludeAlly`, and `IncludeAlly` is what makes an
`AutoRangedModify` action reach allies (gx:1050), so it heals only the owner's units (base `FeastsOfRenown`,
techtree.xml:7944, switches the same action on for Town Centers). The reference stores the action's tactics facts and
`validate()` refuses a `ProtoActionAdd` whose source is not an `AutoRangedModify` / `HealRate` action without
`IncludeAlly`. UNVERIFIED: that the copy keeps the Town Center's
`modifyamount` 1 and `maxrange` 20 (it did in AoE3), giving 50 hitpoints per second within 20.

*Summons.* The Avatar's grid holds one button per summon: the seven playable Titans, the `AbstractTitan` protos that
belong to a culture (`TitanCerberus` proto.xml:6368, `TitanBird` 12769, `TitanYmir` 19149, `TitanAtlantean` 24969,
`TitanXingTian` 59387, `TitanYamataNoOrochi` 74520, `TitanCipactli` 86628; gates, previews, the campaign Titans Kronos,
Gaia and Prometheus and the bosses have no culture), then the Guardian (33990), Nidhogg (18567) and Osiris (33928), in
row 0 and then row 1 from column 1. Each button (`SPCPSummon<unit>`) is an `InfiniteTech` whose `CreateUnit` creates
the unit next to the Avatar; the reference stores each summon's culture and icon, so the button shows the unit's own
icon and says "Summon the Greek Titan". `SPCPOpen` makes the buttons obtainable and enables the units, for the clicker
only. These units have no `trainpoints` and no cost in base data, which is why train entries do not work (see the table
above). MEASURED: the Greek Titan, the Aztec Titan and Osiris appeared next to the Avatar with their messages. A Titan
counts 10 population and is created even past the limit (7/15 became 17/15, then 27/15).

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
   utilities.xs 555-589). The new units carry none of these types and are disabled for every player until `SPCPOpen`
   enables them for the clicker; the Avatar is trained only at the clicker's own Sanctum, and the summons are techs
   on the Avatar's grid that only the clicker can research.
3. **Effects.** Every effect targets the Player or ProtoUnit types, which are per player. `validate()` allows only the
   effect types `Data`, `TechStatus`, `CreateUnit`, `TextOutput` and `SharedLOS` and the 23 Data subtypes the mod uses,
   so `TextOutputAll`, `TextEffectOutput`, `UIAlert`, `MarketReset`, `ConsoleCommand`, `CreatePower` and anything else
   are refused; no tech is a `TeamTech`, nothing uses `includeally` or a god power relation other than Player, and the
   only `all="true"` is Reveal Map's `SharedLOS`, which changes what the researching player sees.
4. **Base data.** The only base-unit edits are the two `mergeMode="add"` tech entries per Town Center proto. They show
   for a player only while the tech is obtainable, which only `SPCPOpen` (and then `SPCPSendHerald`) ever is.
5. **Edge case.** A Japanese AI's New Moon takes up to three of the most expensive techs available at one building for
   free (`maxfreeresearches` 3), and the AI casts it only where the obtainable techs are worth at least 400
   (godpowers_japanese.xs 11, 284-330), sometimes on its own Town Center. `SPCPOpen` costs nothing, so it is taken only
   when fewer than three priced techs are available there. The AI then gets an idle Herald, and `SPCPSendHerald`
   becomes obtainable in the same cell, so a later New Moon there can give it more idle Heralds. `SPCPOpen` also makes
   the panel's techs and the summon buttons obtainable and enables the Avatar, the Titans, the Guardian, Nidhogg and
   Osiris for that AI, but the panel sits only on a Sanctum, which the AI never builds, only a Sanctum trains the
   Avatar, the summon buttons sit only on the Avatar, and no base unit trains any of the summons. At worst it has idle,
   invulnerable Heralds (still UNVERIFIED in game, see [In-game results](#in-game-results)).

## What `validate()` refuses

Every build runs `spcheat.aom.build.validate()` on the techs and units it is about to write, and it fails on:

* names: a name without the `SPCP` prefix or a duplicate name; a TechStatus, CommandAdd, CommandRemove, Enable,
  CreateUnit or train target that is neither a mod name nor a base name proven by the reference;
* techs: any tech but `SPCPOpen` starting OBTAINABLE; a tech without `NeverAutoResearch`, with research points below
  0.1, with a forbidden or unknown flag, or a panel button without `InfiniteTech`; a missing string or a non-base icon;
* reach: an effect type other than `Data`, `TechStatus`, `CreateUnit`, `TextOutput` and `SharedLOS`, or a Data
  subtype the mod does not use (so `TextOutputAll`, `TextEffectOutput`, `UIAlert`, `MarketReset`, `ConsoleCommand`,
  `CreatePower` and the rest); `all=` anywhere but Reveal Map's `SharedLOS`; `includeally`; a non-Player power
  relation;
* data: a `ProtoActionAdd` whose source the reference does not prove to be an own-units-only area heal;
  `ProtoActionAdd`, `ActionEnable` or `ModifyRate` on a base unit; `PopulationCapAddition` on a building without base
  population; Assign on a stat; Percent 0;
* the panel: a cell outside rows 0-2 / columns 0-5; two default entries in one cell; a click that does not refill
  exactly the cells it empties; a hidden button that nothing ever adds; a cell whose clicks never come back to its
  default button or leave a stat changed (every toggle, the gather and the amount cycles); a Town Center cell that base
  units or base techs use;
* the Avatar: two summon buttons in one cell, a summon on the attack-move cell (1, 0), a summon button that is not
  an `InfiniteTech`, or a summon of a unit that does not exist;
* the opener: one that does not make every button and every summon obtainable, does not enable every new unit and
  every summoned unit, or does not switch off every Herald action but Build (or a reference without the Herald's Build
  action);
* the units: tech and train entries on the Herald, Sanctum or Avatar that differ from the panel definition; a missing
  unit; `StartEnabled`, `MythUnit`, `HumanSoldier` or `AbstractArcher`; an unknown flag, icon or string.

## Credits

Ideas only; no file or XML of these mods is copied, every unit and tech is generated from the current base data:

* Frovoc, "2X Resources cheat tech" (Steam Workshop 297698): resource and population cheats.
* toto2379, "Infinite wood and gold" (297786): endless resources.
* shadekic, "Super unit (Overlord)" (309483): the super unit and its summons, the paged panel.
* blacklightmercer, "Beyonders Game - Overpowered Unit" (351604): the stronger super unit, Chinese summons.
* Serpens66: the per-player toggle button (InfiniteTech with CommandRemove / CommandAdd), cheat-mod patterns and the
  AoM modding documentation.
* CryShana: the CryBar modding guide (additive files and merge modes).

## In-game results

Tested on 2026-12-08 with build 100.19.18883: only this mod enabled (`MythLog.txt` lists it under "Enabled Mods"),
1v1 skirmishes on Elysium as the Atlanteans (Gaia) against one AI. Before each game a `DebugOutputGameData` dump
(`config\user.cfg`, deleted afterwards) showed every mod tech, unit and Town Center entry merged unchanged and only
`SPCPOpen` OBTAINABLE.

| # | Check | Result |
|---|---|---|
| 1 | Town Center button at row 3, column 4 | Shown with its rollover; the base buttons are all still there |
| 2 | Opener | One SP Herald at the Town Center and the opening message; the cell then shows **Send another Herald**, which sends another Herald on every click |
| 3 | Herald | Invulnerable, 55 hitpoints, one build button; sent to a gold mine it stays idle; builds the Sanctum in a few seconds |
| 4 | Sanctum buttons | Three rows; every button stays clickable (InfiniteTech) and swaps to its partner in the same cell; the Amount button swaps the five resource buttons |
| 5 | +Food / +Wood / +Favor | +10,000 per click by default, +100,000 after one Amount click; 100,103 Favor, so no Favor cap below that |
| 6 | Money Rain | First build (no cap raise): exactly +10 per second, the engine's cap. Now: about +100 Food, Wood and Gold and +10 Favor per second; OFF stops it |
| 7 | Toggles ON then OFF | God Mode restored 1,200 and 2,400 hitpoints exactly; the gather cycle labels and rates; War Mode, Fast Mode, Population Boost, Free Age-Ups, Divine Powers as in the table above |
| 8 | Endless Resources | A gold mine lost 1 Gold while giving about 677 |
| 9 | Population Boost | 7/15 became 7/115 with one Town Center |
| 10 | Free Age-Ups | Classical Age "Cost: 4 Food, 1s"; the minor god choice and the Temple requirement stay |
| 11 | Reveal Map | The whole map with the AI's buildings on the minimap |
| 12 | SP Avatar | Trained at the Sanctum, one at a time, free; stats as designed |
| 13 | Summons | First build: the train buttons did nothing and hid the Aztec Titan under attack-move. Now: each button creates its unit next to the Avatar (Greek Titan, Aztec Titan and Osiris tested), on every click; a Titan counts 10 population even past the limit |

Still UNVERIFIED:

1. The Avatar's area heal (own units only, 50 hitpoints per second within 20).
2. The AI over a long game: it never gets a Herald, a Sanctum or an Avatar. Repeat with Deathmatch and a Mythic Age
   start (nobody's opener may research itself) and with a Japanese AI casting New Moon (see "Keeping the AI out").
3. Save with toggles ON, load, and turn them OFF; toggles with base upgrades researched in between (see "Stat changes").
4. A very fast double click on a toggle switches it once.
5. Arena of the Gods with the Gaia blessing: the Dryad button and **SP Cheat Panel** are both on the Town Center.

## Rebuilding

From the repository root:

```
python -m spcheat aom extract-reference --data <decoded game\data\gameplay folder> --game-build 100.19.18883
python -m spcheat aom build
python -m spcheat check-package mods/aomr/SPCheatPanelMyth --game aom
```

`extract-reference` reads `proto.xml`, `techtree.xml`, the other `*.techtree` files (Arena of the Gods) and `tactics\`
from a folder decoded from the game's `Data.bar` and writes `data/aomr/reference.xml`: the three template units, the
Town Center grids' free cells (minus every cell a base `CommandAdd` fills during a game), the playable Titans, the
culture and icon of every summon, the `StoryModeGeneral` gather targets, the population of the boosted buildings, the
area-heal source action, the action names of the Herald's tactics file, and every base name and icon the mod uses (it
fails if one is missing). After a game update, re-extract, rebuild, and let the tests show what changed.

To check a build in the game's own merged data, put a line `DebugOutputGameData` into
`%USERPROFILE%\Games\Age of Mythology Retold\<profile id>\config\user.cfg`, start the game to the main menu, and delete
the file again. The game writes the merged `proto.xml` and `techtree.xml` (UTF-16) to
`%LOCALAPPDATA%\Temp\Age of Mythology Retold\Data\game\data\gameplay`.
