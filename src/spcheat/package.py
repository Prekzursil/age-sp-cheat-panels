"""Pre-publish check of a mod folder: only game files, a usable thumbnail, a description the in-game dialog accepts.

Why: the in-game "Publish" zips every file in the mod folder except ``thumbnail.png`` and ``info.json`` and the mod
service rejects packages that hold non-game files (the AoE3 "Unable to publish mod - error code: 5" of 2026-12-07 came
from a folder that also held Python tools and a README). The dialog's description box takes at most 500 characters.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

NOT_UPLOADED = frozenset({"thumbnail.png", "info.json"})
"""Files the game keeps out of the upload zip."""
GAME_FILES = {
    "aoe3": frozenset({".xml", ".xmb"}),
    "aom": frozenset({".xml", ".xmb", ".txt", ".tactics", ".abilities", ".godpowers", ".png", ".xs"}),
}
"""File types a data mod of each game may contain (AoM ships icons as PNG and string tables as .txt)."""
THUMBNAIL_MAX_BYTES = 512_000
THUMBNAIL_MAX_WIDTH = 1920
DESCRIPTION_MAX = 500
DESCRIPTION_FORBIDDEN = '<>%\\="'
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
WIDE = (16, 9)


@dataclass
class PackageReport:
    """Problems found in a mod folder; empty means ready to publish."""

    problems: list[str] = field(default_factory=list)
    uploaded: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True when nothing blocks publishing."""
        return not self.problems


def png_size(data: bytes) -> tuple[int, int, int] | None:
    """(width, height, colour type) of a PNG, or None if ``data`` is not a PNG."""
    if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height, data[25]


def _check_thumbnail(path: Path, report: PackageReport) -> None:
    data = path.read_bytes()
    size = png_size(data)
    if size is None:
        report.problems.append("thumbnail.png is not a PNG file")
        return
    width, height, _colour = size
    if width * WIDE[1] != height * WIDE[0]:
        report.problems.append(f"thumbnail.png is {width}x{height}; use a 16:9 image (for example 960x540)")
    if width > THUMBNAIL_MAX_WIDTH:
        report.problems.append(f"thumbnail.png is {width} pixels wide; use at most {THUMBNAIL_MAX_WIDTH}")
    if len(data) > THUMBNAIL_MAX_BYTES:
        report.problems.append(f"thumbnail.png is {len(data):,} bytes; keep it under {THUMBNAIL_MAX_BYTES:,}")


def check_description(text: str) -> list[str]:
    """Problems with a description for the in-game publish dialog."""
    problems: list[str] = []
    if len(text) > DESCRIPTION_MAX:
        problems.append(f"description has {len(text)} characters; the dialog takes {DESCRIPTION_MAX}")
    bad = sorted({c for c in text if c in DESCRIPTION_FORBIDDEN})
    if bad:
        problems.append(f"description contains {''.join(bad)}; use plain text")
    return problems


def check(mod_dir: Path, game: str, description: str | None = None) -> PackageReport:
    """Check ``mod_dir`` (the folder that goes into the game's local mods folder) for ``game``."""
    report = PackageReport()
    allowed = GAME_FILES[game]
    files = sorted(p for p in mod_dir.rglob("*") if p.is_file())
    if not files:
        report.problems.append(f"{mod_dir} has no files")
    for path in files:
        rel = path.relative_to(mod_dir).as_posix()
        if rel in NOT_UPLOADED:
            continue
        report.uploaded.append(rel)
        if path.suffix.lower() not in allowed:
            report.problems.append(f"{rel}: {path.suffix or 'no extension'} is not a game file type for {game}")
    thumbnail = mod_dir / "thumbnail.png"
    if thumbnail.is_file():
        _check_thumbnail(thumbnail, report)
    else:
        report.problems.append("thumbnail.png is missing (the publish dialog asks for one)")
    if description is not None:
        report.problems += check_description(description)
    return report
