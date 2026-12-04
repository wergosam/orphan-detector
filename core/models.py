"""
core/models.py

Shared data models used across the system.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass(slots=True)
class FileMetadata:

    path: Path
    size_bytes: int
    file_count: int
    is_dir: bool
    atime: float
    mtime: float
    ctime: float


@dataclass(slots=True)
class ScanResult:

    path: Path

    metadata: Optional[FileMetadata]

    category: str

    score_hint: int = 0

    tags: List[str] = field(default_factory=list)

    # set by core.classify.Classifier: "confirmed" / "likely" / "unclear"
    tier: str = "unclear"
