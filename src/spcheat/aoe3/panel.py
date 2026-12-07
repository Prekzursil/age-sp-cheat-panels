"""What the SP Cheat Panel contains: every button, its effects, its place on the Treasury or the Town Center."""

from __future__ import annotations

from dataclasses import dataclass, field

from spcheat.aoe3 import model
from spcheat.aoe3.model import ModBuilder, activate, data, hide, reshow, resource, show, spawn, text, trickle

T = "resources\\images\\icons\\techs\\"
ICON = {
    "Food": T + "infinite_food.png",
    "Wood": T + "infinite_wood.png",
    "Gold": T + "infinite_gold.png",
    "XP": T + "asians\\shrine_xp.png",
    "Trade": T + "asians\\rice_exports.png",
    "Influence": T + "africans\\infinite_influence.png",
    "All": T + "hc_coin_coffers\\hc_coin_coffers.png",
    "Amount": T + "asians\\tech_shrine_resource_upgrade.png",
    "Open": T + "hc_team_chests_of_1000_coin\\hc_team_chests_of_1000_coin.png",
    "Wagon": "resources\\art\\units\\trade\\factory_wagon_icon_64x64.png",
    "Pop": T + "imperial_immigrants\\imp_immigrants.png",
    "Fast": T + "africans\\trainspeed_africa.png",
    "God": T + "asians\\shrine_hitpoints.png",
    "Rain": T + "mexicans\\revolutions\\trickle_economics.png",
    "Gather": T + "hc_silver_smith\\hc_silver_smith.png",
    "Inf": T + "native\\environmentalism.png",
    "Age": T + "americans\\statehood.png",
    "War": T + "hc_gunpowder_infantry_damage\\hc_gunpowder_infantry_damage.png",
    "Reveal": T + "spies\\spies.png",
}
"""Only icons that a base-game tech or unit already shows: hc_wagons.png and hc_coin_trickle.png exist but render
as text placeholders in game."""

RES_LABEL = {"Food": "Food", "Wood": "Wood", "Gold": "Coin", "XP": "XP", "Trade": "Export", "Influence": "Influence"}
RESOURCES = ("Food", "Wood", "Gold", "XP", "Trade", "Influence")
RESOURCE_NOTE = {
    "XP": " XP makes Home City shipments come sooner.",
    "Trade": " Export is the resource of the Asian civilizations.",
    "Influence": " Influence is the resource of the African civilizations.",
}
AMOUNTS = (1000, 10000, 100000)
DEFAULT_AMOUNT = 10000
GATHER_STEPS = (1, 2, 5, 10)
"""Gather rate multipliers of the row 3 cycler (1 = the normal rate)."""
ROW1, ROW2, ROW3 = 2, 4, 5
"""Panel pages on the Treasury (Arsenal layout: page 2 = row 1, page 4 = row 2, page 5 = row 3)."""

WAGON, TREASURY, OVERLORD = "spcpWagon", "spcpTreasury", "spcpOverlord"
OPEN = "spcpOpen"
POP_RESTORE = "spcpPopRestore"
REVEAL = "spcpReveal"
TC_HOSTS = ("TownCenter", "IGCTownCenter", "deSPCCommandPost", "deSPCHeadquarters")

SHARED_LOS = '<effect all="true" type="SharedLOS"></effect>'
"""The base "Spies" effect: the researching player sees what every other player sees. It gives nobody else anything,
so it is the one ``all="true"`` effect the safety rules allow, and only in the Reveal button."""
AREA_HEAL = "AreaHealDoloresImproved"
"""The Padre's strongest area heal (own units only: its tactics entry has no IncludeAlly)."""


@dataclass(frozen=True)
class Toggle:
    """An ON/OFF button pair; OFF applies the exact inverse of ON."""

    key: str
    page: int
    column: int
    title: str
    what: str
    on: tuple[str, ...]
    off: tuple[str, ...]
    on_flags: tuple[str, ...] = ()
    off_flags: tuple[str, ...] = ()


@dataclass
class Panel:
    """The mod's techs plus where each one sits."""

    builder: ModBuilder
    treasury: list[tuple[int, int, str]] = field(default_factory=list)
    treasury_trains: list[tuple[int, int, str]] = field(default_factory=list)
    town_center: list[tuple[int, int, str]] = field(default_factory=list)
    unlocked_by_open: list[str] = field(default_factory=list)
    hidden: set[str] = field(default_factory=set)


