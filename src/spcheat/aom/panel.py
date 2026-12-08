"""What SP Cheat Panel Myth contains: every button, its effects and its cell on the Sanctum or the Town Center.

The Sanctum's grid (rows 0-2, columns 0-5; row 3 is left to the game's common commands)::

    row 0: +Food      | +Wood      | +Gold         | +Favor           | +All              | Amount 1,000/10,000/100,000
    row 1: Gather rate | Money Rain | Fast Mode     | Population Boost | Endless Resources | Free Age-Ups
    row 2: God Mode   | War Mode   | Divine Powers | Reveal Map       | SP Avatar         | (empty)

Each cell shows one button per player: a click takes the clicked button off this player's Sanctum and puts the next
one into the same cell (CommandRemove / CommandAdd on the Sanctum, the Serpens66 pattern). Only the opener
``SPCPOpen`` starts obtainable; it makes every other tech obtainable for the player who clicked it.

The SP Avatar's grid holds one summon button per Titan and extra unit (row 0, then row 1 from column 1: column 0 of
row 1 is the game's attack-move command). Each click creates the unit next to the Avatar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from spcheat.aom import model
from spcheat.aom.model import (
    BuildError,
    Effect,
    ModBuilder,
    command_add,
    command_remove,
    create_unit,
    data,
    enable,
    obtainable,
    player,
    proto,
    resource,
    shared_los_all,
    tech_all,
    text,
    trickle,
    trickle_cap,
    with_flag,
)
from spcheat.aom.reference import GATHERERS

if TYPE_CHECKING:
    from spcheat.aom.reference import Reference

OPEN, SEND = "SPCPOpen", "SPCPSendHerald"
HERALD, SANCTUM, AVATAR = "SPCPHerald", "SPCPSanctum", "SPCPAvatar"
TEMPLATES = {HERALD: "VillagerGreek", SANCTUM: "Temple", AVATAR: "SonOfOsiris"}
"""The Herald is a Greek villager, the Sanctum a Temple (art for all 7 cultures), the Avatar a Son of Osiris (a Hero
with the chain-lightning LightningAttack)."""
HERALD_KEEPS = "Build"
"""The one action of its tactics file (villager.tactics) the Herald keeps; SPCPOpen switches the others off (gather,
hunt, attack, repair, ...) with ActionEnable 0, like base AOTGOceanusMinorWT (aotg_techtree.techtree:6600-6608)."""
HERALD_CELL = (0, 0)
REVEAL = "SPCPReveal"
TC_HOSTS = ("TownCenter", "VillageCenter", "CitadelCenter")
TC_CELL = (2, 3)
"""Free on all three Town Center protos for all 7 cultures, in proto.xml and during a game (the reference subtracts the
cells base techs fill). (1, 5) is free in proto.xml too, but Arena of the Gods' Gaia blessing adds its own button there
(AOTGGaiaUnique, aotg_techtree.techtree:5633). Serpens66's cheat mod also uses (2, 3)."""
SPAWNER = "AbstractTownCenter"
"""CreateUnit generator: the clicker's first Town Center (base PharaohFirstSpawn, techtree.xml:5838)."""
ROWS, COLUMNS = 3, 6
"""Panel rows 0-2 and columns 0-5 of the Sanctum and the Avatar."""

R = "resources\\"
ICON = {
    "Open": R + "shared\\static_color\\buildings\\temple_icon.png",
    "Send": R + "greek\\player_color\\units\\villager_greek_icon.png",
    "Food": R + "nature\\berry_bush_icon.png",
    "Wood": R + "shared\\static_color\\buildings\\wood_pile_icon.png",
    "Gold": R + "nature\\mines\\gold_mine_icon.png",
    "Favor": R + "greek_demeter\\static_color\\technologies\\pious_sacrifice_icon.png",
    "All": R + "greek\\static_color\\god_powers\\plenty_vault_icon.png",
    "Amount": R + "shared\\static_color\\technologies\\coinage_icon.png",
    "Gather": R + "shared\\static_color\\technologies\\pickaxe_icon.png",
    "Rain": R + "greek\\static_color\\technologies\\vaults_of_erebus_icon.png",
    "Fast": R + "atlantean\\static_color\\technologies\\celerity_icon.png",
    "Pop": R + "shared\\static_color\\buildings\\house_icon.png",
    "Endless": R + "shared\\static_color\\technologies\\shaft_mine_icon.png",
    "Age": R + "shared\\static_color\\technologies\\mythic_age_icon.png",
    "God": R + "greek\\static_color\\technologies\\aegis_shield_icon.png",
    "War": R + "shared\\static_color\\technologies\\iron_weapons_icon.png",
    "Divine": R + "chinese\\static_color\\technologies\\divine_light_icon.png",
    "Reveal": R + "shared\\static_color\\technologies\\omniscience_icon.png",
}
"""Only icons a base tech or unit already shows; the reference proves each one exists."""

