"""Techs, effects and strings of the AoE3 DE mod, as plain data the build step turns into XML.

Engine rules these helpers rely on (measured in game on build 100.19.18806, see docs/engine-notes.md):

* tech status is per player; ``TechStatus`` effects only change the researching player's techs;
* a researched tech becomes clickable again only if it has the ``YPInfiniteTech`` flag and is first set unobtainable
  with ``deactivate="true"`` (which does NOT revert its effects), hence the A/B pairs and ON/OFF pairs;
* ``TextOutput`` is shown only to the researching player.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

QUIET = ("YPInfiniteTech", "DoNotQueue", "DENoTextMessageIfFree")
"""Flags of every panel button: repeatable, never queued, no "researched for free" chat line."""

DEFAULT_RESEARCH_POINTS = "0.5000"
"""Research time 0 makes the engine research an obtainable tech by itself at game start, so never use 0."""


def data(  # noqa: PLR0913 - mirrors the attributes of an <effect>
    subtype: str, amount: float, relativity: str, target_type: str, target: str = "", *, extra: str = ""
) -> str:
    """A ``Data`` effect (most stat changes)."""
    return (
        f'<effect type="Data" amount="{amount:.2f}" subtype="{subtype}"{extra} relativity="{relativity}">'
        f'<target type="{target_type}">{target}</target></effect>'
    )


def resource(res: str, amount: float) -> str:
    """Add ``amount`` of ``res`` to the stockpile."""
    return data("Resource", amount, "Absolute", "Player", extra=f' resource="{res}"')


def trickle(res: str, amount: float) -> str:
    """Change the per-second trickle of ``res`` (the engine caps the total near 10 per second)."""
    return data("ResourceTrickleRate", amount, "Absolute", "Player", extra=f' resource="{res}"')


def enable(proto: str) -> str:
    """Make a unit trainable/buildable for this player."""
    return data("Enable", 1.0, "Absolute", "ProtoUnit", proto)


def spawn(proto: str, count: int = 1) -> str:
    """Deliver ``count`` units at the player's Town Center (like a Home City shipment)."""
    return data("FreeHomeCityUnit", count, "Absolute", "Player", extra=f' unittype="{proto}"')


def text(string_id: int) -> str:
    """A notification shown only to the player who researched the tech."""
    return f'<effect type="TextOutput">{string_id}</effect>'


def show(tech_name: str) -> str:
    """Make a tech clickable for this player."""
    return f'<effect type="TechStatus" status="obtainable">{tech_name}</effect>'


def hide(tech_name: str) -> str:
    """Make a tech unclickable; ``deactivate`` lets a researched YPInfiniteTech come back later."""
    return f'<effect type="TechStatus" status="unobtainable" deactivate="true">{tech_name}</effect>'


def activate(tech_name: str) -> str:
    """Apply a hidden tech's effects now (how civilization start techs and vanilla cards apply hidden techs)."""
    return f'<effect type="TechStatus" status="active">{tech_name}</effect>'


def reshow(tech_name: str) -> list[str]:
    """Hide then show again: the way an already researched repeatable tech becomes clickable once more."""
    return [hide(tech_name), show(tech_name)]


@dataclass
class Tech:
    """One technology of the mod."""

    name: str
    dbid: int
    display_name_id: int
    rollover_id: int
    icon: str
    effects: list[str]
    status: str = "UNOBTAINABLE"
    flags: tuple[str, ...] = QUIET
    research_points: str = DEFAULT_RESEARCH_POINTS


class BuildError(ValueError):
    """The mod definition breaks one of the safety or layout rules."""


@dataclass
class ModBuilder:
    """Collects techs and strings; hands out database and string IDs from the mod's private ranges."""

    dbid_range: range = range(96001, 97000)
    string_range: range = range(982001, 983000)
    techs: dict[str, Tech] = field(default_factory=dict)
    strings: dict[int, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Start the ID iterators."""
        self._dbids = iter(self.dbid_range)
        self._string_ids = iter(self.string_range)

    def string(self, value: str) -> int:
        """Register a text and return its string ID."""
        string_id = next(self._string_ids, None)
        if string_id is None:
            msg = f"string ID range {self.string_range} exhausted"
            raise BuildError(msg)
        self.strings[string_id] = value
        return string_id

    def tech(  # noqa: PLR0913 - mirrors the fields of a <tech> element
        self,
        name: str,
        label: str,
        rollover: str,
        icon: str,
        effects: Iterable[str],
        *,
        status: str = "UNOBTAINABLE",
        flags: tuple[str, ...] = QUIET,
        research_points: str = DEFAULT_RESEARCH_POINTS,
    ) -> Tech:
        """Register a tech; its label and rollover become strings."""
        if name in self.techs:
            msg = f"duplicate tech {name}"
            raise BuildError(msg)
        effect_list = list(effects)
        dbid = next(self._dbids, None)
        if dbid is None:
            msg = f"dbid range {self.dbid_range} exhausted"
            raise BuildError(msg)
        tech = Tech(
            name=name,
            dbid=dbid,
            display_name_id=self.string(label),
            rollover_id=self.string(rollover),
            icon=icon,
            effects=effect_list,
            status=status,
            flags=flags,
            research_points=research_points,
        )
        self.techs[name] = tech
        return tech
