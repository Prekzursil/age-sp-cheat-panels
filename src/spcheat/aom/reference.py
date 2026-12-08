"""Game reference data for the AoM Retold generator.

The generator needs a few facts from the game's own data (build 100.19.18883, the game's Data.bar decoded to XML): the
units it clones, the cells of the Town Center grids that neither the base units nor any base tech fills, the playable
Titans, the culture and icon of each unit the Avatar summons, the gather targets the base ``StoryModeGeneral`` tech
boosts, the population the boosted buildings give, the action the Avatar's area heal copies, the actions of the
Herald's tactics file, and the base names and icon paths the mod uses. ``extract`` reads them from ``proto.xml``,
``techtree.xml``, the other ``*.techtree`` files and the ``tactics`` folder and fails if any is missing; ``write``
stores them in ``data/aomr/reference.xml``, so the mod can be rebuilt and checked without the game.
"""

from __future__ import annotations

import copy
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import TYPE_CHECKING

from spcheat.aom.model import PREFIX

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

ROOT_TAG = "aomr-reference"
GRID_ROWS, GRID_COLUMNS = 4, 6
"""A command grid has rows 0-3 and columns 0-5 (gx:183-190); row/column 255 keeps an entry off the grid (base
VillagerGreek walls, proto.xml:1655)."""
TECHTREES = "*.techtree"
"""The gameplay folder's further tech files; base ``aotg_techtree.techtree`` (Arena of the Gods) has a blessing that
adds a button to every Town Center (``AOTGGaiaUnique``, line 5633)."""
STORY_MODE = "StoryModeGeneral"
GATHERERS = "EconomicUpgraded"
"""StoryModeGeneral (techtree.xml:719) boosts the Gather work rate of EconomicUpgraded, which every villager has."""
TITAN_TYPE = "AbstractTitan"
KINDS = ("proto", "unittype", "techflag", "techtype", "unitflag", "icon")
"""The kinds of base names the reference proves to exist."""


class ReferenceDataError(ValueError):
    """The game data or the reference file lacks something the generator needs."""


@dataclass(frozen=True)
class Wanted:
    """What to take from the game data: templates, hosts, base names, population buildings and copied actions."""

    templates: tuple[str, ...]
    hosts: tuple[str, ...]
    names: dict[str, tuple[str, ...]]
    popcap: tuple[str, ...]
    actions: tuple[tuple[str, str], ...]
    tactics: tuple[str, ...] = ()
    """Units whose tactics file's action names the reference keeps."""
    summons: tuple[str, ...] = ()
    """Base units the Avatar summons besides the Titans; the reference keeps their culture and icon too."""


@dataclass(frozen=True)
class Summon:
    """A base unit the Avatar summons: its culture (empty when it has none) and its icon."""

    culture: str
    icon: str


@dataclass(frozen=True)
class Action:
    """A protoaction of a base unit, as its tactics file defines it."""

    unit: str
    name: str
    kind: str
    modify: str
    include_ally: bool


@dataclass(frozen=True)
class Reference:
    """What the generator uses from the game data."""

    game_build: str
    templates: dict[str, ET.Element]
    hosts: dict[str, frozenset[tuple[int, int]]]
    titans: tuple[str, ...]
    summons: dict[str, Summon]
    """Culture and icon of every unit the Avatar summons: the Titans, then ``Wanted.summons``."""
    gather: tuple[str, ...]
    popcap: dict[str, float]
    actions: dict[tuple[str, str], Action]
    tactics: dict[str, tuple[str, ...]]
    """The names of the actions a unit's tactics file defines, by unit."""
    names: dict[str, frozenset[str]]

    def known(self, kind: str, name: str) -> bool:
        """True when the base data has ``name`` of ``kind`` (one of :data:`KINDS`)."""
        return name in self.names.get(kind, frozenset())


def _missing(what: str, names: Iterable[str]) -> None:
    missing = sorted(names)
    if missing:
        msg = f"the game data lacks {what} {missing}"
        raise ReferenceDataError(msg)


