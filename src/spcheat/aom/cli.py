"""``spcheat aom ...`` commands: build the mod, refresh the reference data from the game's base data."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from spcheat.aom import build, reference

if TYPE_CHECKING:
    import argparse

REFERENCE = Path("data/aomr/reference.xml")
MOD = Path("mods/aomr/SPCheatPanelMyth")
"""Default paths, relative to the repository root (where the documented commands run)."""


def register(games: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:  # pyright: ignore[reportPrivateUsage]
    """Add the ``aom`` command group."""
    aom = games.add_parser("aom", help="Age of Mythology: Retold")
    commands = aom.add_subparsers(dest="command", required=True)

    b = commands.add_parser("build", help="generate the mod folder")
    b.add_argument("--reference", type=Path, default=REFERENCE)
    b.add_argument("--out", type=Path, default=MOD)
    b.set_defaults(func=_build)

    r = commands.add_parser("extract-reference", help="refresh data/aomr/reference.xml from the game's base data")
    r.add_argument(
        "--data",
        type=Path,
        required=True,
        help=r"the game's game\data\gameplay folder decoded to XML (proto.xml, techtree.xml, *.techtree, tactics\)",
    )
    r.add_argument("--game-build", required=True, help="game version, for example 100.19.18883")
    r.add_argument("--out", type=Path, default=REFERENCE)
    r.set_defaults(func=_extract)


def _build(args: argparse.Namespace) -> int:
    result = build.build(reference.load(args.reference), args.out)
    print(
        f"SP Cheat Panel Myth (AoM Retold): {result.techs} techs, {result.strings} strings, "
        f"{result.sanctum_buttons} Sanctum buttons, {result.summons} Avatar summons, "
        f"Town Center button on {', '.join(result.hosts)} -> {args.out}"
    )
    return 0


def _extract(args: argparse.Namespace) -> int:
    reference.write(reference.extract(args.data, args.game_build, build.wanted()), args.out)
    print(f"reference written to {args.out}")
    return 0
