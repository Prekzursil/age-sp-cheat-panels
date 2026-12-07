"""Game reference data for the AoE3 DE generator.

The generator needs a few things from the game's own data: the units it clones, which Town Center-like hosts exist,
and every unit's standard population cost. They come from a ``DebugOutputGameData`` dump of the game (see
docs/aoe3de-engine-notes.md) and are stored in ``data/aoe3de/reference.xml``, so the mod can be rebuilt and checked
without the game.
"""

from __future__ import annotations

import copy
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

MOD_PREFIX = "spcp"
TEMPLATE_UNITS = ("ypArsenalWagon", "ypArsenalAsian", "deSPCGreatBank", "Explorer", "dePadre")
"""Units the generator clones or borrows from: the wagon, the Treasury (Arsenal), the Great Bank's model, the SP
Overlord (Explorer) and the Padre, whose area-heal action the Overlord copies at run time."""
HOST_CANDIDATES = ("TownCenter", "IGCTownCenter", "deSPCCommandPost", "deSPCHeadquarters")
ROOT_TAG = "aoe3de-reference"


class ReferenceDataError(ValueError):
    """The game data dump or the reference file lacks something the generator needs."""


@dataclass(frozen=True)
class Reference:
    """What the generator uses from the game data."""

    game_build: str
    templates: dict[str, ET.Element]
    hosts: tuple[str, ...]
    population: tuple[tuple[str, int], ...]


def base_units(proto_root: ET.Element) -> dict[str, ET.Element]:
    """Every unit of a protoy.xml root except this mod's own (so a dump taken with the mod enabled works too)."""
    units: dict[str, ET.Element] = {}
    for unit in proto_root:
        name = unit.get("name", "")
        if unit.tag.lower() == "unit" and name and not name.startswith(MOD_PREFIX):
            units[name] = unit
    return units


def standard_population(units: dict[str, ET.Element]) -> list[tuple[str, int]]:
    """(name, population cost) of every proto of type Unit that has a non-zero cost, sorted by name.

    Only about a quarter of the protos carry a ``populationcount`` field; the others (wagons, heroes, livestock)
    cost nothing, and Free Population OFF must leave them at nothing.
    """
    result: list[tuple[str, int]] = []
    for name, unit in units.items():
        raw = (unit.findtext("populationcount") or "").strip()
        if raw in ("", "0") or not any(t.text == "Unit" for t in unit.findall("unittype")):
            continue
        result.append((name, int(float(raw))))
    return sorted(result)


def extract(proto_path: Path, game_build: str) -> ET.Element:
    """Build the reference element from a protoy.xml dump (UTF-8, or the raw UTF-16 file the game writes)."""
    units = base_units(ET.parse(proto_path).getroot())
    missing = [name for name in TEMPLATE_UNITS if name not in units]
    if missing:
        msg = f"{proto_path} lacks the template units {missing}"
        raise ReferenceDataError(msg)
    root = ET.Element(ROOT_TAG, {"game-build": game_build})
    templates = ET.SubElement(root, "templates")
    for name in TEMPLATE_UNITS:
        templates.append(copy.deepcopy(units[name]))
    hosts = ET.SubElement(root, "hosts")
    for name in HOST_CANDIDATES:
        if name in units:
            ET.SubElement(hosts, "host").text = name
    population = ET.SubElement(root, "population")
    for name, count in standard_population(units):
        ET.SubElement(population, "unit", {"name": name, "count": str(count)})
    return root


def write(root: ET.Element, path: Path) -> None:
    """Write the reference element as indented UTF-8 XML."""
    ET.indent(root, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    body = ET.tostring(root, encoding="unicode", short_empty_elements=True)
    path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + body + "\n", encoding="utf-8", newline="\n")


def load(path: Path) -> Reference:
    """Read a reference file written by :func:`write`."""
    root = ET.parse(path).getroot()
    if root.tag != ROOT_TAG:
        msg = f"{path} is not an {ROOT_TAG} file (root <{root.tag}>)"
        raise ReferenceDataError(msg)
    templates = {u.get("name", ""): u for u in root.iterfind("templates/unit")}
    missing = [name for name in TEMPLATE_UNITS if name not in templates]
    if missing:
        msg = f"{path} lacks the template units {missing}"
        raise ReferenceDataError(msg)
    hosts = tuple((h.text or "").strip() for h in root.iterfind("hosts/host"))
    population = tuple((u.get("name", ""), int(u.get("count", "0"))) for u in root.iterfind("population/unit"))
    return Reference(root.get("game-build", ""), templates, hosts, population)