def base_records(root: ET.Element, tag: str) -> dict[str, ET.Element]:
    """Every ``tag`` child of ``root`` by name, except this mod's own (so merged data works too)."""
    records: dict[str, ET.Element] = {}
    for record in root:
        name = record.get("name", "")
        if record.tag == tag and name and not name.startswith(PREFIX):
            records[name] = record
    return records


def used_cells(unit: ET.Element) -> set[tuple[int, int]]:
    """Grid cells the unit's own train, tech and command entries occupy."""
    cells: set[tuple[int, int]] = set()
    for entry in unit:
        row, column = entry.get("row"), entry.get("column")
        if entry.tag in ("train", "tech", "command") and row is not None and column is not None:
            cells.add((int(row), int(column)))
    return cells


def _command_cell(effect: ET.Element, names: set[str]) -> tuple[int, int] | None:
    """The cell a CommandAdd effect fills on a protounit called, or typed, one of ``names``."""
    target = effect.find("target")
    if effect.get("subtype") != "CommandAdd" or target is None or target.get("type") != "ProtoUnit":
        return None
    row, column = effect.get("row"), effect.get("column")
    if (target.text or "").strip() not in names or row is None or column is None:
        return None
    return int(row), int(column)


def added_cells(unit: ET.Element, effects: Iterable[ET.Element]) -> set[tuple[int, int]]:
    """Grid cells that tech effects fill on the unit during a game (CommandAdd on its name or one of its unit types)."""
    names = {unit.get("name", ""), *(t.text or "" for t in unit.findall("unittype"))}
    return {cell for effect in effects if (cell := _command_cell(effect, names)) is not None}


def free_cells(unit: ET.Element, effects: Iterable[ET.Element] = ()) -> list[tuple[int, int]]:
    """Grid cells neither the unit's own entries nor the CommandAdd ``effects`` occupy, row by row."""
    used = used_cells(unit) | added_cells(unit, effects)
    return [(r, c) for r in range(GRID_ROWS) for c in range(GRID_COLUMNS) if (r, c) not in used]


def titans(units: dict[str, ET.Element]) -> list[str]:
    """The playable Titans: AbstractTitan protos of a culture (gates, previews and campaign Titans have none)."""
    return [
        name
        for name, unit in units.items()
        if unit.findtext("culture") and any(t.text == TITAN_TYPE for t in unit.findall("unittype"))
    ]


def gather_targets(techs: dict[str, ET.Element]) -> list[str]:
    """The unit types whose Gather work rate StoryModeGeneral raises for every villager, in its order."""
    tech = techs.get(STORY_MODE)
    if tech is None:
        msg = f"the game data lacks the tech {STORY_MODE}"
        raise ReferenceDataError(msg)
    targets: list[str] = []
    for effect in tech.iter("effect"):
        unittype = effect.get("unittype", "")
        if (
            effect.get("subtype") == "WorkRate"
            and effect.get("action") == "Gather"
            and effect.findtext("target") == GATHERERS
            and unittype not in targets
        ):
            targets.append(unittype)
    if not targets:
        msg = f"{STORY_MODE} has no Gather work rate effects"
        raise ReferenceDataError(msg)
    return targets


def base_names(units: dict[str, ET.Element], techs: dict[str, ET.Element]) -> dict[str, set[str]]:
    """Every name of each kind in :data:`KINDS` that the base data uses."""

    def texts(records: dict[str, ET.Element], tag: str) -> Iterator[str]:
        return (child.text or "" for record in records.values() for child in record.findall(tag))

    return {
        "proto": set(units),
        "unittype": set(texts(units, "unittype")),
        "techflag": set(texts(techs, "flag")),
        "techtype": set(texts(techs, "techtype")),
        "unitflag": set(texts(units, "flag")),
        "icon": set(texts(units, "icon")) | set(texts(techs, "icon")),
    }


def tactics_actions(unit: ET.Element, tactics_dir: Path) -> list[ET.Element]:
    """The ``<action>`` definitions of the unit's tactics file (the ``<tactic>`` lists only name them)."""
    tactics = unit.findtext("tactics")
    path = tactics_dir / (tactics or "")
    if not tactics or not path.is_file():
        msg = f"{unit.get('name')}: tactics file {path} not found"
        raise ReferenceDataError(msg)
    return ET.parse(path).getroot().findall("action")


