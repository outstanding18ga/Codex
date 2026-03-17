from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


FileKind = Literal["word", "excel", "powerpoint"]


@dataclass(slots=True)
class Operation:
    action: str
    params: dict


@dataclass(slots=True)
class Plan:
    file_kind: FileKind
    operations: list[Operation] = field(default_factory=list)
