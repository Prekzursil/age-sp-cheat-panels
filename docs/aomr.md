# SP Cheat Panel Myth for Age of Mythology: Retold

A single-player cheat panel that lives inside the game: a button on your Town Center sends you a Herald, the Herald
builds the **SP Sanctum**, and the Sanctum's buttons are the cheats. Only your own faction gets them. It works for all
seven pantheons: Greek, Egyptian, Norse, Atlantean, Chinese, Japanese and Aztec.

## Where to find it

1. Start a single-player game (a skirmish, or a scenario that gives you a Town Center).
2. Select your **Town Center**. In its third row of buttons, the fourth one is **SP Cheat Panel (single player)**.
   Click it once.
3. A free, invulnerable **SP Herald** appears at your Town Center and a message tells you what to do next. Select the
   Herald and use its only button to build the **SP Sanctum** anywhere (it builds in a few seconds). The Herald does
   nothing else: it does not gather or fight.
4. Select the **SP Sanctum**. Its three rows of buttons are the cheats.

After the first click the same Town Center button becomes **Send another Herald**, in case you delete the Sanctum and
want to build it somewhere else.

## The buttons

| Row | Buttons |
|---|---|
| 1 | **+Food, +Wood, +Gold, +Favor, +All four**: each click adds the current amount, as often as you like · **Amount** (10,000 → 100,000 → 1,000 → 10,000; the button names always show the current amount) |
| 2 | **Gather rate** (normal → x2 → x5 → x10 → normal) · **Money Rain** · **Fast Mode** · **Population Boost** · **Endless Resources** · **Free Age-Ups** |
| 3 | **God Mode** · **War Mode** · **Divine Powers** · **Reveal Map** · **SP Avatar** (trains your super hero) |

What each mode does while it is ON:

| Mode | Effect (your faction only) |
|---|---|
| Gather rate | Your villagers and fishing ships gather 2, 5 or 10 times faster. |
| Money Rain | +100 Food, Wood and Gold and +10 Favor every second (+6,000 and +600 per minute). The game normally caps this kind of income at 10 per second; the toggle lifts your own cap and puts it back when OFF. |
| Fast Mode | Units train, buildings build and technologies research 50 times faster. |
| Population Boost | Every Town Center, Citadel Center, House and Manor gives 100 more population, and your population limit rises by 1,000. |
| Endless Resources | Trees, gold mines, berry bushes, animals, farms and fish last 1,000 times longer **for your villagers and fishing ships**. Somebody else gathering from the same source still uses it up normally. |
| Free Age-Ups | Advancing to the next age costs 1% and takes 1% of the time. You still choose your minor god and still need the age's usual building (a Temple for the Classical Age). |
| God Mode | Your units and buildings have 100 times their hitpoints. |
| War Mode | Your units and buildings deal 5 times damage, your units move 50% faster and see 10 further. |
| Divine Powers | Your god powers cost 1% of their Favor and recharge 100 times faster, so you can cast them again and again. Powers that can be used only once stay that way. |
| Reveal Map | One click: for the rest of the game you see everything every other player sees, like the Omniscience technology. |

Every toggle is one button: its name says "is OFF - click to turn it ON" or "is ON - click to turn it OFF", and a
message confirms every switch. OFF restores the normal values exactly.

## The SP Avatar

The Sanctum's last button trains the **SP Avatar**: one at a time, free, no population. It has 25,000 hitpoints that
regenerate 50 per second, 90% armor against hack and pierce and 99% against crush, speed 7, and a chain-lightning attack
of 350 divine damage that jumps between 8 targets. It also carries the Town Center's healing aura for your own units
around it (50 hitpoints per second within 20; the healing has not been measured in game yet).

Select the Avatar to summon units next to it, free and as often as you click:

| Row | Summons |
|---|---|
| 1 | The Greek, Egyptian, Norse, Atlantean, Chinese and Japanese Titans |
| 2 | (after the game's attack-move button) the Aztec Titan · the Guardian · Nidhogg · Osiris |

A Titan counts 10 population. Summoning works even past your population limit, but until you have room again you
cannot train other units, so turn on Population Boost first if you want many Titans.

## Only your faction gets the cheats

- Every cheat starts **locked for every player**. Clicking *SP Cheat Panel* unlocks them for the player who clicked,
  and nobody else: technology status in this engine is per player.
- Computer players never click it. The stock AI researches only technologies that count toward its economic or
  military score, myth technologies and age-ups; the opener is none of those (the AI scripts were read to establish
  this, see the [engine notes](aomr-engine-notes.md)).
- Every effect targets only your own player and your own units. Nothing is shared with allies, and nothing changes
  the game's base values for everybody.
- Nothing happens by itself: at the start of a game everybody's resources are exactly the normal starting amounts.
- The Herald and the Sanctum are invulnerable, cost nothing, use no population, and enemies ignore them.

## Where the ideas come from

The panel merges four community mods into one. Everything is re-implemented from the current game data (no file was
copied), every feature is behind a button, and all of it is limited to your own faction:

| Community mod | What it did | What the panel does instead |
|---|---|---|
| *2X Resources cheat tech* by Frovoc | Bigger mines, trees, animals and houses for every player, plus three cheat technologies the AI could research too | +resources buttons, Gather rate, Money Rain, Population Boost |
| *Infinite wood and gold* by toto2379 | Trees and gold mines that never run out, for everybody | Endless Resources, for your gatherers only, as a toggle |
| *Super unit (Overlord)* by shadekic | A super hero with its own buildings and god powers | The SP Avatar |
| *Beyonders Game - Overpowered Unit* by blacklightmercer | A fork of Overlord with Chinese content and Titan powers | The Avatar's summons, for all seven pantheons |

With all four enabled, their global edits overrode each other (two different "infinite" gold mines, for example) and
helped the computer players as much as you. The panel replaces all four, so disable them while it is enabled.

## Limits

- **Single player only.** Everyone in a multiplayer lobby needs the same mods and ranked play does not allow data
  mods, so disable the mod before playing online.
- **Gather rate "normal"** takes the panel's boost back exactly; gather upgrades you research in between are kept.
- **God Mode and Fast Mode** switch back exactly. If you research an upgrade that changes the same values while they
  are on, the result after switching off can differ slightly.
- **Arena of the Gods** and other modes that add Town Center buttons work too: the panel's button sits in a cell no
  base-game button uses.
- Maps without a Town Center have no way in.

## Switching the whole mod on and off

Main menu → **Mods** → **Installed Mods** → *SPCheatPanelMyth* → enable or disable, then restart the game if it asks.
With the mod disabled the game is exactly the original.

## Tested

Tested in game (build 100.19.18883, December 2026) as the Atlanteans against a computer player: every button, each
toggle ON and OFF, the summons and Money Rain were measured, and the game's own merged data (a `DebugOutputGameData`
dump) matched the mod exactly. The measured values and what is still untested are in the
[engine notes](aomr-engine-notes.md#in-game-results).
