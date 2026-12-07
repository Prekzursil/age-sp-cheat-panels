from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import TYPE_CHECKING

import pytest

from spcheat.aoe3 import reference
from tests.helpers import tiny_proto

if TYPE_CHECKING:
    from pathlib import Path


def test_extract_keeps_templates_hosts_and_population(tiny_proto_file: Path) -> None:
    root = reference.extract(tiny_proto_file, "100.19.18806")
    assert root.get("game-build") == "100.19.18806"
    assert [u.get("name") for u in root.iterfind("templates/unit")] == list(reference.TEMPLATE_UNITS)
    assert [h.text for h in root.iterfind("hosts/host")] == ["TownCenter"]
    population = [(u.get("name"), u.get("count")) for u in root.iterfind("population/unit")]
    # sorted by name; zero, missing and non-Unit costs and the mod's own units are left out
    assert population == [("Cannon", "4"), ("Musketeer", "1"), ("Settler", "1")]


def test_write_then_load_round_trips(tiny_proto_file: Path, tmp_path: Path) -> None:
    out = tmp_path / "sub" / "reference.xml"
    reference.write(reference.extract(tiny_proto_file, "1.2.3"), out)
    assert out.read_text(encoding="utf-8").startswith('<?xml version="1.0" encoding="utf-8"?>\n<aoe3de-reference')
    ref = reference.load(out)
    assert ref.game_build == "1.2.3"
    assert set(ref.templates) == set(reference.TEMPLATE_UNITS)
    assert ref.hosts == ("TownCenter",)
    assert ref.population == (("Cannon", 4), ("Musketeer", 1), ("Settler", 1))


def test_extract_reads_the_raw_utf16_dump(tmp_path: Path) -> None:
    path = tmp_path / "protoy.xml"
    path.write_text(tiny_proto().replace('encoding="utf-8"', 'encoding="utf-16"'), encoding="utf-16")
    assert reference.extract(path, "x").find("templates/unit") is not None


def test_extract_needs_the_templates(tmp_path: Path) -> None:
    path = tmp_path / "protoy.xml"
    path.write_text('<proto><unit name="TownCenter"/></proto>', encoding="utf-8")
    with pytest.raises(reference.ReferenceDataError, match="lacks the template units"):
        reference.extract(path, "x")


def test_load_rejects_other_files(tmp_path: Path) -> None:
    path = tmp_path / "other.xml"
    path.write_text("<proto/>", encoding="utf-8")
    with pytest.raises(reference.ReferenceDataError, match="is not an aoe3de-reference file"):
        reference.load(path)


def test_load_needs_the_templates(tmp_path: Path) -> None:
    path = tmp_path / "reference.xml"
    path.write_text('<aoe3de-reference game-build="1"><templates/></aoe3de-reference>', encoding="utf-8")
    with pytest.raises(reference.ReferenceDataError, match="lacks the template units"):
        reference.load(path)


def test_base_units_skips_the_mod_and_non_units() -> None:
    root = ET.fromstring('<proto><unit name="A"/><unit name="spcpX"/><unit/><other name="B"/></proto>')
    assert list(reference.base_units(root)) == ["A"]


def test_committed_reference_is_complete(aoe3_ref: reference.Reference) -> None:
    assert aoe3_ref.game_build
    assert aoe3_ref.hosts[0] == "TownCenter"
    assert ("Settler", 1) in aoe3_ref.population
    assert len(aoe3_ref.population) > 400
