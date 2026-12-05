"""
ui/help_text.py

Ausführlicher Hilfetext für das Hilfe-Menü der GUI.

Der Text beschreibt das tatsächliche Verhalten des Programms
(core/scanner.py, core/matcher.py, core/safety.py, core/trash_manager.py,
core/config.py). Wird die Logik dort geändert, sollte dieser Text
mitgepflegt werden.
"""

from __future__ import annotations

# (Anker, Titel) - Reihenfolge = Reihenfolge im Inhaltsverzeichnis
SECTIONS = [
    ("was", "Was macht das Programm?"),
    ("schnellstart", "Schnellstart"),
    ("scan", "Was wird gescannt?"),
    ("erkennung", "Wie wird ein Eintrag als „verwaist“ erkannt?"),
    ("score", "Der Score"),
    ("zusatz", "Paketprotokoll und Änderungsdatum"),
    ("stufen", "Stufen: Belegt, Wahrscheinlich, Unklar"),
    ("kategorien", "Kategorien"),
    ("oberflaeche", "Die Oberfläche"),
    ("pruefen", "Einträge überprüfen (Prüfen...)"),
    ("schutz", "Schutz, Whitelist und Blacklist"),
    ("loeschen", "Löschen und Wiederherstellen"),
    ("config", "Konfigurationsdatei"),
    ("konsole", "Konsolen-Modi"),
    ("grenzen", "Grenzen und Vorsichtshinweise"),
    ("pakete", "Verwaiste Pakete"),
    ("faq", "Häufige Fragen"),
]