MATERIALS = ("Food", "Wood", "Gold")
RESOURCES = (*MATERIALS, "Favor")
BUTTONS = (*RESOURCES, "All")
"""Row 0, columns 0-4."""
AMOUNTS = (1000, 10000, 100000)
DEFAULT_AMOUNT = 10000
AMOUNT_CELL = (0, 5)
GATHER_STEPS = (1, 2, 5, 10)
"""Gather rate multipliers of the cycle (1 = the normal rate)."""
GATHER_CELL = (1, 0)
FISHERS, FISH = "AbstractFishingShip", "FishResource"
"""Fishing ships gather FishResource (base FishBasket, techtree.xml:12516)."""
RAIN_RATE, RAIN_FAVOR = 100.0, 10.0
"""Money Rain per second: Food, Wood and Gold, and Favor."""
RAIN = {**dict.fromkeys(MATERIALS, RAIN_RATE), "Favor": RAIN_FAVOR}
TRICKLE_CAP = 10.0
"""The most a resource trickle gives per second unless MaximumResourceTrickleRate (gx:1799) raises it. Base data never
sets the cap, but in game a Money Rain of 100 per second gave exactly 10 Food, Wood and Gold per second, so the toggle
raises this player's cap by the difference and lowers it again when OFF."""
POP_BUILDINGS = ("TownCenter", "CitadelCenter", "House", "Manor")
"""The buildings base data gives population (proto.xml populationcapaddition) and base techs boost (DeathMatchGeneral,
FortifiedTownCenter: TownCenter and CitadelCenter). VillageCenter gives none in base data."""
POP_BOOST, POP_LIMIT = 100.0, 1000.0
REVEAL_CELL = (2, 3)
AVATAR_CELL = (2, 4)
SUMMON_EXTRAS = ("Guardian", "Nidhogg", "Osiris")
"""Iconic extras the Avatar summons after the Titans (base units, proven by the reference)."""
SUMMON_TITLES = {"Guardian": "the Guardian", "Nidhogg": "Nidhogg", "Osiris": "Osiris"}
"""How the buttons name the extras; a Titan is named by its culture (the Greek Titan)."""
ATTACK_MOVE_CELL = (1, 0)
"""The game shows the attack-move command (hotkey A) of a military unit at row 1, column 0 and hides an entry the mod
puts there (in game the Aztec Titan's button vanished), so the Avatar's summons skip that cell, like the Animals of Set
base ArchaicAgeSet adds to the Pharaoh (columns 1-4)."""
HEAL_SOURCE, HEAL_ACTION, HEAL_BOOST = "TownCenter", "AreaHeal", 49.0
"""The Avatar copies the Town Center's AreaHeal (town_center.tactics: no IncludeAlly, so own units only, gx:1050) and
raises it from the Town Center's 1 to 50 hitpoints per second (Absolute ModifyRate like base Daktyloi)."""

OPEN_ROLLOVER = (
    "Single-player cheats: each one changes only your own resources, units and buildings, and computer players never "
    "use the panel. Click once: a free, invulnerable SP Herald comes out of your Town Center. Build the SP Sanctum "
    "with it and select the Sanctum: +1,000 / +10,000 / +100,000 Food, Wood, Gold and Favor per click, gather rate "
    "x2 / x5 / x10, Money Rain, Fast Mode, Population Boost, Endless Resources, Free Age-Ups, God Mode, War Mode, "
    "Divine Powers, Reveal Map and the SP Avatar, a super hero that summons the Titans. Every mode switches on and off."
)


