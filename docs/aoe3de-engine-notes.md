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
