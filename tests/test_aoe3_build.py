from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET
from typing import TYPE_CHECKING

import pytest

from spcheat.aoe3 import build, model, panel
from tests.helpers import AOE3_MOD

if TYPE_CHECKING:
    from pathlib import Path

    from spcheat.aoe3.reference import Reference

DATA_FILES = ("Data/techtreemods.xml", "Data/protomods.xml", "Data/strings/English/stringmods.xml")


@pytest.fixture
def built(aoe3_ref: Reference, tmp_path: Path) -> Path:
    build.build(aoe3_ref, tmp_path)
    return tmp_path


def test_build_writes_well_formed_data_files(built: Path) -> None:
    for name in DATA_FILES:
        ET.parse(built / name)  # raises on malformed XML
        assert b"\r\n" not in (built / name).read_bytes()


@pytest.mark.parametrize("name", DATA_FILES)
def test_committed_mod_is_up_to_date(built: Path, name: str) -> None:
    """The committed mod folder must be exactly what the generator writes (python -m spcheat aoe3 build)."""
    assert (AOE3_MOD / name).read_bytes() == (built / name).read_bytes()


def test_build_result_summarises(aoe3_ref: Reference, tmp_path: Path) -> None:
    result = build.build(aoe3_ref, tmp_path)
    techs = ET.parse(tmp_path / "Data/techtreemods.xml").getroot()
    assert result.techs == len(techs)
    assert result.hosts == aoe3_ref.hosts
    assert result.unlocked_by_open > 0


def test_every_tech_is_safe_for_the_ai(built: Path) -> None:
    techs = ET.parse(built / "Data/techtreemods.xml").getroot()
    obtainable = [t.get("name") for t in techs if t.findtext("status") == "OBTAINABLE"]
    assert obtainable == [panel.OPEN]
    for t in techs:
        assert float(t.findtext("researchpoints") or "0") > 0
        flags = {f.text for f in t.findall("flag")}
        assert not flags & set(build.FORBIDDEN_FLAGS)


def test_new_units_are_engine_numbered_and_free(built: Path) -> None:
    protos = ET.parse(built / "Data/protomods.xml").getroot()
    new_units = [u for u in protos if u.get("id") is not None]
    assert [u.get("name") for u in new_units] == [panel.WAGON, panel.TREASURY, panel.OVERLORD]
    for unit in new_units:
        assert unit.get("id") == ""
        assert unit.findtext("dbid") == ""
        assert unit.find("cost") is None
        assert unit.find("bounty") is None
    wagon, treasury, overlord = new_units
    for helper in (wagon, treasury):
        assert "Invulnerable" in {f.text for f in helper.findall("flag")}
    assert [t.text for t in wagon.findall("train")] == [panel.TREASURY]
    assert [r.get("type") for r in wagon.iter("rate")] == [panel.TREASURY]
    assert [t.text for t in treasury.findall("train")] == [panel.OVERLORD]
    assert "Invulnerable" not in {f.text for f in overlord.findall("flag")}


def test_overlord_is_a_limited_super_hero(built: Path) -> None:
    protos = ET.parse(built / "Data/protomods.xml").getroot()
    overlord = next(u for u in protos if u.get("name") == panel.OVERLORD)
    assert float(overlord.findtext("maxhitpoints") or "0") == build.OVERLORD_STATS["hitpoints"]
    assert overlord.findtext("buildlimit") == "1"
    assert overlord.find("populationcount") is None
    assert float(overlord.findtext("unitregen") or "0") > 0
    assert {t.text for t in overlord.findall("train")} == set(build.OVERLORD_KEEPS_TRAINING)
    flags = {f.text for f in overlord.findall("flag")}
    assert not flags & {"KnockoutDeath", "NotDeleteable", "HeroName2"}
    assert {"CanAutoHeal", "ShowAreaHealRate"} <= flags
    types = {t.text for t in overlord.findall("unittype")}
    assert "LogicalTypeNeededForVictory" not in types
    damage = {a.findtext("name"): float(a.findtext("damage") or "0") for a in overlord.findall("protoaction")}
    for name, (value, _rof) in build.OVERLORD_ATTACKS.items():
        assert damage[name] == value
    assert {a.get("type"): a.get("value") for a in overlord.findall("armor")} == {
        "Hand": "0.6000",
        "Ranged": "0.6000",
        "Siege": "0.6000",
    }