def tactics_action(unit: ET.Element, action: str, tactics_dir: Path) -> ET.Element:
    """The ``<action>`` called ``action`` in the unit's tactics file."""
    for candidate in tactics_actions(unit, tactics_dir):
        if candidate.findtext("name") == action:
            return candidate
    msg = f"{unit.get('name')}: {unit.findtext('tactics')} has no action {action}"
    raise ReferenceDataError(msg)


def _add_templates(root: ET.Element, units: dict[str, ET.Element], names: tuple[str, ...]) -> None:
    _missing("the template units", (n for n in names if n not in units))
    templates = ET.SubElement(root, "templates")
    for name in names:
        templates.append(copy.deepcopy(units[name]))


def _add_hosts(
    root: ET.Element, units: dict[str, ET.Element], names: tuple[str, ...], effects: list[ET.Element]
) -> None:
    _missing("the host units", (n for n in names if n not in units))
    hosts = ET.SubElement(root, "hosts")
    for name in names:
        free = " ".join(f"{r},{c}" for r, c in free_cells(units[name], effects))
        ET.SubElement(hosts, "host", {"name": name, "free": free})


def _add_list(root: ET.Element, tag: str, item: str, values: Iterable[str]) -> None:
    section = ET.SubElement(root, tag)
    for value in values:
        ET.SubElement(section, item).text = value


def _add_summons(root: ET.Element, units: dict[str, ET.Element], names: tuple[str, ...]) -> list[str]:
    """Store the culture and icon of each summoned unit; return the icons (base icons by construction)."""
    _missing("the summoned units", (n for n in names if n not in units))
    _missing("an icon for the summoned units", (n for n in names if not units[n].findtext("icon")))
    section = ET.SubElement(root, "summons")
    icons: list[str] = []
    for name in names:
        unit = units[name]
        icon = unit.findtext("icon") or ""
        ET.SubElement(section, "unit", {"name": name, "culture": unit.findtext("culture") or "", "icon": icon})
        icons.append(icon)
    return icons


def _popcap(units: dict[str, ET.Element], name: str) -> str:
    unit = units.get(name)
    return "" if unit is None else unit.findtext("populationcapaddition") or ""


def _add_popcap(root: ET.Element, units: dict[str, ET.Element], names: tuple[str, ...]) -> None:
    _missing("population buildings", (n for n in names if not _popcap(units, n)))
    section = ET.SubElement(root, "popcap")
    for name in names:
        ET.SubElement(section, "unit", {"name": name, "value": f"{float(_popcap(units, name)):g}"})


def _add_actions(
    root: ET.Element, units: dict[str, ET.Element], actions: tuple[tuple[str, str], ...], tactics_dir: Path
) -> None:
    _missing("the action source units", (u for u, _ in actions if u not in units))
    section = ET.SubElement(root, "actions")
    for unit, name in actions:
        action = tactics_action(units[unit], name, tactics_dir)
        attrs = {
            "unit": unit,
            "name": name,
            "type": action.findtext("type") or "",
            "modifytype": action.findtext("modifytype") or "",
            "includeally": "true" if (action.findtext("includeally") or "").strip() == "1" else "false",
        }
        ET.SubElement(section, "action", attrs)


def _add_tactics(root: ET.Element, units: dict[str, ET.Element], names: tuple[str, ...], tactics_dir: Path) -> None:
    _missing("the tactics units", (n for n in names if n not in units))
    section = ET.SubElement(root, "tactics")
    for name in names:
        actions = " ".join(filter(None, (a.findtext("name") for a in tactics_actions(units[name], tactics_dir))))
        ET.SubElement(section, "unit", {"name": name, "actions": actions})


def _add_names(root: ET.Element, base: dict[str, set[str]], wanted: dict[str, tuple[str, ...]]) -> None:
    section = ET.SubElement(root, "names")
    for kind in KINDS:
        names = wanted.get(kind, ())
        _missing(f"the {kind} names", (n for n in names if n not in base[kind]))
        for name in names:
            ET.SubElement(section, "name", {"kind": kind}).text = name


