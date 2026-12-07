# Age of Empires III: DE engine notes

Rules the SP Cheat Panel depends on. Each one was measured in game (build 100.19.18806, December 2026) unless it
says otherwise. They are the reason the generator looks the way it does, so check here before changing it.

## Techs and buttons

| Rule | Consequence in the mod |
|---|---|
| A tech with `status` OBTAINABLE and research time 0 is researched by the engine itself at game start, for every player including the AI. A `TextOutput` it fires then is never shown. | Every tech has research time 0.5 s. (Version 1 of the mod used 0 and its buttons were used up before anyone saw them.) |
| Tech status is per player. `TechStatus` effects change only the researching player's techs. | All cheats start UNOBTAINABLE. Only the opener (`spcpOpen`) is OBTAINABLE, and it unlocks the cheats for the player who clicked it. |
| A researched tech becomes clickable again only if it has the `YPInfiniteTech` flag and is first set `unobtainable` with `deactivate="true"`. Deactivating does **not** revert the tech's effects. | Repeatable buttons are A/B pairs in one slot (A hides itself and shows B, and the reverse). Toggles are ON/OFF pairs whose OFF half applies the exact inverse. |
| `TechStatus status="active"` on a hidden helper tech, after a deactivate, applies its effects again every time. | Free Population OFF re-activates `spcpPopRestore`. |
| `TextOutput` is shown only to the researching player. With `all="true"` and an empty player name it is never shown to the clicker. | Every message is a plain `TextOutput`; nothing is announced to other players. |
| Flags `DoNotQueue` and `DENoTextMessageIfFree` keep buttons out of the queue and suppress the "researched for free" chat line. | Every button has them (`QUIET`). |

## Stat changes

| Rule | Consequence |
|---|---|
| `BasePercent` is additive on the base value: new = current + base × (amount − 1). Its inverse is 2 − amount. | God Mode (Hitpoints 100 / −98) and Fast Mode train time (0.02 / 1.98) switch back exactly. |
| `Percent` multiplies the current value (the vanilla semantics). | Fast Mode build and research speed use 0.02 / 50. |
| `BasePercent 0` on `PopulationCount` is ignored; `BasePercent 2.0` on `Unit` gives +1 to units that have no `populationcount` field (the General, wagons). | Free Population ON uses `Assign 0` with `DEAllowZeroPopCount` + `DEUpdatePopulationCount` (the vanilla `DEUnknownMoroccanAlliance` pattern). |
| `YPForceUnapply` does not revert an `Assign`. | Free Population OFF assigns every unit's standard cost from the game data (measured 8 → 0 → 8 → 0 → 8). |
| `ResourceTrickleRate` is per second and capped near 10 per second (amounts 100 and 1000 both measured +602 to +606 per minute). | Money Rain uses 10 and says "+600 per minute". |

## Version 3 measurements (build 100.19.18806, 2026-12-07/08, Poles)

| Rule | Evidence | Used by |
|---|---|---|
| The ~10/s trickle cap is the player's `MaximumResourceTrickleRate` (10 by default). Raising it with `Absolute +90` lets a `ResourceTrickleRate` of 100 through. | Wood and Coin with nobody gathering went from +0 to +6,067…6,111 per minute. | Money Rain |
| `GatherBonus` (`Assign` on `Player`) multiplies every `Gather` action of the player's villagers and fishing boats; 1.0 is normal. | Food income of two gatherers rose from +36…81 to +352 per minute at x10; a fishing boat on a whale showed 5 Coin/s; a Settler on berries showed 6.70 Food/s. | Gather rate |
| `Yield` (`action="Gather"`, `BasePercent`) on `LogicalTypeLandEconomy` / `AbstractFishingBoat` per resource type changes how long a source lasts for that player's gatherers only. `BasePercent 1000` then `-998` is exact. | With ON, six villagers took 40 Food/s from a 1,000-Food berry bush for 40+ s and it still read 1,000; with OFF the bush was gone within 30 s and a 470-Coin mine was gone within 15 s at x10. The tooltip lists "Changes Gather Yield for …" for every target. `YieldBonus` (documented in the data guide, never used by base data) could not be verified in a first test and is not used. | Endless Resources |
| `Percent 0.01` on `ResearchPoints` and `Cost` of `techWithFlag AgeUpgrade` (plus `AbstractWonder` cost and build points) makes every age-up 1%. | Age II politicians cost 8–9 Food (normally 800+) and the advance took about 3 s. | Free Age-Ups |
| `Damage BasePercent 5 allactions="1"` on `Unit`/`Building`, `MaximumVelocity BasePercent 1.5`, `LOS Absolute +10`; the inverse `-3` / `0.5` / `-10` restores the exact values. | SP Overlord 250 → 1,250 ranged, 500 → 2,500 siege, speed 6.5 → 9.75 → 6.5; Town Center anti-ship 75 → 375. | War Mode |
| `RevealMap` plus the base *Spies* effect `<effect all="true" type="SharedLOS"/>` explores the map and shows what every other player sees, for the researching player. | The minimap showed the whole map with enemy positions; an AI taunted about "spies". | Reveal Map |
| A new unit can get another unit's action with `ProtoActionAdd` (here the Padre's `AreaHealDoloresImproved`) and `ActionEnable`. On the copied action, `ModifyRate BasePercent 5` used a base of 1 (20 → 24 HP/s); `Absolute +80` gives 100. | SP Overlord panel: "Healing 24/s, range 70" with BasePercent; the Absolute version merged exactly (dump check). | SP Overlord |

## Command panels

* The grid is 6 columns × 3 rows. Each `page` starts a new row and buttons pack by column.
* On the Town Center, page 1 fills rows 2 and 3. Column 99 sorts last, so the panel's extra buttons are the first to
  overflow on a crowded Town Center, never a base-game button.
* On the Arsenal (the Treasury's template) pages 2, 4 and 5 are rows 1, 2 and 3.
* `UISkipActiveTechs` hides researched techs, so the A/B halves never show twice.
* `hc_wagons.png` and `hc_coin_trickle.png` render as the words "Wagons" / "Coin Trickle"; only icons a base-game tech or
  unit already shows are used.

## New units

* `<unit id="" name="...">` with an empty `<dbid>` lets the engine number a new unit (the Age of Pirates convention).
* `FreeHomeCityUnit` delivers a unit at the Town Center like a shipment.

## Keeping the AI out

The stock AI researches only through: the cheapest economy upgrade (techs with `WorkRate` effects), the cheapest unit
upgrade (`UpgradeTech` at military buildings), age-ups (`AgeUpgrade`) and Home City cards. The opener has none of
those flags or effects, so the AI never researches it, and the cheats stay UNOBTAINABLE for the AI. The generator
refuses any tech with `TeamTech`, `UpgradeTech`, `AgeUpgrade`, `HomeCity` or `Volatile`, and any effect with
`all="true"`, `TextOutputAll` or `SharedLOS`.

## Checking a build in the game's own data

Put a line `DebugOutputGameData` into `%USERPROFILE%\Games\Age of Empires 3 DE\<profile id>\Startup\user.cfg`, start the
game to the main menu, close it, and delete `user.cfg` again. The merged data (base game plus enabled mods) is in
`%TEMP%\Age of Empires 3 DE\Data\data` as UTF-16 XML. Then run:

```
python -m spcheat aoe3 check-dump --dump "%TEMP%\Age of Empires 3 DE\Data\data" --previous <an earlier UTF-8 dump>
```

The log `%USERPROFILE%\Games\Age of Empires 3 DE\Logs\Age3Log.txt` lists the enabled mods ("Enabled Mods:").