@dataclass(frozen=True)
class Toggle:
    """An ON/OFF button pair in one cell; OFF applies the exact inverse of ON."""

    key: str
    cell: tuple[int, int]
    title: str
    what: str
    on: tuple[Effect, ...]
    off: tuple[Effect, ...]


@dataclass
class Panel:
    """The mod's techs plus where each one sits."""

    builder: ModBuilder = field(default_factory=ModBuilder)
    cells: dict[str, tuple[int, int]] = field(default_factory=dict)
    """Every Sanctum tech and its cell; the CommandAdd effects put a tech only into its own cell."""
    defaults: list[str] = field(default_factory=list)
    """The techs the Sanctum lists in proto_mods.xml: the buttons a player sees first, one per cell."""
    herald_trains: list[tuple[int, int, str]] = field(default_factory=list)
    sanctum_trains: list[tuple[int, int, str]] = field(default_factory=list)
    avatar_techs: list[tuple[int, int, str]] = field(default_factory=list)
    """The summon buttons on the Avatar's grid: (row, column, tech)."""
    summons: dict[str, str] = field(default_factory=dict)
    """Each summon tech and the base unit it creates next to the Avatar."""
    town_center: list[tuple[int, int, str]] = field(default_factory=list)

    def place(self, tech: str, cell: tuple[int, int], *, default: bool) -> None:
        """Record the cell of a Sanctum tech; ``default`` techs are listed on the Sanctum from the start."""
        self.cells[tech] = cell
        if default:
            self.defaults.append(tech)


def swap(me: str, nxt: str, cell: tuple[int, int]) -> list[Effect]:
    """Take the clicked button off this player's Sanctum and put ``nxt`` into the same cell."""
    return [command_remove(me, SANCTUM), command_add(nxt, cell[0], cell[1], SANCTUM)]


def gather(amount: float, targets: tuple[str, ...], subtype: str = "WorkRate") -> tuple[Effect, ...]:
    """``subtype`` BasePercent on every gather target of this player's villagers, plus fish for fishing ships."""
    villagers = (
        data(subtype, amount, "BasePercent", proto(GATHERERS), action="Gather", unittype=target) for target in targets
    )
    ships = data(subtype, amount, "BasePercent", proto(FISHERS), action="Gather", unittype=FISH)
    return (*villagers, ships)


def _money_rain(sign: float) -> tuple[Effect, ...]:
    """Each trickle, after raising this player's cap for it when the rate is above the engine's cap."""
    effects: list[Effect] = []
    for res, rate in RAIN.items():
        if rate > TRICKLE_CAP:
            effects.append(trickle_cap(res, sign * (rate - TRICKLE_CAP)))
        effects.append(trickle(res, sign * rate))
    return tuple(effects)


def _fast(factor: float) -> tuple[Effect, ...]:
    return (
        data("TrainPoints", factor, "Percent", proto("Unit")),
        data("BuildPoints", factor, "Percent", proto("Building")),
        data("ResearchPoints", factor, "Percent", tech_all()),
    )


def _population(sign: float) -> tuple[Effect, ...]:
    buildings = (data("PopulationCapAddition", sign * POP_BOOST, "Absolute", proto(b)) for b in POP_BUILDINGS)
    return (*buildings, data("PopulationLimit", sign * POP_LIMIT, "Absolute", player()))


def _age_up(factor: float) -> tuple[Effect, ...]:
    costs = (data("Cost", factor, "Percent", with_flag("AgeUpgrade"), resource=res) for res in RESOURCES)
    return (data("ResearchPoints", factor, "Percent", with_flag("AgeUpgrade")), *costs)


def _god(amount: float) -> tuple[Effect, ...]:
    return tuple(data("Hitpoints", amount, "BasePercent", proto(kind)) for kind in ("Unit", "Building"))


def _war(damage: float, speed: float, los: float) -> tuple[Effect, ...]:
    return (
        data("Damage", damage, "BasePercent", proto("Unit"), allactions="1"),
        data("Damage", damage, "BasePercent", proto("Building"), allactions="1"),
        data("MaximumVelocity", speed, "BasePercent", proto("Unit")),
        data("LOS", los, "Absolute", proto("Unit")),
    )


def _divine(factor: float) -> tuple[Effect, ...]:
    return (
        data("GodPowerCostFactor", factor, "Percent", player()),
        data("GodPowerROFFactor", factor, "Percent", player()),
    )


