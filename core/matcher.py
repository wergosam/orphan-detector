"""
core/matcher.py

Core intelligence layer of orphan-detector.

Responsible for:
- mapping filesystem entries to installed software
- scoring how confident we are that something is ORPHANED
- combining multiple signal sources:
    - pacman / flatpak / snap packages
    - desktop entries
    - executables
    - aliases
    - fuzzy similarity

IMPORTANT - score_hint semantics:

score_hint is an "orphan confidence" from 0 to 100.

- 100 = nothing on the system references this name at all -> very
        likely a genuine orphan, safe to suggest for deletion.
- 0   = the name exactly matches an installed package, Flatpak app,
        desktop entry, executable, or known alias -> this is
        DEFINITELY still in use, never an orphan.
- in between = only a fuzzy/uncertain similarity was found - could
        be a genuinely related leftover folder, or could be an
        unrelated app that just happens to have a similar name.

Anything that gets a hard match (score 0) is filtered out entirely
by match_all() - it's not just "low priority", it's excluded, since
we know for certain it's still installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Dict, Set, List
from difflib import SequenceMatcher

from core.scanner import ScanResult
from core.evidence import strip_rc_suffix, TAG_CONTAINER_REMOVED


# -----------------------------
# Normalization
# -----------------------------

def normalize(name: str) -> str:
    """
    Normalize identifiers for matching.
    """

    return (
        name.lower()
        .replace("-", "")
        .replace("_", "")
        .replace(".", "")
        .replace(" ", "")
    )


# -----------------------------
# Known vendor/brand folder names
# -----------------------------

# Some apps store their cache/config under the VENDOR or organization
# name rather than the package name (e.g. Firefox uses ~/.cache/mozilla,
# not ~/.cache/firefox). This can't be derived from anything on disk -
# there's no package named "mozilla" to match against - so it has to
# be a small curated list of well-known real-world cases. Not
# exhaustive; extend as more false positives turn up.
VENDOR_ALIASES: Dict[str, List[str]] = {
    "mozilla": ["firefox", "thunderbird"],
    "google": ["chrome", "googlechrome", "googleearthpro"],
    "googlechrome": ["chrome", "googlechrome"],
    "chromium": ["chromium", "chromiumbrowser"],
    "microsoft": ["code", "microsoftedge", "teams"],
    "jetbrains": [
        "pycharm", "intellijidea", "webstorm", "clion",
        "goland", "phpstorm", "rider", "datagrip", "androidstudio"
    ],
    "adobe": ["acrobat", "acrobatreader"],
    "valve": ["steam"],
}


# -----------------------------
# Known KDE/Plasma core infrastructure files
# -----------------------------

# Some KDE/Plasma config files (mostly flat "*rc" files directly under
# ~/.config) belong to the desktop session itself rather than to one
# specific, name-matchable package - their filenames have no
# derivable relationship (substring or fuzzy) to any package name,
# e.g. "emailidentities" for KDE PIM's identity manager. These are
# only ever treated as "installed" if Plasma/KDE itself is actually
# present - on a system where KDE was fully removed, a leftover file
# with one of these names would still correctly show up as an orphan.
KDE_CORE_INFRASTRUCTURE_FILES = {
    "emailidentities",
    "userdirsdirs",
    "userdirslocale",
    "mimeappslist",
    "kdeglobals",
    "kwinrc",
    "dolphinrc",
    "plasmarc",
    "plasmanotifyrc",
    "kactivitymanagerdrc",
    "baloofilerc",
    "kscreenlockerrc",
    "ksplashrc",
    "systemsettingsrc",
    "kxkbrc",
    "krunnerrc",
    "kglobalshortcutsrc",
    "kiorc",
    "ktimezonedrc",
    "kwalletrc",
    "kcminputrc",
    "klaunchrc",
    "krdbrc",
    "menus",
}

# Ordner, die zu Desktop-Umgebung, Audio-/Schrift-Stack oder zum
# System selbst gehören und nicht einem einzelnen Paket gleichen Namens.
# Sie würden sonst mit hohem Score als "verwaist" erscheinen, weil kein
# Paket genauso heißt. Normalisierte Namen (siehe normalize()).
KNOWN_SYSTEM_FOLDERS = {
    # ~/.config
    "dconf", "fontconfig", "gtk20", "gtk30", "gtk40", "pulse", "pipewire",
    "wireplumber", "systemd", "autostart", "environmentd", "menus",
    "xdgdesktopportal", "mimeappslist", "userdirsdirs", "userdirslocale",
    "userdirsconf", "ibus", "fcitx", "fcitx5", "dbus1",
    # ~/.local/share
    "applications", "desktopdirectories", "mime", "icons", "themes", "fonts",
    "keyrings", "recentlyusedxbel", "flatpak", "glib20", "gvfs", "gvfsmetadata",
    # ~/.cache
    "thumbnails", "mesashadercache", "mesashadercachedb", "pip", "nvidia",
    "gstreamer10", "babl", "gegl04", "tracker", "tracker3",
    # typische Ordner der Distributionen selbst
    "updatenotifier", "ubuntureport", "updatemanagercore", "apport",    # Debian/Ubuntu
    "abrt", "dnf",                                                       # Fedora
    "yast", "yast2", "zypp",                                             # openSUSE
    "gnomesoftware", "gnomeshell", "packagekit",                         # distributionsübergreifend
}

KDE_PRESENCE_PACKAGES = {"plasmadesktop", "plasmaworkspace", "kwin", "plasmameta"}


# -----------------------------
# Matcher Configuration
# -----------------------------

@dataclass(slots=True)
class MatchConfig:

    # fuzzy similarity thresholds (0-100, from difflib's ratio)
    fuzzy_high_threshold: int = 92
    fuzzy_mid_threshold: int = 85
    fuzzy_low_threshold: int = 75

    # how much "installed confidence" a fuzzy match at each tier implies
    # (NOT an orphan-confidence value - this gets inverted below)
    fuzzy_high_installed_confidence: int = 80
    fuzzy_mid_installed_confidence: int = 50
    fuzzy_low_installed_confidence: int = 25

    # minimum length a known name must have to count as a substring
    # match - guards against short names like "at" or "ls" spuriously
    # matching inside unrelated longer folder names
    min_substring_match_len: int = 6


# -----------------------------
# Matcher Engine
# -----------------------------

class Matcher:

    def __init__(
        self,
        packages: Iterable[str],
        flatpak: Dict[str, str],
        desktop: Set[str],
        executables: Set[str],
        aliases: Dict[str, List[str]],
        config: MatchConfig | None = None,
        *,
        flatpak_ids: Iterable[str] | None = None,
        snaps: Iterable[str] | None = None,
        flatpak_state: str = "absent",
        snap_state: str = "absent",
    ):

        self.config = config or MatchConfig()

        # normalize sets for fast lookup
        self.packages = {normalize(p) for p in packages}
        self.desktop = {normalize(d) for d in desktop}
        self.executables = {normalize(e) for e in executables}
        self.flatpak = {normalize(k): v for k, v in flatpak.items()}
        self.aliases = {
            normalize(k): {normalize(a) for a in v}
            for k, v in aliases.items()
        }

        # exakte Listen für die Datenordner ~/.var/app (Flatpak) und ~/snap
        self.flatpak_ids = {normalize(i) for i in (flatpak_ids or [])}
        self.snaps = {normalize(s) for s in (snaps or [])}
        self.flatpak_state = flatpak_state
        self.snap_state = snap_state

    # -----------------------------
    # Public API
    # -----------------------------

    def match(self, result: ScanResult) -> ScanResult:
        """
        Enriches a single ScanResult with an orphan-confidence
        score_hint (0-100) and the tags that explain how it was
        derived. A score of 0 means a hard, certain match against
        something installed - see match_all() to filter those out.
        """

        name = normalize(result.path.name)

        # Datenordner von Flatpak-Apps und Snap-Paketen: der Ordnername ist
        # die exakte App-ID bzw. der Snap-Name - hier zählt nur der genaue
        # Vergleich, keine Ähnlichkeit und kein Teilname.
        if result.category == "flatpak":
            return self._match_container(result, name, self.flatpak_ids, self.flatpak_state, "Flatpak")

        if result.category == "snap":
            return self._match_container(result, name, self.snaps, self.snap_state, "Snap")

        reasons: list[str] = []
        installed_confidence = 0
        hard_match = False

        # -------------------------
        # PACKAGE MATCH (certain)
        # -------------------------
        if name in self.packages:
            installed_confidence = 100
            hard_match = True
            reasons.append("package")

        # -------------------------
        # FLATPAK MATCH (certain)
        # -------------------------
        if name in self.flatpak:
            installed_confidence = 100
            hard_match = True
            reasons.append("flatpak")

        # -------------------------
        # DESKTOP ENTRY (certain)
        # -------------------------
        if name in self.desktop:
            installed_confidence = max(installed_confidence, 100)
            hard_match = True
            reasons.append("desktop")

        # -------------------------
        # EXECUTABLE ON PATH (certain)
        # -------------------------
        if name in self.executables:
            installed_confidence = max(installed_confidence, 100)
            hard_match = True
            reasons.append("executable")

        # -------------------------
        # ALIASES (certain, if the aliased package is installed)
        # -------------------------
        for key, aliases in self.aliases.items():

            if name == key or name in aliases:

                if key in self.packages:
                    installed_confidence = 100
                    hard_match = True
                    reasons.append("alias")
                    break

        # -------------------------
        # VENDOR FOLDER (certain, if any of its known apps are installed)
        # -------------------------
        if not hard_match:

            vendor_apps = VENDOR_ALIASES.get(name)

            if vendor_apps:

                for app in vendor_apps:

                    app_n = normalize(app)

                    if (
                        app_n in self.packages
                        or app_n in self.flatpak
                        or app_n in self.desktop
                        or app_n in self.executables
                    ):
                        installed_confidence = 100
                        hard_match = True
                        reasons.append(f"vendor:{app}")
                        break

        # -------------------------
        # KDE/PLASMA CORE INFRASTRUCTURE (certain, but only if Plasma
        # itself is actually installed - see module-level comment)
        # -------------------------
        if not hard_match and name in KDE_CORE_INFRASTRUCTURE_FILES:

            plasma_present = bool(
                KDE_PRESENCE_PACKAGES & self.packages
                or KDE_PRESENCE_PACKAGES & set(self.flatpak.keys())
                or KDE_PRESENCE_PACKAGES & self.executables
            )

            if plasma_present:
                installed_confidence = 100
                hard_match = True
                reasons.append("kde-infrastructure")

        # -------------------------
        # KNOWN SYSTEM / DESKTOP FOLDERS (certain: they belong to the
        # desktop or system infrastructure, not to a removable program)
        # -------------------------
        if not hard_match and name in KNOWN_SYSTEM_FOLDERS:
            installed_confidence = 100
            hard_match = True
            reasons.append("systemordner")

        # -------------------------
        # "<programm>rc" / "<programm>staterc" (certain, if that program
        # is installed): KDE apps store their settings and window state
        # in files like kcalcrc or kjotsstaterc - the name is the program
        # plus a fixed ending, so plain name matching misses them.
        # -------------------------
        if not hard_match:

            rc_base = strip_rc_suffix(name)

            if rc_base:

                known_for_rc = self.packages | set(self.flatpak.keys()) | self.desktop | self.executables

                if rc_base in known_for_rc:
                    installed_confidence = 100
                    hard_match = True
                    reasons.append(f"rc-datei:{rc_base}")

        # -------------------------
        # SUBSTRING CONTAINMENT (certain-ish: a known installed name is
        # embedded as-is inside a noisier filename - very common for
        # KDE/Plasma config files like plasma-org.kde.plasma.desktop-
        # appletsrc, which contain the package name "plasma-desktop"
        # surrounded by DBus-style noise that plain fuzzy-ratio
        # comparison penalizes too harshly to reach any threshold.
        # Checked in BOTH directions: a short folder name like
        # "akonadi" should also match a longer package name like
        # "akonadi-server", not just the other way around.)
        # -------------------------
        if not hard_match:

            known_names = self.packages | set(self.flatpak.keys()) | self.desktop | self.executables

            for known in known_names:

                package_in_folder = (
                    len(known) >= self.config.min_substring_match_len
                    and known in name
                )
                folder_in_package = (
                    len(name) >= self.config.min_substring_match_len
                    and name in known
                )

                if package_in_folder or folder_in_package:
                    installed_confidence = 100
                    hard_match = True
                    reasons.append(f"substring:{known}")
                    break

        # -------------------------
        # FUZZY MATCH (uncertain - only counts if nothing hard matched)
        # -------------------------
        fuzzy = self._best_fuzzy(name)

        if not hard_match:

            if fuzzy >= self.config.fuzzy_high_threshold:
                installed_confidence = max(installed_confidence, self.config.fuzzy_high_installed_confidence)
                reasons.append(f"fuzzy:{fuzzy}")
            elif fuzzy >= self.config.fuzzy_mid_threshold:
                installed_confidence = max(installed_confidence, self.config.fuzzy_mid_installed_confidence)
                reasons.append(f"fuzzy:{fuzzy}")
            elif fuzzy >= self.config.fuzzy_low_threshold:
                installed_confidence = max(installed_confidence, self.config.fuzzy_low_installed_confidence)
                reasons.append(f"fuzzy:{fuzzy}")

        orphan_confidence = 100 - installed_confidence

        # enrich result
        result.score_hint += orphan_confidence
        result.tags.extend(reasons)

        return result

    def _match_container(
        self,
        result: ScanResult,
        name: str,
        installed: Set[str],
        state: str,
        kind: str,
    ) -> ScanResult:
        """
        Bewertet einen Datenordner aus ~/.var/app oder ~/snap.

        - App/Snap ist installiert            -> Score 0 (wird nicht angezeigt)
        - nicht installiert, Abfrage war OK    -> Score 100 + Beleg-Tag
        - Werkzeug gar nicht vorhanden         -> Score 100, aber ohne Beleg
        - Abfrage fehlgeschlagen               -> Score 0 (im Zweifel nichts vorschlagen)
        """

        if state == "error" or name in installed:
            return result

        result.score_hint += 100

        if state == "ok":
            result.tags.append(f"{TAG_CONTAINER_REMOVED}{kind}")

        return result

    def match_all(self, results: Iterable[ScanResult]) -> List[ScanResult]:
        """
        Matches every result and filters out anything that's
        DEFINITELY still installed (score_hint == 0, i.e. a hard
        match on package/flatpak/desktop/executable/alias).

        Only genuine orphan candidates come back out of this.
        """

        candidates = []

        for result in results:

            matched = self.match(result)

            if matched.score_hint > 0:
                candidates.append(matched)

        return candidates

    # -----------------------------
    # Fuzzy logic
    # -----------------------------

    def _best_fuzzy(self, name: str) -> int:

        best = 0

        for pkg in self.packages:

            s = SequenceMatcher(None, name, pkg).ratio() * 100

            if s > best:
                best = s

        return int(best)
