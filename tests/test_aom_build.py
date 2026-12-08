from __future__ import annotations

import dataclasses
import math
import xml.etree.ElementTree as ET
from collections.abc import Callable
from typing import TYPE_CHECKING

import pytest

from spcheat import package
from spcheat.aom import build, model, panel, reference
from spcheat.aom.model import Effect, Target, command_add, command_remove, data, player, proto, with_flag
from tests.helpers import ROOT
from tests.test_aom_reference import AOM_REFERENCE, full_reference

if TYPE_CHECKING:
    from pathlib import Path

AOM_MOD = ROOT / "mods" / "aomr" / "SPCheatPanelMyth"
PROTO = "game/data/gameplay/proto_mods.xml"
TECHTREE = "game/data/gameplay/techtree_mods.xml"
STRINGS = "game/data/strings/English/stringmods.txt"

Mutation = Callable[[panel.Panel], object]


@pytest.fixture
def aom_ref() -> reference.Reference:
    return reference.load(AOM_REFERENCE)


@pytest.fixture
def built(aom_ref: reference.Reference, tmp_path: Path) -> Path:
    build.build(aom_ref, tmp_path)
    return tmp_path


def _parse(path: Path) -> ET.Element:
    return ET.fromstring(path.read_text(encoding="utf-8"))


def _units(built: Path) -> dict[str, ET.Element]:
    return {u.get("name", ""): u for u in _parse(built / PROTO)}


def test_build_writes_the_mod_files(built: Path) -> None:
    for name in (PROTO, TECHTREE):
        raw = (built / name).read_bytes()
        assert raw.startswith(b"<"), "no BOM and no XML declaration, like the community mods"
        assert b"\r" not in raw
        raw.decode("ascii")
        _parse(built / name)  # raises on malformed XML
    strings = (built / STRINGS).read_bytes()
    assert strings.startswith(b'ID = "STR_SPCP_')
    assert strings.count(b"\r\n") == strings.count(b"\n")
    assert strings.endswith(b"\r\n")


@pytest.mark.parametrize("name", [PROTO, TECHTREE, STRINGS])
def test_committed_mod_is_up_to_date(built: Path, name: str) -> None:
    """The committed mod folder must be exactly what the generator writes (python -m spcheat aom build)."""
    assert (AOM_MOD / name).read_bytes() == (built / name).read_bytes()


def test_committed_mod_is_ready_to_publish() -> None:
    report = package.check(AOM_MOD, "aom")
    assert report.uploaded == [PROTO, TECHTREE, STRINGS]
    assert report.problems == []


def test_build_result_summarises(aom_ref: reference.Reference, tmp_path: Path) -> None:
    result = build.build(aom_ref, tmp_path)
    assert result.techs == len(_parse(tmp_path / TECHTREE).findall("tech"))
    assert result.strings == len((tmp_path / STRINGS).read_bytes().splitlines())
    assert result.sanctum_buttons == 39
    assert result.summons == len(aom_ref.titans) + len(panel.SUMMON_EXTRAS)
    assert result.hosts == panel.TC_HOSTS


def test_every_tech_is_safe_for_the_ai(built: Path) -> None:
    techs = _parse(built / TECHTREE).findall("tech")
    assert [t.get("name") for t in techs if t.findtext("status") != "UNOBTAINABLE"] == [panel.OPEN]
    for tech in techs:
        flags = {f.text for f in tech.findall("flag")}
        assert "NeverAutoResearch" in flags
        assert not flags & set(build.FORBIDDEN_FLAGS)
        assert float(tech.findtext("researchpoints") or "0") >= model.RESEARCH_POINTS
        assert tech.find("cost") is None
        assert tech.get("mergeMode") == "add"


def test_only_the_town_center_protos_get_entries(built: Path) -> None:
    base = [u for u in _parse(built / PROTO) if u.get("mergeMode") is None]
    assert [u.get("name") for u in base] == list(panel.TC_HOSTS)
    for unit in base:
        assert [(e.tag, e.attrib, e.text) for e in unit] == [
            ("tech", {"row": "2", "column": "3", "mergeMode": "add"}, panel.OPEN),
            ("tech", {"row": "2", "column": "3", "mergeMode": "add"}, panel.SEND),
        ]


