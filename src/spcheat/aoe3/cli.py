"""``spcheat aoe3 ...`` commands: build the mod, refresh the reference data, check a game data dump."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from spcheat.aoe3 import build, checkdump, reference

if TYPE_CHECKING:
    import argparse

REFERENCE = Path("data/aoe3de/reference.xml")
MOD = Path("mods/aoe3de/SPCheatPanel")
"""Default paths, relative to the repository root (where the documented commands run)."""


def register(games: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:  # pyright: ignore[reportPrivateUsage]
    """Add the ``aoe3`` command group."""
    aoe3 = games.add_parser("aoe3", help="Age of Empires III: Definitive Edition")
    commands = aoe3.add_subparsers(dest="command", required=True)

    b = commands.add_parser("build", help="generate the mod's Data folder")
    b.add_argument("--reference", type=Path, default=REFERENCE)
    b.add_argument("--out", type=Path, default=MOD)
    b.set_defaults(func=_build)

    r = commands.add_parser("extract-reference", help="refresh data/aoe3de/reference.xml from a game data dump")
    r.add_argument("--proto", type=Path, required=True, help="protoy.xml written by DebugOutputGameData")
    r.add_argument("--game-build", required=True, help="game version, for example 100.19.18806")
    r.add_argument("--out", type=Path, default=REFERENCE)
    r.set_defaults(func=_extract)

    c = commands.add_parser("check-dump", help="check that the game merged the mod exactly (DebugOutputGameData dump)")
    c.add_argument("--dump", type=Path, required=True, help=r"the dump folder, %%TEMP%%\Age of Empires 3 DE\Data\data")
    c.add_argument("--previous", type=Path, required=True, help="an earlier UTF-8 dump, to notice lost base-game data")
    c.add_argument("--mod", type=Path, default=MOD)
    c.add_argument("--utf8-copy", type=Path, help="also write UTF-8 copies of the dump here (the next --previous)")
    c.set_defaults(func=_check_dump)


def _build(args: argparse.Namespace) -> int:
    result = build.build(reference.load(args.reference), args.out)
    print(
        f"SP Cheat Panel (AoE3 DE): {result.techs} techs, {result.strings} strings, "
        f"{result.treasury_entries} Treasury entries, {result.unlocked_by_open} unlocked by the opener, "
        f"hosts {', '.join(result.hosts)} -> {args.out}"
    )
    return 0


def _extract(args: argparse.Namespace) -> int:
    reference.write(reference.extract(args.proto, args.game_build), args.out)
    print(f"reference written to {args.out}")
    return 0


def _check_dump(args: argparse.Namespace) -> int:
    report = checkdump.check(args.dump, args.mod, args.previous, args.utf8_copy)
    print("\n".join(report.lines()))
    return 1 if report.failures else 0
