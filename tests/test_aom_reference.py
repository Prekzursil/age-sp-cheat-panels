from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import TYPE_CHECKING

import pytest

from spcheat.aom import build, panel, reference
from tests.helpers import ROOT

if TYPE_CHECKING:
    from pathlib import Path

AOM_REFERENCE = ROOT / "data" / "aomr" / "reference.xml"
RES = "resources\\"
TEMPLATES = f"""
<unit name="VillagerGreek">
  <displaynameid>STR_UNIT_VILLAGER_NAME</displaynameid><rollovertextid>STR_UNIT_VILLAGER_LR</rollovertextid>
  <shortrollovertextid>STR_UNIT_VILLAGER_SR</shortrollovertextid><editornameid>STR_UNIT_VILLAGER_EDT</editornameid>
  <icon>{RES}greek\\player_color\\units\\villager_greek_icon.png</icon>
  <trainpoints>17.0000</trainpoints><populationcount>1</populationcount><cost resourcetype="Food">50.0000</cost>
  <carrycapacity resourcetype="Food">15.0000</carrycapacity><sharedbuildlimitunit>VillagerGreek</sharedbuildlimitunit>
  <unittype>Unit</unittype><unittype>AbstractVillager</unittype><unittype>LogicalTypeHandUnitsAttack</unittype>
  <unittype>LogicalTypeValidTraitorTarget</unittype>
  <train row="0" column="0">House</train><flag>CommonCommands</flag><flag>UseSharedBuildLimit</flag>
  <command row="3" column="3">Repair</command><tactics>villager.tactics</tactics>
  <protoaction><name>Gather</name><rate type="WoodResource">1.0</rate></protoaction>
  <protoaction><name>Build</name><rate type="Building">1.000000</rate></protoaction>
</unit>
<unit name="Temple">
  <displaynameid>STR_BLD_TEMPLE_NAME</displaynameid><rollovertextid>STR_BLD_TEMPLE_LR</rollovertextid>
  <shortrollovertextid>STR_BLD_TEMPLE_SR</shortrollovertextid>
  <icon>{RES}shared\\static_color\\buildings\\temple_icon.png</icon>
  <animfile culture="greek">greek\\buildings\\temple\\temple.xml</animfile><buildpoints>40.0000</buildpoints>
  <maxcontained>5</maxcontained><cost resourcetype="Wood">150.0000</cost>
  <initialresource resourcetype="Favor">1.0000</initialresource>
  <unittype>Building</unittype><unittype>AbstractTemple</unittype><unittype>LogicalTypeValidMeteorTarget</unittype>
  <train row="0" column="1">Minotaur</train><tech row="1" column="0">WingedMessenger</tech>
  <flag>PrayableTo</flag><flag>Immoveable</flag><contain>LogicalTypePickable</contain>
  <command row="3" column="0">SetGatherPoint</command><command row="3" column="5">Delete</command>
  <tactics>temple.tactics</tactics><protoaction><name>AreaHeal</name></protoaction>
</unit>
<unit name="SonOfOsiris">
  <displaynameid>STR_UNIT_SON_OF_OSIRIS_NAME</displaynameid><rollovertextid>STR_UNIT_SON_LR</rollovertextid>
  <shortrollovertextid>STR_UNIT_SON_SR</shortrollovertextid>
  <icon>{RES}egyptian\\player_color\\units\\son_of_osiris_icon.png</icon>
  <autoattackrange>18.0000</autoattackrange><initialhitpoints>420.0000</initialhitpoints>
  <maxhitpoints>420.0000</maxhitpoints><maxvelocity>3.6000</maxvelocity><los>20.0000</los>
  <armor type="Hack" value="0.3000" /><armor type="Pierce" value="0.5000" /><armor type="Crush" value="0.9900" />
  <armor type="Divine" value="0.1000" />
  <unittype>Unit</unittype><unittype>Hero</unittype><unittype>AbstractPharaoh</unittype>
  <flag>CommonCommands</flag><tactics>son_of_osiris.tactics</tactics>
  <protoaction><name>LightningAttack</name><rof>3.000000</rof><damage type="Divine">35.00000</damage>
    <maxrange>18.000000</maxrange><numberbounces>4</numberbounces></protoaction>
</unit>
"""
HOSTS = """
<unit name="TownCenter">
  <populationcapaddition>15</populationcapaddition><tactics>town_center.tactics</tactics>
  <train row="0" column="0">VillagerGreek</train><tech row="1" column="0">GoldenApples</tech>
  <command row="3" column="5">Delete</command><train>TitanGate</train><unittype>AbstractTownCenter</unittype>
</unit>
<unit name="VillageCenter"><train row="2" column="2">Hero</train></unit>
<unit name="CitadelCenter"><populationcapaddition>25.0000</populationcapaddition></unit>
<unit name="TitanCerberus">
  <culture>Greek</culture><icon>resources\\greek\\titan.png</icon><unittype>AbstractTitan</unittype>
</unit>
<unit name="TitanKronos"><unittype>AbstractTitan</unittype></unit>
<unit name="Hoplite"><culture>Greek</culture><unittype>HumanSoldier</unittype></unit>
<unit name="SPCPHerald"><populationcapaddition>1</populationcapaddition></unit>
<unit><icon>nameless.png</icon></unit>
<sound name="NotAUnit" />
"""
STORY = """
<tech name="StoryModeGeneral"><effects>
  <effect type="Data" action="Gather" amount="1.5" subtype="WorkRate" unittype="WoodResource" relativity="BasePercent">
    <target type="ProtoUnit">EconomicUpgraded</target></effect>
  <effect type="Data" action="Gather" amount="1.5" subtype="WorkRate" unittype="WoodResource" relativity="BasePercent">
    <target type="ProtoUnit">EconomicUpgraded</target></effect>
  <effect type="Data" action="Gather" amount="1.5" subtype="WorkRate" unittype="GoldResource" relativity="BasePercent">
    <target type="ProtoUnit">EconomicUpgraded</target></effect>
  <effect type="Data" action="Build" amount="1.5" subtype="WorkRate" unittype="Building" relativity="BasePercent">
    <target type="ProtoUnit">EconomicUpgraded</target></effect>
  <effect type="Data" action="Gather" amount="1.5" subtype="WorkRate" unittype="Temple" relativity="BasePercent">
    <target type="ProtoUnit">AbstractInfantry</target></effect>
  <effect type="Data" amount="1.5" subtype="CarryCapacity" resource="Food" relativity="BasePercent">
    <target type="ProtoUnit">EconomicUpgraded</target></effect>
</effects></tech>
"""
HEAL = """<tactics>
  <action><name stringid="STR_ACTION_RANGED">RangedAttack</name><type>Attack</type></action>
  <action><name>AreaHeal</name><active>0</active><type>AutoRangedModify</type><modifytype>HealRate</modifytype></action>
</tactics>"""
VILLAGER = """<tactics>
  <action><name stringid="STR_ACTION_BUILD">Build</name><type>Build</type><rate type="Building">1.0</rate></action>
  <action><name>Gather</name><type>Gather</type></action>
  <action><type>Unnamed</type></action>
  <action><name>HandAttack</name><type>Attack</type></action>
  <tactic>Default<action priority="80">HandAttack</action><action>Build</action></tactic>
</tactics>"""
AOTG = """<techtree>
<tech name="Blessing"><effects>
  <effect type="Data" amount="1.00" subtype="CommandAdd" tech="BlessingTech" row="1" column="5" relativity="Assign">
    <target type="ProtoUnit">AbstractTownCenter</target></effect>
  <effect type="Data" amount="1.00" subtype="CommandAdd" proto="Hoplite" row="2" column="1" relativity="Assign">
    <target type="ProtoUnit">Temple</target></effect>
  <effect type="Data" amount="1.00" subtype="CommandAdd" tech="NoCell" relativity="Assign">
    <target type="ProtoUnit">TownCenter</target></effect>
  <effect type="Data" amount="1.00" subtype="CommandAdd" tech="Everyone" row="0" column="4" relativity="Assign">
    <target type="Player" /></effect>
  <effect type="Data" amount="1.00" subtype="CommandRemove" tech="GoldenApples" relativity="Assign">
    <target type="ProtoUnit">TownCenter</target></effect>
  <effect type="TechStatus" status="obtainable">BlessingTech</effect>
</effects></tech>
<tech name="SPCPOwn"><effects>
  <effect type="Data" amount="1.00" subtype="CommandAdd" tech="SPCPOwn" row="0" column="3" relativity="Assign">
    <target type="ProtoUnit">TownCenter</target></effect>
</effects></tech>
</techtree>"""
"""Like base Arena of the Gods: a blessing adds a button to every Town Center during the game."""
SMALL = reference.Wanted(
    templates=("VillagerGreek", "Temple"),
    hosts=("TownCenter", "VillageCenter"),
    names={"proto": ("TownCenter",), "unittype": ("AbstractTitan",), "icon": (f"{RES}shared\\a.png",)},
    popcap=("TownCenter", "CitadelCenter"),
    actions=(("TownCenter", "AreaHeal"),),
    tactics=("VillagerGreek",),
)


