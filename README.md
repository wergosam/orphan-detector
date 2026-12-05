# orphan-detector

Findet verwaiste Ordner und Dateien im Home-Verzeichnis (`~/.config`, `~/.cache`,
`~/.local/share`, `~/.local/state`, `~/.var/app`, `~/snap`), also Überreste von Programmen,
die nicht mehr installiert sind, und verschiebt sie auf Wunsch in den Papierkorb.

## Unterstützte Distributionen

Die Distribution wird über `/etc/os-release` (Felder `ID` und `ID_LIKE`) erkannt:

| Familie | Beispiele | Paketliste | Protokoll (Beleg für Deinstallationen) | Internetabfrage |
|---|---|---|---|---|
| Arch | Arch, Manjaro, EndeavourOS, CachyOS, Garuda | `pacman -Qq` | `/var/log/pacman.log` | Arch-Repos, AUR, PyPI, npm |
| Debian | Debian, Ubuntu, Linux Mint, Pop!_OS, Kali | `dpkg-query` | `/var/log/dpkg.log*` (auch `.gz`) | Repology, PyPI, npm |
| Fedora | Fedora, RHEL, Rocky, AlmaLinux, Nobara | `rpm -qa` | `/var/log/dnf.rpm.log*`, `dnf5.log*` | Repology, PyPI, npm |
| SUSE | openSUSE Leap/Tumbleweed, SLES | `rpm -qa` | `/var/log/zypp/history*` | Repology, PyPI, npm |

Auf allen Systemen zusätzlich: Flatpak, Snap, AppImage-Dateien, Desktop-Einträge und `PATH`.

Bei anderen Distributionen (z. B. NixOS, Void, Alpine) gibt es keine Paketliste. Das Programm
läuft trotzdem, bewertet aber nur anhand von Flatpak, Snap, Desktop-Einträgen und `PATH`;
der Score ist dann weniger aussagekräftig (ein Hinweis steht im Log).

**Erprobungsstand:** Die automatischen Tests laufen ohne Netzwerk und ohne Eingriff in das echte
Home. Die Paketabfrage wurde zusätzlich praktisch auf Ubuntu 24.04 (Debian-Familie) mit echtem
`dpkg` ausprobiert. Für Arch, Fedora und openSUSE sind die Abfrage-Ausgaben und Logformate
anhand von Beispieldaten getestet, aber nicht auf echten Systemen; besonders die Logformate von
Fedora (`dnf`) und openSUSE (`zypp`) sollten dort einmal geprüft werden (Hilfe → Protokoll-Ordner,
oder `python3 orphan_detector.py --debug`). Lässt sich ein Protokoll nicht lesen, arbeitet das
Programm ohne diesen Beleg weiter.

## Installation

### Arch Linux und Abkömmlinge (AUR)

```bash
yay -S orphan-detector            # oder: paru -S orphan-detector
```

Das Paket installiert das Programm nach `/usr/lib/orphan-detector`, den Startbefehl
`orphan-detector`, den **Menüeintrag** „Orphan Detector“ (Kategorie System/Dienstprogramme)
und das Icon in allen üblichen Größen. Ohne AUR-Helfer:

```bash
git clone https://aur.archlinux.org/orphan-detector.git
cd orphan-detector && makepkg -si
```

### Andere Distributionen und direkt aus dem Quellordner

Voraussetzungen installieren (siehe unten) und im Projektordner starten:

```bash
python3 orphan_detector.py
```

Optional einen Menüeintrag nur für den eigenen Benutzer anlegen (Pfad im Quellordner anpassen):

```bash
install -Dm644 data/orphan-detector.desktop ~/.local/share/applications/orphan-detector.desktop
sed -i "s|^Exec=.*|Exec=python3 $PWD/orphan_detector.py|" ~/.local/share/applications/orphan-detector.desktop
install -Dm644 data/icons/orphan-detector.svg ~/.local/share/icons/hicolor/scalable/apps/orphan-detector.svg
```

## Voraussetzungen

- Python **3.10 oder neuer** (bei 3.10 zusätzlich das Paket `tomli`)
- Für die grafische Oberfläche: **PyQt6**
- Optional: `flatpak`, `snap`

Typische Paketnamen (bitte mit der Paketsuche der Distribution prüfen; sie ändern sich zwischen
Versionen):

