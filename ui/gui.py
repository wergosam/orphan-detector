"""
ui/gui.py

PyQt6 desktop GUI for orphan-detector.

Features:
- scan is NOT started automatically - user triggers it via
  the "Scan" button
- scan runs in a background QThread so the UI never freezes
- checkboxes for multi-selecting rows
- search box + minimum-score slider to filter the results
- real delete (move to trash) and restore (from trash), both
  running in background threads with a confirmation dialog
  before anything destructive happens
- right-click "Schützen" adds an item to the whitelist so it's
  never suggested for deletion again (persisted to config.toml)
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QAbstractTableModel, QModelIndex, QVariant, QThread, pyqtSignal, QSortFilterProxyModel, QUrl, QSize, QTimer
from PyQt6.QtGui import QAction, QActionGroup, QColor, QIcon, QKeySequence, QDesktopServices, QGuiApplication
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableView,
    QTextEdit,
    QProgressBar,
    QHeaderView,
    QAbstractItemView,
    QStatusBar,
    QMenu,
    QLineEdit,
    QComboBox,
    QLabel,
    QDialog,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QTextBrowser,
)

from core.scanner import Scanner
from core.packages import PackageManager
from core.matcher import Matcher
from core.system_index import build_system_index
from core.metadata import format_size, last_modified
from core.evidence import EvidenceEngine, describe_tag, log_label
from core.verify import verify as verify_path
from core.webinfo import lookup as web_lookup
from core.classify import (
    Classifier, ProcessSnapshot, TIER_RANK, TIER_LABELS, TIER_DESCRIPTIONS,
    TIER_UNCLEAR, VIEW_LEVELS, DEFAULT_VIEW, sort_results,
)
from core.launchers import LauncherIndex
from core.config import DEFAULT_CONFIG_PATH, Config, ConfigLoader
from core.i18n import tr, set_language, LANGUAGES
from core.version import __version__
from core.safety import SafetyEngine
from core.trash_manager import TrashManager
from ui.help_text import get_help
from ui.pkg_dialog import PackageOrphansDialog
from core.i18n import get_language
from core.log import get_logger

log = get_logger(__name__)


COLUMNS = ["", "Stufe", "Score", "Pfad", "Kategorie", "Letzte Änderung", "Größe", "Elemente"]

TIER_COLUMN = 1
SCORE_COLUMN = 2
PATH_COLUMN = 3
CATEGORY_COLUMN = 4
LAST_ACCESS_COLUMN = 5
SIZE_COLUMN = 6
COUNT_COLUMN = 7

# Die Score-Spalte ist schmal: sie enthält nur eine Zahl von 0 bis 100
SCORE_COLUMN_WIDTH = 50

COLUMN_TOOLTIPS = [
    "Zum Löschen vormerken (geschützte Einträge können nicht ausgewählt werden)",
    "Einstufung: Belegt verwaist (konkreter Beleg), Wahrscheinlich (kein Beleg, aber keine Hinweise auf Nutzung) "
    "oder Unklar (widersprüchliche Hinweise)",
    "Score 0-100 aus Namensvergleich, Paketprotokoll und Änderungsdatum - ordnet die Einträge innerhalb einer Stufe",
    "Vollständiger Pfad des Eintrags (Speicherort)",
    "Herkunft: config, cache, data, state (XDG-Ordner), flatpak (~/.var/app) oder snap (~/snap)",
    "Zeitpunkt der letzten Änderung (neueste Datei im Ordner) - lange unveränderte Ordner sind stärkere Waisen-Kandidaten",
    "Gesamtgröße des Ordners bzw. der Datei",
    "Anzahl der enthaltenen Dateien",
]

TIER_COLORS = {
    "confirmed": "#2e7d32",
    "likely": "#b7950b",
    "unclear": "gray",
}


def tier_label(tier: str) -> str:
    """Stufenbezeichnung in der gewählten Sprache."""

    return tr(TIER_LABELS.get(tier, tier))


def tier_description(tier: str) -> str:

    return tr(TIER_DESCRIPTIONS.get(tier, COLUMN_TOOLTIPS[TIER_COLUMN]))


def format_last_access(metadata) -> str:
    """
    Human-readable "how long ago was this last CHANGED", based on the
    newest modification time inside the entry (see core.metadata.
    last_modified - atime is deliberately ignored because merely
    listing a directory refreshes it). Used both as a column and as
    an additional signal in the detail panel - a folder nobody has
    touched in years is a stronger orphan signal than one changed
    yesterday, even independent of the name match.
    """

    import datetime

    timestamp = last_modified(metadata)
    days_ago = (datetime.datetime.now() - datetime.datetime.fromtimestamp(timestamp)).days

    date_str = datetime.datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d")

    if days_ago <= 0:
        return tr("{date} (heute)", date=date_str)
    elif days_ago == 1:
        return tr("{date} (gestern)", date=date_str)
    elif days_ago < 30:
        return tr("{date} (vor {n} Tagen)", date=date_str, n=days_ago)
    elif days_ago < 365:
        months = days_ago // 30
        key = "{date} (vor {n} Monat)" if months == 1 else "{date} (vor {n} Monaten)"
        return tr(key, date=date_str, n=months)
    else:
        years = days_ago // 365
        key = "{date} (vor {n} Jahr)" if years == 1 else "{date} (vor {n} Jahren)"
        return tr(key, date=date_str, n=years)


# -----------------------------
# Table model
# -----------------------------

class ScanResultModel(QAbstractTableModel):

    def __init__(self, results=None, whitelist=None, parent=None):

        super().__init__(parent)

        self._results = results or []
        self._whitelist = whitelist or set()
        self._checked: set[int] = set()

    # -------------------------
    # Required overrides
    # -------------------------

    def rowCount(self, parent=QModelIndex()):

        return len(self._results)

    def columnCount(self, parent=QModelIndex()):

        return len(COLUMNS)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):

        if role == Qt.ItemDataRole.ToolTipRole and orientation == Qt.Orientation.Horizontal:
            return tr(COLUMN_TOOLTIPS[section]) if 0 <= section < len(COLUMN_TOOLTIPS) else QVariant()

        if role != Qt.ItemDataRole.DisplayRole:
            return QVariant()

        if orientation == Qt.Orientation.Horizontal:
            return tr(COLUMNS[section]) if COLUMNS[section] else ""

        return str(section + 1)

    def flags(self, index):

        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags

        base = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable

        if index.column() == 0:

            item = self._results[index.row()]

            if self.is_protected(item):
                return base

            return base | Qt.ItemFlag.ItemIsUserCheckable

        return base

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):

        if not index.isValid():
            return QVariant()

        row = index.row()
        col = index.column()
        item = self._results[row]

        if role == Qt.ItemDataRole.CheckStateRole and col == 0:

            if row in self._checked:
                return Qt.CheckState.Checked

            return Qt.CheckState.Unchecked

        if role == Qt.ItemDataRole.DisplayRole:

            if col == TIER_COLUMN:
                return tier_label(item.tier)
            elif col == SCORE_COLUMN:
                return item.score_hint
            elif col == CATEGORY_COLUMN:
                return item.category
            elif col == SIZE_COLUMN:
                return format_size(item.metadata.size_bytes) if item.metadata else "-"
            elif col == COUNT_COLUMN:
                return item.metadata.file_count if item.metadata else "-"
            elif col == LAST_ACCESS_COLUMN:
                return format_last_access(item.metadata) if item.metadata else "-"
            elif col == PATH_COLUMN:
                return str(item.path)

        if role == Qt.ItemDataRole.ForegroundRole:

            if self.is_protected(item):
                return QColor("gray")

            if col == TIER_COLUMN:
                return QColor(TIER_COLORS.get(item.tier, "gray"))

        if role == Qt.ItemDataRole.ToolTipRole:

            if self.is_protected(item):
                return tr("Geschützt (Whitelist) - wird nie zum Löschen vorgeschlagen")

            if col == PATH_COLUMN:
                return str(item.path)

            if col == TIER_COLUMN:
                return tier_description(item.tier)

            if col == SCORE_COLUMN:
                return tr(COLUMN_TOOLTIPS[SCORE_COLUMN])

        return QVariant()

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):

        if role == Qt.ItemDataRole.CheckStateRole and index.column() == 0:

            row = index.row()
            checked = int(value) == Qt.CheckState.Checked.value

            if checked:
                self._checked.add(row)
            else:
                self._checked.discard(row)

            self.dataChanged.emit(index, index, [role])

            return True

        return False

    # -------------------------
    # Helpers
    # -------------------------

    def is_protected(self, item) -> bool:

        return item.path.name.lower() in self._whitelist

    def result_at(self, row):

        if 0 <= row < len(self._results):
            return self._results[row]

        return None

    def checked_items(self):

        return [self._results[r] for r in sorted(self._checked) if r < len(self._results)]

    def set_results(self, results):

        self.beginResetModel()
        self._results = results
        self._checked = set()
        self.endResetModel()

    def set_whitelist(self, whitelist):

        self._whitelist = whitelist

        if self._results:

            top_left = self.index(0, 0)
            bottom_right = self.index(self.rowCount() - 1, self.columnCount() - 1)
            self.dataChanged.emit(top_left, bottom_right)

    def set_checked_rows(self, rows: set[int]):

        self._checked = set(rows)

        if self._results:

            top_left = self.index(0, 0)
            bottom_right = self.index(self.rowCount() - 1, 0)
            self.dataChanged.emit(top_left, bottom_right, [Qt.ItemDataRole.CheckStateRole])

    def remove_paths(self, paths: set):

        self.beginResetModel()
        self._results = [r for r in self._results if r.path not in paths]
        self._checked = set()
        self.endResetModel()


# -----------------------------
# Search + tier filter proxy
# -----------------------------

class ResultsFilterProxy(QSortFilterProxyModel):

    def __init__(self, parent=None):

        super().__init__(parent)

        self._min_rank = 0
        self._search_text = ""

    def set_min_rank(self, value: int):

        self._min_rank = value
        self.invalidateFilter()

    def set_search_text(self, text: str):

        self._search_text = text.strip().lower()
        self.invalidateFilter()

    def lessThan(self, left, right):

        if left.column() == TIER_COLUMN:

            model = self.sourceModel()

            left_item = model.result_at(left.row())
            right_item = model.result_at(right.row())

            left_rank = TIER_RANK.get(left_item.tier, 0) if left_item else -1
            right_rank = TIER_RANK.get(right_item.tier, 0) if right_item else -1

            return left_rank < right_rank

        if left.column() == SIZE_COLUMN:

            model = self.sourceModel()

            left_item = model.result_at(left.row())
            right_item = model.result_at(right.row())

            left_size = left_item.metadata.size_bytes if left_item and left_item.metadata else -1
            right_size = right_item.metadata.size_bytes if right_item and right_item.metadata else -1

            return left_size < right_size

        if left.column() == LAST_ACCESS_COLUMN:

            model = self.sourceModel()

            left_item = model.result_at(left.row())
            right_item = model.result_at(right.row())

            left_ts = last_modified(left_item.metadata) if left_item and left_item.metadata else -1
            right_ts = last_modified(right_item.metadata) if right_item and right_item.metadata else -1

            return left_ts < right_ts

        return super().lessThan(left, right)

    def filterAcceptsRow(self, source_row, source_parent):

        model = self.sourceModel()
        item = model.result_at(source_row)

        if item is None:
            return False

        if TIER_RANK.get(item.tier, 0) < self._min_rank:
            return False

        if self._search_text:

            haystack = f"{item.category} {item.path}".lower()

            if self._search_text not in haystack:
                return False

        return True


# -----------------------------
# Background scan worker
# -----------------------------

class ScanWorker(QThread):

    finished_scan = pyqtSignal(list)
    failed = pyqtSignal(str)
    stage_changed = pyqtSignal(str)
    progress_changed = pyqtSignal(int, int)  # (current, total)

    def run(self):

        try:

            self.stage_changed.emit(tr("Lade installierte Pakete..."))

            pkg = PackageManager().load()
            desktop, executables, aliases = build_system_index()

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

            self.stage_changed.emit(tr("Lese {log}...", log=log_label()))

            evidence = EvidenceEngine(
                installed=pkg.native | pkg.snap | set(pkg.flatpak.keys())
            )

            self.stage_changed.emit(tr("Zähle Einträge..."))

            scanner = Scanner()

            def on_scan_progress(current, total):

                if current == 1:
                    self.stage_changed.emit(tr("Scanne Dateisystem... (0/{total})", total=total))

                self.progress_changed.emit(current, total)

            raw = scanner.scan(progress_callback=on_scan_progress)

            total = len(raw)

            self.stage_changed.emit(tr("Vergleiche {total} Einträge mit installierten Paketen...", total=total))

            # cap UI updates to roughly 200 signal emits regardless of total,
            # so huge home directories don't flood the event loop
            step = max(1, total // 200) if total else 1

            results = []

            for i, r in enumerate(raw, 1):

                matched = matcher.match(r)

                # score_hint == 0 means a certain match against something
                # installed - definitely not an orphan, exclude entirely
                if matched.score_hint > 0:
                    results.append(evidence.apply(matched))

                if i % step == 0 or i == total:
                    self.progress_changed.emit(i, total)

            self.stage_changed.emit(tr("Prüfe Kandidaten (Prozesse, Starter, Konfigurationsdateien)..."))

            classifier = Classifier(ProcessSnapshot(), LauncherIndex())

            total_c = len(results)
            step_c = max(1, total_c // 100) if total_c else 1

            for i, r in enumerate(results, 1):

                classifier.classify(r)

                if i % step_c == 0 or i == total_c:
                    self.progress_changed.emit(i, total_c)

            sort_results(results)

            self.finished_scan.emit(results)

        except Exception as exc:

            log.exception("Fehler in der GUI")

            self.failed.emit(str(exc))


# -----------------------------
# Background delete worker
# -----------------------------

class DeleteWorker(QThread):

    finished_delete = pyqtSignal(list, list)  # (succeeded_paths, [(path, error), ...])

    def __init__(self, items):

        super().__init__()

        self.items = items

    def run(self):

        tm = TrashManager()

        succeeded = []
        errors = []

        for item in self.items:

            try:
                tm.move_to_trash(item.path)
                succeeded.append(item.path)
            except Exception as exc:
                log.exception("Fehler in der GUI")
                errors.append((item.path, str(exc)))

        self.finished_delete.emit(succeeded, errors)


# -----------------------------
# Restore dialog
# -----------------------------

class RestoreDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle(tr("Papierkorb - Wiederherstellen"))
        self.resize(650, 400)

        layout = QVBoxLayout(self)

        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )
        self.list_widget.setToolTip(tr("Gelöschte Einträge - Mehrfachauswahl mit Strg/Umschalt möglich"))
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()

        self.restore_btn = QPushButton(tr("Wiederherstellen"))
        self.restore_btn.clicked.connect(self._restore_selected)
        self.restore_btn.setToolTip(tr("Stellt die markierten Einträge an ihrem ursprünglichen Ort wieder her"))
        btn_row.addWidget(self.restore_btn)

        self.refresh_btn = QPushButton(tr("Aktualisieren"))
        self.refresh_btn.clicked.connect(self._reload)
        self.refresh_btn.setToolTip(tr("Papierkorb-Liste neu einlesen"))
        btn_row.addWidget(self.refresh_btn)

        self.close_btn = QPushButton(tr("Schließen"))
        self.close_btn.clicked.connect(self.accept)
        self.close_btn.setToolTip(tr("Dialog schließen"))
        btn_row.addWidget(self.close_btn)

        layout.addLayout(btn_row)

        self._reload()

    def _reload(self):

        self.list_widget.clear()

        try:
            self._items = TrashManager().list_trash()
        except Exception as exc:
            log.exception("Fehler in der GUI")
            QMessageBox.critical(self, tr("Fehler"), tr("Papierkorb konnte nicht gelesen werden:\n{error}", error=exc))
            self._items = []
            return

        if not self._items:
            self.list_widget.addItem(tr("Papierkorb ist leer."))
            return

        for entry in self._items:

            label = tr("{original}  (gelöscht: {deleted})", original=entry["original"],
                       deleted=entry["deleted"] or tr("unbekannt"))

            list_item = QListWidgetItem(label)
            list_item.setData(Qt.ItemDataRole.UserRole, entry)

            self.list_widget.addItem(list_item)

    def _restore_selected(self):

        selected = self.list_widget.selectedItems()

        if not selected:
            return

        tm = TrashManager()
        errors = []
        restored = 0

        for list_item in selected:

            entry = list_item.data(Qt.ItemDataRole.UserRole)

            if entry is None:
                continue

            try:
                tm.restore(entry)
                restored += 1
            except Exception as exc:
                log.exception("Fehler in der GUI")
                errors.append((entry["original"], str(exc)))

        if errors:

            text = "\n".join(f"{p}: {e}" for p, e in errors)
            QMessageBox.critical(self, tr("Fehler beim Wiederherstellen"), text)

        if restored:
            QMessageBox.information(self, tr("Wiederhergestellt"), tr("{n} Element(e) wiederhergestellt.", n=restored))

        self._reload()


# -----------------------------
# Verify (single entry check)
# -----------------------------

class VerifyWorker(QThread):
    """Führt core.verify.verify im Hintergrund aus, damit die GUI nicht einfriert."""

    finished_verify = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, path):

        super().__init__()

        self.path = path

    def run(self):

        try:
            self.finished_verify.emit(verify_path(self.path))
        except Exception as exc:
            log.exception("Fehler in der GUI")
            self.failed.emit(str(exc))


_LEVEL_STYLE = {
    "inuse_hard": ("#c62828", "Spricht dagegen"),
    "inuse_soft": ("#ef6c00", "Eher dagegen"),
    "orphan_strong": ("#2e7d32", "Spricht dafür"),
    "orphan_weak": ("#7cb342", "Eher dafür"),
    "info": ("gray", "Info"),
}

_VERDICT_COLOR = {
    "keep": "#c62828",
    "orphan_strong": "#2e7d32",
    "orphan_weak": "#7cb342",
    "unclear": "#ef6c00",
}


class VerifyDialog(QDialog):
    """
    Zeigt das Ergebnis von "Prüfen...": pro Hinweis ein Block mit
    Einstufung (dafür/dagegen/Info) und eine Gesamteinschätzung.
    Die Einschätzung ist eine Entscheidungshilfe, keine Garantie.
    """

    def __init__(self, parent, item):

        super().__init__(parent)

        self.item = item

        self.setWindowTitle(tr("Eintrag prüfen"))
        self.resize(760, 640)

        layout = QVBoxLayout(self)

        size_text = format_size(item.metadata.size_bytes) if item.metadata else tr("unbekannt")
        count_text = item.metadata.file_count if item.metadata else "?"

        self.header = QLabel(
            f"<b>{html.escape(item.path.name)}</b> - "
            f"{tr('{size} ({count} Elemente)', size=size_text, count=count_text)}<br>"
            f"{tr('Speicherort')}: {html.escape(str(item.path.parent))}"
        )
        self.header.setWordWrap(True)
        self.header.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.header)

        self.browser = QTextBrowser()
        self.browser.setHtml("<p>" + tr("Prüfe... das kann bei großen Ordnern einige Sekunden dauern.") + "</p>")
        layout.addWidget(self.browser, 1)

        btn_row = QHBoxLayout()

        self.open_btn = QPushButton(tr("Ordner öffnen"))
        self.open_btn.setToolTip(tr("Öffnet den Ordner im Dateimanager, um den Inhalt selbst anzusehen"))
        self.open_btn.clicked.connect(self._open_folder)
        btn_row.addWidget(self.open_btn)

        btn_row.addStretch(1)

        close_btn = QPushButton(tr("Schließen"))
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)

    def _open_folder(self):

        target = self.item.path if self.item.path.is_dir() else self.item.path.parent

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def show_error(self, message):

        self.browser.setHtml(f"<p><b>{tr('Prüfung fehlgeschlagen:')}</b> {html.escape(message)}</p>")

    def show_report(self, report):

        color = _VERDICT_COLOR.get(report.verdict_level, "gray")

        parts = [
            f'<h3 style="color:{color};">{tr("Einschätzung")}</h3>',
            f"<p>{html.escape(report.verdict)}</p>",
            f"<p><i>{tr('Stufe im Scan:')} {html.escape(tier_label(self.item.tier))} "
            f"- {tr('Score')} {self.item.score_hint}</i></p>",
        ]

        if self.item.tags:
            parts.append("<p><b>" + tr("Begründung aus dem Scan:") + "</b><br>")
            parts.append("<br>".join(f"- {html.escape(describe_tag(t))}" for t in self.item.tags))
            parts.append("</p>")

        parts.append("<hr><h3>" + tr("Einzelne Prüfungen") + "</h3>")

        for finding in report.findings:

            color, label = _LEVEL_STYLE.get(finding.level, ("gray", ""))
            label = tr(label) if label else label

            parts.append(
                f'<p><b style="color:{color};">[{label}]</b> <b>{html.escape(finding.title)}</b>'
            )

            if finding.detail:
                parts.append("<br>" + html.escape(finding.detail).replace("\n", "<br>"))

            parts.append("</p>")

        parts.append(
            "<hr><p><i>" + tr("Hinweis: Die Prüfung ersetzt nicht deinen Blick auf den Inhalt. Bei Unklarheit: Ordner öffnen, ansehen, im Zweifel schützen statt löschen.") + "</i></p>"
        )

        self.browser.setHtml("".join(parts))


# -----------------------------
# Web lookup (Internetabfrage zu einem Eintrag)
# -----------------------------

class WebLookupWorker(QThread):
    """Fragt im Hintergrund die Paket-Repositories ab (nur der Ordnername wird übertragen)."""

    finished_lookup = pyqtSignal(object)

    def __init__(self, folder_name, location=""):

        super().__init__()

        self.folder_name = folder_name
        self.location = location

    def run(self):

        self.finished_lookup.emit(web_lookup(self.folder_name, self.location))


class WebInfoDialog(QDialog):
    """
    Zeigt, was das Internet zu einem Ordnernamen weiß: Treffer aus den
    den Paket-Repositories der Distribution samt Beschreibung. Ein Button öffnet zusätzlich
    eine Websuche im Browser.
    """

    def __init__(self, parent, item):

        super().__init__(parent)

        self.item = item
        self.search_url = ""

        self.setWindowTitle(tr("Im Internet nachschlagen"))
        self.resize(720, 560)

        layout = QVBoxLayout(self)

        self.header = QLabel(
            f"<b>{html.escape(item.path.name)}</b><br>"
            f"<i>{tr('Übertragen wird nur der Ordnername - keine Pfade und keine Inhalte.')}</i>"
        )
        self.header.setWordWrap(True)
        layout.addWidget(self.header)

        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setHtml("<p>" + tr("Frage Paket-Repositories, PyPI und npm ab...") + "</p>")
        layout.addWidget(self.browser, 1)

        btn_row = QHBoxLayout()

        self.web_btn = QPushButton(tr("Websuche im Browser"))
        self.web_btn.setToolTip(tr("Öffnet eine Websuche zu diesem Namen im Standardbrowser"))
        self.web_btn.clicked.connect(self._open_search)
        btn_row.addWidget(self.web_btn)

        btn_row.addStretch(1)

        close_btn = QPushButton(tr("Schließen"))
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)

    def _open_search(self):

        from core.webinfo import web_search_url

        QDesktopServices.openUrl(QUrl(self.search_url or web_search_url(self.item.path.name)))

    def show_info(self, info):

        self.search_url = info.search_url

        parts = []

        if info.terms and not info.offline:
            parts.append(
                "<p><i>" + tr("Gesucht wurde nach:") + " " + html.escape(", ".join(info.terms)) + "</i></p>"
            )

        if info.offline:
            parts.append(
                "<p><b>" + tr("Keine Internetverbindung oder Dienste nicht erreichbar.") + "</b></p>"
            )

        elif not info.hits:
            parts.append(
                "<p>" + tr("Kein Paket mit diesem Namen in den Paket-Repositories, auf PyPI oder npm gefunden.") + " "
                + tr("Das heißt nicht, dass der Ordner unwichtig ist - vielleicht stammt er von einem Programm mit anderem Paketnamen oder von einer Website/einem Spiel. Versuche die Websuche.")
                + "</p>"
            )

        else:

            exact = [h for h in info.hits if h.exact]

            if exact:
                parts.append("<p><b>" + tr("Genau passender Name gefunden:") + "</b> "
                             + html.escape(", ".join(sorted({h.name for h in exact}))) + "</p>")
            else:
                parts.append("<p>" + tr("Kein Paket mit genau diesem Namen, aber ähnlich benannte Pakete:") + "</p>")

            for source, title in (
                ("arch", tr("Offizielle Arch-Repos")),
                ("aur", "AUR"),
                ("repology", tr("Paket-Repositories der Distributionen (Repology)")),
                ("pypi", tr("Python-Pakete (PyPI)")),
                ("npm", tr("JavaScript-Pakete (npm)")),
            ):

                hits = [h for h in info.hits if h.source == source]

                if not hits:
                    continue

                parts.append(f"<h3>{html.escape(title)}</h3>")

                for hit in hits:

                    where = f" [{html.escape(hit.repo)}]" if hit.repo else ""
                    version = f" {html.escape(hit.version)}" if hit.version else ""

                    via = (
                        f" <i>({tr('Suchbegriff')}: {html.escape(hit.term)})</i>"
                        if hit.term and not hit.exact else ""
                    )

                    parts.append(f"<p><b>{html.escape(hit.name)}</b>{version}{where}{via}")

                    if hit.description:
                        parts.append("<br>" + html.escape(hit.description))

                    links = []

                    if hit.url.startswith(("http://", "https://")):
                        links.append(f'<a href="{html.escape(hit.url, quote=True)}">{tr("Projektseite")}</a>')

                    if hit.page_url.startswith("https://"):
                        links.append(f'<a href="{html.escape(hit.page_url, quote=True)}">{tr("Paketseite")}</a>')

                    if links:
                        parts.append("<br>" + " &middot; ".join(links))

                    parts.append("</p>")

        if info.errors and not info.offline:
            parts.append(
                "<hr><p><i>" + tr("Nicht alle Quellen waren erreichbar:") + " "
                + html.escape("; ".join(info.errors)) + "</i></p>"
            )

        if info.search_urls:
            parts.append("<hr><p><b>" + tr("Websuche im Browser (Link anklicken):") + "</b><br>")
            parts.append("<br>".join(
                f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>'
                for label, url in info.search_urls
            ))
            parts.append("</p>")

        parts.append(
            "<hr><p><i>" + tr("Hinweis: Ein gleichnamiges Paket beweist nicht, dass dieser Ordner zu ihm gehört. Im Zweifel: Ordner ansehen und schützen statt löschen.") + "</i></p>"
        )

        self.browser.setHtml("".join(parts))


# -----------------------------
# Help dialog
# -----------------------------

class HelpDialog(QDialog):
    """
    Ausführliche Hilfe: links ein Inhaltsverzeichnis, rechts der
    Hilfetext (ui/help_text.py). Ein Klick auf einen Abschnitt links
    springt an die passende Stelle im Text.
    """

    def __init__(self, parent=None, anchor: str | None = None):

        super().__init__(parent)

        self.setWindowTitle(tr("orphan-detector - Hilfe"))
        self.resize(950, 700)

        layout = QVBoxLayout(self)

        body = QHBoxLayout()

        self.toc = QListWidget()
        self.toc.setMaximumWidth(280)
        self.toc.setToolTip(tr("Inhaltsverzeichnis - Klick springt zum Abschnitt"))

        sections, help_html = get_help(get_language())

        for key, title in sections:
            toc_item = QListWidgetItem(title)
            toc_item.setData(Qt.ItemDataRole.UserRole, key)
            self.toc.addItem(toc_item)

        body.addWidget(self.toc, 1)

        self.browser = QTextBrowser()
        self.browser.setOpenLinks(False)
        self.browser.setHtml(help_html)
        body.addWidget(self.browser, 3)

        layout.addLayout(body)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)

        close_btn = QPushButton(tr("Schließen"))
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)

        self.toc.currentItemChanged.connect(self._on_toc_changed)
        self.browser.anchorClicked.connect(self._on_anchor_clicked)

        if anchor:
            self.go_to(anchor)

    def go_to(self, anchor: str):

        self.browser.scrollToAnchor(anchor)

        for row in range(self.toc.count()):

            if self.toc.item(row).data(Qt.ItemDataRole.UserRole) == anchor:
                self.toc.blockSignals(True)
                self.toc.setCurrentRow(row)
                self.toc.blockSignals(False)
                break

    def _on_toc_changed(self, current, previous):

        if current is not None:
            self.browser.scrollToAnchor(current.data(Qt.ItemDataRole.UserRole))

    def _on_anchor_clicked(self, url):

        fragment = url.fragment()

        if fragment:
            self.go_to(fragment)


# -----------------------------
# Main window
# -----------------------------

class OrphanCleanerGUI(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("orphan-detector")
        self.resize(self._initial_size())

        self.results = []
        self._scan_worker: ScanWorker | None = None
        self._delete_worker: DeleteWorker | None = None
        self._verify_workers: list[VerifyWorker] = []
        self._web_workers: list[WebLookupWorker] = []

        self.config = ConfigLoader().load()
        set_language(self.config.language)
        self.safety = SafetyEngine(self.config.whitelist, self.config.blacklist)

        self._build_ui()
        self._build_menu()

        # erst nach dem Anzeigen des Fensters fragen
        QTimer.singleShot(0, self._check_config_health)

    # -------------------------
    # Setup
    # -------------------------

    # Startgröße: so breit, dass alle Spalten (Stufe, Score, Pfad, Kategorie,
    # Letzte Änderung, Größe, Elemente) samt Seitenleiste vollständig sichtbar sind
    START_WIDTH = 1520
    START_HEIGHT = 760

    def _initial_size(self) -> QSize:
        """Startgröße, aber nie größer als der verfügbare Bildschirm."""

        screen = QGuiApplication.primaryScreen()

        if screen is None:
            return QSize(self.START_WIDTH, self.START_HEIGHT)

        available = screen.availableGeometry()

        return QSize(
            min(self.START_WIDTH, int(available.width() * 0.97)),
            min(self.START_HEIGHT, int(available.height() * 0.92)),
        )

    def _build_menu(self):

        # --- Verwaiste Pakete: direkt in der Menüleiste (ein Klick, kein Untermenü) ---

        packages_action = QAction(tr("Verwaiste &Pakete..."), self)
        packages_action.setStatusTip(
            tr("Findet Pakete, die niemand mehr braucht, prüft sie und entfernt sie nach Bestätigung")
        )
        packages_action.triggered.connect(self.open_pkg_orphans)
        self.menuBar().addAction(packages_action)

        # --- Sprache: die Sprachen stehen direkt im Menü ---

        language_menu = self.menuBar().addMenu(tr("&Sprache"))
        language_menu.setMinimumWidth(180)
        language_menu.setStatusTip(tr("Sprache der Benutzeroberfläche wählen"))

        self._language_group = QActionGroup(self)
        self._language_group.setExclusive(True)

        for code, name in LANGUAGES:

            action = QAction(name, self)
            action.setCheckable(True)
            action.setChecked(code == self.config.language)
            action.triggered.connect(lambda _checked, c=code: self.change_language(c))

            self._language_group.addAction(action)
            language_menu.addAction(action)

        # --- Hilfe ---

        help_menu = self.menuBar().addMenu(tr("&Hilfe"))

        help_action = QAction(tr("&Anleitung und Funktionsweise"), self)
        help_action.setShortcut(QKeySequence("F1"))
        help_action.setStatusTip(tr("Ausführliche Beschreibung, was das Programm macht und wie es funktioniert"))
        help_action.triggered.connect(lambda: self.show_help())
        help_menu.addAction(help_action)

        quick_action = QAction(tr("&Schnellstart"), self)
        quick_action.setStatusTip(tr("Die wichtigsten Schritte in Kürze"))
        quick_action.triggered.connect(lambda: self.show_help("schnellstart"))
        help_menu.addAction(quick_action)

        verify_help_action = QAction(tr("&Ergebnisse überprüfen (Prüfen...)"), self)
        verify_help_action.setStatusTip(tr("Wie du die Treffer verifizierst"))
        verify_help_action.triggered.connect(lambda: self.show_help("pruefen"))
        help_menu.addAction(verify_help_action)

        score_action = QAction(tr("S&tufen und Score verstehen"), self)
        score_action.setStatusTip(tr("Was „Belegt“, „Wahrscheinlich“ und „Unklar“ bedeuten"))
        score_action.triggered.connect(lambda: self.show_help("stufen"))
        help_menu.addAction(score_action)

        help_menu.addSeparator()

        log_action = QAction(tr("&Protokoll-Ordner öffnen"), self)
        log_action.setStatusTip(tr("Öffnet den Ordner mit der Logdatei (hilfreich bei der Fehlersuche)"))
        log_action.triggered.connect(self.open_log_folder)
        help_menu.addAction(log_action)

        safety_action = QAction(tr("Sch&utz, Löschen und Wiederherstellen"), self)
        safety_action.setStatusTip(tr("Whitelist, Papierkorb und Wiederherstellung"))
        safety_action.triggered.connect(lambda: self.show_help("schutz"))
        help_menu.addAction(safety_action)

        help_menu.addSeparator()

        about_action = QAction(tr("&Über orphan-detector"), self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def change_language(self, code: str):
        """Wechselt die Sprache sofort, speichert sie und baut Menü und Oberfläche neu auf."""

        if code == self.config.language:
            return

        busy = (
            (self._scan_worker is not None and self._scan_worker.isRunning())
            or (self._delete_worker is not None and self._delete_worker.isRunning())
        )

        if busy:
            QMessageBox.information(
                self,
                tr("Sprache"),
                tr("Die Sprache kann nicht gewechselt werden, solange ein Scan oder Löschvorgang läuft."),
            )

            for action in self._language_group.actions():
                action.setChecked(action.text() == dict(LANGUAGES).get(self.config.language))

            return

        self.config.language = code
        set_language(code)
        ConfigLoader().save(self.config)

        results = self.results
        search_text = self.search_box.text()
        view_key = self.view_combo.currentData()

        self.menuBar().clear()
        self._build_menu()

        self._build_ui()

        index = self.view_combo.findData(view_key)

        if index >= 0:
            self.view_combo.setCurrentIndex(index)

        self.search_box.setText(search_text)

        if results:
            self.model.set_results(results)
            self._show_counts()

    def show_help(self, anchor: str | None = None):

        dialog = HelpDialog(self, anchor)
        dialog.exec()

    def show_about(self):

        QMessageBox.about(
            self,
            tr("Über orphan-detector"),
            "<b>orphan-detector</b><br>"
            + tr("Version {version}", version=__version__)
            + "<br><br>"
            + tr("Findet verwaiste Konfigurations-, Cache- und Datenordner im Home-Verzeichnis von Programmen, die nicht mehr installiert sind, schlägt sie vor und verschiebt sie auf Wunsch in den Papierkorb. Verwaiste Pakete lassen sich über „Verwaiste Pakete...“ in der Menüleiste prüfen und entfernen.")
            + "<br><br>"
            + tr("Hilfe: Menü <i>{menu}</i> oder Taste F1.", menu=tr("Hilfe"))
        )

    def _build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)

        # --- top bar: search + view level ---

        top_bar = QHBoxLayout()

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(tr("Suche nach Name oder Kategorie..."))
        self.search_box.setToolTip(tr("Ergebnisse nach Name, Pfad oder Kategorie filtern"))
        top_bar.addWidget(self.search_box, 3)

        view_label = QLabel(tr("Anzeigen:"))
        view_label.setToolTip(tr("Welche Stufen in der Tabelle sichtbar sind - und damit gelöscht werden dürfen"))
        top_bar.addWidget(view_label)

        self.view_combo = QComboBox()

        for key, (text, _rank) in VIEW_LEVELS.items():
            self.view_combo.addItem(tr(text), key)

        start_index = self.view_combo.findData(
            self.config.default_view if self.config.default_view in VIEW_LEVELS else DEFAULT_VIEW
        )
        self.view_combo.setCurrentIndex(max(0, start_index))
        self.view_combo.setToolTip(
            tr("Nur belegte Überreste: am sichersten. Belegte + wahrscheinliche: Standard. Alle Kandidaten: zeigt auch unklare Einträge. Die Auswahl gilt auch fürs Löschen.")
        )
        top_bar.addWidget(self.view_combo, 2)

        self.select_visible_btn = QPushButton(tr("Alle sichtbaren auswählen"))
        self.select_visible_btn.setToolTip(
            tr("Hakt alle aktuell sichtbaren (gefilterten) Einträge an - geschützte werden übersprungen")
        )
        top_bar.addWidget(self.select_visible_btn)

        root_layout.addLayout(top_bar)

        # --- body: table + sidebar ---

        body = QHBoxLayout()

        self.model = ScanResultModel(whitelist=self.config.whitelist)

        self.proxy = ResultsFilterProxy()
        self.proxy.setSourceModel(self.model)

        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 30)
        header.setSectionResizeMode(TIER_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(SCORE_COLUMN, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(SCORE_COLUMN, SCORE_COLUMN_WIDTH)
        header.setSectionResizeMode(CATEGORY_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(SIZE_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(COUNT_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(LAST_ACCESS_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(PATH_COLUMN, QHeaderView.ResizeMode.Stretch)

        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.setTextElideMode(Qt.TextElideMode.ElideMiddle)
        self.table.setWordWrap(False)

        self.table.viewport().setToolTip(tr("Scan-Ergebnisse - Rechtsklick auf einen Eintrag zum Schützen"))
        body.addWidget(self.table, 7)

        # --- sidebar ---

        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)

        self.scan_btn = QPushButton(tr("Scan"))
        self.scan_btn.setToolTip(tr("Startet die Suche nach verwaisten Konfigurations-, Cache- und Datenordnern"))
        sidebar_layout.addWidget(self.scan_btn)

        self.verify_btn = QPushButton(tr("Eintrag prüfen..."))
        self.verify_btn.setToolTip(
            tr("Untersucht den markierten Eintrag genauer: Pakete, Paketprotokoll, laufende Prozesse, Inhalt und letzte Änderung")
        )
        sidebar_layout.addWidget(self.verify_btn)

        self.web_btn = QPushButton(tr("Im Internet nachschlagen..."))
        self.web_btn.setToolTip(
            tr("Fragt Paket-Repositories, PyPI und npm nach dem Namen des markierten Eintrags und zeigt, was das Programm ist (es wird nur der Ordnername übertragen)")
        )
        sidebar_layout.addWidget(self.web_btn)

        self.delete_btn = QPushButton(tr("Löschen (in Papierkorb)"))
        self.delete_btn.setToolTip(
            tr("Verschiebt die angehakten Einträge in den Papierkorb (nur Stufen, die unter \"Anzeigen\" gewählt sind) - sie können wiederhergestellt werden")
        )
        sidebar_layout.addWidget(self.delete_btn)

        self.restore_btn = QPushButton(tr("Papierkorb / Wiederherstellen"))
        self.restore_btn.setToolTip(tr("Öffnet den Papierkorb, um gelöschte Einträge wiederherzustellen"))
        sidebar_layout.addWidget(self.restore_btn)

        self.pkg_btn = QPushButton(tr("Verwaiste Pakete..."))
        self.pkg_btn.setToolTip(
            tr("Findet Pakete, die niemand mehr braucht, prüft sie und entfernt sie nach Bestätigung")
        )
        sidebar_layout.addWidget(self.pkg_btn)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(28)
        self.progress.setStyleSheet(
            "QProgressBar { min-height: 28px; max-height: 28px; border: 1px solid gray; "
            "border-radius: 4px; text-align: center; background-color: palette(base); }"
            "QProgressBar::chunk { background-color: palette(highlight); border-radius: 3px; }"
        )
        self.progress.setToolTip(tr("Fortschritt des laufenden Scans"))
        self.progress.hide()   # nur während eines Scans sichtbar
        sidebar_layout.addWidget(self.progress)

        self.stage_label = QLabel("")
        self.stage_label.setStyleSheet("color: gray;")
        self.stage_label.hide()
        sidebar_layout.addWidget(self.stage_label)

        self.selection_label = QLabel(tr("Ausgewählt: {n} Einträge ({size})", n=0, size=format_size(0)))
        self.selection_label.setToolTip(
            tr("Anzahl und Gesamtgröße der angehakten Einträge - so viel Speicherplatz wird beim Löschen (in den Papierkorb) bewegt")
        )
        sidebar_layout.addWidget(self.selection_label)

        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setToolTip(tr("Details zum markierten Eintrag"))
        sidebar_layout.addWidget(self.detail, 1)

        body.addWidget(sidebar, 3)

        root_layout.addLayout(body)

        # --- status bar ---

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage(tr("Bereit"))

        # --- wiring ---

        self.scan_btn.clicked.connect(self.start_scan)
        self.verify_btn.clicked.connect(lambda: self.verify_selected())
        self.web_btn.clicked.connect(lambda: self.web_lookup_selected())
        self.delete_btn.clicked.connect(self.on_delete_clicked)
        self.restore_btn.clicked.connect(self.on_restore_clicked)
        self.pkg_btn.clicked.connect(self.open_pkg_orphans)
        self.search_box.textChanged.connect(self.proxy.set_search_text)
        self.view_combo.currentIndexChanged.connect(self._on_view_changed)
        self.model.dataChanged.connect(lambda *args: self._update_selection_summary())
        self.model.modelReset.connect(self._update_selection_summary)
        self.select_visible_btn.clicked.connect(self._select_all_visible)
        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)
        self.table.customContextMenuRequested.connect(self._show_context_menu)

        # sync proxy filter with the slider's initial (config-based) value
        self.proxy.set_min_rank(self._view_rank())

    # -------------------------
    # Scan
    # -------------------------

    def start_scan(self):

        if self._scan_worker is not None and self._scan_worker.isRunning():
            return

        self.scan_btn.setEnabled(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.stage_label.setText(tr("Scanne... das kann etwas dauern"))
        self.stage_label.show()
        self.progress.show()

        self._scan_worker = ScanWorker()
        self._scan_worker.stage_changed.connect(self._on_scan_stage)
        self._scan_worker.progress_changed.connect(self._on_scan_progress)
        self._scan_worker.finished_scan.connect(self._on_scan_done)
        self._scan_worker.failed.connect(self._on_scan_failed)
        self._scan_worker.start()

    def _on_scan_stage(self, text):

        self.stage_label.setText(text)

    def _on_scan_progress(self, current, total):

        if total <= 0:
            return

        if self.progress.maximum() != total:
            self.progress.setRange(0, total)

        if not self.progress.isTextVisible():
            self.progress.setTextVisible(True)
            self.progress.setFormat("%p% (%v/%m)")

        self.progress.setValue(current)

    def _on_scan_done(self, results):

        self.results = results
        self.model.set_results(results)

        self.scan_btn.setEnabled(True)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.hide()
        self.stage_label.hide()
        self._show_counts()

    def _on_scan_failed(self, message):

        self.scan_btn.setEnabled(True)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.hide()
        self.stage_label.hide()
        self.status.showMessage(tr("Scan fehlgeschlagen: {message}", message=message))

    # -------------------------
    # Filtering
    # -------------------------

    def _view_rank(self) -> int:
        """Kleinster sichtbarer (und löschbarer) Stufenrang laut Auswahlfeld."""

        key = self.view_combo.currentData() or DEFAULT_VIEW

        return VIEW_LEVELS.get(key, VIEW_LEVELS[DEFAULT_VIEW])[1]

    def _on_view_changed(self, _index):

        self.proxy.set_min_rank(self._view_rank())
        self._show_counts()

    def _update_selection_summary(self):

        items = self.model.checked_items()
        total = sum(i.metadata.size_bytes for i in items if i.metadata)

        self.selection_label.setText(tr("Ausgewählt: {n} Einträge ({size})", n=len(items), size=format_size(total)))

    def _tier_counts(self) -> dict:

        counts = {"confirmed": 0, "likely": 0, "unclear": 0}

        for r in self.results:
            counts[r.tier] = counts.get(r.tier, 0) + 1

        return counts

    def _show_counts(self):

        if not self.results:
            self.status.showMessage(tr("Keine Kandidaten gefunden"))
            return

        c = self._tier_counts()

        visible_size = 0

        for view_row in range(self.proxy.rowCount()):

            source_row = self.proxy.mapToSource(self.proxy.index(view_row, 0)).row()
            item = self.model.result_at(source_row)

            if item and item.metadata:
                visible_size += item.metadata.size_bytes

        self.status.showMessage(
            tr(
                "{shown} von {total} Kandidaten angezeigt (zusammen {size}) - {confirmed} belegt, {likely} wahrscheinlich, {unclear} unklar",
                shown=self.proxy.rowCount(), total=len(self.results), size=format_size(visible_size),
                confirmed=c["confirmed"], likely=c["likely"], unclear=c["unclear"],
            )
        )

    def _select_all_visible(self):

        rows = set(self.model._checked)

        for view_row in range(self.proxy.rowCount()):

            source_index = self.proxy.mapToSource(self.proxy.index(view_row, 0))
            item = self.model.result_at(source_index.row())

            if item and not self.model.is_protected(item):
                rows.add(source_index.row())

        self.model.set_checked_rows(rows)

    # -------------------------
    # Selection / detail panel
    # -------------------------

    def _current_source_row(self):

        indexes = self.table.selectionModel().selectedRows()

        if not indexes:
            return None

        return self.proxy.mapToSource(indexes[0]).row()

    def _on_selection_changed(self, selected, deselected):

        row = self._current_source_row()

        if row is None:
            return

        item = self.model.result_at(row)

        if item is None:
            return

        protected_note = (
            "\n\n" + tr("[Geschützt - wird nie zum Löschen vorgeschlagen]") if self.model.is_protected(item) else ""
        )

        unknown = tr("unbekannt")

        if item.metadata:
            size_line = tr("{size} ({count} Elemente)", size=format_size(item.metadata.size_bytes),
                           count=item.metadata.file_count)
        else:
            size_line = unknown

        access_text = format_last_access(item.metadata) if item.metadata else unknown

        reasons = "\n".join(f"- {describe_tag(t)}" for t in item.tags)

        if not reasons:
            reasons = "- " + tr("Kein ähnlich benanntes installiertes Programm gefunden")

        self.detail.setPlainText(
            f"{tr('Name')}: {item.path.name}\n"
            f"{tr('Speicherort')}: {item.path.parent}\n"
            f"{tr('Voller Pfad')}: {item.path}\n\n"
            f"{tr('Größe')}: {size_line}\n"
            f"{tr('Stufe')}: {tier_label(item.tier)}\n"
            f"{tr('Score')}: {item.score_hint}\n"
            f"{tr('Kategorie')}: {item.category}\n"
            f"{tr('Letzte Änderung')}: {access_text}\n\n"
            f"{tr('Begründung')}:\n{reasons}\n\n"
            f"{tr('Tipp: Rechtsklick -> Prüfen... untersucht diesen Eintrag genauer.')}"
            f"{protected_note}"
        )

    def _show_context_menu(self, pos):

        indexes = self.table.selectionModel().selectedRows()

        if not indexes:
            return

        source_index = self.proxy.mapToSource(indexes[0])
        item = self.model.result_at(source_index.row())

        if item is None:
            return

        menu = QMenu(self)
        menu.setToolTipsVisible(True)

        verify_action = QAction(tr("Prüfen..."), self)
        verify_action.setToolTip(
            tr("Untersucht diesen Eintrag genauer (Pakete, Paketprotokoll, Prozesse, Inhalt, letzte Änderung)")
        )
        verify_action.triggered.connect(lambda: self.verify_selected(item))
        menu.addAction(verify_action)

        web_action = QAction(tr("Im Internet nachschlagen..."), self)
        web_action.setToolTip(
            tr("Fragt Paket-Repositories, PyPI und npm nach diesem Namen und zeigt, was das Programm ist (es wird nur der Ordnername übertragen)")
        )
        web_action.triggered.connect(lambda: self.web_lookup_selected(item))
        menu.addAction(web_action)

        menu.addSeparator()

        if self.model.is_protected(item):

            protect_action = QAction(tr("Bereits geschützt"), self)
            protect_action.setEnabled(False)
            protect_action.setToolTip(tr("Dieser Eintrag steht bereits auf der Whitelist"))
            menu.addAction(protect_action)

        else:

            protect_action = QAction(tr("Schützen (zur Whitelist hinzufügen)"), self)
            protect_action.setToolTip(
                tr("Nimmt den Ordnernamen in die Whitelist auf - er wird nie wieder zum Löschen vorgeschlagen")
            )
            protect_action.triggered.connect(lambda: self._protect_item(item))
            menu.addAction(protect_action)

        menu.exec(self.table.viewport().mapToGlobal(pos))

    def verify_selected(self, item=None):

        if item is None:

            row = self._current_source_row()

            if row is not None:
                item = self.model.result_at(row)

        if item is None:
            QMessageBox.information(self, tr("Prüfen"), tr("Bitte zuerst einen Eintrag in der Tabelle markieren."))
            return

        # beendete Hintergrund-Threads aufräumen
        self._verify_workers = [w for w in self._verify_workers if not w.isFinished()]

        dialog = VerifyDialog(self, item)

        worker = VerifyWorker(item.path)
        worker.finished_verify.connect(dialog.show_report)
        worker.failed.connect(dialog.show_error)

        self._verify_workers.append(worker)

        worker.start()

        dialog.exec()

        # Dialog zu: nichts mehr an ihn zustellen und aufräumen
        for signal, slot in (
            (worker.finished_verify, dialog.show_report),
            (worker.failed, dialog.show_error),
        ):
            try:
                signal.disconnect(slot)
            except TypeError:
                pass

        dialog.deleteLater()

    def _check_config_health(self):
        """
        War die Konfigurationsdatei beschädigt, ist die Whitelist leer. Dann ist
        das Löschen gesperrt, bis der Nutzer entscheidet (neu beginnen oder
        die Datei reparieren).
        """

        if not self.config.locked:
            return

        text = tr(
            "Die Konfigurationsdatei konnte nicht gelesen werden:\n{path}\n\nFehler: {error}\n\n"
            "Ohne sie sind die Whitelist (geschützte Ordner) und deine Einstellungen nicht verfügbar. "
            "Aus Sicherheitsgründen ist das Löschen deshalb gesperrt.",
            path=DEFAULT_CONFIG_PATH, error=self.config.load_error,
        )

        if self.config.broken_backup:
            text += "\n\n" + tr("Eine Kopie der defekten Datei wurde gespeichert:\n{backup}", backup=self.config.broken_backup)

        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(tr("Konfiguration beschädigt"))
        box.setText(text)

        reset_btn = None

        if self.config.broken_backup:
            reset_btn = box.addButton(tr("Mit leerer Konfiguration neu beginnen"), QMessageBox.ButtonRole.AcceptRole)

        folder_btn = box.addButton(tr("Konfigurationsordner öffnen"), QMessageBox.ButtonRole.ActionRole)
        lock_btn = box.addButton(tr("Gesperrt weiterarbeiten"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(lock_btn)

        box.exec()

        clicked = box.clickedButton()

        if reset_btn is not None and clicked is reset_btn:

            self.config.load_error = ""
            self.config.broken_backup = ""
            ConfigLoader().save(self.config)

            self.status.showMessage(
                tr("Konfiguration wurde neu angelegt. Die defekte Datei bleibt als Sicherung erhalten."), 10000
            )

        elif clicked is folder_btn:

            QDesktopServices.openUrl(QUrl.fromLocalFile(str(DEFAULT_CONFIG_PATH.parent)))

    def _warn_delete_locked(self):

        QMessageBox.warning(
            self,
            tr("Löschen gesperrt"),
            tr(
                "Das Löschen ist gesperrt, weil die Konfigurationsdatei beschädigt ist (die Whitelist ist nicht verfügbar).\n\n"
                "Repariere die Datei {path} und starte das Programm neu, oder wähle beim Start "
                "„Mit leerer Konfiguration neu beginnen“.",
                path=DEFAULT_CONFIG_PATH,
            ),
        )

    def open_log_folder(self):

        from core.log import log_dir

        folder = log_dir()
        folder.mkdir(parents=True, exist_ok=True)

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def web_lookup_selected(self, item=None):

        if item is None:

            row = self._current_source_row()

            if row is not None:
                item = self.model.result_at(row)

        if item is None:
            QMessageBox.information(
                self, tr("Im Internet nachschlagen"), tr("Bitte zuerst einen Eintrag in der Tabelle markieren.")
            )
            return

        self._web_workers = [w for w in self._web_workers if not w.isFinished()]

        dialog = WebInfoDialog(self, item)

        home = str(Path.home())
        location = str(item.path.parent)
        location = "~" + location[len(home):] if location.startswith(home) else location

        worker = WebLookupWorker(item.path.name, location)
        worker.finished_lookup.connect(dialog.show_info)

        self._web_workers.append(worker)

        worker.start()

        dialog.exec()

        try:
            worker.finished_lookup.disconnect(dialog.show_info)
        except TypeError:
            pass

        dialog.deleteLater()

    def _protect_item(self, item):

        name = item.path.name.lower()

        self.config.whitelist.add(name)
        saved = ConfigLoader().save(self.config)

        self.safety = SafetyEngine(self.config.whitelist, self.config.blacklist)
        self.model.set_whitelist(self.config.whitelist)

        if saved:
            self.status.showMessage(tr("Geschützt: {name}", name=name), 5000)
        else:
            self.status.showMessage(
                tr("Geschützt, aber nur bis zum Beenden (Konfiguration beschädigt): {name}", name=name), 10000
            )

    # -------------------------
    # Delete
    # -------------------------

    def on_delete_clicked(self):

        if self.config.locked:
            self._warn_delete_locked()
            return

        checked = self.model.checked_items()

        if not checked:

            row = self._current_source_row()

            if row is not None:

                item = self.model.result_at(row)

                if item is not None:
                    checked = [item]

        if not checked:
            QMessageBox.information(self, tr("Löschen"), tr("Keine Einträge ausgewählt."))
            return

        allowed_items = []
        blocked_items = []

        min_rank = self._view_rank()

        for item in checked:

            if self.safety.allowed_tier(item.path, TIER_RANK.get(item.tier, 0), min_rank):
                allowed_items.append(item)
            else:
                blocked_items.append(item)

        if blocked_items:

            names = "\n".join(f"- {b.path}" for b in blocked_items)

            QMessageBox.warning(
                self,
                tr("Geschützte Einträge übersprungen"),
                tr(
                    "{n} Eintrag/Einträge sind geschützt oder gehören zu einer Stufe, die in der aktuellen Anzeige ({view}) nicht enthalten ist, und werden übersprungen:\n\n{names}",
                    n=len(blocked_items), view=self.view_combo.currentText(), names=names,
                )
            )

        if not allowed_items:
            return

        total_size = sum(i.metadata.size_bytes for i in allowed_items if i.metadata)

        preview = "\n".join(
            f"[{tier_label(i.tier)}] "
            f"{format_size(i.metadata.size_bytes) if i.metadata else '?':>10}  {i.path}"
            for i in allowed_items[:15]
        )

        if len(allowed_items) > 15:
            preview += "\n" + tr("... und {n} weitere", n=len(allowed_items) - 15)

        warnings = ""

        data_items = [i for i in allowed_items if i.category == "data"]
        container_items = [i for i in allowed_items if i.category in ("flatpak", "snap")]
        unclear_items = [i for i in allowed_items if i.tier == TIER_UNCLEAR]

        if container_items:

            container_size = sum(i.metadata.size_bytes for i in container_items if i.metadata)

            warnings += tr(
                "ACHTUNG: {n} Eintrag/Einträge stammen aus Flatpak-/Snap-Datenordnern (~/.var/app, ~/snap, zusammen {size}). Dort liegen oft persönliche Daten wie Spielstände, Profile oder Datenbanken. Wirf vorher einen Blick hinein (Rechtsklick -> Prüfen...).\n\n",
                n=len(container_items), size=format_size(container_size),
            )

        if data_items:

            data_size = sum(i.metadata.size_bytes for i in data_items if i.metadata)

            warnings += tr(
                "ACHTUNG: {n} Eintrag/Einträge stammen aus dem Ordner 'data' (~/.local/share, zusammen {size}). Dort liegen oft persönliche Daten wie Spielstände, Profile oder Datenbanken. Wirf vorher einen Blick hinein (Rechtsklick -> Prüfen...).\n\n",
                n=len(data_items), size=format_size(data_size),
            )

        if unclear_items:

            warnings += tr(
                "HINWEIS: {n} Eintrag/Einträge sind als 'Unklar' eingestuft - es gibt widersprüchliche Hinweise, ob sie noch gebraucht werden.\n\n",
                n=len(unclear_items),
            )

        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(tr("Löschen bestätigen"))
        box.setText(
            tr(
                "{n} Element(e) in den Papierkorb verschieben?\n\nGesamtgröße: {size}\n\n{warnings}{preview}",
                n=len(allowed_items), size=format_size(total_size), warnings=warnings, preview=preview,
            )
        )
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        box.button(QMessageBox.StandardButton.Yes).setText(tr("Ja"))
        box.button(QMessageBox.StandardButton.No).setText(tr("Nein"))

        box.exec()

        if box.clickedButton() is not box.button(QMessageBox.StandardButton.Yes):
            return

        self.delete_btn.setEnabled(False)
        self.status.showMessage(tr("Lösche..."))

        self._delete_worker = DeleteWorker(allowed_items)
        self._delete_worker.finished_delete.connect(self._on_delete_done)
        self._delete_worker.start()

    def _on_delete_done(self, succeeded, errors):

        self.delete_btn.setEnabled(True)

        if succeeded:

            succeeded_set = set(succeeded)
            self.results = [r for r in self.results if r.path not in succeeded_set]
            self.model.remove_paths(succeeded_set)

        if errors:

            text = "\n".join(f"{p}: {e}" for p, e in errors)
            QMessageBox.critical(self, tr("Fehler beim Löschen"), text)

        summary = tr("{n} Element(e) gelöscht", n=len(succeeded))

        if errors:
            summary += tr(", {n} Fehler", n=len(errors))

        self.status.showMessage(summary, 8000)

    # -------------------------
    # Restore
    # -------------------------

    def on_restore_clicked(self):

        dialog = RestoreDialog(self)
        dialog.exec()

    def open_pkg_orphans(self):
        """Fenster "Verwaiste Pakete"; danach wird ein neuer Scan angeboten, falls Pakete entfernt wurden."""

        dialog = PackageOrphansDialog(self)
        dialog.exec()

        if not dialog.removed_any:
            return

        answer = QMessageBox.question(
            self,
            tr("Neuer Scan?"),
            tr("Es wurden Pakete entfernt. Jetzt neu scannen, um Überreste dieser Programme im Home-Verzeichnis zu finden?"),
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.start_scan()


# -----------------------------
# Entry point
# -----------------------------

APP_ID = "orphan-detector"


def load_app_icon() -> QIcon:
    """
    Programm-Icon: zuerst aus dem Icon-Theme (so installiert es das Paket nach
    /usr/share/icons/hicolor), sonst aus dem Ordner data/icons neben dem
    Quellcode (Start direkt aus dem Projektordner). PNG vor SVG, weil das
    Laden von SVG das Qt-Modul QtSvg voraussetzt.
    """

    icon = QIcon.fromTheme(APP_ID)

    if not icon.isNull():
        return icon

    root = Path(__file__).resolve().parent.parent / "data" / "icons"

    for candidate in (
        root / "hicolor" / "256x256" / "apps" / f"{APP_ID}.png",
        root / f"{APP_ID}.svg",
    ):
        if candidate.is_file():
            return QIcon(str(candidate))

    return QIcon()


def run():

    from core.log import install_excepthooks, setup_logging

    setup_logging()
    install_excepthooks()

    app = QApplication(sys.argv)

    # Name der .desktop-Datei: damit ordnen Wayland und die Taskleiste das Fenster
    # dem Menüeintrag samt Icon zu
    app.setApplicationName(APP_ID)
    app.setDesktopFileName(APP_ID)
    app.setWindowIcon(load_app_icon())

    window = OrphanCleanerGUI()
    window.show()

    app.exec()


if __name__ == "__main__":
    run()
