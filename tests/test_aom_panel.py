from __future__ import annotations

import dataclasses
import math

import pytest

from spcheat.aom import model, panel, reference
from tests.test_aom_reference import AOM_REFERENCE

GATHER = ("WoodResource", "GoldResource", "AbstractTemple")


@pytest.fixture
def aom_ref() -> reference.Reference:
    return reference.load(AOM_REFERENCE)


def test_toggle_techs_carry_their_declared_effects(aom_ref: reference.Reference) -> None:
    """The ON and OFF techs apply the declared halves (test_aom_build checks the written halves are exact inverses)."""
    p = panel.define(aom_ref)
    for tg in panel.toggles(aom_ref.gather):
        on, off = p.builder.techs[f"SPCP{tg.key}On"], p.builder.techs[f"SPCP{tg.key}Off"]
        assert on.effects[: len(tg.on)] == list(tg.on)
        assert off.effects[: len(tg.off)] == list(tg.off)
        assert p.cells[on.name] == p.cells[off.name] == tg.cell


def test_toggles_fill_distinct_cells_of_rows_1_and_2() -> None:
    cells = [t.cell for t in panel.toggles(GATHER)]
    assert len(cells) == len(set(cells))
    assert {row for row, _ in cells} == {1, 2}


def test_gather_cycle_returns_to_the_normal_rate(aom_ref: reference.Reference) -> None:
    p = panel.define(aom_ref)
    added: dict[str, float] = {}
    for step in panel.GATHER_STEPS:
        for effect in p.builder.techs[f"SPCPGather{step}"].effects:
            if effect.subtype == "WorkRate":  # BasePercent adds base x (amount - 1)
                target = effect.get("unittype") or ""
                added[target] = added.get(target, 0.0) + effect.amount - 1.0
    assert set(added) == {*aom_ref.gather, panel.FISH}
    assert all(math.isclose(total, 0.0, abs_tol=1e-9) for total in added.values())
    first = p.builder.techs["SPCPGather1"].effects[0]
    assert (first.amount, first.get("relativity")) == (2.0, "BasePercent")


def test_amount_cycle_swaps_all_five_resource_buttons(aom_ref: reference.Reference) -> None:
    p = panel.define(aom_ref)
    effects = p.builder.techs["SPCPAmount10000"].effects
    removed = [e.get("tech") for e in effects if e.subtype == "CommandRemove"]
    added = [(e.get("tech"), e.get("row"), e.get("column")) for e in effects if e.subtype == "CommandAdd"]
    assert removed == [f"SPCPAdd{r}10000" for r in panel.BUTTONS] + ["SPCPAmount10000"]
    assert added == [(f"SPCPAdd{r}100000", "0", str(c)) for c, r in enumerate(panel.BUTTONS)] + [
        ("SPCPAmount100000", "0", "5")
    ]


def test_default_buttons_fill_rows_0_to_2(aom_ref: reference.Reference) -> None:
    p = panel.define(aom_ref)
    cells = [p.cells[name] for name in p.defaults] + [(r, c) for r, c, _ in p.sanctum_trains]
    assert sorted(cells) == [(r, c) for r in range(3) for c in range(6) if (r, c) != (2, 5)]
    assert p.town_center == [(2, 3, panel.OPEN), (2, 3, panel.SEND)]
    assert p.herald_trains == [(0, 0, panel.SANCTUM)]
    assert list(p.summons.values()) == [*aom_ref.titans, *panel.SUMMON_EXTRAS]
    avatar_cells = [(r, c) for r, c, _ in p.avatar_techs]
    assert avatar_cells == [(0, c) for c in range(6)] + [(1, c) for c in range(1, 5)]  # (1, 0) is attack-move


def test_summon_buttons_create_their_unit_next_to_the_avatar(aom_ref: reference.Reference) -> None:
    p = panel.define(aom_ref)
    greek = p.builder.techs["SPCPSummonTitanCerberus"]
    assert p.builder.strings[greek.label_id] == "Summon the Greek Titan"
    assert greek.icon == aom_ref.summons["TitanCerberus"].icon
    assert "InfiniteTech" in greek.flags
    create = greek.effects[0]
    assert (create.kind, create.get("unit"), create.get("generator")) == ("CreateUnit", "TitanCerberus", panel.AVATAR)
    guardian = p.builder.techs["SPCPSummonGuardian"]
    assert p.builder.strings[guardian.label_id] == "Summon the Guardian"


def test_summons_need_their_reference_data_and_room(aom_ref: reference.Reference) -> None:
    with pytest.raises(model.BuildError, match="no culture and icon for the summon TitanCerberus"):
        panel.define(dataclasses.replace(aom_ref, summons={}))
    many = tuple(f"Titan{i}" for i in range(20))
    known = {name: reference.Summon("Greek", "x.png") for name in (*many, *panel.SUMMON_EXTRAS)}
    with pytest.raises(model.BuildError, match="23 summons do not fit the 17 free cells"):
        panel.define(dataclasses.replace(aom_ref, titans=many, summons=known))


def test_money_rain_and_the_avatar_heal() -> None:
    rain = next(t for t in panel.toggles(GATHER) if t.key == "Rain")
    assert [(e.subtype, e.get("resource"), e.amount) for e in rain.on] == [
        ("MaximumResourceTrickleRate", "Food", 90.0),
        ("ResourceTrickleRate", "Food", 100.0),
        ("MaximumResourceTrickleRate", "Wood", 90.0),
        ("ResourceTrickleRate", "Wood", 100.0),
        ("MaximumResourceTrickleRate", "Gold", 90.0),
        ("ResourceTrickleRate", "Gold", 100.0),
        ("ResourceTrickleRate", "Favor", 10.0),  # at the engine's cap, which stays
    ]
    assert [e.amount for e in rain.off] == [-e.amount for e in rain.on]
    add, enable, rate = panel.avatar_heal()
    assert (add.get("protoaction"), add.get("unittype")) == ("AreaHeal", "TownCenter")
    assert enable.subtype == "ActionEnable"
    assert rate.amount == panel.HEAL_BOOST
    assert all(e.target and e.target.name == panel.AVATAR for e in (add, enable, rate))


def test_the_herald_keeps_only_its_build_action() -> None:
    effects = panel.herald_only_builds(("Build", "Gather", "HandAttack"))
    assert [(e.subtype, e.get("action"), e.amount, e.get("relativity")) for e in effects] == [
        ("ActionEnable", "Gather", 0.0, "Absolute"),
        ("ActionEnable", "HandAttack", 0.0, "Absolute"),
    ]
    assert all(e.target == model.proto(panel.HERALD) for e in effects)