HELP_HTML = """
<h1>orphan-detector - Hilfe</h1>

<p>
<a href="#was">Was macht das Programm?</a> &middot;
<a href="#schnellstart">Schnellstart</a> &middot;
<a href="#scan">Was wird gescannt?</a> &middot;
<a href="#erkennung">Erkennung</a> &middot;
<a href="#score">Score</a> &middot;
<a href="#zusatz">Paketprotokoll</a> &middot;
<a href="#stufen">Stufen</a> &middot;
<a href="#kategorien">Kategorien</a> &middot;
<a href="#oberflaeche">Oberfläche</a> &middot;
<a href="#pruefen">Prüfen</a> &middot;
<a href="#schutz">Schutz</a> &middot;
<a href="#loeschen">Löschen / Wiederherstellen</a> &middot;
<a href="#config">Konfiguration</a> &middot;
<a href="#konsole">Konsole</a> &middot;
<a href="#grenzen">Grenzen</a> &middot;
<a href="#pakete">Pakete</a> &middot;
<a href="#faq">FAQ</a>
</p>

<hr>

<a name="was"></a>
<h2>Was macht das Programm?</h2>
<p>
Wenn du ein Programm deinstallierst, bleiben seine Einstellungen, Caches und
Daten oft im Home-Verzeichnis zurück - zum Beispiel in
<code>~/.config</code>, <code>~/.cache</code> oder <code>~/.local/share</code>.
Solche Überbleibsel nennt man <b>verwaiste Einträge</b> (engl. <i>orphans</i>).
Sie belegen Speicherplatz und machen die Ordner unübersichtlich. Gemeint sind
<b>nicht</b> verwaiste <i>Pakete</i> (wie bei <code>pacman -Qdt</code>), sondern
Dateien und Ordner in deinem Home-Verzeichnis.
</p>
<p>
<b>orphan-detector</b> sucht genau diese Überbleibsel. Das Programm vergleicht die
Namen der Ordner und Dateien in deinen Benutzerverzeichnissen mit allem, was auf
deinem System installiert ist, und gibt jedem Eintrag einen <b>Score</b>, der
angibt, wie wahrscheinlich er verwaist ist. Anschließend kannst du die
Ergebnisse durchsehen, filtern, auswählen und <b>in den Papierkorb
verschieben</b> - nichts wird endgültig gelöscht, und alles lässt sich
wiederherstellen.
</p>
<p>
Wichtig: Das Programm <b>rät</b> anhand von Namen. Es kennt den Inhalt der
Ordner nicht und weiß nicht, ob du sie noch brauchst. Du entscheidest, was
gelöscht wird. Lies dazu auch den Abschnitt
<a href="#grenzen">Grenzen und Vorsichtshinweise</a>.
</p>

<a name="schnellstart"></a>
<h2>Schnellstart</h2>
<ol>
<li>Klicke rechts auf <b>Scan</b>. Der Scan startet nicht automatisch. Er läuft
    im Hintergrund, die Oberfläche bleibt bedienbar, und der Fortschrittsbalken
    zeigt den Stand.</li>
<li>Nach dem Scan erscheinen die Ergebnisse in der Tabelle, sortiert nach
    Stufe (<b>Belegt verwaist</b>, <b>Wahrscheinlich</b>, <b>Unklar</b>) und Score.
    Mit dem Auswahlfeld <b>Anzeigen</b> bestimmst du, welche Stufen sichtbar sind,
    mit dem Suchfeld filterst du nach Namen.</li>
<li>Klicke einen Eintrag an. Rechts im Detailfeld siehst du Größe, Anzahl der
    Dateien, letzte Änderung und warum der Eintrag so bewertet wurde. Bei
    Unsicherheit prüft <b>Eintrag prüfen...</b> den Eintrag gründlich.</li>
<li>Hake in der ersten Spalte die Einträge an, die weg sollen - oder nutze
    <b>Alle sichtbaren auswählen</b>.</li>
<li>Klicke auf <b>Löschen (in Papierkorb)</b>, prüfe die Liste im
    Bestätigungsdialog und bestätige.</li>
<li>Hast du dich vertan: <b>Papierkorb / Wiederherstellen</b> bringt die
    Einträge an ihren ursprünglichen Ort zurück.</li>
</ol>

<a name="scan"></a>
<h2>Was wird gescannt?</h2>
<p>Gescannt werden nur die Ordner, in denen Programme ihre Einstellungen, Caches
und Daten ablegen (die XDG-Standardorte; sie folgen den Umgebungsvariablen
<code>XDG_CONFIG_HOME</code>, <code>XDG_CACHE_HOME</code>,
<code>XDG_DATA_HOME</code> und <code>XDG_STATE_HOME</code>, falls gesetzt).
Deine eigenen Dateien - zum Beispiel <code>~/Downloads</code>,
<code>~/Documents</code> oder <code>~/Pictures</code> - werden <b>nicht</b>
gescannt und nie vorgeschlagen:</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Ordner (Standard)</th><th>Kategorie</th></tr>
<tr><td><code>~/.config</code></td><td>config</td></tr>
<tr><td><code>~/.cache</code></td><td>cache</td></tr>
<tr><td><code>~/.local/share</code></td><td>data</td></tr>
<tr><td><code>~/.local/state</code></td><td>state</td></tr>
<tr><td><code>~/.var/app</code></td><td>flatpak</td></tr>
<tr><td><code>~/snap</code></td><td>snap</td></tr>
</table>
<p>Zusätzlich werden die Datenordner von <b>Flatpak-Apps</b>
(<code>~/.var/app</code>, ein Ordner je App-ID) und von <b>Snap-Paketen</b>
(<code>~/snap</code>, ein Ordner je Paketname) gescannt. Hier zählt nur der
<b>exakte Vergleich</b>: Ist die App bzw. das Paket nicht mehr installiert, ist
der Ordner ein Überrest (Stufe „Belegt verwaist“); ist sie installiert, wird der
Ordner gar nicht angezeigt. Zeigt die Abfrage von <code>flatpak</code> oder
<code>snap</code> einen Fehler, schlägt das Programm für diese Ordner nichts vor.</p>
<p>Dabei gilt:</p>
<ul>
<li><b>Nur die oberste Ebene.</b> Jeder direkte Eintrag eines Scan-Ordners
    (zum Beispiel <code>~/.config/vlc</code>) wird als <i>eine</i> Einheit
    betrachtet und nach seinem eigenen Namen bewertet. Der Inhalt wird nicht in
    einzelne Dateien zerlegt - nur Größe und Dateianzahl werden berechnet.</li>
<li><b>Symbolische Links werden übersprungen.</b></li>
<li>Einträge namens <code>.git</code>, <code>__pycache__</code>,
    <code>.cache</code> und <code>.tmp</code> werden ignoriert.</li>
<li>Die eigenen Daten des Programms (<code>orphan-detector</code>, auch der alte
    Ordner <code>orphan-cleaner</code>) und der
    System-Papierkorb (<code>Trash</code>) werden nie vorgeschlagen.</li>
<li>Jeder Scan bewertet alle Einträge neu. Ein verwaister Ordner verschwindet
    also nicht, nur weil er sich seit dem letzten Scan nicht verändert hat.</li>
</ul>

<a name="erkennung"></a>
<h2>Wie wird ein Eintrag als „verwaist“ erkannt?</h2>
<p>
Zuerst sammelt das Programm, was auf deinem System installiert ist:
</p>
<ul>
<li><b>Pakete</b> der Paketverwaltung der Distribution (<code>pacman</code> bei Arch, <code>dpkg</code> bei Debian/Ubuntu, <code>rpm</code> bei Fedora/openSUSE), dazu
    <b>Flatpak-Apps</b> und <b>Snap-Pakete</b>, falls diese Werkzeuge
    vorhanden sind.</li>
<li><b>Desktop-Einträge</b> (<code>.desktop</code>-Dateien, deren Programm noch
    existiert) aus
    <code>/usr/share/applications</code>, <code>/usr/local/share/applications</code>,
    den Flatpak-Exportordnern und <code>~/.local/share/applications</code>. Aus
    ihnen werden Anzeigename, Dateiname und das tatsächlich gestartete Programm
    (<code>Exec=</code>-Zeile) gelesen. So wird zum Beispiel erkannt, dass das
    Paket <code>code</code> zum Ordner <code>~/.config/Code</code> gehört.</li>
<li><b>Ausführbare Dateien</b> in allen Ordnern der <code>PATH</code>-Variable.</li>
<li><b>AppImage-Dateien</b> (<code>*.AppImage</code>) in den üblichen Ordnern:
    <code>~/Applications</code>, <code>~/AppImages</code>, <code>~/Apps</code>,
    <code>~/Downloads</code>, <code>~/Desktop</code>, <code>~/bin</code>,
    <code>~/.local/bin</code>, <code>/opt</code> und dem Zielordner von
    AppImageLauncher (jeweils eine Unterordner-Ebene tief; weitere Ordner über
    <code>appimage_dirs</code> in der <a href="#config">Konfigurationsdatei</a>).
    Aus dem Dateinamen wird der Programmname ohne Version und Architektur
    gelesen: <code>Obsidian-1.5.3-x86_64.AppImage</code> gehört zum Ordner
    <code>~/.config/obsidian</code>. Ein vorhandenes AppImage zählt wie ein
    installiertes Programm.</li>
</ul>
<p>
Danach wird der Name jedes gefundenen Eintrags <b>normalisiert</b>
(Kleinbuchstaben, ohne Bindestriche, Unterstriche, Punkte und Leerzeichen) und
in dieser Reihenfolge geprüft:
</p>
<ol>
<li><b>Exakter Treffer</b> auf ein Paket, eine Flatpak-App, einen
    Desktop-Eintrag, eine ausführbare Datei oder einen Alias → der Eintrag ist
    <b>sicher noch in Benutzung</b>.</li>
<li><b>Hersteller-Ordner</b>: Manche Programme legen Daten unter dem Namen des
    Herstellers ab (zum Beispiel <code>mozilla</code> für Firefox oder
    Thunderbird, <code>google</code> für Chrome, <code>jetbrains</code> für die
    JetBrains-IDEs). Eine kleine eingebaute Liste ordnet diese Namen den
    Programmen zu; ist eines davon installiert, gilt der Ordner als in
    Benutzung.</li>
<li><b>KDE/Plasma-Systemdateien</b>: Bekannte Konfigurationsdateien der
    Plasma-Oberfläche (zum Beispiel <code>kdeglobals</code> oder
    <code>kwinrc</code>) gelten als in Benutzung - aber nur, wenn Plasma
    tatsächlich installiert ist.</li>
<li><b>Bekannter System-/Desktop-Ordner</b>: Ordner wie <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code> oder <code>pulse</code> gehören zur
    Infrastruktur und werden nie vorgeschlagen.</li>
<li><b>KDE-Dateien <code>&lt;programm&gt;rc</code> und
    <code>&lt;programm&gt;staterc</code></b>: Programme wie Kalkulator oder
    Texteditor speichern Einstellungen und Fensterzustand in Dateien wie
    <code>kcalcrc</code> oder <code>kcalcstaterc</code>. Ist das Programm dahinter
    (hier <code>kcalc</code>) installiert, gilt die Datei als in Benutzung.</li>
<li><b>Namensteil-Treffer</b>: Steckt der Name eines installierten Pakets im
    Ordnernamen (oder umgekehrt), gilt das ebenfalls als sicherer Treffer. Dafür
    müssen die Namen mindestens 6 Zeichen lang sein, damit kurze Namen wie
    <code>at</code> nicht versehentlich in fremden Namen „gefunden“ werden.</li>
<li><b>Ähnlichkeit (Fuzzy)</b>: Wenn nichts davon zutrifft, wird die Ähnlichkeit
    des Namens zu allen installierten Paketen berechnet. Ein ähnlicher Name ist
    ein Hinweis, aber kein Beweis - deshalb senkt er den Score nur.</li>
</ol>
<p>
Einträge mit sicherem Treffer (1. bis 6.) werden <b>gar nicht erst angezeigt</b>,
denn sie sind nachweislich noch in Benutzung. Die Tabelle enthält nur
Kandidaten, bei denen keine solche Zuordnung gefunden wurde.
</p>

<a name="score"></a>
<h2>Der Score</h2>
<p>
Der Score reicht von <b>0 bis 100</b> und bedeutet: <i>Wie sicher ist sich das
Programm, dass der Eintrag verwaist ist?</i>
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Score</th><th>Bedeutung</th></tr>
<tr><td><b>100</b></td><td>Nichts auf dem System verweist auf diesen Namen und
    er ist auch keinem installierten Paket ähnlich. Sehr wahrscheinlich ein
    echter Überrest.</td></tr>
<tr><td><b>75</b></td><td>Schwache Ähnlichkeit zu einem installierten Paket
    (Namensähnlichkeit ab 75 %).</td></tr>
<tr><td><b>50</b></td><td>Mittlere Ähnlichkeit (ab 85 %) - könnte zu einem
    installierten Programm gehören.</td></tr>
<tr><td><b>20</b></td><td>Hohe Ähnlichkeit (ab 92 %) - wahrscheinlich nur eine
    andere Schreibweise eines installierten Programms.</td></tr>
<tr><td><b>0</b></td><td>Sicherer Treffer - wird nicht angezeigt.</td></tr>
</table>
<p>
Je höher der Score, desto eher kannst du den Eintrag entfernen. Bei mittleren
Werten lohnt sich ein genauer Blick in das Detailfeld, bevor du etwas löschst.
Zusätzlich fließen das <b>Paketprotokoll</b> und das <b>Änderungsdatum</b> ein:
Ein belegt deinstalliertes Paket wertet den Score auf, ein kürzlich veränderter
Ordner wertet ihn ab - Details im Abschnitt
<a href="#zusatz">Paketprotokoll und Änderungsdatum</a>. Die oben genannten Werte
gelten für den reinen Namensvergleich.
</p>
<p>
<b>Der Score ordnet, die Stufe entscheidet:</b> Du musst keinen Schwellenwert
einstellen. Aus dem Score und weiteren Prüfungen leitet das Programm automatisch
eine <a href="#stufen">Stufe</a> ab (Belegt verwaist / Wahrscheinlich / Unklar).
Der Score bleibt als Spalte sichtbar und sortiert innerhalb der Stufe.
</p>

<a name="zusatz"></a>
<h2>Paketprotokoll und Änderungsdatum</h2>
<p>
Der Namensvergleich allein ist nur eine Vermutung. Deshalb zieht das Programm
nach dem Vergleich zwei weitere Indizien heran, die den Score verändern. Beide
wirken nur auf Einträge, die nicht schon sicher einem installierten Programm
zugeordnet wurden.
</p>
<h3>1. Das Paketprotokoll (Beleg für eine Deinstallation)</h3>
<p>
Das Paketprotokoll der Distribution (Arch: <code>/var/log/pacman.log</code>, Debian/Ubuntu: <code>/var/log/dpkg.log</code> samt rotierten Dateien, openSUSE: <code>/var/log/zypp/history</code>, Fedora: <code>/var/log/dnf.rpm.log</code>) protokolliert jede Installation und Entfernung
von Paketen. Hat ein Ordner den Namen eines Pakets, das laut Log <b>zuletzt
entfernt</b> wurde und heute nicht mehr installiert ist (auch Varianten wie
<code>foo-bin</code> oder <code>foo-git</code> für einen Ordner <code>foo</code>, und bei
KDE-Dateien der Name ohne <code>rc</code>/<code>staterc</code>: <code>kjotsstaterc</code>
gehört zum Paket <code>kjots</code>), ist
das ein direkter Beleg für einen Überrest:
</p>
<ul>
<li>Der Score wird auf <b>mindestens 90</b> angehoben - allerdings nur, wenn er
    nicht schon sehr niedrig ist (unter 51). Ein sehr ähnlicher Name zu einem
    <i>installierten</i> Paket kann auf ein umbenanntes Paket hindeuten; dann
    bleibt das Programm vorsichtig.</li>
<li>Im Detailfeld steht die Begründung, zum Beispiel
    „Laut Paketprotokoll deinstalliert: foo-bin (2026-03-05)“.</li>
<li>Bei gleichem Score stehen belegte Überreste in der Tabelle weiter oben.</li>
</ul>
<p>
Fehlt das Log oder ist es nicht lesbar, arbeitet das Programm wie zuvor nur mit
dem Namensvergleich.
</p>
<h3>2. Das Änderungsdatum (Abwertung kürzlich veränderter Ordner)</h3>
<p>
Ein Ordner, in den kürzlich geschrieben wurde, wird vermutlich noch von
irgendetwas benutzt - zum Beispiel von einem Programm, das du von Hand
installiert hast und das dem Programm unbekannt ist. Maßgeblich ist die
<b>neueste Datei im Ordner</b>, nicht nur das Datum des Ordners selbst:
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Zuletzt verändert</th><th>Abzug vom Score</th></tr>
<tr><td>in den letzten 7 Tagen</td><td>-40</td></tr>
<tr><td>in den letzten 30 Tagen</td><td>-25</td></tr>
<tr><td>in den letzten 90 Tagen</td><td>-10</td></tr>
<tr><td>länger her</td><td>kein Abzug</td></tr>
</table>
<p>
Der Score sinkt dabei nie unter 1, der Eintrag bleibt also bei niedriger
Anzeigeeinstellung sichtbar. <b>Ausnahme:</b> Belegt das Paketprotokoll die
Deinstallation und wurde der Ordner danach nicht mehr verändert, entfällt der
Abzug - die letzte Änderung ist dann nur das Lebenszeichen des Programms vor der
Deinstallation (Tag „Seit der Deinstallation nicht mehr verändert“). Wurde der
Ordner <i>nach</i> der Deinstallation noch verändert, gilt der Abzug, und das
Detailfeld weist darauf hin.
</p>
<p>
Die Spalte <b>Letzte Änderung</b> nutzt dasselbe Datum. Das Zugriffsdatum
(atime) wird bewusst nicht verwendet: Schon das bloße Auflisten eines Ordners
- was auch dieses Programm beim Scannen tut - kann es aktualisieren, es würde
nach dem ersten Scan alles als „gerade benutzt“ erscheinen lassen.
</p>

<a name="stufen"></a>
<h2>Stufen: Belegt, Wahrscheinlich, Unklar</h2>
<p>
Statt eines Zahlenreglers ordnet das Programm <b>jeden Kandidaten beim Scan
automatisch einer Stufe zu</b>. Die Einstufung nutzt den Score und prüft für die
verbleibenden Kandidaten zusätzlich laufende Prozesse, Starter-Dateien und
Konfigurationsdateien. Die Stufe steht farbig in der Spalte <b>Stufe</b>; der
<b>Score</b> bleibt als Spalte erhalten und sortiert die Einträge innerhalb einer
Stufe.
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Stufe</th><th>Bedeutung</th></tr>
<tr><td><b>Belegt verwaist</b></td><td>Es gibt einen <b>konkreten Beleg</b> für einen
    Überrest <i>und</i> nichts deutet auf Nutzung hin. Belege sind: das Paketprotokoll zeigt die Deinstallation; die Flatpak-/Snap-App eines Datenordners ist nicht mehr installiert; ein Starter-Eintrag zeigt auf ein nicht mehr
    vorhandenes Programm; oder Konfigurationsdateien nennen Systempfade, die es
    nicht mehr gibt.</td></tr>
<tr><td><b>Wahrscheinlich</b></td><td>Kein harter Beleg, aber auch kein ähnlich
    benanntes installiertes Programm (Score mindestens 80), nicht kürzlich
    verändert, nicht in Benutzung.</td></tr>
<tr><td><b>Unklar</b></td><td>Widersprüchliche Hinweise: in den letzten 30 Tagen
    oder nach der Deinstallation noch verändert, ähnlicher Name zu einem
    installierten Programm, läuft gerade, oder ein aktiver Autostart-/Dienst-Eintrag
    zeigt auf ein vorhandenes Programm.</td></tr>
</table>
<h3>Anzeige und Löschen: das Auswahlfeld „Anzeigen“</h3>
<p>Oben in der Leiste legst du fest, welche Stufen du siehst:</p>
<ul>
<li><b>Nur belegte Überreste</b> - am sichersten.</li>
<li><b>Belegte + wahrscheinliche</b> - Standard.</li>
<li><b>Alle Kandidaten</b> - zeigt auch unklare Einträge, damit du sie selbst prüfen
    kannst.</li>
</ul>
<p>
Die Auswahl gilt <b>auch fürs Löschen</b>: Was du siehst, kann gelöscht werden;
Einträge einer ausgeblendeten Stufe werden übersprungen, und das Programm
sagt dir das in einem Hinweis. Der Anfangswert stammt aus der
<a href="#config">Konfigurationsdatei</a> (<code>default_view</code>).
</p>
<h3>Was zusätzlich geprüft wird</h3>
<ul>
<li><b>Starter-Dateien</b> in <code>~/.config/autostart</code>,
    <code>~/.local/share/applications</code> und
    <code>~/.config/systemd/user</code>: Jeder Starter nennt das Programm, das er
    startet. Existiert es nicht mehr, ist der Starter selbst ein Überrest und
    belegt die Deinstallation; solche Starter zählen <b>nicht</b> mehr als „Programm
    installiert“. Existiert das Programm noch, spricht das für Nutzung
    (Stufe Unklar). Lässt sich das Ziel nicht sicher beurteilen (Wrapper wie
    <code>env</code> oder <code>flatpak</code>, Variablen im Pfad), wird der Starter
    weder für noch gegen den Eintrag gewertet.</li>
<li><b>Laufende Prozesse</b> (nur deine eigenen): Hat ein Prozess seinen
    Arbeitsordner oder offene Dateien in dem Ordner, oder läuft er mit dem
    gleichen Namen, ist der Eintrag in Benutzung (Stufe Unklar).</li>
<li><b>Verweise in Konfigurationsdateien</b>: Bis zu 150 kleine Textdateien pro
    Kandidat werden nach Systempfaden wie <code>/usr/bin/foo</code> oder
    <code>/opt/foo</code> durchsucht. Fehlt mindestens die Hälfte der genannten Pfade,
    zählt das als Beleg für einen Überrest.</li>
<li><b>Bekannte System- und Desktop-Ordner</b> wie <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code>, <code>pulse</code>,
    <code>systemd</code> oder <code>autostart</code> gehören nicht zu einem einzelnen
    Programm. Sie werden nie vorgeschlagen.</li>
</ul>
<p>
Zusammen mit <a href="#zusatz">Paketprotokoll und Änderungsdatum</a> entsteht so
eine Einstufung, die ohne Schwellenwert auskommt. Sie bleibt eine
<b>Entscheidungshilfe</b>: Auch „Belegt verwaist“ heißt nur „gehört zu keinem
installierten Programm mehr“, nicht „bedenkenlos löschbar“. Vor allem Ordner der
Kategorie <i>data</i> können persönliche Daten enthalten - dazu warnt das Programm
im Bestätigungsdialog.
</p>

<a name="kategorien"></a>
<h2>Kategorien</h2>
<ul>
<li><b>config</b> - Einstellungen von Programmen (<code>~/.config</code>);
    <b>mittleres Risiko</b>: Bei Neuinstallation gehen Einstellungen verloren.</li>
<li><b>cache</b> - Zwischenspeicher; <b>geringes Risiko</b>, da er sich neu aufbauen
    lässt (<code>~/.cache</code>).</li>
<li><b>data</b> - Daten von Programmen, zum Beispiel Datenbanken, Verläufe,
    Spielstände (<code>~/.local/share</code>). <b>Höchstes Risiko</b>: Hier steckt
    am ehesten etwas Wertvolles. Beim Löschen warnt das Programm ausdrücklich
    vor Einträgen aus <i>data</i>.</li>
<li><b>state</b> - Laufzeitzustand wie Logs und Verläufe
    (<code>~/.local/state</code>).</li>
<li><b>flatpak</b> - Daten von Flatpak-Apps (<code>~/.var/app</code>, ein Ordner je
    App-ID). Enthält Einstellungen <i>und</i> Nutzerdaten der App; ein Überrest nur,
    wenn die App nicht mehr installiert ist. Beim Löschen warnt das Programm wie bei
    <i>data</i>.</li>
<li><b>snap</b> - Daten von Snap-Paketen (<code>~/snap</code>, ein Ordner je
    Paketname); gleiche Regeln wie bei <i>flatpak</i>.</li>
</ul>

<a name="oberflaeche"></a>
<h2>Die Oberfläche</h2>
<h3>Obere Leiste</h3>
<ul>
<li><b>Suchfeld</b> - filtert die Tabelle live nach Name oder Kategorie.</li>
<li><b>Anzeigen</b> - wählt die sichtbaren Stufen: nur belegte Überreste,
    belegte + wahrscheinliche (Standard) oder alle Kandidaten. Die Auswahl gilt auch
    fürs Löschen. Die Statuszeile zeigt, wie viele Kandidaten es je Stufe gibt.</li>
<li><b>Alle sichtbaren auswählen</b> - hakt alle Einträge an, die gerade nach
    Suche und Stufe sichtbar sind. Geschützte Einträge werden übersprungen.</li>
</ul>
<h3>Tabelle</h3>
<ul>
<li><b>Checkbox</b> - Eintrag zum Löschen vormerken.</li>
<li><b>Stufe, Score, Pfad, Kategorie, Letzte Änderung, Größe, Elemente</b> - ein Klick
    auf die Spaltenüberschrift sortiert; fährst du mit der Maus über eine
    Überschrift, erscheint eine kurze Erklärung.</li>
<li>Die Spalte <b>Pfad</b> zeigt den Speicherort; sehr lange Pfade werden in der
    Mitte gekürzt, der volle Pfad steht im Tooltip und im Detailfeld.</li>
<li><b>Graue Zeilen</b> sind geschützt (Whitelist) und lassen sich nicht
    anhaken.</li>
<li><b>Rechtsklick</b> auf einen Eintrag öffnet das Menü: <b>Prüfen...</b> und
    <b>Schützen</b>.</li>
</ul>
<h3>Seitenleiste</h3>
<ul>
<li><b>Scan</b> - startet die Suche. Während sie läuft, ist der Knopf
    gesperrt.</li>
<li><b>Eintrag prüfen...</b> - untersucht den markierten Eintrag gründlich,
    siehe <a href="#pruefen">Einträge überprüfen</a>.</li>
<li><b>Löschen (in Papierkorb)</b> - verschiebt die angehakten Einträge in den
    Papierkorb. Ist nichts angehakt, wird der aktuell markierte Eintrag
    verwendet.</li>
<li><b>Papierkorb / Wiederherstellen</b> - öffnet die Papierkorb-Ansicht.</li>
<li><b>Fortschrittsbalken</b> (nur während eines Scans sichtbar) und <b>Statuszeile</b> - zeigen Stand und Ergebnis
    des Scans.</li>
<li><b>Ausgewählt: n Einträge (Größe)</b> - Anzahl und Gesamtgröße der
    angehakten Einträge, also der Speicherplatz, der beim Löschen in den
    Papierkorb wandert.</li>
<li><b>Detailfeld</b> - zeigt Name, <b>Speicherort</b> (Ordner) und vollen Pfad,
    <b>Größe</b> samt Elementanzahl, Stufe, Score, Kategorie, letzte
    Änderung und die <b>Begründung</b> der Bewertung, zum Beispiel
    „Name ist zu 88 % ähnlich zu einem installierten Paket“ oder „Laut
    Paketprotokoll deinstalliert“. Steht dort nur „Kein ähnlich benanntes
    installiertes Programm gefunden“, spricht nichts für eine Nutzung.</li>
</ul>

<a name="pruefen"></a>
<h2>Einträge überprüfen (Prüfen...)</h2>
<p>
Der Score ist eine schnelle Vorsortierung über alle Einträge. Für Einträge, bei
denen du dir nicht sicher bist, gibt es eine gründliche <b>Einzelprüfung</b>. Sie
ersetzt die manuelle Prüfung im Terminal (<code>pacman -Qs</code>,
<code>grep</code> im Paketprotokoll, <code>which</code>, <code>ls -la</code>).
</p>
<p>
<b>Aufruf:</b> Eintrag markieren und auf <b>Eintrag prüfen...</b> klicken, oder
Rechtsklick → <b>Prüfen...</b>. Die Prüfung läuft im Hintergrund; bei sehr
großen Ordnern kann sie einige Sekunden dauern.
</p>
<p>
<b>Im Internet nachschlagen:</b> Weißt du nicht, was ein Ordner überhaupt ist? Eintrag markieren und auf
<b>Im Internet nachschlagen...</b> klicken (oder Rechtsklick → <b>Im Internet nachschlagen...</b>).
Das Programm fragt dann die offiziellen Arch-Repos, das AUR, PyPI und npm nach dem Ordnernamen (und daraus abgeleiteten Namensteilen) und zeigt Name,
Beschreibung und Links zu den Treffern. Zusätzlich kann eine Websuche im Browser geöffnet werden.
Übertragen wird <b>nur der Ordnername</b> - keine Pfade, keine Dateinamen, keine Inhalte - und nur, wenn du
die Funktion selbst aufrufst. Ein gleichnamiges Paket ist ein Hinweis, kein Beweis.
</p>
<p>Geprüft wird:</p>
<ul>
<li><b>Installierte Pakete</b> (pacman/dpkg/rpm): Gibt es ein Paket mit genau diesem Namen
    oder ähnlich benannte Pakete?</li>
<li><b>Flatpak und Snap</b>: Ist eine App mit diesem Namen installiert?</li>
<li><b>Programm im PATH</b>: Gibt es ein ausführbares Programm dieses Namens?</li>
<li><b>Startmenü-Eintrag</b> (<code>.desktop</code>-Datei) mit diesem Namen?</li>
<li><b>Paketprotokoll</b>: erste Installation, letztes Ereignis und - falls das
    Paket zuletzt entfernt wurde - das Datum der Deinstallation.</li>
<li><b>Ordnerinhalt</b>: Anzahl der Dateien, Gesamtgröße, die größten Einträge,
    die neueste Datei und deren Datum.</li>
<li><b>Verweise in Konfigurationsdateien</b>: Config-Dateien nennen oft
    Systempfade des Programms, etwa <code>/usr/bin/foo</code> oder
    <code>/opt/foo</code>. Existieren diese Pfade nicht mehr, ist das ein
    starker Hinweis auf einen Überrest. Vorhandene Pfade sagen dagegen nichts
    aus (<code>/usr/bin/env</code> gibt es immer) und werden nur neutral
    erwähnt. Gelesen werden bis zu 150 kleine Textdateien.</li>
<li><b>Laufende Prozesse</b>: Läuft gerade ein Prozess mit diesem Namen, oder hat
    einer davon Dateien oder seinen Arbeitsordner in diesem Ordner? Dann ist der
    Eintrag aktuell in Benutzung. (Prüfbar sind nur deine eigenen Prozesse.)</li>
</ul>
<p>
Jeder Hinweis ist farbig als <b>Spricht dafür</b> (Überrest), <b>Eher dafür</b>,
<b>Eher dagegen</b>, <b>Spricht dagegen</b> oder <b>Info</b> gekennzeichnet. Oben
steht eine <b>Gesamteinschätzung</b>:
</p>
<ul>
<li><b>Eher behalten</b> - mindestens ein starker Beleg für aktuelle Nutzung
    (installiertes Paket, Flatpak, Programm im PATH, Startmenü-Eintrag, laufender
    Prozess).</li>
<li><b>Spricht stark für einen Überrest</b> - Belege für Deinstallation oder
    fehlende Systempfade, und nichts deutet auf Nutzung hin.</li>
<li><b>Eher für einen Überrest</b> - nur schwache Hinweise (kein passendes
    Paket, lange unverändert).</li>
<li><b>Gemischt / Unklar</b> - widersprüchliche oder zu wenige Hinweise.</li>
</ul>
<p>
Die Einschätzung ist eine <b>Entscheidungshilfe, keine Garantie</b>. Über den
Knopf <b>Ordner öffnen</b> siehst du den Inhalt im Dateimanager.
</p>
<p>
Zusätzlich gibt es den <b>Praxistest</b>: Lösche (in den Papierkorb) und führe
nach einigen Tagen einen neuen Scan durch. Taucht ein Ordner von selbst wieder
auf, hat ihn ein Programm neu angelegt - er war nicht verwaist, und du kannst
ihn über den Papierkorb zurückholen.
</p>

<a name="schutz"></a>
<h2>Schutz, Whitelist und Blacklist</h2>
<p>
Mit einem <b>Rechtsklick → „Schützen (zur Whitelist hinzufügen)“</b> setzt du den
Ordnernamen auf die <b>Whitelist</b>. Geschützte Einträge
</p>
<ul>
<li>werden grau dargestellt,</li>
<li>lassen sich nicht anhaken und werden von „Alle sichtbaren auswählen“
    übersprungen,</li>
<li>werden beim Löschen <b>immer</b> abgelehnt - egal, wie hoch der Score ist.</li>
</ul>
<p>
Die Whitelist wird in der <a href="#config">Konfigurationsdatei</a> gespeichert
und gilt auch für alle künftigen Scans. Verglichen wird der Ordnername in
Kleinbuchstaben; ein Schutz für <code>Steam</code> gilt also unabhängig davon, in
welchem Scan-Ordner der Eintrag liegt.
</p>
<p>
Die <b>Blacklist</b> ist das Gegenstück: Namen darauf dürfen beim Löschen auch
dann verarbeitet werden, wenn ihre Stufe in der aktuellen Anzeige ausgeblendet
ist. Sie lässt
sich nur in der Konfigurationsdatei von Hand pflegen. Die Whitelist hat immer
Vorrang vor der Blacklist.
</p>

<a name="loeschen"></a>
<h2>Löschen und Wiederherstellen</h2>
<p>
<b>Löschen heißt hier: in den Papierkorb verschieben.</b> Das Programm löscht
nichts endgültig. Der Ablauf:
</p>
<ol>
<li>Jeder ausgewählte Eintrag wird gegen die Schutzregeln geprüft (Whitelist,
    Blacklist, gewählte Anzeigestufe). Abgelehnte Einträge werden aufgelistet und
    übersprungen.</li>
<li>Für die übrigen erscheint ein <b>Bestätigungsdialog</b> mit Anzahl,
    Gesamtgröße und den Pfaden samt Stufe (die ersten 15). Erst nach „Ja“ passiert
    etwas; vorausgewählt ist „Nein“. Enthält die Auswahl Einträge aus <i>data</i>,
    steht ein deutlicher <b>Warnhinweis</b> mit der Größe dabei, ebenso bei
    „Unklar“-Einträgen.</li>
<li>Die Einträge werden in den <b>Papierkorb nach Freedesktop-Standard</b>
    verschoben (<code>~/.local/share/Trash</code>). Zu jedem Eintrag wird der
    ursprüngliche Pfad gespeichert. Gibt es im Papierkorb schon einen Eintrag
    mit gleichem Namen, wird automatisch ein Zähler angehängt.</li>
<li>Danach zeigt die Statuszeile eine Zusammenfassung, auch über eventuelle
    Fehler.</li>
</ol>
<p>
Über <b>Papierkorb / Wiederherstellen</b> siehst du die gelöschten Einträge mit
Löschdatum. Markiere einen oder mehrere (Strg / Umschalt) und klicke auf
<b>Wiederherstellen</b>: Sie kommen an ihren <b>ursprünglichen Ort</b> zurück.
Existiert dort inzwischen schon etwas mit gleichem Namen, wird <b>nichts
überschrieben</b> - der Eintrag bleibt im Papierkorb, und du bekommst eine
Fehlermeldung. Wenn du sicher bist, dass du etwas nicht mehr brauchst, leerst du
den Papierkorb wie gewohnt mit deinem Dateimanager - dann erst wird der
Speicherplatz wirklich frei.
</p>

<a name="config"></a>
<h2>Konfigurationsdatei</h2>
<p>
Die Einstellungen liegen in <code>~/.config/orphan-detector/config.toml</code>.
Fehlt die Datei oder ist sie nicht lesbar, werden die Standardwerte verwendet.
Frühere Versionen hießen <i>orphan-cleaner</i> und legten die Datei unter
<code>~/.config/orphan-cleaner/</code> ab. Beim ersten Start wird sie, falls am
neuen Ort noch nichts liegt, automatisch <b>kopiert</b> - Whitelist und
Einstellungen bleiben erhalten, der alte Ordner bleibt unverändert und wird
nicht gescannt.
Beispiel:
</p>
<pre>
dry_run = true
confirm_delete = true
default_view = "likely"
language = "de"
appimage_dirs = ["~/Programme"]
whitelist = ["steam", "wine"]
blacklist = []
</pre>
<ul>
<li><code>default_view</code> - Anzeigestufe beim Programmstart:
    <code>"confirmed"</code> (nur belegte), <code>"likely"</code> (belegte +
    wahrscheinliche, Standard) oder <code>"all"</code>. Die Auswahl im Programm
    gilt für die laufende Sitzung.</li>
<li><code>language</code> - Sprache der Benutzeroberfläche:
    <code>"de"</code>, <code>"en"</code>, <code>"fr"</code>, <code>"it"</code>,
    <code>"es"</code> oder <code>"pt_BR"</code>. Sie wird im Menü
    <i>Sprache</i> gewählt und automatisch gespeichert.</li>
<li><code>appimage_dirs</code> - zusätzliche Ordner, in denen deine
    AppImage-Dateien liegen, zum Beispiel <code>["~/Programme"]</code>. Die
    Standardordner (siehe <a href="#erkennung">Erkennung</a>) werden immer
    durchsucht.</li>
<li><code>min_delete_score</code> / <code>max_delete_score</code> - stammen aus dem
    früheren Score-Regler und werden nicht mehr verwendet; alte Dateien mit diesen
    Zeilen funktionieren weiter.</li>
<li><code>whitelist</code> - Namen, die nie gelöscht werden. Wird auch durch
    „Schützen“ im Rechtsklick-Menü gefüllt.</li>
<li><code>blacklist</code> - Namen, die unabhängig von der Anzeigestufe gelöscht
    werden dürfen.</li>
<li><code>dry_run</code> und <code>confirm_delete</code> sind Sicherheitsoptionen
    der Konfiguration.</li>
</ul>
<p>
Werte außerhalb von 0-100 (zum Beispiel aus einer alten Version) werden beim
Laden automatisch auf die Standardwerte zurückgesetzt.
</p>

<a name="konsole"></a>
<h2>Konsolen-Modi</h2>
<p>Ohne Argumente startet <code>python orphan_detector.py</code> die grafische
Oberfläche. Für Skripte und Tests gibt es zusätzlich reine Konsolen-Modi, die
nichts löschen:</p>
<ul>
<li><code>python orphan_detector.py --report</code> - Text-Report mit Zusammenfassung
    (Anzahl je Stufe) und den 20 obersten Einträgen mit Stufe, Score und Begründung.</li>
<li><code>python orphan_detector.py --json</code> - alle Ergebnisse als JSON.</li>
<li><code>--limit N</code> - begrenzt die Ausgabe auf die ersten N Ergebnisse.</li>
<li><code>python orphan_detector.py --verify ~/.config/foo</code> - prüft einen
    einzelnen Ordner gründlich (wie <b>Prüfen...</b> in der GUI) und gibt das
    Ergebnis als Text aus.</li>
<li><code>python orphan_detector.py --version</code> - zeigt die Versionsnummer an.</li>
</ul>

<a name="grenzen"></a>
<h2>Grenzen und Vorsichtshinweise</h2>
<ul>
<li><b>Es ist eine Heuristik.</b> Der Score beruht auf Namen, dem Paketprotokoll und
    dem Änderungsdatum, nicht auf dem Inhalt. Ein hoher Score heißt „nichts
    Installiertes passt zum Namen“ - nicht „unwichtig“. Programme,
    die ihre Daten unter einem ungewöhnlichen Namen ablegen, können fälschlich
    hoch bewertet werden.</li>
<li><b>Nicht installiert heißt nicht nutzlos.</b> Manuell installierte oder
    selbst gebaute Programme, die weder in einem Paketmanager noch im
    <code>PATH</code> stehen, werden nicht als installiert erkannt. AppImages
    werden nur gefunden, wenn die Datei in einem der durchsuchten Ordner liegt
    (siehe <code>appimage_dirs</code>). Die Daten anderer Programme erscheinen
    sonst als „verwaist“.</li>
<li><b>Erkannte Quellen:</b> die Paketverwaltung der Distribution (pacman, dpkg oder rpm), Flatpak, Snap, AppImage-Dateien,
    Desktop-Einträge und <code>PATH</code>. Andere Paketsysteme (zum Beispiel
    AUR-Helfer-Caches, Nix, Homebrew) werden nicht gesondert berücksichtigt, soweit
    ihre Programme nicht über Desktop-Einträge oder <code>PATH</code> sichtbar sind.</li>
<li><b>Unterstützte Distributionen:</b> Arch (auch Manjaro, EndeavourOS, CachyOS ...), Debian (auch Ubuntu, Linux Mint, Pop!_OS ...), Fedora (auch RHEL, Rocky, AlmaLinux ...) und openSUSE/SLES. Die Familie wird aus <code>/etc/os-release</code> erkannt und bestimmt Paketabfrage (<code>pacman</code>, <code>dpkg</code>, <code>rpm</code>), Paketprotokoll und die Quellen der Internetabfrage (Arch/AUR bzw. Repology). Bei anderen Distributionen (zum Beispiel NixOS oder Void) gibt es keine Paketliste: dann zählen nur Flatpak, Snap, Desktop-Einträge und <code>PATH</code>, und der Score ist weniger aussagekräftig. Die Protokollformate von Fedora (dnf) und openSUSE (zypp) sind nur eingeschränkt erprobt; lässt sich ein Protokoll nicht lesen, arbeitet das Programm ohne diesen Beleg weiter.</li>
<li><b>Nur die oberste Ebene</b> der Scan-Ordner wird bewertet. Bei
    <code>~/.var/app</code> und <code>~/snap</code> ist das ein Ordner je App;
    deren Unterordner werden nicht einzeln betrachtet.</li>
<li><b>Daten und Spielstände:</b> Prüfe Einträge der Kategorie <i>data</i> vor
    dem Löschen besonders sorgfältig - dort liegen oft Dinge, die sich nicht neu
    erzeugen lassen.</li>
<li><b>Paketprotokoll:</b> Es kennt nur Pakete, die über die Paketverwaltung installiert wurden,
    und nur so weit, wie das Log zurückreicht (wurde es gelöscht oder
    rotiert, fehlen ältere Deinstallationen). Ein Paket, das nur <i>umbenannt</i>
    wurde, erscheint dort als „entfernt“ - deshalb hebt das Programm den Score bei
    sehr ähnlichen Namen nicht an.</li>
<li><b>Prüfen...</b> ist eine Entscheidungshilfe: Auch bei der Einschätzung „Spricht
    stark für einen Überrest“ gilt, den Inhalt im Zweifel anzusehen.</li>
<li><b>Prüfe vor dem Löschen</b> immer die Liste im Bestätigungsdialog. Im
    Zweifel: erst schützen, später entscheiden - oder löschen und mit der
    Wiederherstellung rückgängig machen.</li>
</ul>

<a name="pakete"></a>
<h2>Verwaiste Pakete</h2>
<p>Zusätzlich zur Suche im Home-Verzeichnis kann das Programm <b>verwaiste Pakete</b>
finden und entfernen: Pakete, die als Abhängigkeit installiert wurden und die nichts
mehr braucht. Du erreichst die Funktion über <i>Verwaiste Pakete...</i>
oder den gleichnamigen Knopf. Sie ist nur auf Distributionen mit pacman verfügbar.</p>
<p>Weil das Entfernen von Paketen Administratorrechte braucht und nicht über einen
Papierkorb rückgängig zu machen ist, gelten strengere Regeln:</p>
<ol>
<li><b>Zwei Stufen.</b> <i>Sicher verwaist</i> heißt: nichts braucht das Paket, auch
    nicht optional. <i>Nur optional benötigt</i> heißt: ein installiertes Programm nutzt
    es für eine Zusatzfunktion (z. B. GPU-Unterstützung). Diese Pakete sind
    ausgeblendet, nie vorausgewählt und müssen bewusst eingeblendet werden.
    Fremdpakete (AUR) sind markiert und ebenfalls nicht vorausgewählt.</li>
<li><b>Einzelprüfung.</b> Beim Markieren zeigt das Programm Beschreibung, Größe,
    Installationsgrund sowie wer das Paket benötigt oder optional nutzt.</li>
<li><b>Kaskade (Option).</b> Standardmäßig wird genau das Angehakte entfernt. Mit „Nicht mehr benötigte Abhängigkeiten mitentfernen“ verschwinden zusätzlich Abhängigkeiten, die danach nichts mehr <i>zwingend</i> braucht - optionale Nutzung zählt nicht, deshalb kann ein ganzer Stack (z. B. ROCm) mitgehen. Die Simulation zeigt das vorher.</li>
<li><b>Simulation.</b> Vor dem Entfernen wird berechnet, was <i>wirklich</i> verschwände,
    einschließlich nachrückender Abhängigkeiten. Wäre ein ausdrücklich installiertes
    Paket oder ein Systemkern-Paket betroffen, wird das Entfernen verweigert.</li>
<li><b>Bestätigung.</b> Du siehst die Liste, Warnungen und den genauen Befehl und musst
    ausdrücklich bestätigen.</li>
<li><b>Sicherung und Wiederherstellung.</b> Die Liste wird vorher gespeichert
    (<code>~/.local/state/orphan-detector/removed-packages/</code>). Über
    <i>Wiederherstellen...</i> werden die Pakete wieder installiert, als Abhängigkeit
    markiert; Fremdpakete nur, wenn ihre Datei noch im Paketcache liegt.</li>
<li><b>Nachprüfung.</b> Nach dem Entfernen wird kontrolliert, ob die Pakete wirklich weg
    sind. Danach bietet das Programm einen neuen Scan an, um Überreste im Home zu finden.</li>
</ol>
<p>Nur ansehen, ohne etwas zu verändern: <code>orphan_detector.py --packages</code>.</p>

<a name="faq"></a>
<h2>Häufige Fragen</h2>
<p><b>Warum zeigt die Tabelle nach dem Scan nur wenige Einträge?</b><br>
Standardmäßig sind „Belegte + wahrscheinliche“ sichtbar. Wähle oben bei
<b>Anzeigen</b> „Alle Kandidaten“, um auch unklare Einträge zu sehen. Die
Statuszeile nennt die Zahl der Einträge je Stufe. Beachte: Die Auswahl gilt auch
fürs Löschen - bei „Alle Kandidaten“ solltest du jeden Eintrag besonders
sorgfältig prüfen.</p>

<p><b>Kann ich „Belegt verwaist“ bedenkenlos löschen?</b><br>
Es ist die sicherste Stufe, aber keine Garantie. „Verwaist“ heißt nur: gehört zu
keinem installierten Programm mehr. Der Ordner kann trotzdem Daten enthalten, die
du behalten willst - vor allem in <i>data</i>. Der Papierkorb macht Fehler
korrigierbar.</p>

<p><b>Warum ist ein Eintrag „Unklar“?</b><br>
Das Detailfeld nennt die Gründe: zum Beispiel in den letzten 30 Tagen
verändert, läuft gerade, ein Autostart-Eintrag zeigt auf ein vorhandenes
Programm oder der Name ist einem installierten Paket sehr ähnlich. Mit
<b>Prüfen...</b> kannst du das genauer untersuchen.</p>

<p><b>Ein Programm, das ich benutze, taucht als „verwaist“ auf. Was tun?</b><br>
Rechtsklick → „Schützen“. Der Name kommt auf die Whitelist und wird nie wieder
zum Löschen vorgeschlagen.</p>

<p><b>Ein Ordner eines deinstallierten Programms fehlt in der Liste.</b><br>
Dann hat das Programm einen sicheren Treffer gefunden, etwa weil ein ähnlich
benanntes Paket, ein Desktop-Eintrag oder eine Datei im <code>PATH</code>
existiert, oder der Name als Teil eines installierten Namens vorkommt. Solche
Einträge werden bewusst ausgeblendet, um nichts Wichtiges vorzuschlagen.</p>

<p><b>Ist das Löschen endgültig?</b><br>
Nein. Alles landet zuerst im Papierkorb und lässt sich über
„Papierkorb / Wiederherstellen“ zurückholen, bis du den Papierkorb leerst.</p>

<p><b>Der Scan dauert lange.</b><br>
Für jeden Eintrag wird die Größe rekursiv berechnet. Bei sehr großen Ordnern
(zum Beispiel Caches mit vielen Dateien) kann das dauern. Der Scan läuft im
Hintergrund, die Oberfläche bleibt bedienbar.</p>

<p><b>Wo sehe ich, warum ein Eintrag so bewertet wurde?</b><br>
Im Detailfeld rechts (Abschnitt „Begründung“), nachdem du den Eintrag in der
Tabelle angeklickt hast.</p>

<p><b>Wie kann ich ein Ergebnis überprüfen?</b><br>
Eintrag markieren und <b>Eintrag prüfen...</b> klicken (oder Rechtsklick →
Prüfen...). Das Programm fragt dann Pakete, Paketprotokoll, laufende Prozesse,
Ordnerinhalt und Verweise in Konfigurationsdateien ab und gibt eine
Einschätzung. Details im Abschnitt <a href="#pruefen">Einträge überprüfen</a>.</p>

<p><b>Warum steht bei einem Eintrag „kürzlich geändert“ und der Score ist
niedriger als erwartet?</b><br>
In dem Ordner wurde zuletzt vor kurzem eine Datei geschrieben. Das spricht für
eine aktuelle Nutzung und wertet den Score ab. Wurde das Paket laut Paketprotokoll
vorher deinstalliert und der Ordner danach nicht mehr verändert, entfällt der
Abzug.</p>

<p><b>Wie ändere ich die Sprache?</b><br>
Menü <i>Sprache</i>. Die Änderung gilt sofort und wird
gespeichert.</p>

<p><b>Mein AppImage-Programm erscheint als „verwaist“.</b><br>
Das Programm findet AppImage-Dateien nur in den üblichen Ordnern. Liegt deine
Datei woanders, trage den Ordner unter <code>appimage_dirs</code> in der
<a href="#config">Konfigurationsdatei</a> ein - oder schütze den Eintrag mit
Rechtsklick → „Schützen“.</p>

<p><b>Warum zeigt das Programm Ordner aus <code>~/.var/app</code> oder <code>~/snap</code>?</b><br>
Dort liegen die Daten von Flatpak-Apps und Snap-Paketen. Ist die App
deinstalliert, bleibt der Ordner oft zurück. Die Kategorie heißt <i>flatpak</i>
bzw. <i>snap</i>; sie können Nutzerdaten enthalten, deshalb warnt das Programm
beim Löschen.</p>
"""


def get_help(language: str):
    """
    Liefert (SECTIONS, HELP_HTML) in der gewünschten Sprache.
    Deutsch steht in dieser Datei, die anderen Sprachen in ui/help_<code>.py.
    Ist für eine Sprache keine Datei vorhanden, wird Deutsch verwendet.
    """

    if language and language != "de":

        try:
            import importlib

            module = importlib.import_module(f"ui.help_{language}")
            return module.SECTIONS, module.HELP_HTML
        except (ImportError, AttributeError):
            pass

    return SECTIONS, HELP_HTML
