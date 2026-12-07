"""Command line: ``spcheat <game> <command>`` plus ``spcheat check-package``."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from spcheat import package
from spcheat.aoe3 import cli as aoe3_cli
from spcheat.aom import cli as aom_cli

if TYPE_CHECKING:
    from collections.abc import Sequence


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="spcheat", description=__doc__)
    commands = parser.add_subparsers(dest="game", required=True)
    aoe3_cli.register(commands)
    aom_cli.register(commands)
    p = commands.add_parser("check-package", help="check a mod folder before publishing it in game")
    p.add_argument("mod", type=Path, help="the mod folder (what goes into mods\\local)")
    p.add_argument("--game", choices=sorted(package.GAME_FILES), required=True)
    p.add_argument("--description", type=Path, help="a text file with the description you will paste")
    p.set_defaults(func=_check_package)
    return parser


def _check_package(args: argparse.Namespace) -> int:
    description = args.description.read_text(encoding="utf-8").strip() if args.description else None
    report = package.check(args.mod, args.game, description)
    print(f"upload would contain {len(report.uploaded)} files: {', '.join(report.uploaded)}")
    for problem in report.problems:
        print(f"PROBLEM {problem}")
    print("RESULT: " + ("ready to publish" if report.ok else f"{len(report.problems)} problems"))
    return 0 if report.ok else 1


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line; returns the process exit code."""
    args = _parser().parse_args(argv)
    result: int = args.func(args)
    return result