def catalog(wanted: reference.Wanted) -> tuple[str, str]:
    """Units and techs that carry every name ``wanted`` asks for (except the explicit units above)."""
    explicit = {"TownCenter", "VillageCenter", "CitadelCenter"}
    units = "".join(
        f'<unit name="{name}"><populationcapaddition>10</populationcapaddition>'
        + (f"<icon>{RES}summon\\{name}.png</icon>" if name in wanted.summons else "")
        + "</unit>"
        for name in wanted.names.get("proto", ())
        if name not in explicit
    )
    children = [("unittype", n) for n in wanted.names.get("unittype", ())]
    children += [("flag", n) for n in wanted.names.get("unitflag", ())]
    children += [("icon", n) for n in wanted.names.get("icon", ())]
    units += '<unit name="Catalog">' + "".join(f"<{t}>{n}</{t}>" for t, n in children) + "</unit>"
    tech = [("flag", n) for n in wanted.names.get("techflag", ())]
    tech += [("techtype", n) for n in wanted.names.get("techtype", ())]
    techs = '<tech name="Catalog">' + "".join(f"<{t}>{n}</{t}>" for t, n in tech) + "</tech>"
    return units, techs


def game_data(
    root: Path, wanted: reference.Wanted = SMALL, *, story: str = STORY, heal: str = HEAL, units: str = HOSTS
) -> Path:
    """A decoded ``gameplay`` folder with the templates, the hosts and everything ``wanted`` names."""
    gameplay = root / "gameplay"
    (gameplay / "tactics").mkdir(parents=True)
    more_units, more_techs = catalog(wanted)
    proto = f"<proto>{TEMPLATES}{units}{more_units}</proto>"
    (gameplay / "proto.xml").write_text(proto, encoding="utf-8")
    techtree = f'<techtree>{story}{more_techs}<tech name="SPCPOpen"><flag>Volatile</flag></tech></techtree>'
    (gameplay / "techtree.xml").write_text(techtree, encoding="utf-8")
    (gameplay / "aotg_techtree.techtree").write_text(AOTG, encoding="utf-8")
    (gameplay / "tactics" / "town_center.tactics").write_text(heal, encoding="utf-8")
    (gameplay / "tactics" / "villager.tactics").write_text(VILLAGER, encoding="utf-8")
    return gameplay


