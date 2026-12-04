from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from core.filewalker import FileWalker
from core.log import get_logger
from core.metadata import FileMetadata, MetadataEngine
from core.xdg import xdg

from core.models import ScanResult   # ✅ FIXED


# Folders that must never be suggested for deletion regardless of
# matching results: orphan-detector's own operational data (it isn't
# tracked by pacman/flatpak/snap, so the matcher can never recognize
# it as "installed") - including the folder of its former name
# "orphan-cleaner", which may still hold the old settings - and the
# system Trash (infrastructure, not an app's leftover config).
SELF_EXCLUDED_NAMES = {"orphan-detector", "orphan-cleaner", "trash"}

log = get_logger(__name__)

# Die teuerste Arbeit des Scans ist das Zusammenrechnen der Ordnergrößen
# (viele stat-Aufrufe). Das ist reine Datei-Ein-/Ausgabe, bei der Python
# die GIL freigibt - mehrere Threads beschleunigen das spürbar.
MAX_WORKERS = 16
WORKERS_ENV = "ORPHAN_DETECTOR_WORKERS"


def default_workers() -> int:
    """Anzahl Threads: $ORPHAN_DETECTOR_WORKERS, sonst 2 x CPU-Kerne (4 bis 16)."""

    raw = os.environ.get(WORKERS_ENV, "").strip()

    if raw.isdigit() and int(raw) >= 1:
        return min(int(raw), 64)

    return max(4, min(MAX_WORKERS, (os.cpu_count() or 2) * 2))


class Scanner:

    def __init__(self):

        self.walker = FileWalker()
        self.meta = MetadataEngine()
        self.xdg = xdg.directories()

    def _roots(self):

        return [
            (self.xdg.config, "config"),
            (self.xdg.cache, "cache"),
            (self.xdg.data, "data"),
            (self.xdg.state, "state"),
            # Datenordner von Flatpak-Apps (je App ein Ordner mit der App-ID)
            # und von Snap-Paketen (je Paket ein Ordner mit dem Snap-Namen)
            (Path.home() / ".var" / "app", "flatpak"),
            (Path.home() / "snap", "snap"),
        ]

    def _candidates(self, walker: FileWalker) -> List[Tuple[Path, str]]:
        """Alle obersten Einträge aller Scan-Wurzeln (ohne Programm-eigene Ordner)."""

        found: List[Tuple[Path, str]] = []

        # only the immediate children of each root are candidates -
        # an installed app's whole folder (e.g. ~/.config/matray) is
        # evaluated as ONE unit and matched by its own folder name,
        # not exploded into every file inside it
        for root, category in self._roots():

            for path in walker.top_level(root):

                if path.name.lower() in SELF_EXCLUDED_NAMES:
                    continue

                found.append((path, category))

        return found

    def count_entries(self) -> int:
        """
        Fast pre-count of every top-level entry across all scan roots.

        Skips the expensive part (the recursive size computation).
        """

        # independent walker instance so its inode-dedup state doesn't
        # interfere with a real scan pass
        return len(self._candidates(FileWalker()))

    def _safe_meta(self, path: Path) -> Optional[FileMetadata]:
        """meta.get() ohne Ausnahme: ein Fehler bei einem Eintrag stoppt nicht den ganzen Scan."""

        try:
            return self.meta.get(path)
        except Exception:  # noqa: BLE001 - Einzelfehler isolieren, aber protokollieren
            log.exception("Metadaten für %s nicht berechenbar", path)
            return None

    def scan(
        self,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        workers: Optional[int] = None,
    ) -> List[ScanResult]:
        """
        Liefert zu jedem obersten Eintrag ein ScanResult (Reihenfolge wie die
        Scan-Wurzeln). Die Metadaten (Größe usw.) werden parallel berechnet;
        progress_callback wird nur aus dem aufrufenden Thread gerufen.

        NOTE: there used to be a cache-based "skip if unchanged since last
        scan" check here. That's wrong for this tool - an orphaned folder
        is BY DEFINITION unchanged, so it would disappear from the results
        after the first scan even though it's still an orphan. Every scan
        always evaluates every candidate fresh.
        """

        candidates = self._candidates(self.walker)
        total = len(candidates)

        # don't emit progress for every single entry - cap emissions
        # to roughly 200 updates regardless of how large total is
        step = max(1, total // 200) if total else 1

        n_workers = max(1, workers or default_workers())

        log.info("Scan: %d Einträge, %d Threads", total, n_workers)

        results: List[ScanResult] = []

        with ThreadPoolExecutor(max_workers=n_workers) as pool:

            # map() liefert in Eingabereihenfolge -> Ergebnisse bleiben reproduzierbar
            metas = pool.map(self._safe_meta, [path for path, _category in candidates])

            for processed, ((path, category), meta) in enumerate(zip(candidates, metas), 1):

                if progress_callback is not None:

                    if processed % step == 0 or processed == total:
                        progress_callback(processed, total)

                if meta is None:
                    continue

                results.append(
                    ScanResult(
                        path=path,
                        metadata=meta,
                        category=category,
                        score_hint=0,
                        tags=[]
                    )
                )

        return results
