"""Shared test data."""

from __future__ import annotations

import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AOE3_REFERENCE = ROOT / "data" / "aoe3de" / "reference.xml"
AOE3_MOD = ROOT / "mods" / "aoe3de" / "SPCheatPanel"


def tiny_proto(extra_units: str = "") -> str:
    """A protoy.xml with just the three template units, a Town Center and a few population entries."""
    return textwrap.dedent(
        f"""\
        <?xml version="1.0" encoding="utf-8"?>
        <proto version="4">
          <unit id="1" name="ypArsenalWagon">
            <dbid>1</dbid><unittype>Unit</unittype><unittype>HasBountyValue</unittype>
            <flag>UseSharedBuildLimit</flag><flag>Invulnerable</flag>
            <cost resourcetype="Wood">100.0000</cost><bounty>10</bounty>
            <sharedbuildlimitunit>ypArsenalAsian</sharedbuildlimitunit>
            <train row="0" page="0" column="0">ypArsenalAsian</train>
            <protoaction><name>Build</name><rate type="ypArsenalAsian">1.000000</rate></protoaction>
          </unit>
          <unit id="2" name="ypArsenalAsian">
            <dbid>2</dbid><unittype>Building</unittype><unittype>MilitaryBuilding</unittype>
            <unittype>AbstractTownCenterAttack</unittype><animfile>arsenal.xml</animfile><icon>a.png</icon>
            <tech row="0" page="2" column="0">SomeTech</tech>
          </unit>
          <unit id="3" name="deSPCGreatBank">
            <animfile>bank.xml</animfile><icon>bank.png</icon><portraiticon>bank_p.png</portraiticon>
            <placementfile>bank_place.xml</placementfile><obstructionradiusx>3.5</obstructionradiusx>
            <obstructionradiusz>3.5</obstructionradiusz>
          </unit>
          <unit id="12" name="Explorer"><maxhitpoints>400</maxhitpoints><unittype>Hero</unittype></unit>
          <unit id="13" name="dePadre"><tactics>padre.tactics</tactics></unit>
          <unit id="4" name="TownCenter"><unittype>Building</unittype></unit>
          <unit id="5" name="Settler"><unittype>Unit</unittype><populationcount>1.0000</populationcount></unit>
          <unit id="6" name="Musketeer"><unittype>Unit</unittype><populationcount>1</populationcount></unit>
          <unit id="7" name="Cannon"><unittype>Unit</unittype><populationcount>4.0000</populationcount></unit>
          <unit id="8" name="Sheep"><unittype>Unit</unittype><populationcount>0</populationcount></unit>
          <unit id="9" name="Wagon"><unittype>Unit</unittype></unit>
          <unit id="10" name="House"><unittype>Building</unittype><populationcount>2</populationcount></unit>
          <unit id="11" name="spcpWagon"><unittype>Unit</unittype><populationcount>1</populationcount></unit>
          {extra_units}
        </proto>
        """
    )