def full_reference(tmp_path: Path) -> reference.Reference:
    """A reference extracted from synthetic data that satisfies everything the generator wants."""
    path = tmp_path / "reference.xml"
    reference.write(reference.extract(game_data(tmp_path, build.wanted()), "0.0.1", build.wanted()), path)
    return reference.load(path)


@pytest.fixture
def aom_ref() -> reference.Reference:
    return reference.load(AOM_REFERENCE)


def test_extract_reads_every_section(tmp_path: Path) -> None:
    root = reference.extract(game_data(tmp_path), "1.2.3", SMALL)
    assert root.get("game-build") == "1.2.3"
    assert [u.get("name") for u in root.iterfind("templates/unit")] == ["VillagerGreek", "Temple"]
    hosts = {h.get("name"): h.get("free", "").split() for h in root.iterfind("hosts/host")}
    assert hosts["TownCenter"][:3] == ["0,1", "0,2", "0,3"]  # the mod's own SPCPOwn does not count
    for taken in ("0,0", "1,0", "3,5", "1,5"):  # its train, tech and command entries, and the blessing at 1,5
        assert taken not in hosts["TownCenter"]
    assert len(hosts["TownCenter"]) == reference.GRID_ROWS * reference.GRID_COLUMNS - 4
    assert "1,5" in hosts["VillageCenter"]  # not an AbstractTownCenter in this data
    assert len(hosts["VillageCenter"]) == reference.GRID_ROWS * reference.GRID_COLUMNS - 1
    assert [t.text for t in root.iterfind("titans/titan")] == ["TitanCerberus"]
    assert [t.text for t in root.iterfind("gather/target")] == ["WoodResource", "GoldResource"]
    assert {u.get("name"): u.get("value") for u in root.iterfind("popcap/unit")} == {
        "TownCenter": "15",
        "CitadelCenter": "25",
    }
    action = root.find("actions/action")
    assert action is not None
    assert action.attrib == {
        "unit": "TownCenter",
        "name": "AreaHeal",
        "type": "AutoRangedModify",
        "modifytype": "HealRate",
        "includeally": "false",
    }
    villager = root.find("tactics/unit")
    assert villager is not None
    assert villager.attrib == {"name": "VillagerGreek", "actions": "Build Gather HandAttack"}
    titan_icon = f"{RES}greek\\titan.png"
    assert [u.attrib for u in root.iterfind("summons/unit")] == [
        {"name": "TitanCerberus", "culture": "Greek", "icon": titan_icon}
    ]
    assert [(n.get("kind"), n.text) for n in root.iterfind("names/name")] == [
        ("proto", "TownCenter"),
        ("unittype", "AbstractTitan"),
        ("icon", f"{RES}shared\\a.png"),
        ("icon", titan_icon),  # a summon's icon is a base icon by construction
    ]


