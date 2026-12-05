#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
import time

if sys.version_info < (3, 10):
    sys.exit(
        "orphan-detector benötigt Python 3.10 oder neuer "
        f"(gefunden: {sys.version_info.major}.{sys.version_info.minor}).\n"
        "orphan-detector requires Python 3.10 or newer."
    )

from core.packages import PackageManager
from core.scanner import Scanner
from core.matcher import Matcher
from core.report import Report
from core.system_index import build_system_index
from core.evidence import EvidenceEngine
from core.classify import Classifier, ProcessSnapshot, TIER_LABELS, sort_results
from core.launchers import LauncherIndex
from core.verify import verify, format_text
from core.version import __version__
from core.i18n import set_language
from core.config import ConfigLoader


# -----------------------------
# Progress scanner wrapper
# -----------------------------

def build_results():

    print("[1/4] Loading packages...")

    pkg = PackageManager().load()

    desktop, executables, aliases = build_system_index()

    print("[2/4] Starting scan... (this may take a while)")

    scanner = Scanner()

    results = []

    start = time.time()

    raw = scanner.scan()

    total = len(raw)

    print(f"[SCAN] Found {total} items")

    matcher = Matcher(
        packages=pkg.native | pkg.snap,
        flatpak=pkg.flatpak,
        desktop=desktop,
        executables=executables,
        aliases=aliases,
        flatpak_ids=pkg.flatpak_ids,
        snaps=pkg.snap,
        flatpak_state=pkg.flatpak_state,
        snap_state=pkg.snap_state,
    )

    print("[3/4] Matching items...")

    # Zusatzindizien: Pacman-Log (Deinstallationen) und Änderungsdatum
    evidence = EvidenceEngine(
        installed=pkg.native | pkg.snap | set(pkg.flatpak.keys())
    )

    for i, r in enumerate(raw, 1):

        # progress indicator
        if i % 50 == 0 or i == total:
            sys.stdout.write(f"\r[PROGRESS] {i}/{total}")
            sys.stdout.flush()

        matched = matcher.match(r)

        # score_hint == 0 means a certain match against something
        # installed (package/flatpak/desktop/executable/alias) -
        # definitely not an orphan, so exclude it entirely
        if matched.score_hint > 0:
            results.append(evidence.apply(matched))

    print()

    print(f"[DONE] Completed in {time.time() - start:.2f}s")

    print()
    print("[4/4] Classifying candidates (processes, launchers, config files)...")

    classifier = Classifier(ProcessSnapshot(), LauncherIndex())
    classifier.classify_all(results)

    sort_results(results)

    return results


# -----------------------------
# Output
# -----------------------------

def run_report(results):

    report = Report()

    summary = report.summary(results)

    print("\n=== REPORT ===\n")

    for k, v in summary.items():
        print(f"{k}: {v}")

    print("\nTOP ITEMS:\n")

    for r in report.top(results, 20):
        tags = f"  [{', '.join(r.tags)}]" if r.tags else ""
        print(f"{TIER_LABELS.get(r.tier, r.tier):15s} | {r.score_hint:4d} | {r.category:8s} | {r.path}{tags}")


def run_json(results):

    import json
    from dataclasses import asdict

    print(json.dumps([asdict(r) for r in results], indent=2, default=str))


# -----------------------------
# CLI
# -----------------------------

def parse_args():

    p = argparse.ArgumentParser(
        description="orphan-detector - GUI startet standardmäßig ohne Argumente"
    )

    p.add_argument(
        "--version",
        action="version",
        version=f"orphan-detector {__version__}",
    )

    p.add_argument(
        "--report",
        action="store_true",
        help="Text-Report in der Konsole ausgeben statt GUI zu starten"
    )
    p.add_argument(
        "--json",
        action="store_true",
        help="Ergebnisse als JSON ausgeben statt GUI zu starten"
    )

    p.add_argument(
        "--packages",
        action="store_true",
        help="Verwaiste Pakete auflisten (nur Anzeige, es wird nichts entfernt) und beenden"
    )

    p.add_argument(
        "--verify",
        metavar="PFAD",
        help="Einen einzelnen Ordner ausführlich prüfen (wie \"Prüfen...\" in der GUI) und beenden"
    )

    p.add_argument(
        "--debug",
        action="store_true",
        help="Ausführliches Protokoll (auch auf der Konsole)"
    )

    p.add_argument(
        "--log-file",
        action="store_true",
        help="Pfad der Logdatei ausgeben und beenden"
    )

    # optional safety limiter for debugging
    p.add_argument("--limit", type=int, default=0)

    return p.parse_args()


# -----------------------------
# GUI safe loader
# -----------------------------

def run_gui():
    """
    Launches the PyQt6 GUI without scanning first.

    The scan is triggered from inside the GUI itself
    (Scan button), not before startup.
    """

    try:
        from ui.gui import run as run_qt_app
    except ImportError as exc:
        print("GUI konnte nicht gestartet werden.")
        print(f"Grund: {exc}")
        print("Falls PyQt6 fehlt: pip install PyQt6 --break-system-packages")
        return

    run_qt_app()


# -----------------------------
# Main
# -----------------------------

def main():

    args = parse_args()

    from core.log import get_logger, install_excepthooks, log_path, setup_logging

    if args.log_file:
        print(log_path())
        return

    setup_logging(debug=True if args.debug else None)
    install_excepthooks()

    get_logger(__name__).info("orphan-detector %s gestartet", __version__)

    set_language(ConfigLoader().load().language)

    if args.verify:
        print(format_text(verify(args.verify)))
        return

    if args.packages:
        from core import pkg_orphans

        print(pkg_orphans.format_report(pkg_orphans.scan()))
        return

    # Console fallback modes - explicit opt-in only.
    if args.report or args.json:

        results = build_results()

        # optional debug limiter
        if args.limit > 0:
            results = results[:args.limit]

        if args.json:
            run_json(results)
        else:
            run_report(results)

        return

    # Default (no arguments): launch the GUI.
    # Nothing is scanned yet - that happens once the user
    # clicks "Scan" inside the app.
    run_gui()


if __name__ == "__main__":
    main()