def test_reveal_is_the_only_all_players_effect(built: Path) -> None:
    techs = _parse(built / TECHTREE).findall("tech")
    sharing = [t.get("name") for t in techs if any(e.get("all") for e in t.iter("effect"))]
    assert sharing == [panel.REVEAL]


def test_new_units_are_free_and_never_ai_units(built: Path) -> None:
    units = _units(built)
    for name in (panel.HERALD, panel.SANCTUM, panel.AVATAR):
        unit = units[name]
        assert unit.get("mergeMode") == "add"
        assert unit.find("cost") is None
        types = {t.text for t in unit.findall("unittype")}
        assert not types & set(build.FORBIDDEN_UNIT_TYPES)
        assert "LogicalTypeNeededForVictory" not in types
        assert "StartEnabled" not in {f.text for f in unit.findall("flag")}


def _changes(tech: ET.Element) -> list[ET.Element]:
    """The stat changes of a written tech: its effects without the button swaps and the message."""
    swaps = ("CommandAdd", "CommandRemove")
    return [e for e in tech.iter("effect") if e.get("subtype") not in swaps and e.get("type") != "TextOutput"]


def _key(effect: ET.Element) -> tuple[object, ...]:
    """Everything but the amount: the same stat on the same target with the same relativity."""
    target = effect.find("target")
    where = None if target is None else (target.attrib, target.text)
    return sorted((k, v) for k, v in effect.attrib.items() if k != "amount"), where


def test_every_written_toggle_off_undoes_its_on(built: Path) -> None:
    techs = {t.get("name", ""): t for t in _parse(built / TECHTREE).findall("tech")}
    toggles = sorted(name.removesuffix("On") for name in techs if name.endswith("On"))
    assert toggles == sorted(f"SPCP{key}" for key in ("Rain", "Fast", "Pop", "Endless", "Age", "God", "War", "Divine"))
    for name in toggles:
        on, off = _changes(techs[name + "On"]), _changes(techs[name + "Off"])
        assert on, name
        assert len(on) == len(off), name
        for a, b in zip(on, off, strict=True):
            assert _key(a) == _key(b), name
            amounts, relativity = (float(a.get("amount", "")), float(b.get("amount", ""))), a.get("relativity")
            if relativity == "BasePercent":
                assert math.isclose(sum(amounts), 2.0), name
            elif relativity == "Percent":
                assert math.isclose(math.prod(amounts), 1.0), name
            else:
                assert relativity == "Absolute", name
                assert math.isclose(sum(amounts), 0.0, abs_tol=1e-9), name


def test_herald_only_builds_the_sanctum(built: Path, aom_ref: reference.Reference) -> None:
    opener = next(t for t in _parse(built / TECHTREE).findall("tech") if t.get("name") == panel.OPEN)
    switched_off = [
        e.get("action")
        for e in opener.iter("effect")
        if e.get("subtype") == "ActionEnable" and e.findtext("target") == panel.HERALD and e.get("amount") == "0.00"
    ]
    assert switched_off == [a for a in aom_ref.tactics["VillagerGreek"] if a != panel.HERALD_KEEPS]
    assert "Gather" in switched_off
    herald = _units(built)[panel.HERALD]
    assert [t.text for t in herald.findall("train")] == [panel.SANCTUM]
    assert [a.findtext("name") for a in herald.findall("protoaction")] == ["Build"]
    assert [r.get("type") for r in herald.iter("rate")] == [panel.SANCTUM]
    assert herald.findtext("populationcount") == "0"
    assert build.INVULNERABLE in {f.text for f in herald.findall("flag")}
    types = {t.text for t in herald.findall("unittype")}
    assert not types & {*build.HERALD_DROPS, "LogicalTypeValidTraitorTarget", "LogicalTypeVillagersAttack"}
    assert herald.find("command") is None
    assert herald.find("carrycapacity") is None