def toggles(targets: tuple[str, ...]) -> list[Toggle]:
    """The ON/OFF toggles of rows 1 and 2 (``targets``: the gather targets of the reference)."""
    return [
        Toggle(
            "Rain",
            (1, 1),
            "Money Rain",
            f"you receive {RAIN_RATE:,.0f} Food, Wood and Gold and {RAIN_FAVOR:g} Favor every second",
            _money_rain(1.0),
            _money_rain(-1.0),
        ),
        Toggle(
            "Fast",
            (1, 2),
            "Fast Mode",
            "your units train, buildings build and technologies research 50 times faster; age-ups have their own "
            "button",
            _fast(0.02),
            _fast(50.0),
        ),
        Toggle(
            "Pop",
            (1, 3),
            "Population Boost",
            f"your Town Centers, Citadel Centers, Houses and Manors each give {POP_BOOST:,.0f} more population and "
            f"your population limit rises by {POP_LIMIT:,.0f}",
            _population(1.0),
            _population(-1.0),
        ),
        Toggle(
            "Endless",
            (1, 4),
            "Endless Resources",
            "trees, mines, berries, animals, fields and fish last 1,000 times longer for your villagers and fishing "
            "ships",
            gather(1000.0, targets, "Yield"),
            gather(-998.0, targets, "Yield"),
        ),
        Toggle(
            "Age",
            (1, 5),
            "Free Age-Ups",
            "advancing to the next age costs 1% and takes 1% of the time",
            _age_up(0.01),
            _age_up(100.0),
        ),
        Toggle(
            "God",
            (2, 0),
            "God Mode",
            "your units and buildings have 100 times their hitpoints",
            _god(100.0),
            _god(-98.0),
        ),
        Toggle(
            "War",
            (2, 1),
            "War Mode",
            "your units and buildings deal 5 times damage, your units move 50% faster and see 10 further",
            _war(5.0, 1.5, 10.0),
            _war(-3.0, 0.5, -10.0),
        ),
        Toggle(
            "Divine",
            (2, 2),
            "Divine Powers",
            "your god powers cost 1% of their Favor and recharge 100 times faster",
            _divine(0.01),
            _divine(100.0),
        ),
    ]


def _add_name(res: str, amount: int) -> str:
    return f"SPCPAdd{res}{amount}"


def _resource_buttons(panel: Panel) -> None:
    """Row 0, columns 0-4: one repeatable +resource button per resource and amount."""
    b = panel.builder
    for amount in AMOUNTS:
        for column, res in enumerate(BUTTONS):
            gives = RESOURCES if res == "All" else (res,)
            what = f"{amount:,} Food, Wood, Gold and Favor" if res == "All" else f"{amount:,} {res}"
            name = _add_name(res, amount)
            message = b.string(f"MSG_ADD_{res.upper()}_{amount}", f"SP Cheat Panel: +{what}.")
            rollover = (
                f"SP Cheat Panel: adds {what} to your stockpile, as often as you click. The Amount button switches "
                "between 1,000, 10,000 and 100,000."
            )
            b.tech(name, (f"+{what}", rollover), ICON[res], [*(resource(r, amount) for r in gives), text(message)])
            panel.place(name, (0, column), default=amount == DEFAULT_AMOUNT)


def _amount_cycle(panel: Panel) -> None:
    """Row 0, column 5: swaps the five resource buttons for those of the next amount (1,000 > 10,000 > 100,000)."""
    b = panel.builder
    for i, amount in enumerate(AMOUNTS):
        nxt = AMOUNTS[(i + 1) % len(AMOUNTS)]
        me, then = f"SPCPAmount{amount}", f"SPCPAmount{nxt}"
        effects: list[Effect] = []
        for column, res in enumerate(BUTTONS):
            effects += swap(_add_name(res, amount), _add_name(res, nxt), (0, column))
        message = b.string(f"MSG_AMOUNT_{nxt}", f"SP Cheat Panel: the resource buttons now give {nxt:,} per click.")
        label = f"Amount: {amount:,} per click (click for {nxt:,})"
        rollover = (
            f"SP Cheat Panel: the resource buttons give {amount:,} per click. Click to switch to {nxt:,} (cycle 1,000 "
            "> 10,000 > 100,000)."
        )
        b.tech(
            me,
            (label, rollover),
            ICON["Amount"],
            [*effects, *swap(me, then, AMOUNT_CELL), text(message)],
        )
        panel.place(me, AMOUNT_CELL, default=amount == DEFAULT_AMOUNT)


