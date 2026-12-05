"""
ui/help_fr.py

Texte d'aide français pour le menu d'aide de l'interface (traduction de ui/help_text.py).
Les ancres (première colonne de SECTIONS) sont identiques dans toutes les langues.
"""

from __future__ import annotations

SECTIONS = [
    ("was", "Que fait le programme ?"),
    ("schnellstart", "Démarrage rapide"),
    ("scan", "Qu'est-ce qui est analysé ?"),
    ("erkennung", "Comment une entrée est-elle reconnue comme « orpheline » ?"),
    ("score", "Le score"),
    ("zusatz", "Journal des paquets et date de modification"),
    ("stufen", "Niveaux : Avéré, Probable, Incertain"),
    ("kategorien", "Catégories"),
    ("oberflaeche", "L'interface"),
    ("pruefen", "Vérifier des entrées (Vérifier...)"),
    ("schutz", "Protection, liste blanche et liste noire"),
    ("loeschen", "Supprimer et restaurer"),
    ("config", "Fichier de configuration"),
    ("konsole", "Modes console"),
    ("grenzen", "Limites et précautions"),
    ("pakete", "Paquets orphelins"),
    ("faq", "Questions fréquentes"),
]


HELP_HTML = """
<h1>orphan-detector - Aide</h1>

<p>
<a href="#was">Que fait le programme ?</a> &middot;
<a href="#schnellstart">Démarrage rapide</a> &middot;
<a href="#scan">Qu'est-ce qui est analysé ?</a> &middot;
<a href="#erkennung">Reconnaissance</a> &middot;
<a href="#score">Score</a> &middot;
<a href="#zusatz">Journal des paquets</a> &middot;
<a href="#stufen">Niveaux</a> &middot;
<a href="#kategorien">Catégories</a> &middot;
<a href="#oberflaeche">Interface</a> &middot;
<a href="#pruefen">Vérifier</a> &middot;
<a href="#schutz">Protection</a> &middot;
<a href="#loeschen">Supprimer / Restaurer</a> &middot;
<a href="#config">Configuration</a> &middot;
<a href="#konsole">Console</a> &middot;
<a href="#grenzen">Limites</a> &middot;
<a href="#pakete">Paquets</a> &middot;
<a href="#faq">FAQ</a>
</p>

<hr>

<a name="was"></a>
<h2>Que fait le programme ?</h2>
<p>
Quand vous désinstallez un programme, ses réglages, ses caches et ses données
restent souvent dans votre répertoire personnel - par exemple dans
<code>~/.config</code>, <code>~/.cache</code> ou <code>~/.local/share</code>.
On appelle ces restes des <b>entrées orphelines</b> (<i>orphans</i>).
Elles occupent de l'espace et rendent les dossiers moins lisibles. Il ne s'agit
<b>pas</b> de <i>paquets</i> orphelins (comme avec <code>pacman -Qdt</code>), mais de
fichiers et de dossiers de votre répertoire personnel.
</p>
<p>
<b>orphan-detector</b> recherche précisément ces restes. Le programme compare les
noms des dossiers et fichiers de vos répertoires utilisateur avec tout ce qui est
installé sur votre système et attribue à chaque entrée un <b>score</b> qui indique
la probabilité qu'elle soit orpheline. Vous pouvez ensuite parcourir les
résultats, les filtrer, les sélectionner et les <b>déplacer vers la corbeille</b>
- rien n'est supprimé définitivement, et tout peut être restauré.
</p>
<p>
Important : le programme <b>devine</b> à partir des noms. Il ne connaît pas le contenu
des dossiers et ne sait pas si vous en avez encore besoin. C'est vous qui décidez
de ce qui est supprimé. Lisez aussi la section
<a href="#grenzen">Limites et précautions</a>.
</p>

<a name="schnellstart"></a>
<h2>Démarrage rapide</h2>
<ol>
<li>Cliquez sur <b>Analyser</b> à droite. L'analyse ne démarre pas automatiquement. Elle se déroule
    en arrière-plan, l'interface reste utilisable, et la barre de progression
    indique l'avancement.</li>
<li>Après l'analyse, les résultats apparaissent dans le tableau, triés par
    niveau (<b>Orphelin avéré</b>, <b>Probable</b>, <b>Incertain</b>) et par score.
    Avec la liste <b>Afficher</b>, vous choisissez les niveaux visibles ;
    avec le champ de recherche, vous filtrez par nom.</li>
<li>Cliquez sur une entrée. Dans le champ de détails à droite, vous voyez la taille, le nombre de
    fichiers, la dernière modification et la raison de l'évaluation. En cas de
    doute, <b>Vérifier l'entrée...</b> examine l'entrée en profondeur.</li>
<li>Cochez dans la première colonne les entrées à supprimer - ou utilisez
    <b>Sélectionner tout ce qui est visible</b>.</li>
<li>Cliquez sur <b>Supprimer (vers la corbeille)</b>, vérifiez la liste dans la
    boîte de confirmation et confirmez.</li>
<li>Si vous vous êtes trompé : <b>Corbeille / Restaurer</b> remet les
    entrées à leur emplacement d'origine.</li>
</ol>

<a name="scan"></a>
<h2>Qu'est-ce qui est analysé ?</h2>
<p>Seuls les dossiers dans lesquels les programmes stockent leurs réglages, caches
et données sont analysés (les emplacements standard XDG ; ils suivent les variables d'environnement
<code>XDG_CONFIG_HOME</code>, <code>XDG_CACHE_HOME</code>,
<code>XDG_DATA_HOME</code> et <code>XDG_STATE_HOME</code>, si elles sont définies).
Vos propres fichiers - par exemple <code>~/Downloads</code>,
<code>~/Documents</code> ou <code>~/Pictures</code> - ne sont <b>pas</b>
analysés et ne sont jamais proposés :</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Dossier (par défaut)</th><th>Catégorie</th></tr>
<tr><td><code>~/.config</code></td><td>config</td></tr>
<tr><td><code>~/.cache</code></td><td>cache</td></tr>
<tr><td><code>~/.local/share</code></td><td>data</td></tr>
<tr><td><code>~/.local/state</code></td><td>state</td></tr>
<tr><td><code>~/.var/app</code></td><td>flatpak</td></tr>
<tr><td><code>~/snap</code></td><td>snap</td></tr>
</table>
<p>En outre, les dossiers de données des <b>applications Flatpak</b>
(<code>~/.var/app</code>, un dossier par ID d'application) et des <b>paquets Snap</b>
(<code>~/snap</code>, un dossier par nom de paquet) sont analysés. Seule la
<b>comparaison exacte</b> compte ici : si l'application ou le paquet n'est plus installé,
le dossier est un reste (niveau « Orphelin avéré ») ; s'il est installé, le
dossier n'est pas affiché du tout. Si l'interrogation de <code>flatpak</code> ou de
<code>snap</code> échoue, le programme ne propose rien pour ces dossiers.</p>
<p>Les règles suivantes s'appliquent :</p>
<ul>
<li><b>Uniquement le premier niveau.</b> Chaque entrée directe d'un dossier analysé
    (par exemple <code>~/.config/vlc</code>) est considérée comme <i>une</i> unité
    et évaluée d'après son propre nom. Le contenu n'est pas décomposé en
    fichiers individuels - seuls la taille et le nombre de fichiers sont calculés.</li>
<li><b>Les liens symboliques sont ignorés.</b></li>
<li>Les entrées nommées <code>.git</code>, <code>__pycache__</code>,
    <code>.cache</code> et <code>.tmp</code> sont ignorées.</li>
<li>Les données propres au programme (<code>orphan-detector</code>, ainsi que l'ancien
    dossier <code>orphan-cleaner</code>) et la
    corbeille du système (<code>Trash</code>) ne sont jamais proposées.</li>
<li>Chaque analyse réévalue toutes les entrées. Un dossier orphelin
    ne disparaît donc pas simplement parce qu'il n'a pas changé depuis la dernière analyse.</li>
</ul>

<a name="erkennung"></a>
<h2>Comment une entrée est-elle reconnue comme « orpheline » ?</h2>
<p>
Le programme commence par recenser ce qui est installé sur votre système :
</p>
<ul>
<li>Les <b>paquets</b> du gestionnaire de paquets de la distribution (<code>pacman</code> sur Arch, <code>dpkg</code> sur Debian/Ubuntu, <code>rpm</code> sur Fedora/openSUSE), ainsi que les
    <b>applications Flatpak</b> et les <b>paquets Snap</b>, si ces outils
    sont présents.</li>
<li>Les <b>entrées de bureau</b> (fichiers <code>.desktop</code> dont le programme existe
    encore) provenant de
    <code>/usr/share/applications</code>, <code>/usr/local/share/applications</code>,
    des dossiers d'export Flatpak et de <code>~/.local/share/applications</code>. On y
    lit le nom affiché, le nom du fichier et le programme réellement lancé
    (ligne <code>Exec=</code>). Cela permet par exemple de reconnaître que le
    paquet <code>code</code> correspond au dossier <code>~/.config/Code</code>.</li>
<li>Les <b>fichiers exécutables</b> de tous les dossiers de la variable <code>PATH</code>.</li>
<li><b>Fichiers AppImage</b> (<code>*.AppImage</code>) dans les dossiers usuels :
    <code>~/Applications</code>, <code>~/AppImages</code>, <code>~/Apps</code>,
    <code>~/Downloads</code>, <code>~/Desktop</code>, <code>~/bin</code>,
    <code>~/.local/bin</code>, <code>/opt</code> et le dossier cible
    d'AppImageLauncher (un niveau de sous-dossier de profondeur ; d'autres dossiers via
    <code>appimage_dirs</code> dans le <a href="#config">fichier de configuration</a>).
    Le nom du programme sans version ni architecture est lu dans le nom du fichier :
    <code>Obsidian-1.5.3-x86_64.AppImage</code> correspond au dossier
    <code>~/.config/obsidian</code>. Un AppImage présent compte comme un
    programme installé.</li>
</ul>
<p>
Ensuite, le nom de chaque entrée trouvée est <b>normalisé</b>
(minuscules, sans tirets, tirets bas, points ni espaces) et
vérifié dans cet ordre :
</p>
<ol>
<li><b>Correspondance exacte</b> avec un paquet, une application Flatpak, une
    entrée de bureau, un fichier exécutable ou un alias → l'entrée est
    <b>certainement encore utilisée</b>.</li>
<li><b>Dossier d'éditeur</b> : certains programmes stockent leurs données sous le nom de
    l'éditeur (par exemple <code>mozilla</code> pour Firefox ou
    Thunderbird, <code>google</code> pour Chrome, <code>jetbrains</code> pour les
    IDE JetBrains). Une petite liste intégrée associe ces noms aux
    programmes ; si l'un d'eux est installé, le dossier est considéré comme
    utilisé.</li>
<li><b>Fichiers système KDE/Plasma</b> : les fichiers de configuration connus de
    l'interface Plasma (par exemple <code>kdeglobals</code> ou
    <code>kwinrc</code>) sont considérés comme utilisés - mais seulement si Plasma
    est réellement installé.</li>
<li><b>Dossier système/bureau connu</b> : des dossiers comme <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code> ou <code>pulse</code> font partie de
    l'infrastructure et ne sont jamais proposés.</li>
<li><b>Fichiers KDE <code>&lt;programme&gt;rc</code> et
    <code>&lt;programme&gt;staterc</code></b> : des programmes comme la calculatrice ou
    l'éditeur de texte enregistrent réglages et état de la fenêtre dans des fichiers comme
    <code>kcalcrc</code> ou <code>kcalcstaterc</code>. Si le programme correspondant
    (ici <code>kcalc</code>) est installé, le fichier est considéré comme utilisé.</li>
<li><b>Correspondance partielle de nom</b> : si le nom d'un paquet installé est contenu dans le
    nom du dossier (ou inversement), cela compte aussi comme une correspondance certaine. Pour cela,
    les noms doivent comporter au moins 6 caractères, afin que des noms courts comme
    <code>at</code> ne soient pas « trouvés » par erreur dans des noms sans rapport.</li>
<li><b>Similarité (fuzzy)</b> : si rien de tout cela ne s'applique, la similarité
    du nom avec tous les paquets installés est calculée. Un nom similaire est
    un indice, mais pas une preuve - il ne fait donc que baisser le score.</li>
</ol>
<p>
Les entrées avec une correspondance certaine (1 à 6) ne sont <b>pas affichées du tout</b>,
car elles sont manifestement encore utilisées. Le tableau ne contient que
les candidats pour lesquels aucune association de ce genre n'a été trouvée.
</p>

<a name="score"></a>
<h2>Le score</h2>
<p>
Le score va de <b>0 à 100</b> et signifie : <i>dans quelle mesure le
programme est-il sûr que l'entrée est orpheline ?</i>
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Score</th><th>Signification</th></tr>
<tr><td><b>100</b></td><td>Rien sur le système ne renvoie à ce nom et
    il n'est similaire à aucun paquet installé. Très probablement un
    véritable reste.</td></tr>
<tr><td><b>75</b></td><td>Faible similarité avec un paquet installé
    (similarité de nom à partir de 75 %).</td></tr>
<tr><td><b>50</b></td><td>Similarité moyenne (à partir de 85 %) - pourrait appartenir à un
    programme installé.</td></tr>
<tr><td><b>20</b></td><td>Forte similarité (à partir de 92 %) - probablement une
    autre graphie d'un programme installé.</td></tr>
<tr><td><b>0</b></td><td>Correspondance certaine - non affichée.</td></tr>
</table>
<p>
Plus le score est élevé, plus vous pouvez retirer l'entrée sans crainte. Pour les valeurs
moyennes, il vaut la peine de regarder de près le champ de détails avant de supprimer quoi que ce soit.
Le <b>journal des paquets</b> et la <b>date de modification</b> interviennent en plus :
un paquet prouvé comme désinstallé relève le score, un dossier modifié récemment
l'abaisse - détails dans la section
<a href="#zusatz">Journal des paquets et date de modification</a>. Les valeurs données ci-dessus
valent pour la seule comparaison de noms.
</p>
<p>
<b>Le score classe, le niveau décide :</b> vous n'avez aucun seuil à régler.
À partir du score et d'autres vérifications, le programme déduit automatiquement
un <a href="#stufen">niveau</a> (Orphelin avéré / Probable / Incertain).
Le score reste visible dans une colonne et trie à l'intérieur du niveau.
</p>

<a name="zusatz"></a>
<h2>Journal des paquets et date de modification</h2>
<p>
La comparaison de noms seule n'est qu'une supposition. C'est pourquoi le programme
fait appel, après la comparaison, à deux autres indices qui modifient le score. Les deux
n'agissent que sur les entrées qui n'ont pas déjà été associées avec certitude à un programme
installé.
</p>
<h3>1. Le journal des paquets (preuve d'une désinstallation)</h3>
<p>
Le journal des paquets de la distribution (Arch : <code>/var/log/pacman.log</code>, Debian/Ubuntu : <code>/var/log/dpkg.log</code> avec les fichiers archivés, openSUSE : <code>/var/log/zypp/history</code>, Fedora : <code>/var/log/dnf.rpm.log</code>) enregistre chaque installation et suppression
de paquets. Si un dossier porte le nom d'un paquet qui, d'après le journal, a été <b>supprimé
en dernier</b> et n'est plus installé aujourd'hui (y compris des variantes comme
<code>foo-bin</code> ou <code>foo-git</code> pour un dossier <code>foo</code>, et pour
les fichiers KDE le nom sans <code>rc</code>/<code>staterc</code> : <code>kjotsstaterc</code>
appartient au paquet <code>kjots</code>), c'est
une preuve directe d'un reste :
</p>
<ul>
<li>Le score est relevé à <b>90 au minimum</b> - mais seulement s'il n'est
    pas déjà très bas (inférieur à 51). Un nom très similaire à un paquet
    <i>installé</i> peut indiquer un paquet renommé ; dans ce cas, le
    programme reste prudent.</li>
<li>Le champ de détails indique la justification, par exemple
    « Désinstallé d'après le journal des paquets : foo-bin (2026-03-05) ».</li>
<li>À score égal, les restes avérés apparaissent plus haut dans le tableau.</li>
</ul>
<p>
Si le journal est absent ou illisible, le programme travaille comme avant avec la seule
comparaison de noms.
</p>
<h3>2. La date de modification (dévalorisation des dossiers modifiés récemment)</h3>
<p>
Un dossier dans lequel on a écrit récemment est vraisemblablement encore utilisé par
quelque chose - par exemple par un programme que vous avez installé à la main et qui est inconnu
du programme. Ce qui compte, c'est le <b>fichier le plus récent du dossier</b>, et pas seulement la date du
dossier lui-même :
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Dernière modification</th><th>Retrait sur le score</th></tr>
<tr><td>au cours des 7 derniers jours</td><td>-40</td></tr>
<tr><td>au cours des 30 derniers jours</td><td>-25</td></tr>
<tr><td>au cours des 90 derniers jours</td><td>-10</td></tr>
<tr><td>plus ancien</td><td>aucun retrait</td></tr>
</table>
<p>
Le score ne descend jamais sous 1, l'entrée reste donc visible avec un réglage
d'affichage bas. <b>Exception :</b> si le journal des paquets prouve la
désinstallation et que le dossier n'a pas été modifié ensuite, le retrait
ne s'applique pas - la dernière modification n'est alors que le dernier signe de vie du programme avant la
désinstallation (balise « Inchangé depuis la désinstallation »). Si le
dossier a été modifié <i>après</i> la désinstallation, le retrait s'applique et le
champ de détails le signale.
</p>
<p>
La colonne <b>Dernière modification</b> utilise la même date. La date d'accès
(atime) n'est volontairement pas utilisée : le simple fait de lister un dossier
- ce que ce programme fait pendant l'analyse - peut la mettre à jour ; tout
paraîtrait « tout juste utilisé » après la première analyse.
</p>

<a name="stufen"></a>
<h2>Niveaux : Avéré, Probable, Incertain</h2>
<p>
Au lieu d'un curseur numérique, le programme <b>attribue automatiquement à chaque candidat
un niveau pendant l'analyse</b>. Le classement utilise le score et vérifie en plus, pour les
candidats restants, les processus en cours, les fichiers lanceurs et les fichiers de
configuration. Le niveau apparaît en couleur dans la colonne <b>Niveau</b> ; le
<b>score</b> reste présent en colonne et trie les entrées à l'intérieur d'un
niveau.
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Niveau</th><th>Signification</th></tr>
<tr><td><b>Orphelin avéré</b></td><td>Il existe une <b>preuve concrète</b> d'un
    reste <i>et</i> rien n'indique une utilisation. Les preuves sont : le journal des paquets montre la désinstallation ; l'application Flatpak/Snap d'un dossier de données n'est plus installée ; une entrée de lanceur pointe vers un programme qui n'existe
    plus ; ou des fichiers de configuration citent des chemins système qui n'existent
    plus.</td></tr>
<tr><td><b>Probable</b></td><td>Pas de preuve formelle, mais aussi aucun programme installé
    de nom similaire (score d'au moins 80), pas modifié
    récemment, pas utilisé.</td></tr>
<tr><td><b>Incertain</b></td><td>Indices contradictoires : modifié au cours des 30 derniers jours
    ou après la désinstallation, nom similaire à un
    programme installé, en cours d'exécution, ou une entrée active de démarrage automatique/service
    pointe vers un programme existant.</td></tr>
</table>
<h3>Affichage et suppression : la liste « Afficher »</h3>
<p>En haut de la barre, vous choisissez les niveaux que vous voyez :</p>
<ul>
<li><b>Uniquement les restes avérés</b> - le plus sûr.</li>
<li><b>Avérés + probables</b> - par défaut.</li>
<li><b>Tous les candidats</b> - affiche aussi les entrées incertaines, pour que vous puissiez les vérifier
    vous-même.</li>
</ul>
<p>
Le choix vaut <b>aussi pour la suppression</b> : ce que vous voyez peut être supprimé ;
les entrées d'un niveau masqué sont ignorées, et le programme
vous le signale dans un message. La valeur initiale provient du
<a href="#config">fichier de configuration</a> (<code>default_view</code>).
</p>
<h3>Ce qui est vérifié en plus</h3>
<ul>
<li><b>Fichiers lanceurs</b> dans <code>~/.config/autostart</code>,
    <code>~/.local/share/applications</code> et
    <code>~/.config/systemd/user</code> : chaque lanceur désigne le programme qu'il
    démarre. S'il n'existe plus, le lanceur est lui-même un reste et
    prouve la désinstallation ; de tels lanceurs ne comptent <b>plus</b> comme « programme
    installé ». Si le programme existe encore, cela plaide pour une utilisation
    (niveau Incertain). Si la cible ne peut pas être évaluée avec certitude (enveloppes comme
    <code>env</code> ou <code>flatpak</code>, variables dans le chemin), le lanceur n'est compté
    ni pour ni contre l'entrée.</li>
<li><b>Processus en cours</b> (uniquement les vôtres) : si un processus a son
    dossier de travail ou des fichiers ouverts dans le dossier, ou s'il s'exécute avec le
    même nom, l'entrée est utilisée (niveau Incertain).</li>
<li><b>Références dans les fichiers de configuration</b> : jusqu'à 150 petits fichiers texte par
    candidat sont examinés à la recherche de chemins système comme <code>/usr/bin/foo</code> ou
    <code>/opt/foo</code>. Si au moins la moitié des chemins cités n'existent pas,
    cela compte comme preuve d'un reste.</li>
<li><b>Dossiers système et de bureau connus</b> comme <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code>, <code>pulse</code>,
    <code>systemd</code> ou <code>autostart</code> n'appartiennent pas à un seul
    programme. Ils ne sont jamais proposés.</li>
</ul>
<p>
Avec le <a href="#zusatz">journal des paquets et la date de modification</a>, on obtient ainsi
un classement qui se passe de seuil. Il reste une
<b>aide à la décision</b> : même « Orphelin avéré » signifie seulement « n'appartient plus à aucun
programme installé », pas « supprimable sans réfléchir ». Les dossiers de la
catégorie <i>data</i> surtout peuvent contenir des données personnelles - le programme avertit à ce sujet
dans la boîte de confirmation.
</p>

<a name="kategorien"></a>
<h2>Catégories</h2>
<ul>
<li><b>config</b> - réglages des programmes (<code>~/.config</code>) ;
    <b>risque moyen</b> : les réglages sont perdus en cas de réinstallation.</li>
<li><b>cache</b> - mémoire temporaire ; <b>risque faible</b>, car elle peut être reconstruite
    (<code>~/.cache</code>).</li>
<li><b>data</b> - données des programmes, par exemple bases de données, historiques,
    sauvegardes de jeu (<code>~/.local/share</code>). <b>Risque le plus élevé</b> : c'est ici que
    se trouve le plus probablement quelque chose de précieux. Lors de la suppression, le programme avertit explicitement
    pour les entrées de <i>data</i>.</li>
<li><b>state</b> - état d'exécution comme journaux et historiques
    (<code>~/.local/state</code>).</li>
<li><b>flatpak</b> - données des applications Flatpak (<code>~/.var/app</code>, un dossier par
    ID d'application). Contient les réglages <i>et</i> les données utilisateur de l'application ; un reste seulement
    si l'application n'est plus installée. Lors de la suppression, le programme avertit comme pour
    <i>data</i>.</li>
<li><b>snap</b> - données des paquets Snap (<code>~/snap</code>, un dossier par
    nom de paquet) ; mêmes règles que pour <i>flatpak</i>.</li>
</ul>

<a name="oberflaeche"></a>
<h2>L'interface</h2>
<h3>Barre supérieure</h3>
<ul>
<li><b>Champ de recherche</b> - filtre le tableau en direct par nom ou catégorie.</li>
<li><b>Afficher</b> - choisit les niveaux visibles : uniquement les restes avérés,
    avérés + probables (par défaut) ou tous les candidats. Le choix vaut aussi
    pour la suppression. La barre d'état indique combien de candidats il y a par niveau.</li>
<li><b>Sélectionner tout ce qui est visible</b> - coche toutes les entrées actuellement visibles selon
    la recherche et le niveau. Les entrées protégées sont ignorées.</li>
</ul>
<h3>Tableau</h3>
<ul>
<li><b>Case à cocher</b> - marquer l'entrée pour suppression.</li>
<li><b>Niveau, Score, Chemin, Catégorie, Dernière modification, Taille, Éléments</b> - un clic
    sur l'en-tête de colonne trie ; si vous passez la souris sur un
    en-tête, une courte explication apparaît.</li>
<li>La colonne <b>Chemin</b> montre l'emplacement ; les chemins très longs sont raccourcis au
    milieu, le chemin complet figure dans l'infobulle et dans le champ de détails.</li>
<li>Les <b>lignes grisées</b> sont protégées (liste blanche) et ne peuvent pas être
    cochées.</li>
<li>Le <b>clic droit</b> sur une entrée ouvre le menu : <b>Vérifier...</b> et
    <b>Protéger</b>.</li>
</ul>
<h3>Barre latérale</h3>
<ul>
<li><b>Analyser</b> - lance la recherche. Pendant qu'elle s'exécute, le bouton est
    désactivé.</li>
<li><b>Vérifier l'entrée...</b> - examine l'entrée sélectionnée en profondeur,
    voir <a href="#pruefen">Vérifier des entrées</a>.</li>
<li><b>Supprimer (vers la corbeille)</b> - déplace les entrées cochées vers la
    corbeille. Si rien n'est coché, l'entrée actuellement sélectionnée est
    utilisée.</li>
<li><b>Corbeille / Restaurer</b> - ouvre la vue de la corbeille.</li>
<li><b>Barre de progression</b> (visible uniquement pendant une analyse) et <b>barre d'état</b> - indiquent l'avancement et le résultat
    de l'analyse.</li>
<li><b>Sélectionné : n entrées (taille)</b> - nombre et taille totale des
    entrées cochées, c'est-à-dire l'espace qui part dans la
    corbeille lors de la suppression.</li>
<li><b>Champ de détails</b> - montre le nom, l'<b>emplacement</b> (dossier) et le chemin complet,
    la <b>taille</b> avec le nombre d'éléments, le niveau, le score, la catégorie, la dernière
    modification et la <b>justification</b> de l'évaluation, par exemple
    « Le nom est similaire à 88 % à un paquet installé » ou « Désinstallé
    d'après le journal des paquets ». S'il indique seulement « Aucun programme installé de nom
    similaire trouvé », rien ne plaide pour une utilisation.</li>
</ul>

<a name="pruefen"></a>
<h2>Vérifier des entrées (Vérifier...)</h2>
<p>
Le score est un tri préalable rapide sur toutes les entrées. Pour les entrées dont vous
n'êtes pas sûr, il existe une <b>vérification individuelle</b> approfondie. Elle
remplace la vérification manuelle dans le terminal (<code>pacman -Qs</code>,
<code>grep</code> dans le journal des paquets, <code>which</code>, <code>ls -la</code>).
</p>
<p>
<b>Lancement :</b> sélectionnez une entrée et cliquez sur <b>Vérifier l'entrée...</b>, ou
clic droit → <b>Vérifier...</b>. La vérification s'exécute en arrière-plan ; pour des
dossiers très volumineux, elle peut prendre quelques secondes.
</p>
<p>
<b>Rechercher sur Internet :</b> vous ne savez pas ce qu'est un dossier ? Sélectionnez une entrée et cliquez sur
<b>Rechercher sur Internet...</b> (ou clic droit → <b>Rechercher sur Internet...</b>). Le programme interroge
les dépôts officiels d'Arch et l'AUR avec le nom du dossier et affiche nom, description et liens des
résultats. Une recherche web peut aussi être ouverte dans le navigateur. <b>Seul le nom du dossier</b> est
transmis - ni chemins, ni noms de fichiers, ni contenus - et uniquement lorsque vous appelez vous-même la
fonction. Un paquet du même nom est un indice, pas une preuve.
</p>
<p>Ce qui est vérifié :</p>
<ul>
<li><b>Paquets installés</b> (pacman/dpkg/rpm) : existe-t-il un paquet portant exactement ce nom
    ou des paquets aux noms similaires ?</li>
<li><b>Flatpak et Snap</b> : une application de ce nom est-elle installée ?</li>
<li><b>Programme dans le PATH</b> : existe-t-il un programme exécutable de ce nom ?</li>
<li><b>Entrée du menu de démarrage</b> (fichier <code>.desktop</code>) portant ce nom ?</li>
<li><b>Journal des paquets</b> : première installation, dernier événement et - si le
    paquet a été supprimé en dernier - la date de la désinstallation.</li>
<li><b>Contenu du dossier</b> : nombre de fichiers, taille totale, les plus grosses entrées,
    le fichier le plus récent et sa date.</li>
<li><b>Références dans les fichiers de configuration</b> : les fichiers de config citent souvent
    des chemins système du programme, comme <code>/usr/bin/foo</code> ou
    <code>/opt/foo</code>. Si ces chemins n'existent plus, c'est un
    indice fort d'un reste. Des chemins existants, en revanche, ne disent rien
    (<code>/usr/bin/env</code> existe toujours) et ne sont mentionnés que de
    façon neutre. Jusqu'à 150 petits fichiers texte sont lus.</li>
<li><b>Processus en cours</b> : un processus de ce nom s'exécute-t-il actuellement, ou l'un d'eux
    a-t-il des fichiers ou son dossier de travail dans ce dossier ? Alors l'entrée
    est actuellement utilisée. (Seuls vos propres processus peuvent être vérifiés.)</li>
</ul>
<p>
Chaque constat est marqué en couleur : <b>Va dans ce sens</b> (reste), <b>Plutôt pour</b>,
<b>Plutôt contre</b>, <b>Va à l'encontre</b> ou <b>Info</b>. En haut
figure une <b>évaluation globale</b> :
</p>
<ul>
<li><b>Plutôt à conserver</b> - au moins une preuve solide d'une utilisation actuelle
    (paquet installé, Flatpak, programme dans le PATH, entrée du menu de démarrage, processus
    en cours).</li>
<li><b>Indique fortement un reste</b> - preuves de désinstallation ou de
    chemins système manquants, et rien n'indique une utilisation.</li>
<li><b>Plutôt un reste</b> - seulement de faibles indices (aucun paquet
    correspondant, inchangé depuis longtemps).</li>
<li><b>Mitigé / Incertain</b> - indices contradictoires ou trop peu nombreux.</li>
</ul>
<p>
L'évaluation est une <b>aide à la décision, pas une garantie</b>. Avec le
bouton <b>Ouvrir le dossier</b>, vous voyez le contenu dans le gestionnaire de fichiers.
</p>
<p>
Il existe en outre le <b>test pratique</b> : supprimez (vers la corbeille) et lancez
une nouvelle analyse au bout de quelques jours. Si un dossier réapparaît tout seul,
un programme l'a recréé - il n'était pas orphelin, et vous pouvez
le récupérer depuis la corbeille.
</p>

<a name="schutz"></a>
<h2>Protection, liste blanche et liste noire</h2>
<p>
Avec un <b>clic droit → « Protéger (ajouter à la liste blanche) »</b>, vous placez le
nom du dossier sur la <b>liste blanche</b>. Les entrées protégées
</p>
<ul>
<li>sont affichées en gris,</li>
<li>ne peuvent pas être cochées et sont ignorées par « Sélectionner tout ce qui est visible »,</li>
<li>sont <b>toujours</b> refusées lors de la suppression - quel que soit le score.</li>
</ul>
<p>
La liste blanche est enregistrée dans le <a href="#config">fichier de configuration</a>
et vaut aussi pour toutes les analyses futures. Le nom du dossier est comparé en
minuscules ; une protection pour <code>Steam</code> vaut donc quel que soit le
dossier d'analyse où se trouve l'entrée.
</p>
<p>
La <b>liste noire</b> est la contrepartie : les noms qui y figurent peuvent être traités lors de la suppression même
si leur niveau est masqué dans l'affichage actuel. Elle ne
peut être tenue qu'à la main dans le fichier de configuration. La liste blanche a toujours
priorité sur la liste noire.
</p>

<a name="loeschen"></a>
<h2>Supprimer et restaurer</h2>
<p>
<b>Supprimer signifie ici : déplacer vers la corbeille.</b> Le programme ne supprime
rien définitivement. Le déroulement :
</p>
<ol>
<li>Chaque entrée sélectionnée est confrontée aux règles de protection (liste blanche,
    liste noire, niveau d'affichage choisi). Les entrées refusées sont listées et
    ignorées.</li>
<li>Pour les autres, une <b>boîte de confirmation</b> apparaît avec le nombre,
    la taille totale et les chemins avec leur niveau (les 15 premiers). Ce n'est qu'après « Oui » que
    quelque chose se passe ; « Non » est présélectionné. Si la sélection contient des entrées de <i>data</i>,
    un <b>avertissement</b> bien visible avec la taille est affiché, de même pour les
    entrées « Incertain ».</li>
<li>Les entrées sont déplacées dans la <b>corbeille selon la norme Freedesktop</b>
    (<code>~/.local/share/Trash</code>). Pour chaque entrée, le chemin
    d'origine est enregistré. Si la corbeille contient déjà une entrée
    du même nom, un compteur est ajouté automatiquement.</li>
<li>Ensuite, la barre d'état affiche un récapitulatif, y compris les éventuelles
    erreurs.</li>
</ol>
<p>
Avec <b>Corbeille / Restaurer</b>, vous voyez les entrées supprimées avec leur
date de suppression. Sélectionnez-en une ou plusieurs (Ctrl / Maj) et cliquez sur
<b>Restaurer</b> : elles retournent à leur <b>emplacement d'origine</b>.
Si quelque chose du même nom s'y trouve déjà entre-temps, <b>rien n'est
écrasé</b> - l'entrée reste dans la corbeille, et vous recevez un
message d'erreur. Quand vous êtes sûr de ne plus avoir besoin de quelque chose, vous videz
la corbeille comme d'habitude avec votre gestionnaire de fichiers - c'est alors seulement que
l'espace est réellement libéré.
</p>

<a name="config"></a>
<h2>Fichier de configuration</h2>
<p>
Les réglages se trouvent dans <code>~/.config/orphan-detector/config.toml</code>.
Si le fichier est absent ou illisible, les valeurs par défaut sont utilisées.
Les versions précédentes s'appelaient <i>orphan-cleaner</i> et enregistraient le fichier dans
<code>~/.config/orphan-cleaner/</code>. Au premier démarrage, s'il n'y a encore rien
au nouvel emplacement, il est automatiquement <b>copié</b> - la liste blanche et les
réglages sont conservés, l'ancien dossier reste inchangé et n'est
pas analysé.
Exemple :
</p>
<pre>
dry_run = true
confirm_delete = true
default_view = "likely"
language = "fr"
appimage_dirs = ["~/Programmes"]
whitelist = ["steam", "wine"]
blacklist = []
</pre>
<ul>
<li><code>default_view</code> - niveau d'affichage au démarrage du programme :
    <code>"confirmed"</code> (uniquement avérés), <code>"likely"</code> (avérés +
    probables, par défaut) ou <code>"all"</code>. Le choix dans le programme
    vaut pour la session en cours.</li>
<li><code>language</code> - langue de l'interface :
    <code>"de"</code>, <code>"en"</code>, <code>"fr"</code>, <code>"it"</code>,
    <code>"es"</code> ou <code>"pt_BR"</code>. Elle se règle dans le menu
    <i>Langue</i> et est enregistrée automatiquement.</li>
<li><code>appimage_dirs</code> - dossiers supplémentaires où se trouvent vos fichiers
    AppImage, par exemple <code>["~/Programmes"]</code>. Les dossiers par défaut
    (voir <a href="#erkennung">Reconnaissance</a>) sont toujours explorés.</li>
<li><code>min_delete_score</code> / <code>max_delete_score</code> - proviennent de
    l'ancien curseur de score et ne sont plus utilisés ; les anciens fichiers contenant ces
    lignes continuent de fonctionner.</li>
<li><code>whitelist</code> - noms qui ne sont jamais supprimés. Également remplie par
    « Protéger » dans le menu du clic droit.</li>
<li><code>blacklist</code> - noms qui peuvent être supprimés indépendamment du
    niveau d'affichage.</li>
<li><code>dry_run</code> et <code>confirm_delete</code> sont des options de sécurité
    de la configuration.</li>
</ul>
<p>
Les valeurs hors de 0-100 (par exemple d'une ancienne version) sont automatiquement réinitialisées aux
valeurs par défaut au chargement.
</p>

<a name="konsole"></a>
<h2>Modes console</h2>
<p>Sans argument, <code>python orphan_detector.py</code> lance l'interface
graphique. Pour les scripts et les tests, il existe aussi des modes console purs qui
ne suppriment rien :</p>
<ul>
<li><code>python orphan_detector.py --report</code> - rapport texte avec récapitulatif
    (nombre par niveau) et les 20 premières entrées avec niveau, score et justification.</li>
<li><code>python orphan_detector.py --json</code> - tous les résultats en JSON.</li>
<li><code>--limit N</code> - limite la sortie aux N premiers résultats.</li>
<li><code>python orphan_detector.py --verify ~/.config/foo</code> - vérifie un
    dossier isolé en profondeur (comme <b>Vérifier...</b> dans l'interface) et affiche le
    résultat sous forme de texte.</li>
<li><code>python orphan_detector.py --version</code> - affiche le numéro de version.</li>
</ul>

<a name="grenzen"></a>
<h2>Limites et précautions</h2>
<ul>
<li><b>C'est une heuristique.</b> Le score repose sur les noms, le journal des paquets et
    la date de modification, pas sur le contenu. Un score élevé signifie « rien
    d'installé ne correspond au nom » - pas « sans importance ». Les programmes
    qui stockent leurs données sous un nom inhabituel peuvent être évalués à tort
    très haut.</li>
<li><b>Non installé ne veut pas dire inutile.</b> Les programmes installés manuellement ou
    compilés soi-même qui ne figurent dans aucun gestionnaire de paquets ni dans le
    <code>PATH</code> ne sont pas reconnus comme installés. Les AppImages ne sont trouvés que si
    le fichier se trouve dans l'un des dossiers explorés (voir <code>appimage_dirs</code>).
    Les données d'autres programmes apparaissent sinon comme « orphelines ».</li>
<li><b>Sources reconnues :</b> le gestionnaire de paquets de la distribution (pacman, dpkg ou rpm), Flatpak, Snap, fichiers AppImage,
    entrées de bureau et <code>PATH</code>. Les autres systèmes de paquets (par exemple caches
    d'assistants AUR, Nix, Homebrew) ne sont pas pris en compte séparément, tant que leurs
    programmes ne sont pas visibles via des entrées de bureau ou le <code>PATH</code>.</li>
<li><b>Distributions prises en charge :</b> Arch (aussi Manjaro, EndeavourOS, CachyOS ...), Debian (aussi Ubuntu, Linux Mint, Pop!_OS ...), Fedora (aussi RHEL, Rocky, AlmaLinux ...) et openSUSE/SLES. La famille est détectée à partir de <code>/etc/os-release</code> et détermine la requête de paquets (<code>pacman</code>, <code>dpkg</code>, <code>rpm</code>), le journal des paquets et les sources de la recherche en ligne (Arch/AUR ou Repology). Sur d'autres distributions (par exemple NixOS ou Void), il n'y a pas de liste de paquets : seuls Flatpak, Snap, les entrées de bureau et <code>PATH</code> comptent, et le score est moins significatif. Les formats de journal de Fedora (dnf) et openSUSE (zypp) n'ont été testés que de façon limitée ; si un journal est illisible, le programme continue sans cette preuve.</li>
<li><b>Seul le premier niveau</b> des dossiers analysés est évalué. Pour
    <code>~/.var/app</code> et <code>~/snap</code>, c'est un dossier par application ;
    leurs sous-dossiers ne sont pas examinés individuellement.</li>
<li><b>Données et sauvegardes de jeu :</b> examinez les entrées de la catégorie <i>data</i> avec un soin
    particulier avant de supprimer - elles contiennent souvent des choses qui ne peuvent pas être
    recréées.</li>
<li><b>Journal des paquets :</b> il ne connaît que les paquets installés via le gestionnaire de paquets,
    et seulement aussi loin que remonte le journal (s'il a été supprimé ou
    archivé, les anciennes désinstallations manquent). Un paquet simplement <i>renommé</i>
    y apparaît comme « supprimé » - c'est pourquoi le programme ne relève pas le score pour
    des noms très similaires.</li>
<li><b>Vérifier...</b> est une aide à la décision : même avec l'évaluation « Indique
    fortement un reste », en cas de doute, regardez le contenu.</li>
<li><b>Avant de supprimer</b>, vérifiez toujours la liste dans la boîte de confirmation. En cas
    de doute : protégez d'abord, décidez plus tard - ou supprimez et annulez avec
    la restauration.</li>
</ul>

<a name="pakete"></a>
<h2>Paquets orphelins</h2>
<p>En plus de la recherche dans le répertoire personnel, le programme peut trouver et
supprimer des <b>paquets orphelins</b> : des paquets installés comme dépendance dont plus
rien n'a besoin. Accès via <i>Paquets orphelins...</i> ou le bouton du même nom.
Disponible uniquement sur les distributions utilisant pacman.</p>
<p>Comme la suppression de paquets exige les droits d'administrateur et ne peut pas être
annulée via une corbeille, des règles plus strictes s'appliquent :</p>
<ol>
<li><b>Deux niveaux.</b> <i>Orphelin sûr</i> : rien n'a besoin du paquet, même en option.
    <i>Requis seulement en option</i> : un programme installé l'utilise pour une fonction
    supplémentaire (p. ex. la prise en charge du GPU). Ces paquets sont masqués, jamais
    présélectionnés et doivent être affichés volontairement. Les paquets externes (AUR)
    sont signalés et non présélectionnés.</li>
<li><b>Vérification détaillée.</b> À la sélection, le programme affiche la description, la
    taille, la raison d'installation et qui requiert le paquet ou l'utilise en option.</li>
<li><b>Cascade (option).</b> Par défaut, exactement ce qui est coché est supprimé. Avec « Supprimer aussi les dépendances devenues inutiles », les dépendances dont plus rien n'a <i>strictement</i> besoin partent aussi - l'usage optionnel ne compte pas, donc toute une pile (p. ex. ROCm) peut disparaître. La simulation l'affiche au préalable.</li>
<li><b>Simulation.</b> Avant la suppression, il calcule ce qui disparaîtrait <i>réellement</i>,
    y compris les dépendances devenues inutiles. Si un paquet installé explicitement ou du
    cœur du système était concerné, la suppression est refusée.</li>
<li><b>Confirmation.</b> Vous voyez la liste, les avertissements et la commande exacte, et
    devez confirmer explicitement.</li>
<li><b>Sauvegarde et restauration.</b> La liste est enregistrée au préalable
    (<code>~/.local/state/orphan-detector/removed-packages/</code>). <i>Restaurer...</i>
    réinstalle les paquets, marqués comme dépendances ; les paquets externes seulement si
    leur fichier est encore dans le cache de paquets.</li>
<li><b>Contrôle final.</b> Ensuite, le programme vérifie que les paquets ont bien disparu
    et propose un nouveau scan pour trouver les restes dans le répertoire personnel.</li>
</ol>
<p>Pour seulement consulter, sans rien modifier : <code>orphan_detector.py --packages</code>.</p>

<a name="faq"></a>
<h2>Questions fréquentes</h2>
<p><b>Pourquoi le tableau n'affiche-t-il que peu d'entrées après l'analyse ?</b><br>
Par défaut, « Avérés + probables » est visible. Choisissez en haut sous
<b>Afficher</b> « Tous les candidats » pour voir aussi les entrées incertaines. La
barre d'état indique le nombre d'entrées par niveau. Attention : le choix vaut aussi
pour la suppression - avec « Tous les candidats », vous devriez examiner chaque entrée avec
un soin particulier.</p>

<p><b>Puis-je supprimer « Orphelin avéré » sans souci ?</b><br>
C'est le niveau le plus sûr, mais pas une garantie. « Orphelin » signifie seulement : n'appartient plus à
aucun programme installé. Le dossier peut tout de même contenir des données que
vous voulez garder - surtout dans <i>data</i>. La corbeille permet de corriger
les erreurs.</p>

<p><b>Pourquoi une entrée est-elle « Incertain » ?</b><br>
Le champ de détails indique les raisons : par exemple modifié au cours des 30 derniers jours,
en cours d'exécution, une entrée de démarrage automatique pointe vers un programme
existant, ou le nom est très similaire à un paquet installé. Avec
<b>Vérifier...</b>, vous pouvez l'examiner de plus près.</p>

<p><b>Un programme que j'utilise apparaît comme « orphelin ». Que faire ?</b><br>
Clic droit → « Protéger ». Le nom est placé sur la liste blanche et n'est plus jamais
proposé à la suppression.</p>

<p><b>Un dossier d'un programme désinstallé manque dans la liste.</b><br>
Dans ce cas, le programme a trouvé une correspondance certaine, par exemple parce qu'un paquet de nom
similaire, une entrée de bureau ou un fichier dans le <code>PATH</code>
existe, ou parce que le nom apparaît comme partie d'un nom installé. De telles
entrées sont volontairement masquées pour ne rien proposer d'important.</p>

<p><b>La suppression est-elle définitive ?</b><br>
Non. Tout va d'abord dans la corbeille et peut être récupéré via
« Corbeille / Restaurer » jusqu'à ce que vous vidiez la corbeille.</p>

<p><b>L'analyse prend du temps.</b><br>
Pour chaque entrée, la taille est calculée récursivement. Pour de très gros dossiers
(par exemple des caches contenant beaucoup de fichiers), cela peut durer. L'analyse s'exécute en
arrière-plan, l'interface reste utilisable.</p>

<p><b>Où voir pourquoi une entrée a été évaluée ainsi ?</b><br>
Dans le champ de détails à droite (section « Justification »), après avoir cliqué sur l'entrée dans le
tableau.</p>

<p><b>Comment vérifier un résultat ?</b><br>
Sélectionnez l'entrée et cliquez sur <b>Vérifier l'entrée...</b> (ou clic droit →
Vérifier...). Le programme interroge alors les paquets, le journal des paquets, les processus en cours,
le contenu du dossier et les références dans les fichiers de configuration, et donne une
évaluation. Détails dans la section <a href="#pruefen">Vérifier des entrées</a>.</p>

<p><b>Pourquoi une entrée indique-t-elle « modifié récemment » et le score est-il
plus bas que prévu ?</b><br>
Un fichier a été écrit dans ce dossier il y a peu. Cela plaide pour une
utilisation actuelle et abaisse le score. Si le paquet a été désinstallé d'après le journal des paquets
auparavant et que le dossier n'a pas été modifié ensuite, le retrait
ne s'applique pas.</p>

<p><b>Comment changer la langue ?</b><br>
Menu <i>Langue</i>. Le changement s'applique immédiatement et est
mémorisé.</p>

<p><b>Mon programme AppImage apparaît comme « orphelin ».</b><br>
Le programme ne trouve les fichiers AppImage que dans les dossiers usuels. Si votre fichier se trouve
ailleurs, ajoutez le dossier sous <code>appimage_dirs</code> dans le
<a href="#config">fichier de configuration</a> - ou protégez l'entrée par
clic droit → « Protéger ».</p>

<p><b>Pourquoi le programme affiche-t-il des dossiers de <code>~/.var/app</code> ou <code>~/snap</code> ?</b><br>
Ce sont les emplacements des données des applications Flatpak et des paquets Snap. Si l'application est
désinstallée, le dossier reste souvent. La catégorie s'appelle <i>flatpak</i>
ou <i>snap</i> ; ils peuvent contenir des données utilisateur, c'est pourquoi le programme avertit lors de la
suppression.</p>
"""
