from __future__ import annotations

import pytest

from spcheat.aom import model


def test_data_effects_write_the_base_syntax() -> None:
    assert model.resource("Gold", 75).xml() == (
        '<effect type="Data" amount="75.00" subtype="Resource" resource="Gold" relativity="Absolute">'
        '<target type="Player" /></effect>'
    )
    assert 'subtype="ResourceTrickleRate" resource="Favor"' in model.trickle("Favor", 1).xml()
    assert model.trickle_cap("Gold", 90).xml() == (
        '<effect type="Data" amount="90.00" subtype="MaximumResourceTrickleRate" resource="Gold" '
        'relativity="Absolute"><target type="Player" /></effect>'
    )
    assert model.enable("SPCPHerald").xml().endswith('<target type="ProtoUnit">SPCPHerald</target></effect>')
    assert model.data("Cost", 0.5, "Percent", model.with_flag("AgeUpgrade"), resource="Food").xml() == (
        '<effect type="Data" amount="0.50" subtype="Cost" resource="Food" relativity="Percent">'
        '<target type="techWithFlag">AgeUpgrade</target></effect>'
    )
    assert model.tech_all().xml() == (
        '<target type="techAll" ignoreageups="" excludetypes="HeroPromotion|ResearchableCommand" />'
    )


def test_other_effects_write_the_base_syntax() -> None:
    assert model.text("STR_X").xml() == '<effect type="TextOutput">STR_X</effect>'
    assert model.obtainable("X").xml() == '<effect type="TechStatus" status="obtainable">X</effect>'
    assert model.shared_los_all().xml() == '<effect type="SharedLOS" all="true" />'
    spawn = model.create_unit("SPCPHerald", "AbstractTownCenter").xml()
    assert spawn.startswith('<effect type="CreateUnit" unit="SPCPHerald" generator="AbstractTownCenter"><pattern ')
    assert spawn.endswith("</pattern></effect>")


def test_command_effects_follow_the_serpens66_pattern() -> None:
    add = model.command_add("SPCPGodOff", 2, 0, "SPCPSanctum")
    assert add.xml() == (
        '<effect type="Data" amount="1.00" subtype="CommandAdd" tech="SPCPGodOff" row="2" column="0" '
        'relativity="Assign"><target type="ProtoUnit">SPCPSanctum</target></effect>'
    )
    remove = model.command_remove("SPCPGodOn", "SPCPSanctum")
    assert remove.subtype == "CommandRemove"
    assert remove.get("tech") == "SPCPGodOn"
    assert remove.get("row") is None
    assert remove.amount == 1.0


def test_effect_without_amount_or_subtype() -> None:
    effect = model.text("STR_X")
    assert effect.subtype == ""
    assert effect.amount == 0.0


def test_string_stems() -> None:
    assert model.string_stem("SPCPAddFood10000") == "ADD_FOOD_10000"
    assert model.string_stem("SPCPSendHerald") == "SEND_HERALD"
    assert model.string_stem("SPCPOpen") == "OPEN"
    assert model.string_stem("Other") == "OTHER"


def test_builder_registers_techs_and_strings() -> None:
    b = model.ModBuilder()
    tech = b.tech("SPCPAddFood1000", ("+1,000 Food", "Adds food."), "icon.png", [model.text("STR_X")])
    assert (tech.label_id, tech.rollover_id) == ("STR_SPCP_ADD_FOOD_1000_NAME", "STR_SPCP_ADD_FOOD_1000_LR")
    assert b.strings == {"STR_SPCP_ADD_FOOD_1000_NAME": "+1,000 Food", "STR_SPCP_ADD_FOOD_1000_LR": "Adds food."}
    assert tech.flags == model.BUTTON.flags
    assert tech.status == "UNOBTAINABLE"
    opener = b.tech("SPCPOpen", ("Open", "Opens."), "icon.png", [], kind=model.OPENER)
    assert (opener.status, opener.flags) == ("OBTAINABLE", model.ONCE.flags)
    assert "InfiniteTech" not in model.ONCE.flags
    assert tech.research_points == model.RESEARCH_POINTS


def test_builder_rejects_duplicates_and_unsafe_text() -> None:
    b = model.ModBuilder()
    b.tech("SPCPA", ("L", "R"), "i", [])
    with pytest.raises(model.BuildError, match="duplicate tech SPCPA"):
        b.tech("SPCPA", ("L", "R"), "i", [])
    with pytest.raises(model.BuildError, match="duplicate string STR_SPCP_A_NAME"):
        b.string("A_NAME", "again")
    for bad in ('say "hi"', "back\\slash", "two\nlines"):
        with pytest.raises(model.BuildError, match=r"do not fit stringmods\.txt"):
            b.string("BAD", bad)