def test_write_then_load_round_trips(tmp_path: Path) -> None:
    out = tmp_path / "sub" / "reference.xml"
    reference.write(reference.extract(game_data(tmp_path), "1.2.3", SMALL), out)
    assert out.read_bytes().startswith(b'<?xml version="1.0" encoding="utf-8"?>\n<aomr-reference')
    assert b"\r\n" not in out.read_bytes()
    ref = reference.load(out)
    assert ref.game_build == "1.2.3"
    assert set(ref.templates) == {"VillagerGreek", "Temple"}
    assert (2, 3) in ref.hosts["TownCenter"]
    assert (1, 0) not in ref.hosts["TownCenter"]
    assert (1, 5) not in ref.hosts["TownCenter"]
    assert ref.titans == ("TitanCerberus",)
    assert ref.summons == {"TitanCerberus": reference.Summon("Greek", f"{RES}greek\\titan.png")}
    assert ref.gather == ("WoodResource", "GoldResource")
    assert ref.popcap == {"TownCenter": 15.0, "CitadelCenter": 25.0}
    assert ref.actions[("TownCenter", "AreaHeal")] == reference.Action(
        "TownCenter", "AreaHeal", "AutoRangedModify", "HealRate", include_ally=False
    )
    assert ref.tactics == {"VillagerGreek": ("Build", "Gather", "HandAttack")}
    assert ref.known("proto", "TownCenter")
    assert not ref.known("proto", "VillageCenter")
    assert not ref.known("no such kind", "TownCenter")


def test_extract_records_an_ally_heal(tmp_path: Path) -> None:
    ally = HEAL.replace("<modifytype>", "<includeally>1</includeally><modifytype>")
    root = reference.extract(game_data(tmp_path, heal=ally), "1", SMALL)
    assert root.find("actions/action[@includeally='true']") is not None


@pytest.mark.parametrize(
    ("wanted", "message"),
    [
        (reference.Wanted(("Nope",), (), {}, (), ()), r"lacks the template units \['Nope'\]"),
        (reference.Wanted((), ("Nope",), {}, (), ()), r"lacks the host units \['Nope'\]"),
        (reference.Wanted((), (), {}, ("VillageCenter", "Nope"), ()), r"population buildings \['Nope', 'Vill"),
        (reference.Wanted((), (), {}, (), (("Nope", "AreaHeal"),)), "lacks the action source units"),
        (reference.Wanted((), (), {}, (), (("Temple", "AreaHeal"),)), "tactics file .*temple.tactics not found"),
        (reference.Wanted((), (), {}, (), (("Hoplite", "AreaHeal"),)), "Hoplite: tactics file"),
        (reference.Wanted((), (), {}, (), (("TownCenter", "Nope"),)), "town_center.tactics has no action Nope"),
        (reference.Wanted((), (), {}, (), (), ("Nope",)), r"lacks the tactics units \['Nope'\]"),
        (reference.Wanted((), (), {}, (), (), ("Temple",)), "Temple: tactics file .*temple.tactics not found"),
        (reference.Wanted((), (), {"icon": ("x.png",)}, (), ()), r"lacks the icon names \['x.png'\]"),
        (reference.Wanted((), (), {}, (), (), (), ("Nope",)), r"lacks the summoned units \['Nope'\]"),
        (reference.Wanted((), (), {}, (), (), (), ("Hoplite",)), r"lacks an icon for the summoned units \['Hoplite'\]"),
    ],
)
def test_extract_reports_missing_data(tmp_path: Path, wanted: reference.Wanted, message: str) -> None:
    with pytest.raises(reference.ReferenceDataError, match=message):
        reference.extract(game_data(tmp_path), "1", wanted)


