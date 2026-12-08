"""Techs, effects and strings of the AoM Retold mod, as plain data the build step turns into XML.

Engine rules these helpers rely on (official data guide, cited as gx:N = line N of its text export, and the base data
of build 100.19.18883; see docs/aomr-engine-notes.md):

* tech status and Data effects are per player: they change only the researching player's techs and protounits
  ("Grants the current player ...", gx:1686), unless a tech is a ``TeamTech`` (gx:1603) or an effect says
  ``all="true"``;
* ``InfiniteTech`` (gx:1608) keeps a researched button clickable (the Serpens66 toggle pattern);
* ``CommandAdd`` / ``CommandRemove`` with ``tech=`` put a button into, or take it out of, one protounit's command grid
  for this player only (gx:1953-1960);
* string IDs are symbolic (``STR_...``), there is no numeric range to reserve.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

PREFIX = "SPCP"
"""Every new unit and tech of the mod starts with it; no base unit or tech does (0 of 1,759 units and 896 techs)."""
STRING_PREFIX = "STR_SPCP_"
RESEARCH_POINTS = 0.1
"""Research points 0 make the engine research an obtainable tech by itself (gx:1628), so every tech takes 0.1 s, the
value Serpens66's tested cheat buttons use."""
PATTERN = (
    '<pattern type="Leaving" speed="0.00" radius="0.00" quantity="1.00" minradius="0.00">'
    '<offset x="-5.00" y="0.00" z="0.00" /></pattern>'
)
"""The CreateUnit spawn pattern of the data guide's example (gx:1739) and base ThorDwarfSpawn."""
UNSAFE_TEXT = re.compile(r'["\\\r\n]')
"""stringmods.txt quotes every string and escapes with a backslash; the mod's texts need neither."""
_WORD = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[A-Za-z])(?=\d)")

Attrs = tuple[tuple[str, str], ...]


class BuildError(ValueError):
    """The mod definition breaks one of the safety or layout rules."""


@dataclass(frozen=True)
class Kind:
    """How a tech starts (its status) and the flags it carries."""

    status: str
    flags: tuple[str, ...]


BUTTON = Kind("UNOBTAINABLE", ("InfiniteTech", "NeverAutoResearch", "DoNotQueue", "NoTextMessage"))
"""Every repeatable button: clickable again (gx:1608), never auto-researched (gx:1628), never queued (gx:1607), no
"researched" notification while TextOutput still shows (gx:1611)."""
ONCE = Kind("UNOBTAINABLE", BUTTON.flags[1:])
"""A one-click tech (Reveal Map): the same flags without InfiniteTech."""
OPENER = Kind("OBTAINABLE", ONCE.flags)
"""The opener: the only tech that starts obtainable, for every player."""


def num(value: float) -> str:
    """Effect amounts as the base data writes them (``1.50``)."""
    return f"{value:.2f}"


@dataclass(frozen=True)
class Target:
    """The ``<target>`` of a Data effect: a protounit or unit type, the player, or a set of techs."""

    kind: str
    name: str = ""
    attrs: Attrs = ()

    def xml(self) -> str:
        """The element, written like the base data (an empty target closes itself)."""
        extra = "".join(f' {key}="{value}"' for key, value in self.attrs)
        if self.name:
            return f'<target type="{self.kind}"{extra}>{self.name}</target>'
        return f'<target type="{self.kind}"{extra} />'


@dataclass(frozen=True)
class Effect:
    """One ``<effect>``: its type, attributes in output order, and text, target or spawn pattern."""

    kind: str
    attrs: Attrs = ()
    text: str = ""
    target: Target | None = None
    body: str = ""

    def get(self, key: str) -> str | None:
        """The value of attribute ``key``, if the effect has it."""
        return dict(self.attrs).get(key)

    @property
    def subtype(self) -> str:
        """The Data subtype (empty for other effect types)."""
        return self.get("subtype") or ""

    @property
    def amount(self) -> float:
        """The Data amount (0 when the effect has none)."""
        return float(self.get("amount") or 0)

    def xml(self) -> str:
        """The element on one line."""
        attrs = "".join(f' {key}="{value}"' for key, value in self.attrs)
        inner = self.text or (self.target.xml() if self.target else "") or self.body
        if inner:
            return f'<effect type="{self.kind}"{attrs}>{inner}</effect>'
        return f'<effect type="{self.kind}"{attrs} />'


def player() -> Target:
    """The researching player."""
    return Target("Player")


def proto(name: str) -> Target:
    """Every protounit of this player that is, or has the unit type, ``name``."""
    return Target("ProtoUnit", name)


def tech_all() -> Target:
    """Every tech except age-ups, hero promotions and researchable commands (base DeathMatchGeneral, gx:1758-1759)."""
    return Target("techAll", attrs=(("ignoreageups", ""), ("excludetypes", "HeroPromotion|ResearchableCommand")))