def fmt(number: int) -> str:
    """1000 -> '1,000'."""
    return f"{number:,}"


ECONOMY = ("Food", "Wood", "Gold", "Trade", "Influence")
RAIN_RATE, RAIN_XP = 100, 50
"""Money Rain per second. The engine caps a trickle at the player's MaximumResourceTrickleRate (10 by default, which is
why v2's 100 and 1000 both measured about +600 per minute), so the toggle raises that cap by the same amount."""
DEFAULT_TRICKLE_CAP = 10


def _money_rain(sign: int) -> tuple[str, ...]:
    raise_cap = RAIN_RATE - DEFAULT_TRICKLE_CAP
    raise_xp_cap = RAIN_XP - DEFAULT_TRICKLE_CAP
    effects = [
        data("MaximumResourceTrickleRate", sign * raise_cap, "Absolute", "Player", extra=f' resource="{r}"')
        for r in ECONOMY
    ]
    effects.append(
        data("MaximumResourceTrickleRate", sign * raise_xp_cap, "Absolute", "Player", extra=' resource="XP"')
    )
    effects += [trickle(r, sign * RAIN_RATE) for r in ECONOMY]
    effects.append(trickle("XP", sign * RAIN_XP))
    return tuple(effects)


def _age_up(amount: float) -> tuple[str, ...]:
    """Cost and time of every age-up (AgeUpgrade techs and the Asian wonders), as base DESPCHMGenericAgeUpBoost."""
    effects = [data("ResearchPoints", amount, "Percent", "techWithFlag", "AgeUpgrade")]
    effects += [
        data("Cost", amount, "Percent", "techWithFlag", "AgeUpgrade", extra=f' resource="{r}"')
        for r in ("Food", "Wood", "Gold")
    ]
    effects += [
        data("Cost", amount, "Percent", "ProtoUnit", "AbstractWonder", extra=f' resource="{r}"')
        for r in ("Food", "Wood", "Gold")
    ]
    effects.append(data("BuildPoints", amount, "Percent", "ProtoUnit", "AbstractWonder"))
    return tuple(effects)


YIELD_LAND = (
    "Tree",
    "AbstractMine",
    "Huntable",
    "Herdable",
    "AbstractBerryBush",
    "deTorpBush2",
    "deFishingHole",
    "ypGroveBuilding",
    "ypBerryBuilding",
    "AbstractMountainMonastery",
    "deFurTrade",
)
"""Gather targets whose Yield the base game changes on LogicalTypeLandEconomy (every civilization's gatherers)."""
YIELD_SEA = ("AbstractFish", "AbstractWhale")
"""Gather targets of fishing boats (base DEHCFurTradeLakota changes AbstractFish Yield on AbstractFishingBoat)."""


def _yield(amount: float) -> tuple[str, ...]:
    """Make resources last ``amount`` times longer (BasePercent) for this player's gatherers and fishing boats."""
    land = [
        data(
            "Yield",
            amount,
            "BasePercent",
            "ProtoUnit",
            "LogicalTypeLandEconomy",
            extra=f' action="Gather" unittype="{u}"',
        )
        for u in YIELD_LAND
    ]
    sea = [
        data(
            "Yield", amount, "BasePercent", "ProtoUnit", "AbstractFishingBoat", extra=f' action="Gather" unittype="{u}"'
        )
        for u in YIELD_SEA
    ]
    return (*land, *sea)


def _war(damage: float, speed: float, los: float) -> tuple[str, ...]:
    return (
        data("Damage", damage, "BasePercent", "ProtoUnit", "Unit", extra=' allactions="1"'),
        data("Damage", damage, "BasePercent", "ProtoUnit", "Building", extra=' allactions="1"'),
        data("MaximumVelocity", speed, "BasePercent", "ProtoUnit", "Unit"),
        data("LOS", los, "Absolute", "ProtoUnit", "Unit"),
    )


