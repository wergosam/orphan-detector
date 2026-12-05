"""
ui/pkg_dialog.py

Fenster "Verwaiste Pakete": findet Pakete, die niemand mehr braucht, prüft sie
und entfernt sie nach Bestätigung. Die Logik steckt in core/pkg_orphans.py,
die Texte in core/pkg_report.py - hier ist nur die Oberfläche.

Ablauf beim Entfernen:
    Auswahl -> Simulation (was würde wirklich entfernt?) -> Prüfung auf Risiken
    -> Bestätigung mit Befehl -> Sicherung der Liste -> Entfernen über pkexec
    -> Nachprüfung (ist es wirklich weg?) -> Liste neu einlesen
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QGuiApplication
from PyQt6.QtWidgets import (
    QAbstractItemView, QCheckBox, QDialog, QDialogButtonBox, QHBoxLayout, QHeaderView,
    QInputDialog, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QTextBrowser, QVBoxLayout,
)

from core import pkg_orphans as po
from core.i18n import tr
from core.log import get_logger
from core.metadata import format_size
from core.pkg_report import (
    blocked_text, confirm_html, detail_html, origin_label, tier_label,
)

log = get_logger(__name__)

COL_CHECK, COL_TIER, COL_NAME, COL_VERSION, COL_SIZE, COL_ORIGIN, COL_OPTIONAL = range(7)

TIER_COLORS = {po.TIER_SAFE: "#2e7d32", po.TIER_OPTIONAL: "#ef6c00"}

# pkexec: 126 = Anmeldung abgebrochen / nicht erlaubt, 127 = nicht gefunden
PKEXEC_DENIED = (126, 127)


# -----------------------------
# Hintergrundarbeiter
# -----------------------------

class PkgScanWorker(QThread):

    finished_scan = pyqtSignal(object)

    def run(self):

        try:
            self.finished_scan.emit(po.scan())
        except Exception:
            log.exception("Fehler beim Suchen verwaister Pakete")
            self.finished_scan.emit(po.OrphanScan(error="exception"))


class SimulationWorker(QThread):

    finished_sim = pyqtSignal(object, object)   # (Simulation, CascadeReport)

    def __init__(self, names, scan_result, cascade=False):

        super().__init__()

        self.names = names
        self.scan_result = scan_result
        self.cascade = cascade

    def run(self):

        try:
            simulation = po.simulate(self.names, cascade=self.cascade)
            report = po.assess(self.names, simulation, self.scan_result)
        except Exception as exc:
            log.exception("Fehler bei der Simulation")
            simulation = po.Simulation(ok=False, error=str(exc))
            report = po.assess(self.names, simulation, self.scan_result)

        self.finished_sim.emit(simulation, report)


class CommandWorker(QThread):
    """Führt einen (privilegierten) Befehl aus und meldet die Ausgabe Zeile für Zeile."""

    line = pyqtSignal(str)
    finished_cmd = pyqtSignal(int, object)      # (Exit-Code, noch installierte Pakete)

    def __init__(self, command, check_names=()):

        super().__init__()

        self.command = command
        self.check_names = list(check_names)

    def run(self):

        code = po.run_streaming(self.command, self.line.emit)
        remaining = po.still_installed(self.check_names) if self.check_names else []

        self.finished_cmd.emit(code, remaining)


# -----------------------------
# Bestätigungsfenster
# -----------------------------

class RemovalConfirmDialog(QDialog):

    def __init__(self, parent, report, scan_result, simulation, command_text):

        super().__init__(parent)

        self.setWindowTitle(tr("Pakete entfernen - bitte prüfen"))
        self.resize(720, 560)

        layout = QVBoxLayout(self)

        view = QTextBrowser()
        view.setHtml(confirm_html(report, scan_result, simulation.error))
        view.setToolTip(tr("Alles, was entfernt würde - die Simulation ändert nichts am System"))
        layout.addWidget(view, 1)

        layout.addWidget(QLabel(tr("Befehl, der ausgeführt wird:")))

        self.command_text = command_text
        command_box = QLineEdit(command_text)
        command_box.setReadOnly(True)
        command_box.setToolTip(tr("Derselbe Befehl lässt sich auch im Terminal ausführen"))
        layout.addWidget(command_box)

        self.confirm_box = QCheckBox(tr("Ich habe die Liste geprüft und möchte diese Pakete entfernen"))
        self.confirm_box.setToolTip(tr("Erst nach dem Anhaken lässt sich das Entfernen starten"))
        layout.addWidget(self.confirm_box)

        buttons = QDialogButtonBox()
        self.remove_btn = buttons.addButton(tr("Entfernen"), QDialogButtonBox.ButtonRole.AcceptRole)
        self.copy_btn = buttons.addButton(tr("Befehl kopieren"), QDialogButtonBox.ButtonRole.ActionRole)
        cancel_btn = buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        cancel_btn.setDefault(True)

        self.remove_btn.setEnabled(False)
        self.remove_btn.setToolTip(tr("Entfernt die Pakete nach Anmeldung als Administrator"))
        self.copy_btn.setToolTip(tr("Kopiert den Befehl in die Zwischenablage, um ihn selbst im Terminal auszuführen"))

        self.confirm_box.toggled.connect(self.remove_btn.setEnabled)
        self.copy_btn.clicked.connect(self._copy)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def _copy(self):

        QGuiApplication.clipboard().setText(self.command_text)


# -----------------------------
# Hauptfenster "Verwaiste Pakete"
# -----------------------------

class PackageOrphansDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle(tr("Verwaiste Pakete"))
        self.resize(1100, 700)

        self.removed_any = False

        self._scan_result = po.OrphanScan()
        self._checked: set[str] = set()
        self._worker: QThread | None = None
        self._busy_flag = False
        self._loaded_once = False
        self._pending_removal: list[str] = []
        self._cascade = False

        self._build_ui()

        if not po.supported():
            self._show_unsupported()
            return

        self.reload()

    # -------------------------
    # Aufbau
    # -------------------------

    def _build_ui(self):

        layout = QVBoxLayout(self)

        self.intro = QLabel(tr(
            "Pakete, die als Abhängigkeit installiert wurden und die nichts mehr braucht. "
            "Vor dem Entfernen wird simuliert, was wirklich verschwindet, und die Liste gesichert."
        ))
        self.intro.setWordWrap(True)
        layout.addWidget(self.intro)

        top = QHBoxLayout()

        self.show_optional_box = QCheckBox(tr("Auch nur optional benötigte Pakete anzeigen (riskanter)"))
        self.show_optional_box.setToolTip(tr(
            "Zeigt Pakete, die ein installiertes Programm nur für eine Zusatzfunktion nutzt. "
            "Sie sind nie vorausgewählt - ein Entfernen kann diese Funktion abschalten."
        ))
        self.show_optional_box.toggled.connect(self._populate)
        top.addWidget(self.show_optional_box)

        top.addStretch(1)

        self.select_safe_btn = QPushButton(tr("Alle sicheren auswählen"))
        self.select_safe_btn.setToolTip(tr("Hakt alle sicher verwaisten Repository-Pakete an"))
        self.select_safe_btn.clicked.connect(self._select_safe)
        top.addWidget(self.select_safe_btn)

        self.select_none_btn = QPushButton(tr("Auswahl aufheben"))
        self.select_none_btn.setToolTip(tr("Entfernt alle Häkchen"))
        self.select_none_btn.clicked.connect(self._select_none)
        top.addWidget(self.select_none_btn)

        layout.addLayout(top)

        self.cascade_box = QCheckBox(tr("Nicht mehr benötigte Abhängigkeiten mitentfernen (Kaskade)"))
        self.cascade_box.setToolTip(tr(
            "Aus: es wird genau das Angehakte entfernt. An: zusätzlich auch Abhängigkeiten, die danach nichts mehr zwingend braucht - "
            "optionale Nutzung zählt dabei nicht, es kann also deutlich mehr verschwinden. Die Simulation zeigt es vorher."
        ))
        layout.addWidget(self.cascade_box)

        headers = [
            "", tr("Stufe"), tr("Paket"), tr("Version"), tr("Größe"), tr("Herkunft"), tr("Optional benötigt von"),
        ]

        self.table = QTableWidget(0, len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setWordWrap(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(COL_CHECK, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(COL_CHECK, 30)

        for col in (COL_TIER, COL_VERSION, COL_SIZE, COL_ORIGIN):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

        header.setSectionResizeMode(COL_NAME, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(COL_OPTIONAL, QHeaderView.ResizeMode.Stretch)

        self.table.setToolTip(tr("Kandidaten - Häkchen setzen, dann „Prüfen und entfernen...“ wählen"))
        self.table.itemChanged.connect(self._on_item_changed)
        self.table.currentCellChanged.connect(self._on_current_changed)
        layout.addWidget(self.table, 3)

        self.detail = QTextBrowser()
        self.detail.setToolTip(tr("Einzelprüfung des markierten Pakets"))
        layout.addWidget(self.detail, 2)

        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(2000)
        self.log_view.setPlaceholderText(tr("Ausgabe des Entfernens erscheint hier"))
        self.log_view.setFixedHeight(110)
        layout.addWidget(self.log_view)

        self.summary = QLabel("")
        layout.addWidget(self.summary)

        buttons = QHBoxLayout()

        self.remove_btn = QPushButton(tr("Prüfen und entfernen..."))
        self.remove_btn.setToolTip(tr(
            "Simuliert das Entfernen, zeigt alles, was verschwinden würde, und fragt vor dem Ausführen nach"
        ))
        self.remove_btn.clicked.connect(self._on_remove)
        buttons.addWidget(self.remove_btn)

        self.restore_btn = QPushButton(tr("Wiederherstellen..."))
        self.restore_btn.setToolTip(tr("Installiert Pakete einer früheren Entfernung wieder (aus dem Repository oder dem Paketcache)"))
        self.restore_btn.clicked.connect(self._on_restore)
        buttons.addWidget(self.restore_btn)

        self.refresh_btn = QPushButton(tr("Neu einlesen"))
        self.refresh_btn.setToolTip(tr("Fragt die Paketverwaltung erneut nach verwaisten Paketen"))
        self.refresh_btn.clicked.connect(self.reload)
        buttons.addWidget(self.refresh_btn)

        buttons.addStretch(1)

        self.close_btn = QPushButton(tr("Schließen"))
        self.close_btn.setToolTip(tr("Dialog schließen"))
        self.close_btn.clicked.connect(self.accept)
        buttons.addWidget(self.close_btn)

        layout.addLayout(buttons)

        self._controls = [
            self.show_optional_box, self.cascade_box, self.select_safe_btn, self.select_none_btn,
            self.remove_btn, self.restore_btn, self.refresh_btn, self.table,
        ]

    def _show_unsupported(self):

        self.intro.setText(tr("Das Entfernen verwaister Pakete wird auf dieser Distribution noch nicht unterstützt."))

        for widget in self._controls:
            widget.setEnabled(False)

    # -------------------------
    # Ablaufsteuerung
    # -------------------------

    def _busy(self) -> bool:

        return self._busy_flag

    def _start(self, worker: QThread):
        """Startet einen Arbeiter; der vorige wird zuvor sicher beendet (er steckt nur noch im Auslaufen)."""

        if self._worker is not None:
            self._worker.wait()

        self._worker = worker
        worker.start()

    def _set_busy(self, busy: bool):

        self._busy_flag = busy

        for widget in self._controls:
            widget.setEnabled(not busy)

        self.close_btn.setEnabled(not busy)

    def reject(self):
        """Während ein Vorgang läuft, lässt sich das Fenster nicht schließen (Esc, Kreuz)."""

        if self._busy():
            return

        super().reject()

    def closeEvent(self, event):

        if self._busy():
            event.ignore()
            return

        super().closeEvent(event)

    # -------------------------
    # Liste
    # -------------------------

    def reload(self):

        if self._busy():
            return

        self.summary.setText(tr("Suche läuft..."))
        self._set_busy(True)

        worker = PkgScanWorker()
        worker.finished_scan.connect(self._on_scan_done)
        self._start(worker)

    def _on_scan_done(self, result):

        self._set_busy(False)
        self._scan_result = result

        if not result.supported:
            self._show_unsupported()
            return

        if result.error:
            self.table.setRowCount(0)
            self.summary.setText("")
            QMessageBox.critical(
                self, tr("Fehler"),
                tr("Die Paketliste konnte nicht gelesen werden. Details stehen im Protokoll (Hilfe → Protokoll-Ordner öffnen)."),
            )
            return

        known = {p.name for p in result.packages}

        if not self._loaded_once:
            # beim ersten Laden: nur die sicheren Repository-Waisen vorab anhaken
            self._checked = {p.name for p in result.packages if p.preselected}
            self._loaded_once = True
        else:
            # danach die eigene Auswahl behalten (neue Funde bleiben bewusst ungehakt)
            self._checked &= known

        self._populate()

    def _visible_packages(self):

        show_optional = self.show_optional_box.isChecked()

        return [
            p for p in self._scan_result.packages
            if show_optional or p.tier != po.TIER_OPTIONAL
        ]

    def _populate(self, *_args):

        packages = self._visible_packages()

        self.table.blockSignals(True)
        self.table.setRowCount(len(packages))

        for row, info in enumerate(packages):

            check = QTableWidgetItem()
            check.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            check.setCheckState(Qt.CheckState.Checked if info.name in self._checked else Qt.CheckState.Unchecked)
            check.setData(Qt.ItemDataRole.UserRole, info.name)
            self.table.setItem(row, COL_CHECK, check)

            tier_item = QTableWidgetItem(tier_label(info))
            tier_item.setForeground(QColor(TIER_COLORS.get(info.tier, "gray")))
            self.table.setItem(row, COL_TIER, tier_item)

            self.table.setItem(row, COL_NAME, QTableWidgetItem(info.name))
            self.table.setItem(row, COL_VERSION, QTableWidgetItem(info.version))

            size_item = QTableWidgetItem(format_size(info.size))
            size_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, COL_SIZE, size_item)

            origin_item = QTableWidgetItem(origin_label(info))

            if info.foreign:
                origin_item.setForeground(QColor("#ef6c00"))

            self.table.setItem(row, COL_ORIGIN, origin_item)
            self.table.setItem(row, COL_OPTIONAL, QTableWidgetItem(", ".join(info.optional_for)))

        self.table.blockSignals(False)

        if not packages:
            self.detail.setHtml("<p>" + tr("Keine verwaisten Pakete gefunden.") + "</p>")

        self._update_summary()

    def _on_item_changed(self, item):

        if item.column() != COL_CHECK:
            return

        name = item.data(Qt.ItemDataRole.UserRole)

        if item.checkState() == Qt.CheckState.Checked:
            self._checked.add(name)
        else:
            self._checked.discard(name)

        self._update_summary()

    def _on_current_changed(self, row, _col, _prev_row, _prev_col):

        packages = self._visible_packages()

        if 0 <= row < len(packages):
            self.detail.setHtml(detail_html(packages[row]))

    def _selected_infos(self):

        return [p for p in self._visible_packages() if p.name in self._checked]

    def _update_summary(self):

        chosen = self._selected_infos()

        self.summary.setText(tr(
            "Ausgewählt: {n} Pakete ({size})", n=len(chosen), size=format_size(sum(p.size for p in chosen)),
        ))
        self.remove_btn.setEnabled(bool(chosen) and not self._busy())

    def _select_safe(self):

        self._checked = {p.name for p in self._scan_result.packages if p.preselected}
        self._populate()

    def _select_none(self):

        self._checked = set()
        self._populate()

    # -------------------------
    # Entfernen
    # -------------------------

    def _on_remove(self):

        chosen = self._selected_infos()

        if not chosen or self._busy():
            return

        self.summary.setText(tr("Simulation läuft..."))
        self._set_busy(True)

        # die Wahl gilt für Simulation UND Entfernen - sie wird hier einmal festgehalten
        self._cascade = self.cascade_box.isChecked()

        worker = SimulationWorker([p.name for p in chosen], self._scan_result, self._cascade)
        worker.finished_sim.connect(self._on_simulation_done)
        self._start(worker)

    def _on_simulation_done(self, simulation, report):

        self._set_busy(False)
        self._update_summary()

        if report.blocked:
            QMessageBox.critical(self, tr("Entfernen nicht möglich"), blocked_text(report, self._scan_result))
            return

        command = po.removal_command(report.selected, self._cascade)
        dialog = RemovalConfirmDialog(self, report, self._scan_result, simulation, po.shell_line(command))

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        privileged = po.privileged(command)

        if privileged is None:
            QMessageBox.warning(
                self, tr("Keine Administrator-Anmeldung möglich"),
                tr("pkexec wurde nicht gefunden. Führe diesen Befehl selbst im Terminal aus:") + "\n\n" + po.shell_line(command),
            )
            return

        known = self._scan_result.by_name()
        backup_list = [known[n] for n in report.selected if n in known] + list(report.extras)

        try:
            backup_path = po.save_backup(backup_list)
        except OSError as exc:
            log.exception("Sicherung fehlgeschlagen")
            QMessageBox.critical(
                self, tr("Fehler"),
                tr("Die Sicherung der Liste ist fehlgeschlagen, deshalb wird nichts entfernt:\n{error}", error=exc),
            )
            return

        log.info("Entferne %d Pakete (Sicherung: %s)", len(backup_list), backup_path)

        self._pending_removal = [p.name for p in backup_list]
        self.log_view.clear()
        self.log_view.appendPlainText(po.shell_line(command))
        self.summary.setText(tr("Pakete werden entfernt..."))
        self._set_busy(True)

        worker = CommandWorker(privileged, self._pending_removal)
        worker.line.connect(self.log_view.appendPlainText)
        worker.finished_cmd.connect(self._on_removal_done)
        self._start(worker)

    def _on_removal_done(self, code, remaining):

        self._set_busy(False)

        removed = [n for n in self._pending_removal if n not in set(remaining)]

        if removed:
            self.removed_any = True

        if code in PKEXEC_DENIED:
            QMessageBox.warning(
                self, tr("Abgebrochen"),
                tr("Die Anmeldung als Administrator wurde abgebrochen oder nicht erlaubt. Es wurde nichts entfernt."),
            )
        elif code != 0:
            QMessageBox.critical(
                self, tr("Fehler beim Entfernen"),
                tr("Der Vorgang endete mit Fehlercode {code}. Die Ausgabe steht im Fenster; die Liste wurde gesichert.", code=code),
            )
        elif remaining:
            QMessageBox.warning(
                self, tr("Nicht alles entfernt"),
                tr("{n} Pakete sind noch installiert:", n=len(remaining)) + "\n" + ", ".join(remaining),
            )
        else:
            QMessageBox.information(
                self, tr("Fertig"),
                tr("{n} Pakete wurden entfernt und ihre Entfernung bestätigt.", n=len(removed)),
            )

        self.reload()

    # -------------------------
    # Wiederherstellen
    # -------------------------

    def _on_restore(self):

        if self._busy():
            return

        backups = po.list_backups()

        if not backups:
            QMessageBox.information(self, tr("Wiederherstellen"), tr("Es gibt noch keine Sicherung einer Entfernung."))
            return

        labels = [
            tr("{date} - {n} Pakete", date=b.created.replace("T", " ") or b.path.stem, n=b.count)
            for b in backups
        ]

        label, accepted = QInputDialog.getItem(
            self, tr("Wiederherstellen"), tr("Welche Entfernung rückgängig machen?"), labels, 0, False,
        )

        if not accepted:
            return

        backup = backups[labels.index(label)]
        plan = po.restore_plan(backup, po.cache_dirs())

        if plan.empty:
            QMessageBox.warning(
                self, tr("Wiederherstellen"),
                tr("Keines der Pakete lässt sich wieder installieren (Fremdpakete fehlen im Paketcache):") + "\n" + ", ".join(plan.missing),
            )
            return

        commands = po.restore_commands(plan)
        text = tr("Es werden {n} Pakete wieder installiert.", n=len(backup.packages) - len(plan.missing))

        if plan.missing:
            text += "\n\n" + tr("Nicht möglich (nicht im Paketcache):") + "\n" + ", ".join(plan.missing)

        text += "\n\n" + "\n".join(po.shell_line(c) for c in commands)

        answer = QMessageBox.question(self, tr("Wiederherstellen"), text + "\n\n" + tr("Fortfahren?"))

        if answer != QMessageBox.StandardButton.Yes:
            return

        privileged = po.privileged(po.combine(commands))

        if privileged is None:
            QMessageBox.warning(
                self, tr("Keine Administrator-Anmeldung möglich"),
                tr("pkexec wurde nicht gefunden. Führe diesen Befehl selbst im Terminal aus:") + "\n\n"
                + "\n".join(po.shell_line(c) for c in commands),
            )
            return

        self.log_view.clear()
        self.summary.setText(tr("Pakete werden installiert..."))
        self._set_busy(True)

        worker = CommandWorker(privileged)
        worker.line.connect(self.log_view.appendPlainText)
        worker.finished_cmd.connect(self._on_restore_done)
        self._start(worker)

    def _on_restore_done(self, code, _remaining):

        self._set_busy(False)

        if code in PKEXEC_DENIED:
            QMessageBox.warning(self, tr("Abgebrochen"), tr("Die Anmeldung als Administrator wurde abgebrochen oder nicht erlaubt."))
        elif code != 0:
            QMessageBox.critical(
                self, tr("Fehler"),
                tr("Der Vorgang endete mit Fehlercode {code}. Die Ausgabe steht im Fenster.", code=code),
            )
        else:
            QMessageBox.information(self, tr("Fertig"), tr("Die Pakete wurden wieder installiert."))

        self.reload()
