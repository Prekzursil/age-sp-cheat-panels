from __future__ import annotations

import math
import re

import pytest

from spcheat.aoe3 import panel

EFFECT = re.compile(
    r'amount="(-?[\d.]+)" subtype="([^"]+)"([^>]*) relativity="([^"]+)"><target type="([^"]*)">([^<]*)<'
)


def _parse(effects: tuple[str, ...]) -> list[tuple[float, str, str, str, str, str]]:
    parsed = []
    for effect in effects:
        match = EFFECT.search(effect)
        assert match, effect
        amount, subtype, extra, relativity, target_type, target = match.groups()
        parsed.append((float(amount), subtype, extra, relativity, target_type, target))
    return parsed


@pytest.mark.parametrize("toggle", [t for t in panel.toggles() if t.key != "Pop"], ids=lambda t: t.key)
def test_off_is_the_exact_inverse_of_on(toggle: panel.Toggle) -> None:
    on, off = _parse(toggle.on), _parse(toggle.off)
    assert len(on) == len(off)
    for (a_on, *rest_on), (a_off, *rest_off) in zip(on, off, strict=True):
        assert rest_on == rest_off  # same stat, same target, same relativity
        relativity = rest_on[2]
        if relativity == "BasePercent":
            assert math.isclose(a_on + a_off, 2.0)
        elif relativity == "Percent":
            assert math.isclose(a_on * a_off, 1.0)
        elif relativity == "Absolute":
            assert math.isclose(a_on + a_off, 0.0, abs_tol=1e-9)
        else:
            pytest.fail(f"{toggle.key}: {relativity} has no exact inverse")


def test_free_population_off_restores_standard_costs() -> None:
    pop = next(t for t in panel.toggles() if t.key == "Pop")
    assert pop.off == (panel.hide(panel.POP_RESTORE), panel.activate(panel.POP_RESTORE))


def test_toggles_fill_distinct_slots() -> None:
    slots = [(t.page, t.column) for t in panel.toggles()]
    assert len(slots) == len(set(slots))


def test_gather_cycler_returns_to_normal() -> None:
    p = panel.define((("Settler", 1),))
    last = p.builder.techs[f"spcpGather{panel.GATHER_STEPS[-1]}"]
    assert 'amount="1.00" subtype="GatherBonus"' in last.effects[0]
    assert f"spcpGather{panel.GATHER_STEPS[0]}" in p.unlocked_by_open


def test_money_rain_raises_the_cap_by_the_extra_rate() -> None:
    rain = next(t for t in panel.toggles() if t.key == "Rain")
    caps = [e for e in rain.on if "MaximumResourceTrickleRate" in e]
    rates = [e for e in rain.on if 'subtype="ResourceTrickleRate"' in e]
    assert len(caps) == len(rates) == len(panel.ECONOMY) + 1
    assert f'amount="{panel.RAIN_RATE - panel.DEFAULT_TRICKLE_CAP:.2f}"' in caps[0]