def test_sanctum_is_the_panel_host(built: Path) -> None:
    sanctum = _units(built)[panel.SANCTUM]
    assert sanctum.findtext("buildlimit") == "1"
    assert float(sanctum.findtext("buildpoints") or "0") == build.BUILD_POINTS
    assert build.INVULNERABLE in {f.text for f in sanctum.findall("flag")}
    assert [c.text for c in sanctum.findall("command")] == ["Delete"]
    assert [t.text for t in sanctum.findall("train")] == [panel.AVATAR]
    assert len(sanctum.findall("tech")) == 16
    assert len(sanctum.findall("animfile")) == 7
    for tag in ("tactics", "protoaction", "contain", "initialresource", "partisantype"):
        assert sanctum.find(tag) is None
    types = {t.text for t in sanctum.findall("unittype")}
    assert "Building" in types
    assert not types & set(build.SANCTUM_DROPS)


def test_avatar_is_a_limited_super_hero_and_summoner(built: Path, aom_ref: reference.Reference) -> None:
    avatar = _units(built)[panel.AVATAR]
    assert float(avatar.findtext("maxhitpoints") or "0") == build.AVATAR_HITPOINTS
    assert float(avatar.findtext("unitregen") or "0") == build.AVATAR_REGEN
    assert avatar.findtext("buildlimit") == "1"
    assert avatar.findtext("populationcount") == "0"
    types = {t.text for t in avatar.findall("unittype")}
    assert "Hero" in types
    assert "AbstractPharaoh" not in types
    assert build.TRAINER in {f.text for f in avatar.findall("flag")}
    assert {a.get("type"): a.get("value") for a in avatar.findall("armor")} == {
        "Hack": "0.9000",
        "Pierce": "0.9000",
        "Crush": "0.9900",
    }
    lightning = next(a for a in avatar.findall("protoaction") if a.findtext("name") == "LightningAttack")
    assert float(lightning.findtext("damage") or "0") == build.AVATAR_LIGHTNING["damage"]
    assert lightning.findtext("numberbounces") == str(build.AVATAR_BOUNCES)
    assert avatar.findall("train") == []  # the summoned units have no train points; techs create them
    techs = [(t.get("row"), t.get("column"), t.text) for t in avatar.findall("tech")]
    assert [t for _, _, t in techs] == [f"SPCPSummon{u}" for u in (*aom_ref.titans, *panel.SUMMON_EXTRAS)]
    assert all(int(r or "9") < panel.ROWS for r, _, _ in techs)
    assert ("1", "0") not in [(r, c) for r, c, _ in techs]


def test_strings_cover_every_reference(built: Path) -> None:
    lines = (built / STRINGS).read_text(encoding="utf-8").splitlines()
    ids = {line.split('"')[1] for line in lines}
    techs = _parse(built / TECHTREE).findall("tech")
    used = {t.findtext("displaynameid") for t in techs} | {t.findtext("rollovertextid") for t in techs}
    used |= {e.text for t in techs for e in t.iter("effect") if e.get("type") == "TextOutput"}
    for unit in _units(built).values():
        used |= {unit.findtext(tag) for tag in build.STRING_FIELDS} - {None}
    assert used == ids


def test_synthetic_game_data_builds(tmp_path: Path) -> None:
    ref = full_reference(tmp_path)
    result = build.build(ref, tmp_path / "mod")
    assert result.summons == len(ref.titans) + len(panel.SUMMON_EXTRAS)
    avatar = _units(tmp_path / "mod")[panel.AVATAR]
    armor = {a.get("type"): a.get("value") for a in avatar.findall("armor")}
    assert armor["Divine"] == "0.1000"  # an armor type the Avatar table does not set keeps its value


def _tech(p: panel.Panel, name: str) -> model.Tech:
    return p.builder.techs[name]


