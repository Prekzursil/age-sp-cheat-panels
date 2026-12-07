from __future__ import annotations

import copy
import xml.etree.ElementTree as ET
from collections.abc import Callable
from typing import TYPE_CHECKING

import pytest

from spcheat.aoe3 import build, checkdump, panel

if TYPE_CHECKING:
    from pathlib import Path

    from spcheat.aoe3.reference import Reference

BASE_TECHS = (
    '<tech name="BaseTechA" type="Normal"><status>OBTAINABLE</status></tech><tech name="BaseTechB" type="Normal"/>'
)
BASE_UNITS = (
    '<unit id="1" name="TownCenter"><tech row="0" page="1" column="0">BaseTechA</tech></unit>'
    '<unit id="2" name="Settler"/>'
    + "".join(f'<unit id="{i}" name="{h}"/>' for i, h in enumerate(panel.TC_HOSTS[1:], start=3))
)

Mutator = Callable[[ET.Element, ET.Element, ET.Element], None]


def _write_utf16(path: Path, root: ET.Element) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = ET.tostring(root, encoding="unicode")
    path.write_text('<?xml version="1.0" encoding="UTF-16"?>\n' + body, encoding="utf-16")


def make_dumps(mod: Path, tmp: Path, mutate: Mutator | None = None) -> tuple[Path, Path]:
    """A previous (UTF-8) dump of the base game and a raw (UTF-16) dump of base game + mod, like the game writes."""
    previous, raw = tmp / "previous", tmp / "raw"
    previous.mkdir()
    (previous / "techtreey.xml").write_text(f"<techtree>{BASE_TECHS}</techtree>", encoding="utf-8")
    (previous / "protoy.xml").write_text(f"<proto>{BASE_UNITS}</proto>", encoding="utf-8")

    techtree = ET.fromstring(f"<techtree>{BASE_TECHS}</techtree>")
    for tech in ET.parse(mod / "Data/techtreemods.xml").getroot():
        merged = copy.deepcopy(tech)
        merged.attrib.pop("mergeMode")
        for effect in merged.iter("effect"):  # the engine writes attribute names in its own case
            if "subtype" in effect.attrib:
                effect.set("SubType", effect.attrib.pop("subtype"))
        techtree.append(merged)
    proto = ET.fromstring(f"<proto>{BASE_UNITS}</proto>")
    hosts = {u.get("name"): u for u in proto}
    for unit in ET.parse(mod / "Data/protomods.xml").getroot():
        if unit.get("id") is None:  # entries added to an existing unit
            host = hosts[unit.get("name")]
            for entry in unit:
                ET.SubElement(host, entry.tag.lower(), entry.attrib).text = entry.text
            continue
        merged = copy.deepcopy(unit)
        merged.set("id", "4321")
        proto.append(merged)
    strings = ET.fromstring("<stringtable><language name='English'/></stringtable>")
    for s in ET.parse(mod / "Data/strings/English/stringmods.xml").getroot().iter("String"):
        ET.SubElement(strings[0], "String", {"_locid": s.get("_locID", "")}).text = s.text
    ET.SubElement(strings[0], "String", {"_locID": "1"}).text = "base string"
    if mutate is not None:
        mutate(techtree, proto, strings)
    _write_utf16(raw / "techtreey.xml", techtree)
    _write_utf16(raw / "protoy.xml", proto)
    _write_utf16(raw / "strings" / "english" / "stringtabley.xml", strings)
    (raw / "notes.xml").write_text("<ignored/>", encoding="utf-8")
    return raw, previous


@pytest.fixture
def mod(aoe3_ref: Reference, tmp_path: Path) -> Path:
    out = tmp_path / "mod"
    build.build(aoe3_ref, out)
    return out


def test_a_faithful_merge_passes(mod: Path, tmp_path: Path) -> None:
    raw, previous = make_dumps(mod, tmp_path)
    report = checkdump.check(raw, mod, previous, tmp_path / "utf8")
    assert report.failures == []
    assert report.lines()[-1] == "RESULT: PASS"
    copy_text = (tmp_path / "utf8" / "techtreey.xml").read_text(encoding="utf-8")
    assert copy_text.startswith('<?xml version="1.0" encoding="utf-8"?>')


