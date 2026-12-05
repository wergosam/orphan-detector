"""
core/pkg_report.py

Texte für die Oberfläche "Verwaiste Pakete" (ohne Qt, damit sie testbar sind):
Detailansicht eines Pakets und der Bestätigungstext vor dem Entfernen.
"""

from __future__ import annotations

import html
from typing import List, Optional, Set

from core.i18n import tr
from core.metadata import format_size
from core.pkg_orphans import (
    CascadeReport, OrphanScan, PackageInfo, TIER_OPTIONAL, is_protected,
)


def tier_label(info: PackageInfo) -> str:

    if info.tier == TIER_OPTIONAL:
        return tr("Nur optional benötigt")

    return tr("Sicher verwaist")


def tier_description(info: PackageInfo) -> str:

    if info.tier == TIER_OPTIONAL:
        return tr("Ein installiertes Paket nutzt dieses Paket nur optional (Zusatzfunktion). Das Entfernen kann diese Funktion abschalten.")

    return tr("Als Abhängigkeit installiert und von nichts mehr benötigt, auch nicht optional.")


def origin_label(info: PackageInfo) -> str:

    return tr("Fremdpaket (AUR)") if info.foreign else tr("Repository")


def _row(label: str, value: str) -> str:

    return f"<tr><td><b>{html.escape(label)}</b>&nbsp;</td><td>{html.escape(value)}</td></tr>"


def detail_html(info: PackageInfo) -> str:
    """Die Einzelprüfung eines Pakets: was ist es, wer nutzt es, woher kommt es?"""

    none = tr("keines")
    rows = [
        _row(tr("Paket"), f"{info.name} {info.version}".strip()),
        _row(tr("Beschreibung"), info.description or "-"),
        _row(tr("Größe"), format_size(info.size)),
        _row(tr("Installiert am"), info.install_date or "-"),
        _row(
            tr("Installationsgrund"),
            tr("ausdrücklich installiert") if info.reason == "explicit" else tr("als Abhängigkeit installiert"),
        ),
        _row(tr("Benötigt von"), ", ".join(info.required_by) or none),
        _row(tr("Optional benötigt von"), ", ".join(info.optional_for) or none),
        _row(tr("Herkunft"), origin_label(info)),
    ]

    color = "#ef6c00" if info.tier == TIER_OPTIONAL else "#2e7d32"

    text = f'<p style="color:{color}"><b>{html.escape(tier_label(info))}</b> - {html.escape(tier_description(info))}</p>'

    if info.foreign:
        text += "<p>" + html.escape(tr(
            "Fremdpaket: Es steht in keinem Repository. Nach dem Entfernen lässt es sich nur aus dem Paketcache oder durch erneutes Bauen wieder installieren."
        )) + "</p>"

    return text + "<table>" + "".join(rows) + "</table>"


def warning_lines(report: CascadeReport, scan: OrphanScan, kinds: Optional[Set[str]] = None) -> List[str]:
    """Lesbare Warnungen zu den Codes aus core.pkg_orphans.assess() (optional nur bestimmte Arten)."""

    known = scan.by_name()
    extras = {p.name: p for p in report.extras}
    lines: List[str] = []
    seen = set()

    for code in report.warnings:

        if code in seen:
            continue

        seen.add(code)

        kind, _, name = code.partition(":")

        if kinds is not None and kind not in kinds:
            continue

        info = extras.get(name) or known.get(name)
        users = ", ".join(info.optional_for) if info and info.optional_for else "?"

        if kind == "explicit":
            lines.append(tr("„{name}“ wurde ausdrücklich installiert und würde mit entfernt - das wird nicht ausgeführt.", name=name))
        elif kind == "protected":
            lines.append(tr("„{name}“ gehört zum Systemkern und würde mit entfernt - das wird nicht ausgeführt.", name=name))
        elif kind == "optional":
            lines.append(tr("„{name}“ wird von {users} nur optional genutzt - ohne das Paket fehlt dort eine Zusatzfunktion.", name=name, users=users))
        elif kind == "foreign":
            lines.append(tr("„{name}“ ist ein Fremdpaket (AUR) und lässt sich später nur aus dem Paketcache wieder installieren.", name=name))

    return lines


def _items(infos: List[PackageInfo]) -> str:

    return "<ul>" + "".join(
        f"<li>{html.escape(p.name)} <span style=\"color:gray\">{html.escape(p.version)} - {html.escape(format_size(p.size))}</span></li>"
        for p in infos
    ) + "</ul>"


def confirm_html(report: CascadeReport, scan: OrphanScan, simulation_error: str = "") -> str:
    """Der Text des Bestätigungsfensters vor dem Entfernen."""

    known = scan.by_name()
    chosen = [known[n] for n in report.selected if n in known]
    total = len(chosen) + len(report.extras)

    parts = [
        "<p><b>" + html.escape(tr(
            "Es werden {n} Pakete entfernt (zusammen {size}).", n=total, size=format_size(report.total_size),
        )) + "</b></p>",
        "<p>" + html.escape(tr("Deine Auswahl ({n}):", n=len(chosen))) + "</p>" + _items(chosen),
    ]

    if report.extras:
        parts.append(
            "<p>" + html.escape(tr(
                "Zusätzlich ({n}) - Abhängigkeiten, die danach niemand mehr braucht:", n=len(report.extras),
            )) + "</p>" + _items(report.extras)
        )

    if report.unknown:
        detail = f" ({html.escape(simulation_error)})" if simulation_error else ""
        parts.append(
            '<p style="color:#ef6c00"><b>' + html.escape(tr(
                "Die Simulation war nicht möglich - es können mehr Pakete entfernt werden als aufgelistet."
            )) + "</b>" + detail + "</p>"
        )

    warnings = warning_lines(report, scan)

    if warnings:
        parts.append(
            '<p style="color:#ef6c00"><b>' + html.escape(tr("Bitte beachten:")) + "</b></p><ul>"
            + "".join(f"<li>{html.escape(w)}</li>" for w in warnings) + "</ul>"
        )

    parts.append("<p>" + html.escape(tr(
        "Die Liste wird vor dem Entfernen gesichert. Über „Wiederherstellen...“ lassen sich die Pakete wieder installieren."
    )) + "</p>")

    return "".join(parts)


def blocked_text(report: CascadeReport, scan: OrphanScan) -> str:
    """Meldung, wenn die Auswahl nicht entfernt werden darf."""

    reasons = warning_lines(report, scan, {"explicit", "protected"})

    return tr("Die Auswahl wird nicht entfernt:") + "\n\n" + "\n".join(reasons)