def _drop_effect(p: panel.Panel, name: str, keep: Callable[[Effect], bool]) -> None:
    tech = _tech(p, name)
    tech.effects = [e for e in tech.effects if keep(e)]


def _strip(p: panel.Panel, name: str, subtype: str) -> None:
    _drop_effect(p, name, lambda e: e.subtype != subtype)


def _rewrite(p: panel.Panel, name: str, change: Callable[[Effect], Effect]) -> None:
    tech = _tech(p, name)
    tech.effects = [change(e) for e in tech.effects]


def _with(effect: Effect, key: str, value: str, subtype: str = "") -> Effect:
    """The effect with attribute ``key`` set to ``value`` (only for the Data ``subtype``, when given)."""
    if subtype and effect.subtype != subtype:
        return effect
    return dataclasses.replace(effect, attrs=tuple((k, value if k == key else v) for k, v in effect.attrs))


def _off_repeats_on(p: panel.Panel) -> None:
    """SPCPGodOff gives Hitpoints BasePercent +100 again instead of taking it back."""
    on = [e for e in _tech(p, "SPCPGodOn").effects if e.subtype == "Hitpoints"]
    off = _tech(p, "SPCPGodOff")
    off.effects = [*on, *(e for e in off.effects if e.subtype != "Hitpoints")]


