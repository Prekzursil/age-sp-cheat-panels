from __future__ import annotations

import runpy
import shutil
from typing import TYPE_CHECKING

import pytest

from spcheat import cli
from tests.helpers import AOE3_REFERENCE
from tests.test_aoe3_checkdump import make_dumps

if TYPE_CHECKING:
    from pathlib import Path


def test_build_and_extract_reference(tmp_path: Path, tiny_proto_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["aoe3", "build", "--reference", str(AOE3_REFERENCE), "--out", str(tmp_path / "mod")]) == 0
    assert (tmp_path / "mod" / "Data" / "techtreemods.xml").is_file()
    assert "SP Cheat Panel (AoE3 DE):" in capsys.readouterr().out
    out = tmp_path / "ref.xml"
    args = ["aoe3", "extract-reference", "--proto", str(tiny_proto_file), "--game-build", "9.9", "--out", str(out)]
    assert cli.main(args) == 0
    assert out.read_text(encoding="utf-8").count('game-build="9.9"') == 1


def test_check_dump_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mod = tmp_path / "mod"
    cli.main(["aoe3", "build", "--reference", str(AOE3_REFERENCE), "--out", str(mod)])
    raw, previous = make_dumps(mod, tmp_path)
    args = ["aoe3", "check-dump", "--dump", str(raw), "--previous", str(previous), "--mod", str(mod)]
    assert cli.main([*args, "--utf8-copy", str(tmp_path / "copy")]) == 0
    assert capsys.readouterr().out.rstrip().endswith("RESULT: PASS")
    shutil.rmtree(raw / "strings")
    assert cli.main(args) == 1


def test_module_entry_point(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["spcheat", "--help"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("spcheat", run_name="__main__")
    assert exc.value.code == 0