def toggles() -> list[Toggle]:
    """The ON/OFF toggles of rows 2 and 3 (measured behaviour of each stat in the comments)."""
    return [
        # BasePercent 0 on PopulationCount does nothing and YPForceUnapply does not revert an Assign, so OFF
        # activates POP_RESTORE, which assigns every unit its standard cost from the game data (8 -> 0 -> 8).
        Toggle(
            "Pop",
            ROW2,
            2,
            "Free Population",
            "your units cost no population, so you can train past the population limit",
            (data("PopulationCount", 0.0, "Assign", "ProtoUnit", "Unit"),),
            (hide(POP_RESTORE), activate(POP_RESTORE)),
            ("DEAllowZeroPopCount", "DEUpdatePopulationCount"),
            ("DEUpdatePopulationCount",),
        ),
        Toggle(
            "Fast",
            ROW2,
            3,
            "Fast Mode",
            "your units train, buildings build, technologies research and shipments arrive 50 times faster",
            (
                data("TrainPoints", 0.02, "BasePercent", "ProtoUnit", "Unit"),
                data("BuildPoints", 0.02, "Percent", "ProtoUnit", "Building"),
                data("ResearchPoints", 0.02, "Percent", "techAll"),
            ),
            (
                data("TrainPoints", 1.98, "BasePercent", "ProtoUnit", "Unit"),
                data("BuildPoints", 50.0, "Percent", "ProtoUnit", "Building"),
                data("ResearchPoints", 50.0, "Percent", "techAll"),
            ),
        ),
        Toggle(
            "God",
            ROW2,
            4,
            "God Mode",
            "your units and buildings have 100 times their hitpoints",
            (
                data("Hitpoints", 100.0, "BasePercent", "ProtoUnit", "Unit"),
                data("Hitpoints", 100.0, "BasePercent", "ProtoUnit", "Building"),
            ),
            (
                data("Hitpoints", -98.0, "BasePercent", "ProtoUnit", "Unit"),
                data("Hitpoints", -98.0, "BasePercent", "ProtoUnit", "Building"),
            ),
        ),
        Toggle(
            "Rain",
            ROW2,
            5,
            "Money Rain",
            f"you receive {RAIN_RATE} Food, Wood, Coin, Export and Influence and {RAIN_XP} XP every second "
            f"(+{RAIN_RATE * 60:,} and +{RAIN_XP * 60:,} per minute)",
            _money_rain(1),
            _money_rain(-1),
        ),
        # Yield = how long a resource lasts per unit gathered (base cards HCSilversmith "Mines last longer" and
        # DEHCEnvironmentalism "Trees last significantly longer"); only this player's gatherers are changed.
        Toggle(
            "Inf",
            ROW3,
            1,
            "Endless Resources",
            "mines, trees, bushes, animals and fish last 1,000 times longer for your gatherers",
            _yield(1000.0),
            _yield(-998.0),
        ),
        Toggle(
            "Age",
            ROW3,
            2,
            "Free Age-Ups",
            "advancing to the next age (and the Asian wonders) costs 1% and takes 1% of the time",
            _age_up(0.01),
            _age_up(100.0),
        ),
        Toggle(
            "War",
            ROW3,
            3,
            "War Mode",
            "your units and buildings deal 5 times damage, units move 50% faster and see 10 further",
            _war(5.0, 1.5, 10.0),
            _war(-3.0, 0.5, -10.0),
        ),
    ]


def _resource_buttons(b: ModBuilder, panel: Panel) -> None:
    """Row 1: +resource buttons, one A/B pair per resource and amount; row 2 column 0: +every resource."""
    for col, res in enumerate(RESOURCES):
        for amt in AMOUNTS:
            a, bb = f"spcpR{res}{amt}A", f"spcpR{res}{amt}B"
            label = f"+{fmt(amt)} {RES_LABEL[res]}"
            ro = (
                f"SP Cheat Panel: adds {fmt(amt)} {RES_LABEL[res]} to your stockpile, as often as you click."
                f"{RESOURCE_NOTE.get(res, '')} The Amount button (second row) switches between 1,000, 10,000 and "
                "100,000."
            )
            b.tech(a, label, ro, ICON[res], [resource(res, amt), *reshow(bb)])
            b.tech(bb, label, ro, ICON[res], [resource(res, amt), *reshow(a)])
            panel.treasury += [(ROW1, col, a), (ROW1, col, bb)]
            if amt == DEFAULT_AMOUNT:
                panel.unlocked_by_open.append(a)
    for amt in AMOUNTS:
        a, bb = f"spcpRAll{amt}A", f"spcpRAll{amt}B"
        label = f"+{fmt(amt)} of every resource"
        ro = (
            f"SP Cheat Panel: adds {fmt(amt)} Food, Wood, Coin, XP, Export and Influence at once, as often as you "
            "click."
        )
        effects = [resource(r, amt) for r in RESOURCES]
        b.tech(a, label, ro, ICON["All"], [*effects, *reshow(bb)])
        b.tech(bb, label, ro, ICON["All"], [*effects, *reshow(a)])
        panel.treasury += [(ROW2, 0, a), (ROW2, 0, bb)]
        if amt == DEFAULT_AMOUNT:
            panel.unlocked_by_open.append(a)