MUTATIONS: list[tuple[Mutation, str]] = [
    (lambda p: _tech(p, "SPCPGodOn").effects.append(model.obtainable("Nope")), "TechStatus target Nope"),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(model.shared_los_all()),
        "all= is allowed only on the SharedLOS of SPCPReveal",
    ),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "status", "OBTAINABLE"), "only SPCPOpen may start OBTAINABLE"),
    (lambda p: setattr(_tech(p, "SPCPOpen"), "status", "ACTIVE"), "only SPCPOpen may start OBTAINABLE"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "research_points", 0.0), "research points below 0.1"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "flags", ("AgeUpgrade",)), "forbidden flag AgeUpgrade"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "flags", ("AgeUpgrade",)), "SPCPGodOn: lacks NeverAutoResearch"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "flags", model.ONCE.flags), "a panel button needs InfiniteTech"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "flags", (*model.BUTTON.flags, "Bogus")), "unknown flag Bogus"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "icon", "nope.png"), "icon nope.png is not a base icon"),
    (lambda p: setattr(_tech(p, "SPCPGodOn"), "label_id", "STR_NOPE"), "string STR_NOPE missing"),
    (lambda p: p.builder.tech("Stray", ("L", "R"), panel.ICON["God"], []), "Stray: the mod's names start with SPCP"),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("MarketReset", 1, "Absolute", player())),
        "SPCPGodOn: Data subtype MarketReset is not allowed",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(Effect("TextOutputAll", text="STR_SPCP_MSG_OPEN")),
        "effect type TextOutputAll is not allowed",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(
            Effect("TextEffectOutput", (("selfMsg", "STR_SPCP_MSG_OPEN"), ("playerMsg", "STR_SPCP_MSG_OPEN")))
        ),
        "SPCPGodOn: effect type TextEffectOutput is not allowed",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(
            Effect("UIAlert", (("selfMsg", "STR_SPCP_MSG_OPEN"), ("target", "All")))
        ),
        "SPCPGodOn: effect type UIAlert is not allowed",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(
            data("Hitpoints", 2, "BasePercent", proto("Unit"), includeally="1")
        ),
        "includeally reaches allies",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(Effect("Power", (("powerplayerrelation", "Enemy"),))),
        "powerplayerrelation Enemy",
    ),
    (lambda p: _tech(p, "SPCPGodOn").effects.append(model.text("STR_SPCP_NOPE")), "string STR_SPCP_NOPE missing"),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(model.create_unit("Nope", panel.SPAWNER)),
        "CreateUnit Nope at AbstractTownCenter does not exist",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(model.create_unit(panel.HERALD, "Nowhere")),
        "CreateUnit SPCPHerald at Nowhere does not exist",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(Effect("Data", (("subtype", "Hitpoints"),))),
        "Hitpoints has no Player, ProtoUnit, techAll or techWithFlag target",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("Hitpoints", 2, "BasePercent", Target("Tech", "X"))),
        "Hitpoints has no Player, ProtoUnit",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("Hitpoints", 2, "BasePercent", proto("Nope"))),
        "Hitpoints target Nope does not exist",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("Cost", 2, "Percent", with_flag("Nope"))),
        "tech flag Nope does not exist",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(
            data("ResearchPoints", 2, "Percent", Target("techAll", attrs=(("excludetypes", "Nope|HeroPromotion"),)))
        ),
        "tech type Nope does not exist",
    ),
    (
        lambda p: _tech(p, "SPCPOpen").effects.append(
            data("ProtoActionAdd", 1, "Assign", proto(panel.AVATAR), protoaction="AreaHeal", unittype="Temple")
        ),
        "ProtoActionAdd copies no known own-units-only area heal",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(
            data("WorkRate", 2, "BasePercent", proto("Unit"), action="Gather", unittype="Nope")
        ),
        "unit type Nope does not exist",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("PopulationCapAddition", 5, "Absolute", proto("Temple"))),
        "SPCPGodOn: Temple gives no population in base data",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(command_add("Nope", 2, 0, panel.SANCTUM)),
        "CommandAdd Nope must name a mod tech on SPCPSanctum",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(command_remove("SPCPGodOn", "TownCenter")),
        "CommandRemove SPCPGodOn must name a mod tech on SPCPSanctum",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(model.enable("Unit")),
        "Enable target Unit is not a unit",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(
            data("ActionEnable", 1, "Absolute", proto("TownCenter"), action="AreaHeal")
        ),
        "ActionEnable may only change the mod's own units, not TownCenter",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("Hitpoints", 2, "Assign", proto("Unit"))),
        "Assign Hitpoints cannot be undone",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("TrainPoints", 0, "Percent", proto("Unit"))),
        "Percent 0 TrainPoints cannot be undone",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(command_add("SPCPGodOff", 2, 1, panel.SANCTUM)),
        "SPCPGodOn: adds SPCPGodOff outside its cell",
    ),
    (lambda p: _strip(p, "SPCPGodOn", "CommandRemove"), "SPCPGodOn: the cells it empties and fills differ"),
    (lambda p: _strip(p, "SPCPGodOn", "CommandRemove"), "SPCPGodOn: swaps buttons but leaves itself on the grid"),
    (lambda p: _strip(p, "SPCPGodOn", "CommandAdd"), "SPCPGodOff: never added to the grid"),
    (lambda p: p.cells.update(SPCPGodOff=(3, 0)), "SPCPGodOff at row 3 column 0 is off the grid"),
    (lambda p: p.cells.update(SPCPGodOff=(2, 6)), "SPCPGodOff at row 2 column 6 is off the grid"),
    (
        lambda p: p.avatar_techs.append((-1, 0, "SPCPSummonGuardian")),
        "SPCPSummonGuardian at row -1 column 0 is off the grid",
    ),
    (
        lambda p: p.avatar_techs.append((1, 0, "SPCPSummonOsiris")),
        r"SPCPSummonOsiris sits on the Avatar's attack-move cell \(1, 0\)",
    ),
    (lambda p: p.avatar_techs.append((0, 0, "SPCPSummonOsiris")), r"Avatar cell \(0, 0\) lists 2 buttons"),
    (lambda p: p.avatar_techs.append((2, 0, "SPCPGodOn")), "SPCPGodOn is not a summon tech"),
    (
        lambda p: setattr(_tech(p, "SPCPSummonNidhogg"), "flags", model.ONCE.flags),
        "SPCPSummonNidhogg: a panel button needs InfiniteTech",
    ),
    (lambda p: p.herald_trains.append((0, 6, panel.SANCTUM)), "SPCPSanctum at row 0 column 6 is off the grid"),
    (lambda p: p.defaults.append("SPCPGodOff"), r"cell \(2, 0\) lists 2 default entries"),
    (lambda p: p.sanctum_trains.append((2, 0, panel.AVATAR)), r"cell \(2, 0\) lists 2 default entries"),
    (lambda p: p.defaults.append(panel.OPEN), "SPCPOpen is not a Sanctum tech"),
    (lambda p: p.sanctum_trains.append((2, 5, "Hoplite")), "Hoplite is not one of the mod's units"),
    (lambda p: p.herald_trains.append((0, 1, "House")), "House is not one of the mod's units"),
    (lambda p: p.summons.update(SPCPSummonGuardian="Nope"), "the Avatar summons Nope, which does not exist"),
    (lambda p: p.town_center.append((2, 3, "Nope")), "Town Center entry Nope is not a mod tech"),
    (lambda p: p.town_center.append((0, 0, panel.OPEN)), r"TownCenter: cell \(0, 0\) is taken in base data"),
    (
        lambda p: p.town_center.append((1, 5, panel.OPEN)),  # Arena of the Gods' Gaia blessing adds a button there
        r"TownCenter: cell \(1, 5\) is taken in base data",
    ),
    (
        lambda p: _strip(p, panel.OPEN, ""),
        "SPCPOpen must make every panel tech, every summon and SPCPSendHerald obtainable",
    ),
    (
        lambda p: _drop_effect(p, panel.OPEN, lambda e: e.text != "SPCPSummonOsiris"),
        "SPCPOpen must make every panel tech, every summon and SPCPSendHerald obtainable",
    ),
    (
        lambda p: _drop_effect(
            p, panel.OPEN, lambda e: not (e.subtype == "Enable" and e.target == proto("SPCPAvatar"))
        ),
        r"SPCPOpen does not enable \['SPCPAvatar'\]",
    ),
    (
        lambda p: _drop_effect(p, panel.OPEN, lambda e: not (e.subtype == "Enable" and e.target == proto("Osiris"))),
        r"SPCPOpen does not enable \['Osiris'\]",
    ),
    (
        lambda p: _drop_effect(p, panel.OPEN, lambda e: e.get("action") != "Gather"),
        "SPCPOpen must switch off every Herald action but Build",
    ),
    (
        lambda p: _tech(p, panel.OPEN).effects.append(
            data("ActionEnable", 0, "Absolute", proto(panel.HERALD), action=panel.HERALD_KEEPS)
        ),
        "SPCPOpen must switch off every Herald action but Build",
    ),
    (_off_repeats_on, "SPCPGodOn > SPCPGodOff: Hitpoints on Unit does not return to its start value"),
    (
        lambda p: _drop_effect(p, "SPCPRainOff", lambda e: e.get("resource") != "Wood"),
        "SPCPRainOn > SPCPRainOff: ResourceTrickleRate resource=Wood on Player does not return to its start value",
    ),
    (
        lambda p: _rewrite(p, "SPCPRainOff", lambda e: _with(e, "amount", "-80.00", "MaximumResourceTrickleRate")),
        "SPCPRainOn > SPCPRainOff: MaximumResourceTrickleRate resource=Food on Player does not return",
    ),
    (
        lambda p: _rewrite(p, "SPCPFastOff", lambda e: _with(e, "relativity", "BasePercent", "TrainPoints")),
        "SPCPFastOn > SPCPFastOff: TrainPoints on Unit does not return to its start value",
    ),
    (
        lambda p: _rewrite(p, "SPCPWarOff", lambda e: _with(e, "amount", "-9.00", "LOS")),
        "SPCPWarOn > SPCPWarOff: LOS on Unit does not return to its start value",
    ),
    (
        lambda p: _rewrite(p, "SPCPWarOff", lambda e: _with(e, "amount", "-2.90", "Damage")),
        "SPCPWarOn > SPCPWarOff: Damage allactions=1 on Building does not return to its start value",
    ),
    (
        lambda p: _rewrite(p, "SPCPAgeOff", lambda e: _with(e, "amount", "99.00", "ResearchPoints")),
        "SPCPAgeOn > SPCPAgeOff: ResearchPoints on AgeUpgrade does not return to its start value",
    ),
    (
        lambda p: _rewrite(p, "SPCPGather10", lambda e: _with(e, "amount", "-7.00", "WorkRate")),
        "SPCPGather1 > SPCPGather2 > SPCPGather5 > SPCPGather10: "
        "WorkRate action=Gather unittype=WoodResource on EconomicUpgraded does not return",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(data("Hitpoints", 3, "Assign", proto("Building"))),
        "SPCPGodOn > SPCPGodOff: Hitpoints on Building does not return to its start value",
    ),
    (
        lambda p: _tech(p, "SPCPGodOn").effects.append(model.create_unit(panel.HERALD, panel.SPAWNER)),
        "SPCPGodOn > SPCPGodOff: CreateUnit unit=SPCPHerald generator=AbstractTownCenter does not return",
    ),
    (
        lambda p: _rewrite(
            p,
            "SPCPGather10",
            lambda e: command_add("SPCPGather2", 1, 0, panel.SANCTUM) if e.get("tech") == "SPCPGather1" else e,
        ),
        "SPCPGather1: clicking through its cell never shows it again",
    ),
]