```bash
# Arch / Manjaro / EndeavourOS
sudo pacman -S python-pyqt6

# Debian / Ubuntu / Linux Mint
sudo apt install python3-pyqt6            # bei Python 3.10 zusätzlich: python3-tomli

# Fedora
sudo dnf install python3-pyqt6

# openSUSE
sudo zypper install python3-qt6           # Name je nach Version; ggf. "zypper search PyQt6"

# Falls es kein Distributionspaket gibt: in einer virtuellen Umgebung
python3 -m venv --system-site-packages .venv && . .venv/bin/activate
pip install PyQt6 tomli
```

## Benutzung

```bash
python3 orphan_detector.py                  # grafische Oberfläche
python3 orphan_detector.py --report         # Text-Report in der Konsole
python3 orphan_detector.py --json           # JSON-Ausgabe
python3 orphan_detector.py --verify ~/.config/foo    # einen Eintrag ausführlich prüfen
python3 orphan_detector.py --debug          # ausführliches Protokoll auch auf der Konsole
python3 orphan_detector.py --log-file       # Pfad der Logdatei ausgeben
```

Die Logdatei liegt unter `~/.local/state/orphan-detector/orphan-detector.log`
(Menü: Hilfe → Protokoll-Ordner öffnen).

## Verwaiste Pakete (nur pacman-Familie)

Zusätzlich zu den Ordnern im Home findet das Programm verwaiste **Pakete**
(Menüleiste *Verwaiste Pakete...*; nur Ansicht: `orphan_detector.py --packages`).
Weil das Entfernen Root-Rechte braucht und nicht über einen Papierkorb rückgängig
zu machen ist, gelten strengere Regeln:

- zwei Stufen: *sicher verwaist* (`-Qdtq`) und *nur optional benötigt* (Differenz zu `-Qdttq`) -
  Letztere sind ausgeblendet und nie vorausgewählt; Fremdpakete (AUR) sind markiert
- Standard: es wird nur entfernt, was angehakt ist (`-Rn`). Die Option *Abhängigkeiten mitentfernen*
  (`-Rns`, wie orphan-manager) zieht zusätzlich alles nach, was danach nichts mehr *zwingend* braucht -
  optionale Nutzung zählt dabei nicht, so kann ein ganzer Stack (z. B. ROCm) verschwinden
- Simulation (`-Rnp` bzw. `-Rnsp`) vor dem Entfernen; ausdrücklich installierte oder Systemkern-Pakete in der Kaskade sperren das Entfernen
- Bestätigung mit angezeigtem Befehl, Ausführung über `pkexec`
- Sicherung der Liste in `~/.local/state/orphan-detector/removed-packages/` und
  *Wiederherstellen...* (Repository, bei Fremdpaketen aus dem Paketcache)
- Nachprüfung, danach Angebot eines neuen Home-Scans

## Tests

```bash
python3 -m unittest discover -s tests -t .        # ohne Zusatzpakete
python3 -m pytest                                  # falls pytest installiert ist
```

## Datenschutz

Die Internetabfrage („Im Internet nachschlagen…“) läuft nur auf ausdrückliche Anforderung und
überträgt ausschließlich den Ordnernamen bzw. daraus abgeleitete Suchbegriffe.

## Für Maintainer: Release und AUR

Der PKGBUILD liegt in `packaging/arch/` (zusammen mit der passenden `.SRCINFO`).
Vor der ersten Veröffentlichung die mit `TODO` markierten Werte ersetzen
(Maintainer, GitHub-Benutzer in `url`, Lizenz in `license`) und eine `LICENSE`-Datei ins
Repository legen (der PKGBUILD installiert sie automatisch, sobald sie existiert).

```bash
# 1. Version in core/version.py und packaging/arch/PKGBUILD (pkgver) erhöhen, committen
git tag v1.8.2 && git push --tags            # erzeugt den Quellcode-Tarball auf GitHub

# 2. AUR-Repository (einmalig anlegen: Konto auf aur.archlinux.org, SSH-Schlüssel hinterlegen)
git clone ssh://aur@aur.archlinux.org/orphan-detector.git aur-orphan-detector
cp packaging/arch/PKGBUILD aur-orphan-detector/
cd aur-orphan-detector

# 3. Prüfsumme eintragen, testen, .SRCINFO erzeugen, veröffentlichen
updpkgsums
makepkg -si                                   # baut, führt die Tests aus, installiert
makepkg --printsrcinfo > .SRCINFO
git add PKGBUILD .SRCINFO && git commit -m "orphan-detector 1.8.2" && git push
```

Die Tests laufen bei jedem Push über GitHub Actions (`.github/workflows/tests.yml`),
auch in Containern von Arch, Debian, Fedora und openSUSE.