def _amount_cycler(b: ModBuilder, panel: Panel) -> None:
    """Row 2, column 1: hides the current group of resource buttons and shows the next one."""

    def group(amt: int) -> list[str]:
        return [f"spcpR{r}{amt}" for r in RESOURCES] + [f"spcpRAll{amt}"]

    for i, amt in enumerate(AMOUNTS):
        nxt = AMOUNTS[(i + 1) % len(AMOUNTS)]
        me, nxt_cycler = f"spcpAmount{amt}", f"spcpAmount{nxt}"
        effects: list[str] = []
        for g in group(amt):
            effects += [hide(g + "A"), hide(g + "B")]
        effects += [show(g + "A") for g in group(nxt)]
        effects += reshow(nxt_cycler)
        effects.append(text(b.string(f"SP Cheat Panel: resource buttons now give {fmt(nxt)} per click.")))
        b.tech(
            me,
            f"Amount: {fmt(amt)} per click (click for {fmt(nxt)})",
            f"SP Cheat Panel: the resource buttons give {fmt(amt)} per click. Click to switch to {fmt(nxt)} "
            "(cycle 1,000 > 10,000 > 100,000).",
            ICON["Amount"],
            effects,
        )
        panel.treasury.append((ROW2, 1, me))
        if amt == DEFAULT_AMOUNT:
            panel.unlocked_by_open.append(me)


def _gather_cycler(b: ModBuilder, panel: Panel) -> None:
    """Row 3, column 0: gather rate x1 > x2 > x5 > x10 > x1 (GatherBonus is a Player-wide multiplier, default 1)."""
    for i, step in enumerate(GATHER_STEPS):
        nxt = GATHER_STEPS[(i + 1) % len(GATHER_STEPS)]
        me, nxt_tech = f"spcpGather{step}", f"spcpGather{nxt}"
        now = "normal" if step == 1 else f"x{step}"
        then = "normal" if nxt == 1 else f"x{nxt}"
        b.tech(
            me,
            f"Gather rate: {now} (click for {then})",
            f"SP Cheat Panel: your villagers and fishing boats gather at the {now} rate. Click to switch to {then} "
            "(cycle normal > x2 > x5 > x10).",
            ICON["Gather"],
            [
                data("GatherBonus", float(nxt), "Assign", "Player"),
                *reshow(nxt_tech),
                text(b.string(f"SP Cheat Panel: gather rate is now {then}.")),
            ],
        )
        panel.treasury.append((ROW3, 0, me))
        if step == 1:
            panel.unlocked_by_open.append(me)


def _toggle_buttons(b: ModBuilder, panel: Panel) -> None:
    for tg in toggles():
        on, off = f"spcp{tg.key}On", f"spcp{tg.key}Off"
        b.tech(
            on,
            f"{tg.title} is OFF - click to turn it ON",
            f"SP Cheat Panel: turn {tg.title} ON: {tg.what}. Click the same button again to turn it OFF.",
            ICON[tg.key],
            [*tg.on, *reshow(off), text(b.string(f"SP Cheat Panel: {tg.title} is ON."))],
            flags=(*model.QUIET, *tg.on_flags),
        )
        b.tech(
            off,
            f"{tg.title} is ON - click to turn it OFF",
            f"SP Cheat Panel: {tg.title} is ON ({tg.what}). Click to turn it OFF and restore the normal values.",
            ICON[tg.key],
            [*tg.off, *reshow(on), text(b.string(f"SP Cheat Panel: {tg.title} is OFF."))],
            flags=(*model.QUIET, *tg.off_flags),
        )
        panel.treasury += [(tg.page, tg.column, on), (tg.page, tg.column, off)]
        panel.unlocked_by_open.append(on)