@pytest.mark.parametrize(("mutate", "message"), MUTATIONS)
def test_validate_catches_rule_breaks(aom_ref: reference.Reference, mutate: Mutation, message: str) -> None:
    p = panel.define(aom_ref)
    units = build.make_units(aom_ref, p)
    build.validate(p, aom_ref, units)  # the real definition passes
    mutate(p)
    with pytest.raises(model.BuildError, match=message):
        build.validate(p, aom_ref, units)


def _add(unit: ET.Element, tag: str, text: str) -> None:
    ET.SubElement(unit, tag).text = text


def _rename_string(unit: ET.Element) -> None:
    for element in unit.iter("displaynameid"):
        element.text = "STR_NOPE"


def _first(unit: ET.Element, tag: str) -> ET.Element:
    element = unit.find(tag)
    assert element is not None
    return element


UNIT_MUTATIONS: list[tuple[int, Callable[[ET.Element], object], str]] = [
    (0, lambda u: u.set("name", "Herald"), "Herald: a new unit needs the SPCP prefix and mergeMode add"),
    (0, lambda u: u.attrib.pop("mergeMode"), "a new unit needs the SPCP prefix and mergeMode add"),
    (0, lambda u: build.add_flags(u, "StartEnabled"), "StartEnabled would enable it for every player"),
    (0, lambda u: build.add_flags(u, "Bogus"), "SPCPHerald: unknown flag Bogus"),
    (0, lambda u: _add(u, "unittype", "MythUnit"), "unit type MythUnit lets the stock AI train it"),
    (0, lambda u: _add(u, "icon", "nope.png"), "icon nope.png is not a base icon"),
    (0, lambda u: _add(u, "train", "Nope"), "trains Nope, which does not exist"),
    (0, _rename_string, "string STR_NOPE missing"),
    (0, lambda u: _first(u, "train").set("column", "1"), "SPCPHerald: its tech and train entries differ"),
    (1, lambda u: _first(u, "tech").set("row", "1"), "SPCPSanctum: its tech and train entries differ"),
    (1, lambda u: u.remove(_first(u, "train")), "SPCPSanctum: its tech and train entries differ"),
    (2, lambda u: _first(u, "tech").set("row", "2"), "SPCPAvatar: its tech and train entries differ"),
    (2, lambda u: _add(u, "train", "TitanCerberus"), "SPCPAvatar: its tech and train entries differ"),
    (2, lambda u: _add(u, "tech", panel.OPEN), "SPCPAvatar: its tech and train entries differ"),
]