def test_extract_needs_titans_and_story_mode(tmp_path: Path) -> None:
    empty = reference.Wanted((), (), {}, (), ())
    with pytest.raises(reference.ReferenceDataError, match="lacks playable Titans"):
        reference.extract(game_data(tmp_path / "a", units=""), "1", empty)
    with pytest.raises(reference.ReferenceDataError, match="lacks the tech StoryModeGeneral"):
        reference.extract(game_data(tmp_path / "b", story=""), "1", empty)
    no_gather = '<tech name="StoryModeGeneral"><effects /></tech>'
    with pytest.raises(reference.ReferenceDataError, match="has no Gather work rate effects"):
        reference.extract(game_data(tmp_path / "c", story=no_gather), "1", empty)


def test_base_records_skip_the_mod_and_other_tags() -> None:
    root = ET.fromstring('<proto><unit name="A"/><unit name="SPCPHerald"/><unit/><sound name="B"/></proto>')
    assert list(reference.base_records(root, "unit")) == ["A"]


def test_free_cells_ignore_off_grid_entries() -> None:
    unit = ET.fromstring('<unit><train row="255" column="255">Wall</train><train>Gate</train></unit>')
    assert reference.used_cells(unit) == {(255, 255)}
    assert len(reference.free_cells(unit)) == reference.GRID_ROWS * reference.GRID_COLUMNS


def test_added_cells_follow_the_unit_types() -> None:
    effects = list(ET.fromstring(AOTG).iter("effect"))
    town_center = ET.fromstring('<unit name="TownCenter"><unittype>AbstractTownCenter</unittype></unit>')
    assert reference.added_cells(town_center, effects) == {(1, 5), (0, 3)}  # base_records skips SPCPOwn, not this
    assert reference.added_cells(ET.fromstring('<unit name="Temple" />'), effects) == {(2, 1)}
    assert reference.added_cells(ET.fromstring('<unit name="Hoplite" />'), effects) == set()


def test_load_rejects_other_files(tmp_path: Path) -> None:
    path = tmp_path / "other.xml"
    path.write_text("<proto/>", encoding="utf-8")
    with pytest.raises(reference.ReferenceDataError, match="is not an aomr-reference file"):
        reference.load(path)


def test_the_build_wanted_list_extracts_from_synthetic_data(tmp_path: Path) -> None:
    ref = full_reference(tmp_path)
    assert ref.titans == ("TitanCerberus",)
    assert list(ref.summons) == ["TitanCerberus", *panel.SUMMON_EXTRAS]
    assert all(ref.known("icon", icon) for icon in build.wanted().names["icon"])
    assert all(ref.known("icon", summon.icon) for summon in ref.summons.values())


def test_committed_reference_is_complete(aom_ref: reference.Reference) -> None:
    assert aom_ref.game_build == "100.19.18883"
    assert set(aom_ref.templates) == set(panel.TEMPLATES.values())
    assert aom_ref.titans == (
        "TitanCerberus",
        "TitanBird",
        "TitanYmir",
        "TitanAtlantean",
        "TitanXingTian",
        "TitanYamataNoOrochi",
        "TitanCipactli",
    )
    assert aom_ref.gather == (
        "WoodResource",
        "AbstractFarm",
        "Huntable",
        "Herdable",
        "NonConvertableHerdable",
        "WildCrops",
        "GoldResource",
        "AbstractTemple",
    )
    assert list(aom_ref.summons) == [*aom_ref.titans, *panel.SUMMON_EXTRAS]
    assert [aom_ref.summons[t].culture for t in aom_ref.titans] == [
        "Greek",
        "Egyptian",
        "Norse",
        "Atlantean",
        "Chinese",
        "Japanese",
        "Aztec",
    ]
    assert all(aom_ref.known("icon", summon.icon) for summon in aom_ref.summons.values())
    for host in ("TownCenter", "VillageCenter", "CitadelCenter"):
        assert (2, 3) in aom_ref.hosts[host]
        assert (1, 5) not in aom_ref.hosts[host]  # Arena of the Gods' Gaia blessing adds its button there
    assert aom_ref.popcap == {"TownCenter": 15.0, "CitadelCenter": 25.0, "House": 10.0, "Manor": 20.0}
    heal = aom_ref.actions[("TownCenter", "AreaHeal")]
    assert (heal.kind, heal.modify, heal.include_ally) == ("AutoRangedModify", "HealRate", False)
    assert aom_ref.tactics["VillagerGreek"] == (
        "Build",
        "Repair",
        "RangedAttack",
        "Hunting",
        "Gather",
        "NoWork",
        "HandAttack",
        "ChopAttack",
        "SmartDropsite",
    )
    for kind, names in build.wanted().names.items():
        assert all(aom_ref.known(kind, name) for name in names), kind