def overlord_setup() -> list[str]:
    """Give the SP Overlord the Padre's area heal (own units only) and switch on its single-target heal.

    The copied action keeps the Padre's 20 HP per second; ModifyRate Absolute +80 makes it 100 (measured in game:
    BasePercent used a base of 1 on the copied action, so BasePercent 5 only gave 24).
    """
    return [
        data(
            "ProtoActionAdd",
            1.0,
            "Assign",
            "ProtoUnit",
            OVERLORD,
            extra=f' protoaction="{AREA_HEAL}" unittype="dePadre"',
        ),
        data("ActionEnable", 1.0, "Absolute", "ProtoUnit", OVERLORD, extra=f' action="{AREA_HEAL}"'),
        data("ModifyRate", 80.0, "Absolute", "ProtoUnit", OVERLORD, extra=f' action="{AREA_HEAL}"'),
        data("ActionEnable", 1.0, "Absolute", "ProtoUnit", OVERLORD, extra=' action="Heal"'),
    ]


def define(population: tuple[tuple[str, int], ...]) -> Panel:
    """Create every tech of the mod. The call order fixes the IDs, so keep it stable."""
    b = ModBuilder()
    panel = Panel(b)
    _resource_buttons(b, panel)
    _amount_cycler(b, panel)
    _toggle_buttons(b, panel)
    _gather_cycler(b, panel)

    b.tech(
        REVEAL,
        "Reveal the map and see what every other player sees",
        "SP Cheat Panel: explores the whole map and lets you see everything your enemies and allies see, for the "
        "rest of the game (like the Spies technology). Nobody else gets anything.",
        ICON["Reveal"],
        [
            data("RevealMap", 1.0, "Absolute", "Player"),
            SHARED_LOS,
            text(b.string("SP Cheat Panel: the map is revealed.")),
        ],
    )
    panel.treasury.append((ROW3, 4, REVEAL))
    panel.unlocked_by_open.append(REVEAL)
    panel.treasury_trains.append((ROW3, 5, OVERLORD))

    b.tech(
        POP_RESTORE,
        "SP Cheat Panel: standard population costs",
        "Hidden helper of the Free Population toggle: gives every unit its standard population cost back.",
        ICON["Pop"],
        [data("PopulationCount", float(p), "Assign", "ProtoUnit", n) for n, p in population],
        flags=("Shadow", "YPInfiniteTech", "DEUpdatePopulationCount"),
    )
    panel.hidden.add(POP_RESTORE)

    # Town Center entry: the opener, then a repeatable "send another wagon"
    sent = b.string("SP Cheat Panel: another SP Cheat Wagon is on its way to your Town Center.")
    for x, y in (("A", "B"), ("B", "A")):
        b.tech(
            f"spcpSendWagon{x}",
            "SP Cheat Panel: send another Cheat Wagon",
            "Sends one more SP Cheat Wagon to your Town Center, for example if you deleted the SP Cheat Treasury.",
            ICON["Wagon"],
            [spawn(WAGON), *reshow(f"spcpSendWagon{y}"), text(sent)],
        )
    hint = b.string(
        "SP Cheat Panel unlocked for you: your SP Cheat Wagon is at your Town Center. Select it and build the "
        "SP Cheat Treasury with it, then select the Treasury to use the cheats."
    )
    b.tech(
        OPEN,
        "SP Cheat Panel (single player)",
        "Single-player cheats for YOU only (computer players never get them). Click once: a free SP Cheat Wagon "
        "arrives at your Town Center. Build the SP Cheat Treasury with it and select the Treasury: +1,000 / +10,000 / "
        "+100,000 of any resource per click, Free Population, Fast Mode, God Mode, Money Rain, gather rate x2 / x5 / "
        "x10, Endless Resources, Free Age-Ups, War Mode, Reveal Map and the SP Overlord hero (each mode toggles on and "
        "off).",
        ICON["Open"],
        [
            model.enable(WAGON),
            model.enable(TREASURY),
            model.enable(OVERLORD),
            *overlord_setup(),
            spawn(WAGON),
            *(show(t) for t in panel.unlocked_by_open),
            show("spcpSendWagonA"),
            text(hint),
        ],
        status="OBTAINABLE",
        flags=("DoNotQueue", "DENoTextMessageIfFree"),
    )
    # Column 1 lands in the first tech row; column 99 sorts last, so it is the first thing to overflow on a crowded
    # Town Center, never a base-game button.
    panel.town_center = [(1, 1, OPEN), (1, 99, "spcpSendWagonA"), (1, 99, "spcpSendWagonB")]
    return panel
