"""
ui/help_en.py

English help text for the help menu of the GUI (translation of ui/help_text.py).
The anchors (first column of SECTIONS) are identical in all languages.
"""

from __future__ import annotations

SECTIONS = [
    ("was", "What does the program do?"),
    ("schnellstart", "Quick start"),
    ("scan", "What is scanned?"),
    ("erkennung", "How is an entry recognized as “orphaned”?"),
    ("score", "The score"),
    ("zusatz", "Package log and modification date"),
    ("stufen", "Levels: Confirmed, Likely, Unclear"),
    ("kategorien", "Categories"),
    ("oberflaeche", "The user interface"),
    ("pruefen", "Verifying entries (Verify...)"),
    ("schutz", "Protection, whitelist and blacklist"),
    ("loeschen", "Deleting and restoring"),
    ("config", "Configuration file"),
    ("konsole", "Console modes"),
    ("grenzen", "Limits and cautions"),
    ("pakete", "Orphaned packages"),
    ("faq", "Frequently asked questions"),
]


HELP_HTML = """
<h1>orphan-detector - Help</h1>

<p>
<a href="#was">What does the program do?</a> &middot;
<a href="#schnellstart">Quick start</a> &middot;
<a href="#scan">What is scanned?</a> &middot;
<a href="#erkennung">Recognition</a> &middot;
<a href="#score">Score</a> &middot;
<a href="#zusatz">Package log</a> &middot;
<a href="#stufen">Levels</a> &middot;
<a href="#kategorien">Categories</a> &middot;
<a href="#oberflaeche">Interface</a> &middot;
<a href="#pruefen">Verify</a> &middot;
<a href="#schutz">Protection</a> &middot;
<a href="#loeschen">Delete / Restore</a> &middot;
<a href="#config">Configuration</a> &middot;
<a href="#konsole">Console</a> &middot;
<a href="#grenzen">Limits</a> &middot;
<a href="#pakete">Packages</a> &middot;
<a href="#faq">FAQ</a>
</p>

<hr>

<a name="was"></a>
<h2>What does the program do?</h2>
<p>
When you uninstall a program, its settings, caches and data often stay behind
in your home directory - for example in
<code>~/.config</code>, <code>~/.cache</code> or <code>~/.local/share</code>.
Such leftovers are called <b>orphaned entries</b> (<i>orphans</i>).
They take up storage space and make the folders harder to survey. This does
<b>not</b> mean orphaned <i>packages</i> (as with <code>pacman -Qdt</code>), but
files and folders in your home directory.
</p>
<p>
<b>orphan-detector</b> looks for exactly these leftovers. The program compares the
names of the folders and files in your user directories with everything that is
installed on your system and gives each entry a <b>score</b> that indicates how
likely it is to be orphaned. Afterwards you can browse the results, filter them,
select them and <b>move them to the trash</b> - nothing is deleted permanently,
and everything can be restored.
</p>
<p>
Important: the program <b>guesses</b> based on names. It does not know the contents
of the folders and does not know whether you still need them. You decide what is
deleted. Please also read the section
<a href="#grenzen">Limits and cautions</a>.
</p>

<a name="schnellstart"></a>
<h2>Quick start</h2>
<ol>
<li>Click <b>Scan</b> on the right. The scan does not start automatically. It runs
    in the background, the interface stays usable, and the progress bar
    shows the status.</li>
<li>After the scan, the results appear in the table, sorted by
    level (<b>Confirmed orphan</b>, <b>Likely</b>, <b>Unclear</b>) and score.
    With the <b>Show</b> selection box you decide which levels are visible,
    and with the search box you filter by name.</li>
<li>Click an entry. In the detail field on the right you see the size, number of
    files, last modification and why the entry was rated this way. If you are
    unsure, <b>Verify entry...</b> examines the entry thoroughly.</li>
<li>Tick the entries to be removed in the first column - or use
    <b>Select all visible</b>.</li>
<li>Click <b>Delete (to trash)</b>, check the list in the
    confirmation dialog and confirm.</li>
<li>If you made a mistake: <b>Trash / Restore</b> brings the
    entries back to their original location.</li>
</ol>

<a name="scan"></a>
<h2>What is scanned?</h2>
<p>Only the folders in which programs store their settings, caches
and data are scanned (the XDG standard locations; they follow the environment variables
<code>XDG_CONFIG_HOME</code>, <code>XDG_CACHE_HOME</code>,
<code>XDG_DATA_HOME</code> and <code>XDG_STATE_HOME</code>, if set).
Your own files - for example <code>~/Downloads</code>,
<code>~/Documents</code> or <code>~/Pictures</code> - are <b>not</b>
scanned and never suggested:</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Folder (default)</th><th>Category</th></tr>
<tr><td><code>~/.config</code></td><td>config</td></tr>
<tr><td><code>~/.cache</code></td><td>cache</td></tr>
<tr><td><code>~/.local/share</code></td><td>data</td></tr>
<tr><td><code>~/.local/state</code></td><td>state</td></tr>
<tr><td><code>~/.var/app</code></td><td>flatpak</td></tr>
<tr><td><code>~/snap</code></td><td>snap</td></tr>
</table>
<p>In addition, the data folders of <b>Flatpak apps</b>
(<code>~/.var/app</code>, one folder per app ID) and of <b>Snap packages</b>
(<code>~/snap</code>, one folder per package name) are scanned. Only the
<b>exact comparison</b> counts here: if the app or package is no longer installed,
the folder is a leftover (level “Confirmed orphan”); if it is installed, the
folder is not shown at all. If querying <code>flatpak</code> or
<code>snap</code> fails, the program suggests nothing for these folders.</p>
<p>The following applies:</p>
<ul>
<li><b>Top level only.</b> Every direct entry of a scan folder
    (for example <code>~/.config/vlc</code>) is treated as <i>one</i> unit
    and rated by its own name. The contents are not broken down into
    individual files - only size and file count are calculated.</li>
<li><b>Symbolic links are skipped.</b></li>
<li>Entries named <code>.git</code>, <code>__pycache__</code>,
    <code>.cache</code> and <code>.tmp</code> are ignored.</li>
<li>The program's own data (<code>orphan-detector</code>, also the old
    folder <code>orphan-cleaner</code>) and the
    system trash (<code>Trash</code>) are never suggested.</li>
<li>Every scan rates all entries anew. An orphaned folder
    therefore does not disappear just because it has not changed since the last scan.</li>
</ul>

<a name="erkennung"></a>
<h2>How is an entry recognized as “orphaned”?</h2>
<p>
First the program collects what is installed on your system:
</p>
<ul>
<li><b>Packages</b> from the distribution's package manager (<code>pacman</code> on Arch, <code>dpkg</code> on Debian/Ubuntu, <code>rpm</code> on Fedora/openSUSE), plus
    <b>Flatpak apps</b> and <b>Snap packages</b>, if these tools
    are present.</li>
<li><b>Desktop entries</b> (<code>.desktop</code> files whose program still
    exists) from
    <code>/usr/share/applications</code>, <code>/usr/local/share/applications</code>,
    the Flatpak export folders and <code>~/.local/share/applications</code>. From
    them the display name, file name and the program that is actually started
    (<code>Exec=</code> line) are read. This is how it is recognized, for example, that the
    package <code>code</code> belongs to the folder <code>~/.config/Code</code>.</li>
<li><b>Executable files</b> in all folders of the <code>PATH</code> variable.</li>
<li><b>AppImage files</b> (<code>*.AppImage</code>) in the usual folders:
    <code>~/Applications</code>, <code>~/AppImages</code>, <code>~/Apps</code>,
    <code>~/Downloads</code>, <code>~/Desktop</code>, <code>~/bin</code>,
    <code>~/.local/bin</code>, <code>/opt</code> and the target folder of
    AppImageLauncher (each one subfolder level deep; more folders via
    <code>appimage_dirs</code> in the <a href="#config">configuration file</a>).
    The program name without version and architecture is read from the file name:
    <code>Obsidian-1.5.3-x86_64.AppImage</code> belongs to the folder
    <code>~/.config/obsidian</code>. An existing AppImage counts like an
    installed program.</li>
</ul>
<p>
Then the name of each entry found is <b>normalized</b>
(lowercase, without hyphens, underscores, dots and spaces) and
checked in this order:
</p>
<ol>
<li><b>Exact match</b> with a package, a Flatpak app, a
    desktop entry, an executable file or an alias → the entry is
    <b>certainly still in use</b>.</li>
<li><b>Vendor folder</b>: Some programs store data under the name of the
    vendor (for example <code>mozilla</code> for Firefox or
    Thunderbird, <code>google</code> for Chrome, <code>jetbrains</code> for the
    JetBrains IDEs). A small built-in list maps these names to the
    programs; if one of them is installed, the folder counts as in
    use.</li>
<li><b>KDE/Plasma system files</b>: Known configuration files of the
    Plasma desktop (for example <code>kdeglobals</code> or
    <code>kwinrc</code>) count as in use - but only if Plasma
    is actually installed.</li>
<li><b>Known system/desktop folder</b>: Folders such as <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code> or <code>pulse</code> are part of the
    infrastructure and are never suggested.</li>
<li><b>KDE files <code>&lt;program&gt;rc</code> and
    <code>&lt;program&gt;staterc</code></b>: Programs such as the calculator or
    text editor store settings and window state in files like
    <code>kcalcrc</code> or <code>kcalcstaterc</code>. If the program behind it
    (here <code>kcalc</code>) is installed, the file counts as in use.</li>
<li><b>Partial name match</b>: If the name of an installed package is contained in the
    folder name (or vice versa), this also counts as a certain match. For this,
    the names must be at least 6 characters long, so that short names such as
    <code>at</code> are not accidentally “found” in unrelated names.</li>
<li><b>Similarity (fuzzy)</b>: If none of this applies, the similarity
    of the name to all installed packages is calculated. A similar name is
    a hint, but not proof - so it only lowers the score.</li>
</ol>
<p>
Entries with a certain match (1 to 6) are <b>not shown at all</b>,
because they are demonstrably still in use. The table contains only
candidates for which no such assignment was found.
</p>

<a name="score"></a>
<h2>The score</h2>
<p>
The score ranges from <b>0 to 100</b> and means: <i>How sure is the
program that the entry is orphaned?</i>
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Score</th><th>Meaning</th></tr>
<tr><td><b>100</b></td><td>Nothing on the system refers to this name and
    it is not similar to any installed package either. Very likely a
    real leftover.</td></tr>
<tr><td><b>75</b></td><td>Weak similarity to an installed package
    (name similarity from 75 %).</td></tr>
<tr><td><b>50</b></td><td>Medium similarity (from 85 %) - might belong to an
    installed program.</td></tr>
<tr><td><b>20</b></td><td>High similarity (from 92 %) - probably just a
    different spelling of an installed program.</td></tr>
<tr><td><b>0</b></td><td>Certain match - is not shown.</td></tr>
</table>
<p>
The higher the score, the more readily you can remove the entry. For medium
values it is worth taking a close look at the detail field before you delete anything.
In addition, the <b>package log</b> and the <b>modification date</b> play a part:
A package proven to be uninstalled raises the score, a recently modified
folder lowers it - details in the section
<a href="#zusatz">Package log and modification date</a>. The values given above
apply to the pure name comparison.
</p>
<p>
<b>The score orders, the level decides:</b> You do not have to set a threshold.
From the score and further checks the program automatically derives
a <a href="#stufen">level</a> (Confirmed orphan / Likely / Unclear).
The score remains visible as a column and sorts within the level.
</p>

<a name="zusatz"></a>
<h2>Package log and modification date</h2>
<p>
The name comparison alone is only a guess. That is why, after the comparison,
the program draws on two further indications that change the score. Both
affect only entries that have not already been definitely assigned to an installed
program.
</p>
<h3>1. The package log (evidence of an uninstallation)</h3>
<p>
The distribution's package log (Arch: <code>/var/log/pacman.log</code>, Debian/Ubuntu: <code>/var/log/dpkg.log</code> including rotated files, openSUSE: <code>/var/log/zypp/history</code>, Fedora: <code>/var/log/dnf.rpm.log</code>) records every installation and removal
of packages. If a folder has the name of a package that, according to the log, was <b>last
removed</b> and is not installed today (also variants such as
<code>foo-bin</code> or <code>foo-git</code> for a folder <code>foo</code>, and for
KDE files the name without <code>rc</code>/<code>staterc</code>: <code>kjotsstaterc</code>
belongs to the package <code>kjots</code>), that is
direct evidence of a leftover:
</p>
<ul>
<li>The score is raised to <b>at least 90</b> - but only if it is
    not already very low (below 51). A very similar name to an
    <i>installed</i> package can indicate a renamed package; in that case the
    program stays cautious.</li>
<li>The detail field shows the reason, for example
    “Uninstalled according to the package log: foo-bin (2026-03-05)”.</li>
<li>With the same score, confirmed leftovers are placed higher in the table.</li>
</ul>
<p>
If the log is missing or not readable, the program works as before with the name
comparison only.
</p>
<h3>2. The modification date (lowering recently modified folders)</h3>
<p>
A folder that has been written to recently is probably still being used by
something - for example by a program that you installed by hand and that is unknown
to the program. What counts is the <b>newest file in the folder</b>, not just the date of
the folder itself:
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Last modified</th><th>Deduction from the score</th></tr>
<tr><td>in the last 7 days</td><td>-40</td></tr>
<tr><td>in the last 30 days</td><td>-25</td></tr>
<tr><td>in the last 90 days</td><td>-10</td></tr>
<tr><td>longer ago</td><td>no deduction</td></tr>
</table>
<p>
The score never drops below 1, so the entry stays visible with a low
display setting. <b>Exception:</b> If the package log proves the
uninstallation and the folder was not modified afterwards, the
deduction does not apply - the last modification is then only the program's last sign of life before the
uninstallation (tag “Not modified since the uninstallation”). If the
folder was modified <i>after</i> the uninstallation, the deduction applies and the
detail field points this out.
</p>
<p>
The <b>Last modified</b> column uses the same date. The access date
(atime) is deliberately not used: Even merely listing a folder
- which this program does while scanning - can update it; it would make
everything look “just used” after the first scan.
</p>

<a name="stufen"></a>
<h2>Levels: Confirmed, Likely, Unclear</h2>
<p>
Instead of a numeric slider, the program <b>automatically assigns every candidate
to a level during the scan</b>. The classification uses the score and, for the
remaining candidates, additionally checks running processes, launcher files and
configuration files. The level appears in color in the <b>Level</b> column; the
<b>Score</b> remains as a column and sorts the entries within a
level.
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Level</th><th>Meaning</th></tr>
<tr><td><b>Confirmed orphan</b></td><td>There is <b>concrete evidence</b> of a
    leftover <i>and</i> nothing points to use. Evidence is: the package log shows the uninstallation; the Flatpak/Snap app of a data folder is no longer installed; a launcher entry points to a program that no longer
    exists; or configuration files name system paths that no longer
    exist.</td></tr>
<tr><td><b>Likely</b></td><td>No hard evidence, but also no similarly
    named installed program (score at least 80), not recently
    modified, not in use.</td></tr>
<tr><td><b>Unclear</b></td><td>Conflicting signs: modified in the last 30 days
    or after the uninstallation, name similar to an
    installed program, currently running, or an active autostart/service entry
    points to an existing program.</td></tr>
</table>
<h3>Display and deleting: the “Show” selection box</h3>
<p>At the top of the bar you decide which levels you see:</p>
<ul>
<li><b>Confirmed leftovers only</b> - the safest.</li>
<li><b>Confirmed + likely</b> - default.</li>
<li><b>All candidates</b> - also shows unclear entries so that you can check them
    yourself.</li>
</ul>
<p>
The selection <b>also applies to deleting</b>: What you see can be deleted;
entries of a hidden level are skipped, and the program
tells you so in a notice. The initial value comes from the
<a href="#config">configuration file</a> (<code>default_view</code>).
</p>
<h3>What is additionally checked</h3>
<ul>
<li><b>Launcher files</b> in <code>~/.config/autostart</code>,
    <code>~/.local/share/applications</code> and
    <code>~/.config/systemd/user</code>: Every launcher names the program it
    starts. If it no longer exists, the launcher itself is a leftover and
    proves the uninstallation; such launchers <b>no longer</b> count as “program
    installed”. If the program still exists, that speaks for use
    (level Unclear). If the target cannot be judged reliably (wrappers such as
    <code>env</code> or <code>flatpak</code>, variables in the path), the launcher is
    counted neither for nor against the entry.</li>
<li><b>Running processes</b> (only your own): If a process has its
    working folder or open files in the folder, or runs with the
    same name, the entry is in use (level Unclear).</li>
<li><b>References in configuration files</b>: Up to 150 small text files per
    candidate are searched for system paths such as <code>/usr/bin/foo</code> or
    <code>/opt/foo</code>. If at least half of the named paths are missing,
    this counts as evidence of a leftover.</li>
<li><b>Known system and desktop folders</b> such as <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code>, <code>pulse</code>,
    <code>systemd</code> or <code>autostart</code> do not belong to a single
    program. They are never suggested.</li>
</ul>
<p>
Together with <a href="#zusatz">package log and modification date</a> this results in
a classification that needs no threshold. It remains a
<b>decision aid</b>: Even “Confirmed orphan” only means “no longer belongs to any
installed program”, not “safe to delete without a second thought”. Folders of the
category <i>data</i> in particular can contain personal data - the program warns about this
in the confirmation dialog.
</p>

<a name="kategorien"></a>
<h2>Categories</h2>
<ul>
<li><b>config</b> - settings of programs (<code>~/.config</code>);
    <b>medium risk</b>: settings are lost on reinstallation.</li>
<li><b>cache</b> - temporary storage; <b>low risk</b>, as it can be rebuilt
    (<code>~/.cache</code>).</li>
<li><b>data</b> - data of programs, for example databases, histories,
    save games (<code>~/.local/share</code>). <b>Highest risk</b>: This is where
    something valuable is most likely to be. When deleting, the program explicitly warns
    about entries from <i>data</i>.</li>
<li><b>state</b> - runtime state such as logs and histories
    (<code>~/.local/state</code>).</li>
<li><b>flatpak</b> - data of Flatpak apps (<code>~/.var/app</code>, one folder per
    app ID). Contains settings <i>and</i> user data of the app; a leftover only if
    the app is no longer installed. When deleting, the program warns as with
    <i>data</i>.</li>
<li><b>snap</b> - data of Snap packages (<code>~/snap</code>, one folder per
    package name); same rules as for <i>flatpak</i>.</li>
</ul>

<a name="oberflaeche"></a>
<h2>The user interface</h2>
<h3>Top bar</h3>
<ul>
<li><b>Search box</b> - filters the table live by name or category.</li>
<li><b>Show</b> - selects the visible levels: confirmed leftovers only,
    confirmed + likely (default) or all candidates. The selection also applies
    to deleting. The status bar shows how many candidates there are per level.</li>
<li><b>Select all visible</b> - ticks all entries that are currently visible according to
    search and level. Protected entries are skipped.</li>
</ul>
<h3>Table</h3>
<ul>
<li><b>Checkbox</b> - mark the entry for deletion.</li>
<li><b>Level, Score, Path, Category, Last modified, Size, Items</b> - a click
    on the column header sorts; if you hover the mouse over a
    header, a short explanation appears.</li>
<li>The <b>Path</b> column shows the location; very long paths are shortened in the
    middle, the full path is in the tooltip and in the detail field.</li>
<li><b>Gray rows</b> are protected (whitelist) and cannot be
    ticked.</li>
<li><b>Right-click</b> on an entry opens the menu: <b>Verify...</b> and
    <b>Protect</b>.</li>
</ul>
<h3>Sidebar</h3>
<ul>
<li><b>Scan</b> - starts the search. While it runs, the button is
    disabled.</li>
<li><b>Verify entry...</b> - examines the selected entry thoroughly,
    see <a href="#pruefen">Verifying entries</a>.</li>
<li><b>Delete (to trash)</b> - moves the ticked entries to the
    trash. If nothing is ticked, the currently selected entry is
    used.</li>
<li><b>Trash / Restore</b> - opens the trash view.</li>
<li><b>Progress bar</b> (visible only during a scan) and <b>status bar</b> - show the status and result
    of the scan.</li>
<li><b>Selected: n entries (size)</b> - number and total size of the
    ticked entries, i.e. the storage space that moves to the
    trash when deleting.</li>
<li><b>Detail field</b> - shows name, <b>location</b> (folder) and full path,
    <b>size</b> including item count, level, score, category, last
    modification and the <b>reasons</b> for the rating, for example
    “Name is 88 % similar to an installed package” or “Uninstalled
    according to the package log”. If it only says “No similarly named
    installed program found”, nothing speaks for use.</li>
</ul>

<a name="pruefen"></a>
<h2>Verifying entries (Verify...)</h2>
<p>
The score is a quick pre-sorting across all entries. For entries you are
not sure about, there is a thorough <b>individual check</b>. It
replaces the manual check in the terminal (<code>pacman -Qs</code>,
<code>grep</code> in the package log, <code>which</code>, <code>ls -la</code>).
</p>
<p>
<b>How to start it:</b> select an entry and click <b>Verify entry...</b>, or
right-click → <b>Verify...</b>. The check runs in the background; for very
large folders it can take a few seconds.
</p>
<p>
<b>Look up online:</b> not sure what a folder is at all? Select an entry and click
<b>Look up online...</b> (or right-click → <b>Look up online...</b>). The program then queries the
official Arch repos and the AUR for the folder name and shows the name, description and links of the
hits. A web search can also be opened in the browser. <b>Only the folder name</b> is sent - no paths,
no file names, no contents - and only when you call the function yourself. A package of the same name
is a hint, not proof.
</p>
<p>What is checked:</p>
<ul>
<li><b>Installed packages</b> (pacman/dpkg/rpm): Is there a package with exactly this name
    or similarly named packages?</li>
<li><b>Flatpak and Snap</b>: Is an app with this name installed?</li>
<li><b>Program in PATH</b>: Is there an executable program of this name?</li>
<li><b>Start menu entry</b> (<code>.desktop</code> file) with this name?</li>
<li><b>Package log</b>: first installation, last event and - if the
    package was last removed - the date of the uninstallation.</li>
<li><b>Folder contents</b>: number of files, total size, the largest entries,
    the newest file and its date.</li>
<li><b>References in configuration files</b>: Config files often name
    system paths of the program, such as <code>/usr/bin/foo</code> or
    <code>/opt/foo</code>. If these paths no longer exist, that is a
    strong sign of a leftover. Existing paths, on the other hand, say nothing
    (<code>/usr/bin/env</code> always exists) and are only mentioned
    neutrally. Up to 150 small text files are read.</li>
<li><b>Running processes</b>: Is a process with this name currently running, or does
    one of them have files or its working folder in this folder? Then the
    entry is currently in use. (Only your own processes can be checked.)</li>
</ul>
<p>
Each finding is marked in color as <b>Speaks in favor</b> (leftover), <b>Rather in favor</b>,
<b>Rather against</b>, <b>Speaks against</b> or <b>Info</b>. At the top
there is an <b>overall assessment</b>:
</p>
<ul>
<li><b>Rather keep</b> - at least one strong piece of evidence of current use
    (installed package, Flatpak, program in PATH, start menu entry, running
    process).</li>
<li><b>Strongly suggests a leftover</b> - evidence of an uninstallation or
    missing system paths, and nothing points to use.</li>
<li><b>Rather suggests a leftover</b> - only weak signs (no matching
    package, unchanged for a long time).</li>
<li><b>Mixed / Unclear</b> - conflicting or too few signs.</li>
</ul>
<p>
The assessment is a <b>decision aid, not a guarantee</b>. With the
<b>Open folder</b> button you can see the contents in the file manager.
</p>
<p>
There is also the <b>practical test</b>: Delete (to the trash) and run
a new scan after a few days. If a folder reappears by itself,
a program has created it anew - it was not orphaned, and you can
bring it back from the trash.
</p>

<a name="schutz"></a>
<h2>Protection, whitelist and blacklist</h2>
<p>
With a <b>right-click → “Protect (add to whitelist)”</b> you put the
folder name on the <b>whitelist</b>. Protected entries
</p>
<ul>
<li>are shown in gray,</li>
<li>cannot be ticked and are skipped by “Select all visible”,</li>
<li>are <b>always</b> rejected when deleting - no matter how high the score is.</li>
</ul>
<p>
The whitelist is stored in the <a href="#config">configuration file</a>
and also applies to all future scans. The folder name is compared in
lowercase; a protection for <code>Steam</code> therefore applies regardless of
which scan folder the entry is in.
</p>
<p>
The <b>blacklist</b> is the counterpart: Names on it may be processed when deleting even
if their level is hidden in the current view. It can
only be maintained by hand in the configuration file. The whitelist always
takes precedence over the blacklist.
</p>

<a name="loeschen"></a>
<h2>Deleting and restoring</h2>
<p>
<b>Deleting here means: moving to the trash.</b> The program does not delete
anything permanently. The procedure:
</p>
<ol>
<li>Every selected entry is checked against the protection rules (whitelist,
    blacklist, chosen display level). Rejected entries are listed and
    skipped.</li>
<li>For the rest, a <b>confirmation dialog</b> appears with the count,
    total size and the paths including level (the first 15). Only after “Yes” does
    anything happen; “No” is preselected. If the selection contains entries from <i>data</i>,
    a clear <b>warning</b> with the size is shown, likewise for
    “Unclear” entries.</li>
<li>The entries are moved to the <b>trash according to the Freedesktop standard</b>
    (<code>~/.local/share/Trash</code>). For each entry the
    original path is stored. If the trash already contains an entry
    with the same name, a counter is appended automatically.</li>
<li>Afterwards the status bar shows a summary, including any
    errors.</li>
</ol>
<p>
Via <b>Trash / Restore</b> you see the deleted entries with their
deletion date. Select one or more (Ctrl / Shift) and click
<b>Restore</b>: They return to their <b>original location</b>.
If something with the same name already exists there, <b>nothing is
overwritten</b> - the entry stays in the trash, and you get an
error message. When you are sure that you no longer need something, you empty
the trash as usual with your file manager - only then is the
storage space really freed.
</p>

<a name="config"></a>
<h2>Configuration file</h2>
<p>
The settings are in <code>~/.config/orphan-detector/config.toml</code>.
If the file is missing or not readable, the default values are used.
Earlier versions were called <i>orphan-cleaner</i> and stored the file under
<code>~/.config/orphan-cleaner/</code>. On first start it is, if nothing exists
at the new location yet, automatically <b>copied</b> - whitelist and
settings are kept, the old folder remains unchanged and is
not scanned.
Example:
</p>
<pre>
dry_run = true
confirm_delete = true
default_view = "likely"
language = "en"
appimage_dirs = ["~/Programs"]
whitelist = ["steam", "wine"]
blacklist = []
</pre>
<ul>
<li><code>default_view</code> - display level at program start:
    <code>"confirmed"</code> (confirmed only), <code>"likely"</code> (confirmed +
    likely, default) or <code>"all"</code>. The selection in the program
    applies for the current session.</li>
<li><code>language</code> - language of the user interface:
    <code>"de"</code>, <code>"en"</code>, <code>"fr"</code>, <code>"it"</code>,
    <code>"es"</code> or <code>"pt_BR"</code>. It is set in the menu
    <i>Language</i> and saved automatically.</li>
<li><code>appimage_dirs</code> - additional folders in which your AppImage
    files are located, for example <code>["~/Programs"]</code>. The default
    folders (see <a href="#erkennung">Recognition</a>) are always searched.</li>
<li><code>min_delete_score</code> / <code>max_delete_score</code> - come from the
    former score slider and are no longer used; old files with these
    lines continue to work.</li>
<li><code>whitelist</code> - names that are never deleted. Also filled by
    “Protect” in the right-click menu.</li>
<li><code>blacklist</code> - names that may be deleted regardless of the
    display level.</li>
<li><code>dry_run</code> and <code>confirm_delete</code> are safety options
    of the configuration.</li>
</ul>
<p>
Values outside 0-100 (for example from an old version) are automatically reset to the
default values on loading.
</p>

<a name="konsole"></a>
<h2>Console modes</h2>
<p>Without arguments, <code>python orphan_detector.py</code> starts the graphical
interface. For scripts and tests there are also pure console modes that
delete nothing:</p>
<ul>
<li><code>python orphan_detector.py --report</code> - text report with summary
    (count per level) and the top 20 entries with level, score and reasons.</li>
<li><code>python orphan_detector.py --json</code> - all results as JSON.</li>
<li><code>--limit N</code> - limits the output to the first N results.</li>
<li><code>python orphan_detector.py --verify ~/.config/foo</code> - checks a
    single folder thoroughly (like <b>Verify...</b> in the GUI) and outputs the
    result as text.</li>
<li><code>python orphan_detector.py --version</code> - shows the version number.</li>
</ul>

<a name="grenzen"></a>
<h2>Limits and cautions</h2>
<ul>
<li><b>It is a heuristic.</b> The score is based on names, the package log and
    the modification date, not on the contents. A high score means “nothing
    installed matches the name” - not “unimportant”. Programs
    that store their data under an unusual name may be wrongly rated
    high.</li>
<li><b>Not installed does not mean useless.</b> Manually installed or
    self-built programs that are in no package manager and not in the
    <code>PATH</code> are not recognized as installed. AppImages are only found if
    the file is in one of the searched folders (see <code>appimage_dirs</code>).
    The data of other programs otherwise appears as “orphaned”.</li>
<li><b>Recognized sources:</b> the distribution's package manager (pacman, dpkg or rpm), Flatpak, Snap, AppImage files,
    desktop entries and <code>PATH</code>. Other package systems (for example AUR helper
    caches, Nix, Homebrew) are not specially taken into account, as long as their
    programs are not visible via desktop entries or <code>PATH</code>.</li>
<li><b>Supported distributions:</b> Arch (also Manjaro, EndeavourOS, CachyOS ...), Debian (also Ubuntu, Linux Mint, Pop!_OS ...), Fedora (also RHEL, Rocky, AlmaLinux ...) and openSUSE/SLES. The family is detected from <code>/etc/os-release</code> and determines the package query (<code>pacman</code>, <code>dpkg</code>, <code>rpm</code>), the package log and the sources of the online lookup (Arch/AUR or Repology). On other distributions (for example NixOS or Void) there is no package list: only Flatpak, Snap, desktop entries and <code>PATH</code> count, and the score is less meaningful. The log formats of Fedora (dnf) and openSUSE (zypp) have only been tested to a limited extent; if a log cannot be read, the program carries on without that evidence.</li>
<li><b>Only the top level</b> of the scan folders is rated. For
    <code>~/.var/app</code> and <code>~/snap</code> that is one folder per app;
    their subfolders are not looked at individually.</li>
<li><b>Data and save games:</b> Check entries of the category <i>data</i> especially
    carefully before deleting - they often contain things that cannot be
    recreated.</li>
<li><b>Package log:</b> It only knows packages that were installed via the package manager,
    and only as far back as the log goes (if it was deleted or
    rotated, older uninstallations are missing). A package that was merely <i>renamed</i>
    appears there as “removed” - that is why the program does not raise the score for
    very similar names.</li>
<li><b>Verify...</b> is a decision aid: Even with the assessment “Strongly
    suggests a leftover”, when in doubt, look at the contents.</li>
<li><b>Before deleting</b>, always check the list in the confirmation dialog. When
    in doubt: protect first, decide later - or delete and undo with
    the restore function.</li>
</ul>

<a name="pakete"></a>
<h2>Orphaned packages</h2>
<p>In addition to searching the home directory, the program can find and remove
<b>orphaned packages</b>: packages that were installed as a dependency and that nothing
needs any more. Open it via <i>Orphaned packages...</i> or the button of the same
name. It is only available on distributions that use pacman.</p>
<p>Because removing packages needs administrator rights and cannot be undone through a
trash folder, stricter rules apply:</p>
<ol>
<li><b>Two levels.</b> <i>Safely orphaned</i> means nothing needs the package, not even
    optionally. <i>Only optionally needed</i> means an installed program uses it for an
    extra feature (e.g. GPU support). These packages are hidden, never preselected and must
    be shown deliberately. Foreign packages (AUR) are marked and not preselected either.</li>
<li><b>Detailed check.</b> When you select a package, the program shows its description,
    size, install reason and who requires it or uses it optionally.</li>
<li><b>Cascade (option).</b> By default exactly what is ticked is removed. With "Also remove dependencies that are no longer needed", dependencies that nothing <i>strictly</i> needs afterwards go too - optional use does not count, so a whole stack (e.g. ROCm) can disappear. The simulation shows this beforehand.</li>
<li><b>Simulation.</b> Before removal it calculates what would <i>really</i> disappear,
    including dependencies that become unneeded. If an explicitly installed or system-core
    package were affected, the removal is refused.</li>
<li><b>Confirmation.</b> You see the list, warnings and the exact command and must confirm
    explicitly.</li>
<li><b>Backup and restore.</b> The list is saved beforehand
    (<code>~/.local/state/orphan-detector/removed-packages/</code>). <i>Restore...</i>
    installs the packages again, marked as dependencies; foreign packages only if their
    file is still in the package cache.</li>
<li><b>Verification.</b> Afterwards the program checks that the packages are really gone
    and offers a new scan to find leftovers in the home directory.</li>
</ol>
<p>To only look without changing anything: <code>orphan_detector.py --packages</code>.</p>

<a name="faq"></a>
<h2>Frequently asked questions</h2>
<p><b>Why does the table show only a few entries after the scan?</b><br>
By default “Confirmed + likely” is visible. Choose “All candidates” at the top under
<b>Show</b> to also see unclear entries. The
status bar gives the number of entries per level. Note: The selection also applies
to deleting - with “All candidates” you should check every entry especially
carefully.</p>

<p><b>Can I delete “Confirmed orphan” without worry?</b><br>
It is the safest level, but not a guarantee. “Orphaned” only means: no longer belongs to
any installed program. The folder can still contain data that
you want to keep - especially in <i>data</i>. The trash makes mistakes
correctable.</p>

<p><b>Why is an entry “Unclear”?</b><br>
The detail field names the reasons: for example modified in the last 30 days,
currently running, an autostart entry points to an existing
program, or the name is very similar to an installed package. With
<b>Verify...</b> you can examine this more closely.</p>

<p><b>A program that I use shows up as “orphaned”. What should I do?</b><br>
Right-click → “Protect”. The name goes on the whitelist and is never again
suggested for deletion.</p>

<p><b>A folder of an uninstalled program is missing from the list.</b><br>
Then the program found a certain match, for example because a similarly
named package, a desktop entry or a file in the <code>PATH</code>
exists, or the name occurs as part of an installed name. Such
entries are deliberately hidden so as not to suggest anything important.</p>

<p><b>Is deleting permanent?</b><br>
No. Everything first goes to the trash and can be brought back via
“Trash / Restore” until you empty the trash.</p>

<p><b>The scan takes a long time.</b><br>
For each entry the size is calculated recursively. For very large folders
(for example caches with many files) this can take a while. The scan runs in the
background, the interface stays usable.</p>

<p><b>Where do I see why an entry was rated this way?</b><br>
In the detail field on the right (section “Reasons”), after you have clicked the entry in the
table.</p>

<p><b>How can I verify a result?</b><br>
Select the entry and click <b>Verify entry...</b> (or right-click →
Verify...). The program then queries packages, package log, running processes,
folder contents and references in configuration files and gives an
assessment. Details in the section <a href="#pruefen">Verifying entries</a>.</p>

<p><b>Why does an entry say “recently modified” and the score is
lower than expected?</b><br>
A file was written in that folder only a short time ago. That speaks for
current use and lowers the score. If the package was uninstalled according to the package log
beforehand and the folder was not modified afterwards, the
deduction does not apply.</p>

<p><b>How do I change the language?</b><br>
Menu <i>Language</i>. The change applies immediately and is
remembered.</p>

<p><b>My AppImage program shows up as “orphaned”.</b><br>
The program finds AppImage files only in the usual folders. If your file is
elsewhere, add the folder under <code>appimage_dirs</code> in the
<a href="#config">configuration file</a> - or protect the entry with
right-click → “Protect”.</p>

<p><b>Why does the program show folders from <code>~/.var/app</code> or <code>~/snap</code>?</b><br>
That is where the data of Flatpak apps and Snap packages lives. If the app is
uninstalled, the folder often stays behind. The category is called <i>flatpak</i>
or <i>snap</i>; they can contain user data, so the program warns when
deleting.</p>
"""