def test_strings_cover_every_reference(built: Path) -> None:
    strings = ET.parse(built / "Data/strings/English/stringmods.xml").getroot()
    ids = {s.get("_locID") for s in strings.iter("String")}
    techs = ET.parse(built / "Data/techtreemods.xml").getroot()
    for t in techs:
        assert t.findtext("displaynameid") in ids
        assert t.findtext("rollovertextid") in ids
        for effect in t.iter("effect"):
            if effect.get("type") == "TextOutput":
                assert (effect.text or "").strip() in ids


def test_escape_handles_markup() -> None:
    xml = build.strings_xml({1: "a < b & c > d"})
    assert "a &lt; b &amp; c &gt; d" in xml


def _panel(population: tuple[tuple[str, int], ...]) -> panel.Panel:
    return panel.define(population)


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda p: p.builder.techs["spcpPopOn"].effects.append(model.show("nope")), "TechStatus target nope"),
        (
            lambda p: p.builder.techs["spcpGodOn"].effects.append('<effect all="true"/>'),
            'forbidden effect text all="true"',
        ),
        (lambda p: setattr(p.builder.techs["spcpGodOn"], "status", "OBTAINABLE"), "may start OBTAINABLE"),
        (lambda p: setattr(p.builder.techs["spcpGodOn"], "research_points", "0"), "research time 0"),
        (lambda p: setattr(p.builder.techs["spcpGodOn"], "flags", ("AgeUpgrade",)), "forbidden flag AgeUpgrade"),
        (lambda p: p.treasury.pop(), "panel entries and techs differ"),
        (lambda p: p.treasury.append((9, 0, p.treasury[0][2])), "off the grid"),
        (lambda p: p.treasury.append((panel.ROW1, 6, p.treasury[0][2])), "off the grid"),
        (lambda p: p.treasury_trains.append((panel.ROW3, 9, panel.OVERLORD)), "off the grid"),
        (lambda p: p.treasury_trains.append((panel.ROW3, 4, "Musketeer")), "not one of the mod's units"),
        (lambda p: p.builder.techs["spcpGodOn"].effects.append(panel.SHARED_LOS), "forbidden effect text SharedLOS"),
        (
            lambda p: p.builder.techs["spcpGodOn"].effects.append(
                model.data("ActionEnable", 1, "Absolute", "ProtoUnit", "Musketeer", extra=' action="Heal"')
            ),
            "Musketeer is not one of the mod's own units",
        ),
        (
            lambda p: p.builder.techs["spcpGodOn"].effects.append(
                model.data("Hitpoints", 2, "Percent", "ProtoUnit", ' x="1"')
            ),
            "malformed target",
        ),
    ],
)
def test_validate_catches_rule_breaks(aoe3_ref: Reference, mutate: object, message: str) -> None:
    p = _panel(aoe3_ref.population)
    build.validate(p, aoe3_ref.population)  # the real definition passes
    assert callable(mutate)
    mutate(p)
    with pytest.raises(model.BuildError, match=message):
        build.validate(p, aoe3_ref.population)


def test_validate_checks_the_population_table(aoe3_ref: Reference) -> None:
    p = _panel(aoe3_ref.population)
    with pytest.raises(model.BuildError, match="population table looks wrong"):
        build.validate(p, aoe3_ref.population[:10])


def test_units_need_the_wagon_action(aoe3_ref: Reference) -> None:
    wagon = aoe3_ref.templates["ypArsenalWagon"]
    stripped = ET.Element(wagon.tag, wagon.attrib)
    stripped.extend(c for c in wagon if c.tag != "protoaction")
    broken = dataclasses.replace(aoe3_ref, templates={**aoe3_ref.templates, "ypArsenalWagon": stripped})
    with pytest.raises(model.BuildError, match="has no protoaction Build"):
        build.make_units(broken, _panel(aoe3_ref.population))


def test_add_flags_does_not_duplicate() -> None:
    unit = ET.fromstring("<unit><flag>Invulnerable</flag></unit>")
    build.add_flags(unit, "Invulnerable", "UISkipActiveTechs")
    assert [f.text for f in unit.findall("flag")] == ["Invulnerable", "UISkipActiveTechs"]


def test_reveal_is_the_only_shared_los(built: Path) -> None:
    techs = ET.parse(built / "Data/techtreemods.xml").getroot()
    sharing = [t.get("name") for t in techs if any(e.get("type") == "SharedLOS" for e in t.iter("effect"))]
    assert sharing == [panel.REVEAL]
