from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from spcheat import cli
from spcheat.aom import build, reference
from spcheat.aom import cli as aom_cli
from tests.test_aom_reference import AOM_REFERENCE, game_data

if TYPE_CHECKING:
    from pathlib import Path


def test_build_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "mod"
    assert cli.main(["aom", "build", "--reference", str(AOM_REFERENCE), "--out", str(out)]) == 0
    assert (out / "game" / "data" / "gameplay" / "techtree_mods.xml").is_file()
    printed = capsys.readouterr().out
    assert "SP Cheat Panel Myth (AoM Retold): 51 techs" in printed
    assert "Town Center button on TownCenter, VillageCenter, CitadelCenter" in printed


def test_extract_reference_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    data = game_data(tmp_path, build.wanted())
    out = tmp_path / "ref.xml"
    args = ["aom", "extract-reference", "--data", str(data), "--game-build", "9.9", "--out", str(out)]
    assert cli.main(args) == 0
    assert reference.load(out).game_build == "9.9"
    assert f"reference written to {out}" in capsys.readouterr().out


def test_defaults_point_into_the_repository() -> None:
    assert aom_cli.REFERENCE.as_posix() == "data/aomr/reference.xml"
    assert aom_cli.MOD.as_posix() == "mods/aomr/SPCheatPanelMyth"


def test_aom_needs_a_command(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        cli.main(["aom"])
    assert "build" in capsys.readouterr().err
