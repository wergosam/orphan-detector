from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Iterable

import os
from core.log import get_logger

log = get_logger(__name__)


def parallel_stat(paths: Iterable[Path], workers: int = 8):

    def stat(p: Path):

        try:
            return p.stat()
        except Exception as exc:
            log.debug("stat: übersprungen (%s)", exc)
            return None

    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(stat, paths))