def _drop_tech(name: str) -> Mutator:
    def mutate(techtree: ET.Element, _proto: ET.Element, _strings: ET.Element) -> None:
        techtree.remove(next(t for t in techtree if t.get("name") == name))

    return mutate


def _set_status(techtree: ET.Element, _proto: ET.Element, _strings: ET.Element) -> None:
    tech = next(t for t in techtree if t.get("name") == "spcpGodOn")
    status = tech.find("status")
    assert status is not None
    status.text = "OBTAINABLE"


def _change_effect(techtree: ET.Element, _proto: ET.Element, _strings: ET.Element) -> None:
    tech = next(t for t in techtree if t.get("name") == "spcpGodOn")
    next(tech.iter("effect")).set("amount", "3.00")


def _change_flags(techtree: ET.Element, _proto: ET.Element, _strings: ET.Element) -> None:
    tech = next(t for t in techtree if t.get("name") == "spcpGodOn")
    tech.remove(next(f for f in tech if f.tag == "flag"))


def _change_time(techtree: ET.Element, _proto: ET.Element, _strings: ET.Element) -> None:
    tech = next(t for t in techtree if t.get("name") == "spcpGodOn")
    rp = tech.find("researchpoints")
    assert rp is not None
    rp.text = "0.0000"


def _drop_unit(name: str) -> Mutator:
    def mutate(_techtree: ET.Element, proto: ET.Element, _strings: ET.Element) -> None:
        proto.remove(next(u for u in proto if u.get("name") == name))

    return mutate


def _unit_flag(_techtree: ET.Element, proto: ET.Element, _strings: ET.Element) -> None:
    unit = next(u for u in proto if u.get("name") == panel.TREASURY)
    ET.SubElement(unit, "flag").text = "Extra"


def _no_panel(_techtree: ET.Element, proto: ET.Element, _strings: ET.Element) -> None:
    unit = next(u for u in proto if u.get("name") == "TownCenter")
    for c in [c for c in unit if c.tag == "tech" and (c.text or "").startswith("spcp")]:
        unit.remove(c)


def _string_text(_techtree: ET.Element, _proto: ET.Element, strings: ET.Element) -> None:
    next(s for s in strings.iter("String") if s.get("_locid")).text = "changed"


def _string_gone(_techtree: ET.Element, _proto: ET.Element, strings: ET.Element) -> None:
    strings[0].remove(next(s for s in strings.iter("String") if s.get("_locid")))


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_drop_tech("spcpGodOn"), "mod techs merged"),
        (_drop_tech("BaseTechB"), "no base-game tech lost"),
        (_set_status, "spcpGodOn.status"),
        (_change_effect, "spcpGodOn.effects differ"),
        (_change_flags, "spcpGodOn.flags"),
        (_change_time, "spcpGodOn.researchpoints"),
        (_drop_unit("Settler"), "no base-game unit lost"),
        (_drop_unit(panel.WAGON), f"{panel.WAGON} present in the merged data"),
        (_unit_flag, f"{panel.TREASURY}: new unit merged"),
        (_no_panel, "TownCenter: 0/3 panel entries merged"),
        (_string_text, "merged strings equal the mod text"),
        (_string_gone, "strings merged"),
    ],
)
def test_broken_merges_are_reported(mod: Path, tmp_path: Path, mutate: Mutator, message: str) -> None:
    raw, previous = make_dumps(mod, tmp_path, mutate)
    report = checkdump.check(raw, mod, previous)
    assert any(message in f for f in report.failures), report.failures
    assert report.lines()[-1].endswith("FAILED")


def test_obtainable_check_names_the_culprits(mod: Path, tmp_path: Path) -> None:
    raw, previous = make_dumps(mod, tmp_path, _set_status)
    failures = checkdump.check(raw, mod, previous).failures
    assert any("only spcpOpen starts OBTAINABLE: ['spcpGodOn', 'spcpOpen']" in f for f in failures)


def test_read_dump_text_accepts_utf8(tmp_path: Path) -> None:
    path = tmp_path / "x.xml"
    path.write_bytes(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?><a/>')
    assert checkdump.read_dump_text(path) == '<?xml version="1.0" encoding="utf-8"?><a/>'


def test_field_text_is_case_insensitive() -> None:
    el = ET.fromstring("<tech><Status> OBTAINABLE </Status></tech>")
    assert checkdump.field_text(el, "status") == "OBTAINABLE"
    assert checkdump.field_text(el, "icon") is None