def _rate(step: int) -> str:
    return "normal" if step == 1 else f"x{step}"


def _gather_cycle(panel: Panel, targets: tuple[str, ...]) -> None:
    """Row 1, column 0: gather rate normal > x2 > x5 > x10 > normal (BasePercent steps 2, 4, 6, -8 add up to 0)."""
    b = panel.builder
    for i, step in enumerate(GATHER_STEPS):
        nxt = GATHER_STEPS[(i + 1) % len(GATHER_STEPS)]
        me, then = f"SPCPGather{step}", f"SPCPGather{nxt}"
        message = b.string(f"MSG_GATHER_{nxt}", f"SP Cheat Panel: your gather rate is now {_rate(nxt)}.")
        label = f"Gather rate: {_rate(step)} (click for {_rate(nxt)})"
        rollover = (
            f"SP Cheat Panel: your villagers and fishing ships gather at the {_rate(step)} rate. Click to switch to "
            f"{_rate(nxt)} (cycle normal > x2 > x5 > x10)."
        )
        b.tech(
            me,
            (label, rollover),
            ICON["Gather"],
            [*gather(nxt - step + 1.0, targets), *swap(me, then, GATHER_CELL), text(message)],
        )
        panel.place(me, GATHER_CELL, default=step == GATHER_STEPS[0])


def _toggle_buttons(panel: Panel, pairs: list[Toggle]) -> None:
    b = panel.builder
    for tg in pairs:
        on, off = f"SPCP{tg.key}On", f"SPCP{tg.key}Off"
        on_message = b.string(f"MSG_{tg.key.upper()}_ON", f"SP Cheat Panel: {tg.title} is ON.")
        off_message = b.string(f"MSG_{tg.key.upper()}_OFF", f"SP Cheat Panel: {tg.title} is OFF.")
        b.tech(
            on,
            (
                f"{tg.title} is OFF - click to turn it ON",
                f"SP Cheat Panel: turn {tg.title} ON: {tg.what}. Click the same button again to turn it OFF.",
            ),
            ICON[tg.key],
            [*tg.on, *swap(on, off, tg.cell), text(on_message)],
        )
        b.tech(
            off,
            (
                f"{tg.title} is ON - click to turn it OFF",
                f"SP Cheat Panel: {tg.title} is ON ({tg.what}). Click to turn it OFF and restore the normal values.",
            ),
            ICON[tg.key],
            [*tg.off, *swap(off, on, tg.cell), text(off_message)],
        )
        panel.place(on, tg.cell, default=True)
        panel.place(off, tg.cell, default=False)


def _reveal(panel: Panel) -> None:
    b = panel.builder
    message = b.string("MSG_REVEAL", "SP Cheat Panel: you now see what every other player sees.")
    rollover = (
        "SP Cheat Panel: for the rest of the game you see everything every other player sees, like the Omniscience "
        "technology. Nobody else gets anything. One click."
    )
    b.tech(
        REVEAL,
        ("Reveal Map: see what every other player sees", rollover),
        ICON["Reveal"],
        [shared_los_all(), text(message)],
        kind=model.ONCE,
    )
    panel.place(REVEAL, REVEAL_CELL, default=True)


def summon_title(ref: Reference, unit: str) -> str:
    """How the Avatar's button names ``unit``: ``the Greek Titan`` for a Titan, otherwise its SUMMON_TITLES entry."""
    info = ref.summons.get(unit)
    if info is None:
        msg = f"the reference has no culture and icon for the summon {unit}"
        raise BuildError(msg)
    if unit in ref.titans:
        return f"the {info.culture} Titan"
    return SUMMON_TITLES.get(unit, unit)


