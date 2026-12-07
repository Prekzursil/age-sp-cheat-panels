# SP Cheat Panel for Age of Empires III: Definitive Edition

A single-player cheat panel that lives inside the game: a button on your Town Center gives you a wagon, the wagon
builds the **SP Cheat Treasury**, and the Treasury's buttons are the cheats. Only your own faction gets them.

## Where to find it

1. Start a single-player game (a skirmish, or a scenario or campaign map that gives you a Town Center).
2. Select your **Town Center**. In its second row of buttons, right after the age-up button, there is a
   treasure-chest button: **SP Cheat Panel (single player)**. Click it once.
3. A free **SP Cheat Wagon** arrives at your Town Center and a message tells you what to do next. Select the wagon
   and use its only button to build the **SP Cheat Treasury** anywhere (it builds in about a second).
4. Select the **SP Cheat Treasury**. Its three rows of buttons are the cheats.

The chest button disappears after use. In its place, at the end of that row, a wagon button sends another SP Cheat
Wagon, in case you delete the Treasury.

## The buttons

| Row | Buttons |
|---|---|
| 1 | **+Food, +Wood, +Coin, +XP, +Export, +Influence**: each click adds the current amount, as often as you like. |
| 2 | **+every resource** (all six at once) · **Amount** (1,000 → 10,000 → 100,000 → 1,000; the button names always show the current amount) · **Free Population** · **Fast Mode** · **God Mode** · **Money Rain** |
| 3 | **Gather rate** (normal → x2 → x5 → x10 → normal) · **Endless Resources** · **Free Age-Ups** · **War Mode** · **Reveal Map** · **SP Overlord** |

What each mode does while it is ON:

| Mode | Effect (your faction only) |
|---|---|
| Free Population | Your units cost no population, so you can train past the limit. OFF gives every unit its standard cost back. |
| Fast Mode | Units train, buildings build, technologies research and Home City shipments arrive 50 times faster. |
| God Mode | Your units and buildings have 100 times their hitpoints. |
| Money Rain | +100 Food, Wood, Coin, Export and Influence and +50 XP every second (about +6,000 and +3,000 per minute). The game normally caps this kind of income at 10 per second; the toggle lifts your own cap and puts it back when OFF. |
| Gather rate | Your villagers and fishing boats gather 2, 5 or 10 times faster. |
| Endless Resources | Mines, trees, bushes, animals and fish last 1,000 times longer **for your gatherers**. Somebody else gathering from the same mine still uses it up normally. |
| Free Age-Ups | Advancing to the next age costs 1% and takes 1% of the time (politicians, alliances, Asian wonders: every civilization's own way of aging up). |
| War Mode | Your units and buildings deal 5 times damage, your units move 50% faster and see 10 further. |
| Reveal Map | One click: explores the whole map and lets you see everything other players see, for the rest of the game. |
| SP Overlord | Trains your super hero (one at a time, free, no population): 25,000 hitpoints, 60% armor against everything, regeneration, a healing aura for your own units (range 70), a 100-hitpoints-per-second heal, 250 ranged / 300 hand / 500 siege damage, and it can build Town Centers and Trading Posts. |

Every toggle uses one button: its name says "is OFF - click to turn it ON" or "is ON - click to turn it OFF", and a
message confirms every switch. OFF restores the normal values exactly.

Export is the resource of the Asian civilizations, Influence that of the African civilizations.

## Only your faction gets the cheats

- Every cheat starts **locked for every player**. Clicking *SP Cheat Panel* unlocks them for the player who clicked,
  and nobody else: technology status in this engine is per player.
- Computer players never click it. The stock AI researches only what its scripts pick (economy and unit upgrades,
  age-ups, Home City cards), and the opener is none of those; the generator refuses to build a cheat that could look
  like one (see [the engine notes](aoe3de-engine-notes.md)).
- Every effect targets only your own player and your own units. Nothing is shared with allies, and nothing changes
  the game's base values for everybody.
- Nothing happens by itself: at the start of a game everybody's resources are exactly the normal starting amounts.
- The wagon and the Treasury are invulnerable, cost nothing, use no population, and enemies ignore them.

## Limits

- **Single player only.** Everyone in a multiplayer lobby needs the same mods and ranked play does not allow data
  mods, so disable the mod before playing online.
- **Free Population OFF** sets each unit back to the standard cost from the game data. If your civilization or a
  card had made a unit cheaper, that unit costs the standard amount after you switch it off.
- **Gather rate "normal"** sets your gather multiplier to exactly 1. A gather bonus from a revolution or from the
  campaign's Story difficulty is reset by it.
- **Endless Resources:** two cards set a gathering value outright (United States *Fed Overmountain Settlers*, Lakota
  *Fur Trade*). Sending one of them while Endless Resources is ON and turning the mode OFF afterwards leaves that
  value wrong for the rest of the game, so switch Endless Resources off before sending those cards.
- **Fast Mode and God Mode** switch back exactly. If you send a card that changes the same values while they are on,
  the result after switching off can differ slightly.
- **XP** from the panel counts toward your Home City level at the end of the game, like any other XP.
- Maps without any Town Center, Command Post or campaign Town Center or Headquarters have no way in.

## Switching the whole mod on and off

Main menu → **Mods** → **Installed Mods** → *SPCheatPanel* → enable or disable, then restart the game if it asks.
With the mod disabled the game is exactly the original.

## Tested

Version 3 was tested in game (build 100.19.18806, December 2026) as the Poles against seven computer players, and
version 2 as the United States. The game's own merged data (a `DebugOutputGameData` dump) matched the mod exactly.
The measured values are in [the engine notes](aoe3de-engine-notes.md).
