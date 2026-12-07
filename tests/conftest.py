from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from spcheat.aoe3 import reference
from tests.helpers import AOE3_REFERENCE, tiny_proto

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def aoe3_ref() -> reference.Reference:
    return reference.load(AOE3_REFERENCE)


@pytest.fixture
def tiny_proto_file(tmp_path: Path) -> Path:
    path = tmp_path / "protoy.xml"
    path.write_text(tiny_proto(), encoding="utf-8")
    return path