@pytest.mark.parametrize(("index", "mutate", "message"), UNIT_MUTATIONS)
def test_validate_checks_the_new_units(
    aom_ref: reference.Reference, index: int, mutate: Callable[[ET.Element], object], message: str
) -> None:
    p = panel.define(aom_ref)
    units = build.make_units(aom_ref, p)
    mutate(units[index])
    with pytest.raises(model.BuildError, match=message):
        build.validate(p, aom_ref, units)


def _heal(ref: reference.Reference, **changes: object) -> reference.Reference:
    key = (panel.HEAL_SOURCE, panel.HEAL_ACTION)
    return dataclasses.replace(ref, actions={key: dataclasses.replace(ref.actions[key], **changes)})


REF_CHANGES: list[tuple[Callable[[reference.Reference], reference.Reference], str]] = [
    (lambda r: _heal(r, include_ally=True), "SPCPOpen: ProtoActionAdd copies no known own-units-only area heal"),
    (lambda r: _heal(r, kind="Attack"), "SPCPOpen: ProtoActionAdd copies no known own-units-only area heal"),
    (lambda r: _heal(r, modify="Damage"), "SPCPOpen: ProtoActionAdd copies no known own-units-only area heal"),
    (
        lambda r: dataclasses.replace(r, popcap={k: v for k, v in r.popcap.items() if k != "Manor"}),
        "SPCPPopOn: Manor gives no population in base data",
    ),
    (
        lambda r: dataclasses.replace(r, tactics={}),
        "the reference lacks the Build action of VillagerGreek's tactics file",
    ),
    (
        lambda r: dataclasses.replace(
            r, hosts={**r.hosts, "CitadelCenter": r.hosts["CitadelCenter"] - {panel.TC_CELL}}
        ),
        r"CitadelCenter: cell \(2, 3\) is taken in base data",
    ),
]


