from __future__ import annotations

import struct
import zlib
from typing import TYPE_CHECKING

import pytest

from spcheat import cli, package

if TYPE_CHECKING:
    from pathlib import Path


def png(width: int, height: int, *, padding: int = 0) -> bytes:
    """A minimal valid RGB PNG of the given size (black), optionally padded with a large ancillary chunk."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    raw = b"".join(b"\x00" + b"\x00" * width * 3 for _ in range(height))
    body = chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw))
    if padding:
        body += chunk(b"tEXt", b"pad\x00" + b"x" * padding)
    return package.PNG_SIGNATURE + body + chunk(b"IEND", b"")


def make_mod(root: Path, files: dict[str, bytes]) -> Path:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return root


def test_png_size_reads_the_header() -> None:
    assert package.png_size(png(16, 9)) == (16, 9, 2)
    assert package.png_size(b"GIF89a") is None
    assert package.png_size(package.PNG_SIGNATURE + b"\x00\x00\x00\x0dIHDX") is None


def test_a_clean_aoe3_mod_is_ready(tmp_path: Path) -> None:
    mod = make_mod(tmp_path, {"Data/techtreemods.xml": b"<x/>", "thumbnail.png": png(32, 18), "info.json": b"{}"})
    report = package.check(mod, "aoe3", "Single-player cheat panel. Plain text, no markup.")
    assert report.ok
    assert report.uploaded == ["Data/techtreemods.xml"]


def test_non_game_files_are_reported(tmp_path: Path) -> None:
    mod = make_mod(
        tmp_path,
        {
            "Data/a.xml": b"<x/>",
            "README.txt": b"hi",
            "tools/build.py": b"",
            "LICENSE": b"",
            "thumbnail.png": png(32, 18),
        },
    )
    problems = package.check(mod, "aoe3").problems
    assert "README.txt: .txt is not a game file type for aoe3" in problems
    assert "tools/build.py: .py is not a game file type for aoe3" in problems
    assert "LICENSE: no extension is not a game file type for aoe3" in problems


def test_aom_allows_string_tables_and_icons(tmp_path: Path) -> None:
    files = {
        "game/data/gameplay/proto_mods.xml": b"<x/>",
        "game/data/strings/English/stringmods.txt": b"ID = x",
        "game/ui_myth/resources/spcp/icon.png": png(4, 4),
        "thumbnail.png": png(32, 18),
    }
    assert package.check(make_mod(tmp_path, files), "aom").ok


@pytest.mark.parametrize(
    ("thumbnail", "message"),
    [
        (b"not a png", "thumbnail.png is not a PNG file"),
        (png(651, 804), "thumbnail.png is 651x804; use a 16:9 image"),
        (png(1952, 1098), "thumbnail.png is 1952 pixels wide"),
        (png(32, 18, padding=package.THUMBNAIL_MAX_BYTES), "keep it under"),
    ],
    ids=["not-a-png", "portrait", "too-wide", "too-big"],
)
def test_thumbnail_problems(tmp_path: Path, thumbnail: bytes, message: str) -> None:
    mod = make_mod(tmp_path, {"Data/a.xml": b"<x/>", "thumbnail.png": thumbnail})
    assert any(message in p for p in package.check(mod, "aoe3").problems)


def test_missing_thumbnail_and_empty_folder(tmp_path: Path) -> None:
    assert (
        "thumbnail.png is missing (the publish dialog asks for one)"
        in package.check(make_mod(tmp_path / "a", {"Data/a.xml": b"<x/>"}), "aoe3").problems
    )
    empty = tmp_path / "empty"
    empty.mkdir()
    assert any("has no files" in p for p in package.check(empty, "aoe3").problems)


def test_description_rules() -> None:
    assert package.check_description("fine") == []
    long_text = "x" * (package.DESCRIPTION_MAX + 1)
    assert package.check_description(long_text) == ["description has 501 characters; the dialog takes 500"]
    assert package.check_description('a <b> = "c"') == ['description contains "<=>; use plain text']


def test_check_package_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mod = make_mod(tmp_path / "mod", {"Data/a.xml": b"<x/>", "thumbnail.png": png(32, 18)})
    description = tmp_path / "description.txt"
    description.write_text("Plain description.\n", encoding="utf-8")
    assert cli.main(["check-package", str(mod), "--game", "aoe3", "--description", str(description)]) == 0
    assert "RESULT: ready to publish" in capsys.readouterr().out
    (mod / "README.txt").write_text("x", encoding="utf-8")
    assert cli.main(["check-package", str(mod), "--game", "aoe3"]) == 1
    assert "PROBLEM README.txt" in capsys.readouterr().out