def _summons(panel: Panel, ref: Reference) -> None:
    """The Herald builds the Sanctum, the Sanctum trains the Avatar, and the Avatar's buttons summon the units.

    The summoned units have no train points in base data (techs and god powers create them; the Animals of Set the
    Pharaoh trains have 3 to 6), and in game train entries for them on the Avatar did nothing. So each summon is an
    InfiniteTech that creates its unit next to the Avatar (CreateUnit with the Avatar as generator, gx:1739).
    """
    panel.herald_trains.append((*HERALD_CELL, SANCTUM))
    panel.sanctum_trains.append((*AVATAR_CELL, AVATAR))
    units = (*ref.titans, *SUMMON_EXTRAS)
    cells = [(r, c) for r in range(ROWS) for c in range(COLUMNS) if (r, c) != ATTACK_MOVE_CELL]
    if len(units) > len(cells):
        msg = f"{len(units)} summons do not fit the {len(cells)} free cells of the Avatar's grid"
        raise BuildError(msg)
    b = panel.builder
    for (row, column), unit in zip(cells[: len(units)], units, strict=True):
        title = summon_title(ref, unit)
        name = f"SPCPSummon{unit}"
        message = b.string(f"MSG_{model.string_stem(name)}", f"SP Cheat Panel: {title} stands next to your SP Avatar.")
        rollover = f"SP Cheat Panel: {title} appears next to your SP Avatar. Free, as often as you click."
        icon = ref.summons[unit].icon
        b.tech(name, (f"Summon {title}", rollover), icon, [create_unit(unit, AVATAR), text(message)])
        panel.avatar_techs.append((row, column, name))
        panel.summons[name] = unit


def herald_only_builds(actions: tuple[str, ...]) -> list[Effect]:
    """Switch off every action of the Herald's tactics file but Build, for this player's Heralds."""
    return [data("ActionEnable", 0.0, "Absolute", proto(HERALD), action=a) for a in actions if a != HERALD_KEEPS]


def avatar_heal() -> list[Effect]:
    """Give this player's Avatar the Town Center's area heal (own units only) and switch it on at 50 per second."""
    return [
        data("ProtoActionAdd", 1.0, "Assign", proto(AVATAR), protoaction=HEAL_ACTION, unittype=HEAL_SOURCE),
        data("ActionEnable", 1.0, "Absolute", proto(AVATAR), action=HEAL_ACTION),
        data("ModifyRate", HEAL_BOOST, "Absolute", proto(AVATAR), action=HEAL_ACTION),
    ]


def _entry(panel: Panel, herald_actions: tuple[str, ...]) -> None:
    """The Town Center buttons: the opener and, in the same cell once the opener is used, Send another Herald."""
    b = panel.builder
    sent = b.string("MSG_SEND_HERALD", "SP Cheat Panel: another SP Herald is on its way to your Town Center.")
    rollover = (
        "Sends one more SP Herald to your Town Center, for example if you deleted your SP Sanctum and want to build it "
        "somewhere else."
    )
    b.tech(
        SEND,
        ("SP Cheat Panel: send another Herald", rollover),
        ICON["Send"],
        [create_unit(HERALD, SPAWNER), text(sent)],
    )
    hint = b.string(
        "MSG_OPEN",
        "SP Cheat Panel unlocked for you: your SP Herald is at your Town Center. Select it and build the SP Sanctum, "
        "then select the Sanctum to use the cheats.",
    )
    b.tech(
        OPEN,
        ("SP Cheat Panel (single player)", OPEN_ROLLOVER),
        ICON["Open"],
        [
            *(enable(unit) for unit in (HERALD, SANCTUM, AVATAR, *panel.summons.values())),
            *herald_only_builds(herald_actions),
            *avatar_heal(),
            create_unit(HERALD, SPAWNER),
            *(obtainable(tech) for tech in (*panel.cells, *panel.summons)),
            obtainable(SEND),
            text(hint),
        ],
        kind=model.OPENER,
    )
    panel.town_center = [(*TC_CELL, OPEN), (*TC_CELL, SEND)]


def define(ref: Reference) -> Panel:
    """Create every tech of the mod. The call order fixes the output order, so keep it stable."""
    panel = Panel()
    _resource_buttons(panel)
    _amount_cycle(panel)
    _gather_cycle(panel, ref.gather)
    _toggle_buttons(panel, toggles(ref.gather))
    _reveal(panel)
    _summons(panel, ref)
    _entry(panel, ref.tactics.get(TEMPLATES[HERALD], ()))
    return panel
