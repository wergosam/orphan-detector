"""
ui/tui.py

Interactive TUI for orphan-detector.

Features:
- scan is NOT started automatically - user triggers it via
  the "Scan" button or the 's' key
- scan runs in a background thread so the UI never freezes
- selectable scan results
- live score display
- detail panel
- delete / ignore actions
"""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.widgets import (
    DataTable,
    Footer,
    Header,
    Static,
    Button,
    LoadingIndicator,
)
from textual.containers import Horizontal, Vertical
from textual import work

from core.scanner import Scanner
from core.packages import PackageManager
from core.matcher import Matcher
from core.evidence import EvidenceEngine


class OrphanCleanerTUI(App):

    CSS = """
    Screen {
        layout: horizontal;
    }

    DataTable {
        width: 70%;
    }

    #sidebar {
        width: 30%;
        padding: 1;
        border: solid white;
    }

    #detail {
        height: 1fr;
    }

    #scan_btn {
        margin-bottom: 1;
        width: 100%;
    }

    #status {
        margin-top: 1;
        color: $text-muted;
    }

    LoadingIndicator {
        height: 1;
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        ("s", "start_scan", "Scan"),
        ("d", "delete", "Mark delete"),
        ("q", "quit", "Quit"),
    ]

    def __init__(self):

        super().__init__()

        self.results = []
        self.selected = set()
        self._scanning = False

    # -------------------------
    # Setup
    # -------------------------

    def compose(self) -> ComposeResult:

        yield Header()

        with Horizontal():

            self.table = DataTable()
            self.table.add_columns("Score", "Category", "Path")

            yield self.table

            with Vertical(id="sidebar"):

                yield Button("Scan", id="scan_btn", variant="primary")
                yield LoadingIndicator(id="loading")
                yield Static(
                    "No scan has been run yet.\n\n"
                    "Press the Scan button (or 's') to start.",
                    id="detail",
                )
                yield Static("", id="status")

        yield Footer()

    def on_mount(self):

        # Important: nothing is scanned here. The scan only starts
        # once the user explicitly requests it.
        self.query_one("#loading", LoadingIndicator).display = False

    # -------------------------
    # Scan trigger
    # -------------------------

    def on_button_pressed(self, event: Button.Pressed):

        if event.button.id == "scan_btn":
            self.action_start_scan()

    def action_start_scan(self):

        if self._scanning:
            return

        self._scanning = True

        self.query_one("#scan_btn", Button).disabled = True
        self.query_one("#loading", LoadingIndicator).display = True
        self.query_one("#status", Static).update("Scanning... this may take a while")

        self._run_scan()

    @work(thread=True, exclusive=True)
    def _run_scan(self):
        """
        Runs in a background thread so the UI stays responsive.
        """

        results = self._collect_results()

        # hand results back to the UI thread
        self.call_from_thread(self._on_scan_done, results)

    def _collect_results(self):

        scanner = Scanner()
        pkg = PackageManager().load()

        matcher = Matcher(
            packages=pkg.native | pkg.snap,
            flatpak=pkg.flatpak,
            desktop=set(),
            executables=set(),
            aliases={},
            flatpak_ids=pkg.flatpak_ids,
            snaps=pkg.snap,
            flatpak_state=pkg.flatpak_state,
            snap_state=pkg.snap_state,
        )

        raw = scanner.scan()

        evidence = EvidenceEngine(
            installed=pkg.native | pkg.snap | set(pkg.flatpak.keys())
        )

        results = [evidence.apply(matcher.match(r)) for r in raw]

        evidence.sort(results)

        return results

    def _on_scan_done(self, results):

        self.results = results

        self.table.clear()

        for r in self.results:

            self.table.add_row(
                str(r.score_hint),
                r.category,
                str(r.path)
            )

        self._scanning = False

        self.query_one("#scan_btn", Button).disabled = False
        self.query_one("#loading", LoadingIndicator).display = False
        self.query_one("#status", Static).update(
            f"Scan complete - {len(results)} items found"
        )

    # -------------------------
    # Interaction
    # -------------------------

    def on_data_table_row_selected(self, event: DataTable.RowSelected):

        row_index = event.row_index

        if not self.results:
            return

        item = self.results[row_index]

        self.query_one("#detail", Static).update(
            f"[b]Path:[/b]\n{item.path}\n\n"
            f"[b]Score:[/b] {item.score_hint}\n"
            f"[b]Category:[/b] {item.category}\n\n"
            f"[b]Tags:[/b]\n{', '.join(item.tags)}"
        )

    # -------------------------
    # Key bindings
    # -------------------------

    def action_delete(self):

        row = self.table.cursor_row

        if row is None or not self.results:
            return

        item = self.results[row]

        self.selected.add(item.path)

        self.notify(f"Marked for deletion: {item.path}")

    def action_quit(self):

        self.exit()