def extract(data_dir: Path, game_build: str, wanted: Wanted) -> ET.Element:
    """Build the reference element from the decoded base data in ``data_dir``.

    ``data_dir`` is the game's ``gameplay`` data folder decoded to XML: ``proto.xml``, ``techtree.xml``, the other
    ``*.techtree`` files and the ``tactics`` folder.
    """
    units = base_records(ET.parse(data_dir / "proto.xml").getroot(), "unit")
    trees = [ET.parse(path).getroot() for path in (data_dir / "techtree.xml", *sorted(data_dir.glob(TECHTREES)))]
    techs = base_records(trees[0], "tech")
    effects = [
        effect for tree in trees for tech in base_records(tree, "tech").values() for effect in tech.iter("effect")
    ]
    root = ET.Element(ROOT_TAG, {"game-build": game_build})
    _add_templates(root, units, wanted.templates)
    _add_hosts(root, units, wanted.hosts, effects)
    found = titans(units)
    _missing("playable Titans", [] if found else ["AbstractTitan with a culture"])
    _add_list(root, "titans", "titan", found)
    icons = _add_summons(root, units, (*found, *wanted.summons))
    _add_list(root, "gather", "target", gather_targets(techs))
    _add_popcap(root, units, wanted.popcap)
    _add_actions(root, units, wanted.actions, data_dir / "tactics")
    _add_tactics(root, units, wanted.tactics, data_dir / "tactics")
    names = {**wanted.names, "icon": tuple(dict.fromkeys((*wanted.names.get("icon", ()), *icons)))}
    _add_names(root, base_names(units, techs), names)
    return root


def write(root: ET.Element, path: Path) -> None:
    """Write the reference element as indented UTF-8 XML with LF line ends."""
    ET.indent(root, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    body = ET.tostring(root, encoding="unicode", short_empty_elements=True)
    path.write_bytes(('<?xml version="1.0" encoding="utf-8"?>\n' + body + "\n").encode())


def _cells(free: str) -> frozenset[tuple[int, int]]:
    pairs = (cell.split(",") for cell in free.split())
    return frozenset((int(r), int(c)) for r, c in pairs)


def _action(element: ET.Element) -> Action:
    return Action(
        unit=element.get("unit", ""),
        name=element.get("name", ""),
        kind=element.get("type", ""),
        modify=element.get("modifytype", ""),
        include_ally=element.get("includeally") == "true",
    )


def load(path: Path) -> Reference:
    """Read a reference file written by :func:`write`."""
    root = ET.parse(path).getroot()
    if root.tag != ROOT_TAG:
        msg = f"{path} is not an {ROOT_TAG} file (root <{root.tag}>)"
        raise ReferenceDataError(msg)
    names: dict[str, set[str]] = {kind: set() for kind in KINDS}
    for name in root.iterfind("names/name"):
        names.setdefault(name.get("kind", ""), set()).add(name.text or "")
    actions = [_action(a) for a in root.iterfind("actions/action")]
    return Reference(
        game_build=root.get("game-build", ""),
        templates={u.get("name", ""): u for u in root.iterfind("templates/unit")},
        hosts={h.get("name", ""): _cells(h.get("free", "")) for h in root.iterfind("hosts/host")},
        titans=tuple(t.text or "" for t in root.iterfind("titans/titan")),
        summons={
            u.get("name", ""): Summon(u.get("culture", ""), u.get("icon", "")) for u in root.iterfind("summons/unit")
        },
        gather=tuple(t.text or "" for t in root.iterfind("gather/target")),
        popcap={u.get("name", ""): float(u.get("value", "0")) for u in root.iterfind("popcap/unit")},
        actions={(a.unit, a.name): a for a in actions},
        tactics={u.get("name", ""): tuple(u.get("actions", "").split()) for u in root.iterfind("tactics/unit")},
        names={kind: frozenset(values) for kind, values in names.items()},
    )