def with_flag(flag: str) -> Target:
    """Every tech that carries ``flag`` (base DeathMatchGeneral uses ``AgeUpgrade``)."""
    return Target("techWithFlag", flag)


def data(subtype: str, amount: float, relativity: str, target: Target, **extra: str) -> Effect:
    """A Data effect: ``type, amount, subtype, extra..., relativity`` like the base techs."""
    attrs: Attrs = (("amount", num(amount)), ("subtype", subtype), *extra.items(), ("relativity", relativity))
    return Effect("Data", attrs, target=target)


def resource(res: str, amount: float) -> Effect:
    """Add ``amount`` of ``res`` to the stockpile (base Tlaloques, gx:1776)."""
    return data("Resource", amount, "Absolute", player(), resource=res)


def trickle(res: str, amount: float) -> Effect:
    """Change the per-second trickle of ``res`` (base VaultsOfErebus, gx:1797)."""
    return data("ResourceTrickleRate", amount, "Absolute", player(), resource=res)


def trickle_cap(res: str, amount: float) -> Effect:
    """Change the most a trickle of ``res`` gives per second (gx:1799: Absolute and Assign only)."""
    return data("MaximumResourceTrickleRate", amount, "Absolute", player(), resource=res)


def enable(unit: str) -> Effect:
    """Make a protounit trainable or buildable for this player (base ClassicalAgeGreek)."""
    return data("Enable", 1.0, "Absolute", proto(unit))


def create_unit(unit: str, generator: str) -> Effect:
    """Create one ``unit`` at the player's first ``generator`` (base PharaohFirstSpawn, gx:1739)."""
    return Effect("CreateUnit", (("unit", unit), ("generator", generator)), body=PATTERN)


def text(string_id: str) -> Effect:
    """A notification shown only to the researching player (gx:1675)."""
    return Effect("TextOutput", text=string_id)


def obtainable(tech: str) -> Effect:
    """Make a tech clickable for this player (gx:1678)."""
    return Effect("TechStatus", (("status", "obtainable"),), text=tech)


def command_add(tech: str, row: int, column: int, host: str) -> Effect:
    """Put ``tech`` into cell (row, column) of this player's ``host`` grid (Serpens66 pattern, gx:1953)."""
    attrs: Attrs = (
        ("amount", num(1.0)),
        ("subtype", "CommandAdd"),
        ("tech", tech),
        ("row", str(row)),
        ("column", str(column)),
        ("relativity", "Assign"),
    )
    return Effect("Data", attrs, target=proto(host))


def command_remove(tech: str, host: str) -> Effect:
    """Take ``tech`` off this player's ``host`` grid (gx:1958)."""
    attrs: Attrs = (("amount", num(1.0)), ("subtype", "CommandRemove"), ("tech", tech), ("relativity", "Assign"))
    return Effect("Data", attrs, target=proto(host))


def shared_los_all() -> Effect:
    """The researching player sees what every other player sees (base Omniscience, gx:1686)."""
    return Effect("SharedLOS", (("all", "true"),))


def string_stem(name: str) -> str:
    """``SPCPAddFood10000`` -> ``ADD_FOOD_10000`` (the part of its string IDs after ``STR_SPCP_``)."""
    return _WORD.sub("_", name.removeprefix(PREFIX)).upper()


@dataclass
class Tech:
    """One technology of the mod."""

    name: str
    label_id: str
    rollover_id: str
    icon: str
    effects: list[Effect]
    status: str = BUTTON.status
    flags: tuple[str, ...] = BUTTON.flags
    research_points: float = RESEARCH_POINTS


@dataclass
class ModBuilder:
    """Collects techs and strings and refuses duplicates."""

    techs: dict[str, Tech] = field(default_factory=dict)
    strings: dict[str, str] = field(default_factory=dict)

    def string(self, key: str, value: str) -> str:
        """Register a text as ``STR_SPCP_<key>`` and return that ID."""
        string_id = STRING_PREFIX + key
        if string_id in self.strings:
            msg = f"duplicate string {string_id}"
            raise BuildError(msg)
        if UNSAFE_TEXT.search(value):
            msg = f"{string_id}: quotes, backslashes and line breaks do not fit stringmods.txt"
            raise BuildError(msg)
        self.strings[string_id] = value
        return string_id

    def tech(
        self, name: str, text: tuple[str, str], icon: str, effects: Iterable[Effect], *, kind: Kind = BUTTON
    ) -> Tech:
        """Register a tech; its label and rollover ``text`` become ``STR_SPCP_<stem>_NAME`` and ``..._LR``."""
        if name in self.techs:
            msg = f"duplicate tech {name}"
            raise BuildError(msg)
        stem = string_stem(name)
        label, rollover = text
        tech = Tech(
            name=name,
            label_id=self.string(stem + "_NAME", label),
            rollover_id=self.string(stem + "_LR", rollover),
            icon=icon,
            effects=list(effects),
            status=kind.status,
            flags=kind.flags,
        )
        self.techs[name] = tech
        return tech
