r"""Check that the game merged the mod exactly, using a ``DebugOutputGameData`` dump.

With ``DebugOutputGameData`` in ``Startup\\user.cfg`` the game writes the merged data (base game plus enabled mods) as
UTF-16 XML to ``%TEMP%\\Age of Empires 3 DE\\Data\\data``. This module compares that dump with the mod's own files and
with an earlier dump (so a base-game tech or unit that silently disappeared is noticed too).
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from spcheat.aoe3.panel import OPEN

if TYPE_CHECKING:
    from pathlib import Path

ENCODING_DECLARATION = re.compile(r"""encoding=(["'])utf-?16(le|be)?\1""", re.IGNORECASE)
UTF16_BOMS = (b"\xff\xfe", b"\xfe\xff")


@dataclass
class Report:
    """Results of every check, in order."""

    results: list[tuple[bool, str]] = field(default_factory=list)

    def check(self, message: str, *, passed: bool) -> None:
        """Record one check."""
        self.results.append((passed, message))

    @property
    def failures(self) -> list[str]:
        """Messages of the failed checks."""
        return [m for ok, m in self.results if not ok]

    def lines(self) -> list[str]:
        """Printable lines plus a final verdict."""
        out = [("ok   " if ok else "FAIL ") + m for ok, m in self.results]
        out.append("RESULT: " + ("PASS" if not self.failures else f"{len(self.failures)} FAILED"))
        return out


def read_dump_text(path: Path) -> str:
    """Decode a dump file (UTF-16 with BOM as the game writes it, or UTF-8) and fix its encoding declaration."""
    raw = path.read_bytes()
    decoded = raw.decode("utf-16") if raw[:2] in UTF16_BOMS else raw.decode("utf-8-sig")
    return ENCODING_DECLARATION.sub('encoding="utf-8"', decoded, count=1)


def load_dump(raw_dir: Path, name: str, utf8_dir: Path | None = None) -> ET.Element:
    """Parse one dump file; optionally keep a UTF-8 copy (useful as the next run's ``previous`` dump)."""
    text = read_dump_text(raw_dir / name)
    if utf8_dir is not None:
        target = utf8_dir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    return ET.fromstring(text.encode("utf-8"))


def _low(value: str) -> str:
    return value.lower()


def field_text(el: ET.Element, tag: str) -> str | None:
    """Stripped text of the first child ``tag`` (case-insensitive), or None."""
    child = next((c for c in el if _low(c.tag) == tag), None)
    return (child.text or "").strip() if child is not None else None


def normalized_effects(tech: ET.Element) -> list[tuple[object, ...]]:
    """Comparable form of a tech's effects (attribute case and number formatting ignored)."""
    result: list[tuple[object, ...]] = []
    for effect in tech.iter():
        if _low(effect.tag) != "effect":
            continue
        a = {_low(k): v for k, v in effect.attrib.items()}
        target = next((c for c in effect if _low(c.tag) == "target"), None)
        result.append(
            (
                a.get("type"),
                a.get("subtype"),
                round(float(a["amount"]), 2) if "amount" in a else None,
                a.get("relativity"),
                _low(a.get("status", "")),
                a.get("resource"),
                a.get("unittype"),
                _low(a.get("deactivate", "")),
                a.get("all"),
                target.get("type") if target is not None else None,
                (target.text or "").strip() if target is not None else None,
                (effect.text or "").strip(),
            )
        )
    return result


def _flags(el: ET.Element) -> list[str]:
    return sorted(_low(f.text or "") for f in el if _low(f.tag) == "flag")


def _check_techs(report: Report, mod_dir: Path, techtree: ET.Element, previous: ET.Element) -> None:
    mod = {
        t.get("name", ""): t for t in ET.parse(mod_dir / "Data" / "techtreemods.xml").getroot() if _low(t.tag) == "tech"
    }
    merged = {t.get("name", ""): t for t in techtree if _low(t.tag) == "tech"}
    before = {t.get("name", "") for t in previous if _low(t.tag) == "tech"}
    report.check(f"all {len(mod)} mod techs merged", passed=all(n in merged for n in mod))
    lost = sorted(n for n in before if n not in merged and not n.startswith("spc"))
    report.check(f"no base-game tech lost ({len(merged)} techs now, {len(before)} before) {lost[:5]}", passed=not lost)
    bad: list[str] = []
    for name, m in mod.items():
        d = merged.get(name)
        if d is None:
            continue
        for tag in ("status", "researchpoints", "displaynameid", "rollovertextid", "icon"):
            mv, dv = field_text(m, tag), field_text(d, tag)
            if tag == "researchpoints":
                mv, dv = str(float(mv or "nan")), str(float(dv or "nan"))
            if _low(str(mv)) != _low(str(dv)):
                bad.append(f"{name}.{tag}: mod {mv} dump {dv}")
        if _flags(m) != _flags(d):
            bad.append(f"{name}.flags: mod {_flags(m)} dump {_flags(d)}")
        if normalized_effects(m) != normalized_effects(d):
            bad.append(f"{name}.effects differ")
    details = "".join("\n     " + b for b in bad[:6])
    report.check("every merged tech equals its mod definition" + details, passed=not bad)
    obtainable = sorted(n for n in mod if _low(field_text(merged.get(n, mod[n]), "status") or "") == "obtainable")
    report.check(f"only {OPEN} starts OBTAINABLE: {obtainable}", passed=obtainable == [OPEN])


def _check_protos(report: Report, mod_dir: Path, proto: ET.Element, previous: ET.Element) -> None:
    mod = ET.parse(mod_dir / "Data" / "protomods.xml").getroot()
    merged = {u.get("name", ""): u for u in proto if _low(u.tag) == "unit"}
    before = {u.get("name", "") for u in previous if _low(u.tag) == "unit"}
    lost = sorted(n for n in before if n not in merged)
    report.check(f"no base-game unit lost ({len(merged)} units now, {len(before)} before) {lost[:5]}", passed=not lost)
    for unit in mod:
        name = unit.get("name", "")
        d = merged.get(name)
        if d is None:
            report.check(f"{name} present in the merged data", passed=False)
            continue
        want = [
            (c.get("page"), c.get("column"), (c.text or "").strip()) for c in unit if _low(c.tag) in ("tech", "train")
        ]
        have = {(c.get("page"), c.get("column"), (c.text or "").strip()) for c in d if _low(c.tag) in ("tech", "train")}
        missing = [w for w in want if w not in have]
        if unit.get("id") is not None:  # a new unit: the engine assigns id/dbid; flags and unit types must survive
            same_flags = _flags(unit) == _flags(d)
            same_types = sorted(t.text or "" for t in unit if _low(t.tag) == "unittype") == sorted(
                t.text or "" for t in d if _low(t.tag) == "unittype"
            )
            report.check(
                f"{name}: new unit merged (id={d.get('id')}, flags {'same' if same_flags else 'DIFFER'}, "
                f"unit types {'same' if same_types else 'DIFFER'})",
                passed=d.get("id") is not None and same_flags and same_types,
            )
        merged_entries = f"{name}: {len(want) - len(missing)}/{len(want)} panel entries merged {missing[:4]}"
        report.check(merged_entries, passed=not missing)


def _check_strings(report: Report, mod_dir: Path, raw_dir: Path, utf8_dir: Path | None) -> None:
    path = mod_dir / "Data" / "strings" / "English" / "stringmods.xml"
    wanted = {s.get("_locID", ""): s.text or "" for s in ET.parse(path).getroot().iter() if _low(s.tag) == "string"}
    found: dict[str, str] = {}
    for f in sorted(raw_dir.rglob("*.xml")):
        if "string" not in _low(f.name):
            continue
        root = load_dump(raw_dir, f.relative_to(raw_dir).as_posix(), utf8_dir)
        for s in root.iter():
            loc_id = {_low(k): v for k, v in s.attrib.items()}.get("_locid")
            if _low(s.tag) == "string" and loc_id in wanted:
                found[loc_id] = s.text or ""
    report.check(f"strings merged: {len(found)}/{len(wanted)}", passed=len(found) == len(wanted))
    wrong = sorted(k for k in found if found[k] != wanted[k])
    report.check(f"merged strings equal the mod text {wrong[:3]}", passed=not wrong)


def check(raw_dir: Path, mod_dir: Path, previous_dir: Path, utf8_dir: Path | None = None) -> Report:
    """Run every check of a dump against the mod and an earlier (UTF-8) dump."""
    report = Report()
    techtree = load_dump(raw_dir, "techtreey.xml", utf8_dir)
    proto = load_dump(raw_dir, "protoy.xml", utf8_dir)
    _check_techs(report, mod_dir, techtree, ET.parse(previous_dir / "techtreey.xml").getroot())
    _check_protos(report, mod_dir, proto, ET.parse(previous_dir / "protoy.xml").getroot())
    _check_strings(report, mod_dir, raw_dir, utf8_dir)
    return report
