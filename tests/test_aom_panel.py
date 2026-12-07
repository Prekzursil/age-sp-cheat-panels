from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pytest

from spcheat.aom import panel, reference
from tests.test_aom_reference import AOM_REFERENCE

if TYPE_CHECKING:
    from spcheat.aom.model import Effect

GATHER = ("WoodResource", "GoldResource", "AbstractTemple")


@pytest.fixture
def aom_ref() -> reference.Reference:
    return reference.load(AOM_REFERENCE)


def _key(effect: Effect) -> tuple[object, ...]:
    """Everything but the amount: the same stat on the same target."""
    return (effect.kind, [(k, v) for k, v in effect.attrs if k != "amount"], effect.target)


@pytest.mark.parametrize("toggle", panel.toggles(GATHER), ids=lambda t: t.key)
def test_off_is_the_exact_inverse_of_on(toggle: panel.Toggle) -> None:
    assert len(toggle.on) == len(toggle.off)
    for on, off in zip(toggle.on, toggle.off, strict=True):
        assert _key(on) == _key(off)
        relativity = on.get("relativity")
        if relativity == "BasePercent":
            assert math.isclose(on.amount + off.amount, 2.0)
        elif relativity == "Percent":
            assert math.isclose(on.amount * off.amount, 1.0)
        else:
            assert relativity == "Absolute"
            assert math.isclose(on.amount + off.amount, 0.0, abs_tol=1e-9)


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
    assert p.town_center == [(1, 5, panel.OPEN), (1, 5, panel.SEND)]
    assert [unit for _, _, unit in p.avatar_trains] == [*aom_ref.titans, *panel.SUMMON_EXTRAS]


def test_money_rain_and_the_avatar_heal() -> None:
    rain = next(t for t in panel.toggles(GATHER) if t.key == "Rain")
    assert [(e.get("resource"), e.amount) for e in rain.on] == [
        ("Food", 100.0),
        ("Wood", 100.0),
        ("Gold", 100.0),
        ("Favor", 1.0),
    ]
    add, enable, rate = panel.avatar_heal()
    assert (add.get("protoaction"), add.get("unittype")) == ("AreaHeal", "TownCenter")
    assert enable.subtype == "ActionEnable"
    assert rate.amount == panel.HEAL_BOOST
    assert all(e.target and e.target.name == panel.AVATAR for e in (add, enable, rate))
