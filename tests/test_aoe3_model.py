from __future__ import annotations

import pytest

from spcheat.aoe3 import model


def test_effect_helpers_write_engine_syntax() -> None:
    assert model.resource("Gold", 1000) == (
        '<effect type="Data" amount="1000.00" subtype="Resource" resource="Gold" relativity="Absolute">'
        '<target type="Player"></target></effect>'
    )
    assert 'subtype="ResourceTrickleRate" resource="XP"' in model.trickle("XP", 5)
    assert model.enable("spcpWagon").endswith('<target type="ProtoUnit">spcpWagon</target></effect>')
    assert 'amount="2.00" subtype="FreeHomeCityUnit" unittype="spcpWagon"' in model.spawn("spcpWagon", 2)
    assert model.text(5) == '<effect type="TextOutput">5</effect>'
    assert model.show("X") == '<effect type="TechStatus" status="obtainable">X</effect>'
    assert model.hide("X") == '<effect type="TechStatus" status="unobtainable" deactivate="true">X</effect>'
    assert model.activate("X") == '<effect type="TechStatus" status="active">X</effect>'
    assert model.reshow("X") == [model.hide("X"), model.show("X")]


def test_builder_hands_out_ids_in_order() -> None:
    b = model.ModBuilder()
    first = b.tech("a", "Label", "Rollover", "icon.png", [model.show("a")])
    assert (first.dbid, first.display_name_id, first.rollover_id) == (96001, 982001, 982002)
    assert b.strings == {982001: "Label", 982002: "Rollover"}
    assert first.flags == model.QUIET
    assert first.research_points == model.DEFAULT_RESEARCH_POINTS
    assert first.status == "UNOBTAINABLE"


def test_builder_rejects_duplicate_techs() -> None:
    b = model.ModBuilder()
    b.tech("a", "L", "R", "i", [])
    with pytest.raises(model.BuildError, match="duplicate tech a"):
        b.tech("a", "L", "R", "i", [])


def test_builder_reports_exhausted_string_ids() -> None:
    b = model.ModBuilder(string_range=range(1, 2))
    b.string("only one")
    with pytest.raises(model.BuildError, match="string ID range"):
        b.string("one too many")


def test_builder_reports_exhausted_dbids() -> None:
    b = model.ModBuilder(dbid_range=range(1, 2))
    b.tech("a", "L", "R", "i", [])
    with pytest.raises(model.BuildError, match="dbid range"):
        b.tech("b", "L", "R", "i", [])