@pytest.mark.parametrize(("change", "message"), REF_CHANGES)
def test_validate_checks_the_reference_facts(
    aom_ref: reference.Reference, change: Callable[[reference.Reference], reference.Reference], message: str
) -> None:
    p = panel.define(aom_ref)
    units = build.make_units(aom_ref, p)
    with pytest.raises(model.BuildError, match=message):
        build.validate(p, change(aom_ref), units)


def test_validate_wants_unique_names(aom_ref: reference.Reference) -> None:
    p = panel.define(aom_ref)
    herald, _sanctum, avatar = build.make_units(aom_ref, p)
    with pytest.raises(model.BuildError, match="names are not unique"):
        build.validate(p, aom_ref, (herald, herald, avatar))
    with pytest.raises(model.BuildError, match="SPCPSanctum is missing"):
        build.validate(p, aom_ref, (herald, herald, avatar))
    avatar.set("name", panel.OPEN)
    with pytest.raises(model.BuildError, match="names are not unique"):
        build.validate(p, aom_ref, (herald, avatar))


def test_units_need_their_templates_and_actions(aom_ref: reference.Reference) -> None:
    without = dataclasses.replace(aom_ref, templates={})
    with pytest.raises(model.BuildError, match="the reference lacks the template unit VillagerGreek"):
        build.make_units(without, panel.define(aom_ref))
    villager = aom_ref.templates["VillagerGreek"]
    stripped = ET.Element(villager.tag, villager.attrib)
    stripped.extend(c for c in villager if c.tag != "protoaction")
    broken = dataclasses.replace(aom_ref, templates={**aom_ref.templates, "VillagerGreek": stripped})
    with pytest.raises(model.BuildError, match="SPCPHerald has no protoaction Build"):
        build.make_units(broken, panel.define(aom_ref))


def test_unit_helpers() -> None:
    unit = ET.fromstring("<unit><flag>Invulnerable</flag></unit>")
    build.add_flags(unit, "Invulnerable", "ForceBuildingData")
    assert [f.text for f in unit.findall("flag")] == ["Invulnerable", "ForceBuildingData"]
    bare = ET.Element("unit")
    build.add_flags(bare, "Invulnerable")
    build.set_child(bare, "los", "9", after="maxhitpoints")  # no anchor: appended
    build.insert_before(bare, "command", [ET.Element("train")])  # no anchor: appended
    assert [c.tag for c in bare] == ["flag", "los", "train"]
