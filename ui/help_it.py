"""
ui/help_it.py

Testo della guida in italiano per il menu della guida dell'interfaccia (traduzione di ui/help_text.py).
Le ancore (prima colonna di SECTIONS) sono identiche in tutte le lingue.
"""

from __future__ import annotations

SECTIONS = [
    ("was", "Cosa fa il programma?"),
    ("schnellstart", "Avvio rapido"),
    ("scan", "Cosa viene scansionato?"),
    ("erkennung", "Come viene riconosciuta una voce come «orfana»?"),
    ("score", "Il punteggio"),
    ("zusatz", "Log dei pacchetti e data di modifica"),
    ("stufen", "Livelli: Accertato, Probabile, Incerto"),
    ("kategorien", "Categorie"),
    ("oberflaeche", "L'interfaccia"),
    ("pruefen", "Verificare le voci (Verifica...)"),
    ("schutz", "Protezione, lista bianca e lista nera"),
    ("loeschen", "Eliminare e ripristinare"),
    ("config", "File di configurazione"),
    ("konsole", "Modalità console"),
    ("grenzen", "Limiti e avvertenze"),
    ("pakete", "Pacchetti orfani"),
    ("faq", "Domande frequenti"),
]


HELP_HTML = """
<h1>orphan-detector - Guida</h1>

<p>
<a href="#was">Cosa fa il programma?</a> &middot;
<a href="#schnellstart">Avvio rapido</a> &middot;
<a href="#scan">Cosa viene scansionato?</a> &middot;
<a href="#erkennung">Riconoscimento</a> &middot;
<a href="#score">Punteggio</a> &middot;
<a href="#zusatz">Log dei pacchetti</a> &middot;
<a href="#stufen">Livelli</a> &middot;
<a href="#kategorien">Categorie</a> &middot;
<a href="#oberflaeche">Interfaccia</a> &middot;
<a href="#pruefen">Verifica</a> &middot;
<a href="#schutz">Protezione</a> &middot;
<a href="#loeschen">Elimina / Ripristina</a> &middot;
<a href="#config">Configurazione</a> &middot;
<a href="#konsole">Console</a> &middot;
<a href="#grenzen">Limiti</a> &middot;
<a href="#pakete">Pacchetti</a> &middot;
<a href="#faq">FAQ</a>
</p>

<hr>

<a name="was"></a>
<h2>Cosa fa il programma?</h2>
<p>
Quando disinstalli un programma, le sue impostazioni, cache e dati
rimangono spesso nella directory home - per esempio in
<code>~/.config</code>, <code>~/.cache</code> o <code>~/.local/share</code>.
Questi residui si chiamano <b>voci orfane</b> (ingl. <i>orphans</i>).
Occupano spazio e rendono le cartelle poco chiare. Non si tratta
<b>di</b> <i>pacchetti</i> orfani (come con <code>pacman -Qdt</code>), ma di
file e cartelle nella tua directory home.
</p>
<p>
<b>orphan-detector</b> cerca esattamente questi residui. Il programma confronta i
nomi delle cartelle e dei file nelle tue directory utente con tutto ciò che è
installato sul tuo sistema e assegna a ogni voce un <b>punteggio</b> che indica
quanto è probabile che sia orfana. In seguito puoi sfogliare i
risultati, filtrarli, selezionarli e <b>spostarli nel cestino</b>
- nulla viene eliminato definitivamente e tutto può essere ripristinato.
</p>
<p>
Importante: il programma <b>indovina</b> in base ai nomi. Non conosce il contenuto
delle cartelle e non sa se ti servono ancora. Sei tu a decidere cosa viene
eliminato. Leggi anche la sezione
<a href="#grenzen">Limiti e avvertenze</a>.
</p>

<a name="schnellstart"></a>
<h2>Avvio rapido</h2>
<ol>
<li>Clicca su <b>Scansiona</b> a destra. La scansione non parte automaticamente. Viene eseguita
    in background, l'interfaccia resta utilizzabile e la barra di avanzamento
    mostra lo stato.</li>
<li>Dopo la scansione, i risultati compaiono nella tabella, ordinati per
    livello (<b>Orfano accertato</b>, <b>Probabile</b>, <b>Incerto</b>) e punteggio.
    Con il campo di selezione <b>Mostra</b> decidi quali livelli sono visibili,
    con il campo di ricerca filtri per nome.</li>
<li>Clicca su una voce. Nel campo dei dettagli a destra vedi dimensione, numero di
    file, ultima modifica e perché la voce è stata valutata così. In caso di
    dubbio, <b>Verifica voce...</b> esamina la voce a fondo.</li>
<li>Spunta nella prima colonna le voci da rimuovere - oppure usa
    <b>Seleziona tutti i visibili</b>.</li>
<li>Clicca su <b>Elimina (nel cestino)</b>, controlla l'elenco nella
    finestra di conferma e conferma.</li>
<li>Se hai sbagliato: <b>Cestino / Ripristina</b> riporta le
    voci nella loro posizione originale.</li>
</ol>

<a name="scan"></a>
<h2>Cosa viene scansionato?</h2>
<p>Vengono scansionate solo le cartelle in cui i programmi salvano impostazioni, cache
e dati (le posizioni standard XDG; seguono le variabili d'ambiente
<code>XDG_CONFIG_HOME</code>, <code>XDG_CACHE_HOME</code>,
<code>XDG_DATA_HOME</code> e <code>XDG_STATE_HOME</code>, se impostate).
I tuoi file personali - per esempio <code>~/Downloads</code>,
<code>~/Documents</code> o <code>~/Pictures</code> - <b>non</b> vengono
scansionati e non vengono mai proposti:</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Cartella (predefinita)</th><th>Categoria</th></tr>
<tr><td><code>~/.config</code></td><td>config</td></tr>
<tr><td><code>~/.cache</code></td><td>cache</td></tr>
<tr><td><code>~/.local/share</code></td><td>data</td></tr>
<tr><td><code>~/.local/state</code></td><td>state</td></tr>
<tr><td><code>~/.var/app</code></td><td>flatpak</td></tr>
<tr><td><code>~/snap</code></td><td>snap</td></tr>
</table>
<p>Inoltre vengono scansionate le cartelle di dati delle <b>app Flatpak</b>
(<code>~/.var/app</code>, una cartella per ID dell'app) e dei <b>pacchetti Snap</b>
(<code>~/snap</code>, una cartella per nome del pacchetto). Qui conta solo il
<b>confronto esatto</b>: se l'app o il pacchetto non è più installato,
la cartella è un residuo (livello «Orfano accertato»); se è installato, la
cartella non viene mostrata affatto. Se l'interrogazione di <code>flatpak</code> o
<code>snap</code> dà errore, il programma non propone nulla per queste cartelle.</p>
<p>Valgono queste regole:</p>
<ul>
<li><b>Solo il livello più alto.</b> Ogni voce diretta di una cartella di scansione
    (per esempio <code>~/.config/vlc</code>) è considerata <i>un'unica</i> unità
    e valutata in base al proprio nome. Il contenuto non viene scomposto in
    singoli file - vengono calcolati solo dimensione e numero di file.</li>
<li><b>I collegamenti simbolici vengono saltati.</b></li>
<li>Le voci chiamate <code>.git</code>, <code>__pycache__</code>,
    <code>.cache</code> e <code>.tmp</code> vengono ignorate.</li>
<li>I dati del programma stesso (<code>orphan-detector</code>, anche la vecchia
    cartella <code>orphan-cleaner</code>) e il
    cestino di sistema (<code>Trash</code>) non vengono mai proposti.</li>
<li>Ogni scansione rivaluta tutte le voci. Una cartella orfana
    non scompare quindi solo perché non è cambiata dall'ultima scansione.</li>
</ul>

<a name="erkennung"></a>
<h2>Come viene riconosciuta una voce come «orfana»?</h2>
<p>
Per prima cosa il programma raccoglie ciò che è installato sul tuo sistema:
</p>
<ul>
<li>I <b>pacchetti</b> del gestore di pacchetti della distribuzione (<code>pacman</code> su Arch, <code>dpkg</code> su Debian/Ubuntu, <code>rpm</code> su Fedora/openSUSE), più le
    <b>app Flatpak</b> e i <b>pacchetti Snap</b>, se questi strumenti
    sono presenti.</li>
<li>Le <b>voci desktop</b> (file <code>.desktop</code> il cui programma esiste
    ancora) da
    <code>/usr/share/applications</code>, <code>/usr/local/share/applications</code>,
    dalle cartelle di esportazione di Flatpak e da <code>~/.local/share/applications</code>. Da
    esse vengono letti il nome visualizzato, il nome del file e il programma effettivamente avviato
    (riga <code>Exec=</code>). In questo modo si riconosce per esempio che il
    pacchetto <code>code</code> appartiene alla cartella <code>~/.config/Code</code>.</li>
<li>I <b>file eseguibili</b> in tutte le cartelle della variabile <code>PATH</code>.</li>
<li><b>File AppImage</b> (<code>*.AppImage</code>) nelle cartelle consuete:
    <code>~/Applications</code>, <code>~/AppImages</code>, <code>~/Apps</code>,
    <code>~/Downloads</code>, <code>~/Desktop</code>, <code>~/bin</code>,
    <code>~/.local/bin</code>, <code>/opt</code> e la cartella di destinazione di
    AppImageLauncher (ciascuna con un livello di sottocartelle; altre cartelle tramite
    <code>appimage_dirs</code> nel <a href="#config">file di configurazione</a>).
    Dal nome del file viene letto il nome del programma senza versione e architettura:
    <code>Obsidian-1.5.3-x86_64.AppImage</code> corrisponde alla cartella
    <code>~/.config/obsidian</code>. Un AppImage presente conta come
    programma installato.</li>
</ul>
<p>
Poi il nome di ogni voce trovata viene <b>normalizzato</b>
(minuscole, senza trattini, trattini bassi, punti e spazi) e
controllato in quest'ordine:
</p>
<ol>
<li><b>Corrispondenza esatta</b> con un pacchetto, un'app Flatpak, una
    voce desktop, un file eseguibile o un alias → la voce è
    <b>sicuramente ancora in uso</b>.</li>
<li><b>Cartella del produttore</b>: alcuni programmi salvano i dati con il nome del
    produttore (per esempio <code>mozilla</code> per Firefox o
    Thunderbird, <code>google</code> per Chrome, <code>jetbrains</code> per gli
    IDE JetBrains). Un piccolo elenco integrato associa questi nomi ai
    programmi; se uno di essi è installato, la cartella è considerata in
    uso.</li>
<li><b>File di sistema KDE/Plasma</b>: i file di configurazione noti
    dell'interfaccia Plasma (per esempio <code>kdeglobals</code> o
    <code>kwinrc</code>) sono considerati in uso - ma solo se Plasma
    è effettivamente installato.</li>
<li><b>Cartella di sistema/desktop nota</b>: cartelle come <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code> o <code>pulse</code> fanno parte
    dell'infrastruttura e non vengono mai proposte.</li>
<li><b>File KDE <code>&lt;programma&gt;rc</code> e
    <code>&lt;programma&gt;staterc</code></b>: programmi come la calcolatrice o
    l'editor di testo salvano impostazioni e stato della finestra in file come
    <code>kcalcrc</code> o <code>kcalcstaterc</code>. Se il programma corrispondente
    (qui <code>kcalc</code>) è installato, il file è considerato in uso.</li>
<li><b>Corrispondenza di parte del nome</b>: se il nome di un pacchetto installato è contenuto nel
    nome della cartella (o viceversa), conta anch'essa come corrispondenza certa. A tal fine
    i nomi devono avere almeno 6 caratteri, in modo che nomi brevi come
    <code>at</code> non vengano «trovati» per errore in nomi estranei.</li>
<li><b>Somiglianza (fuzzy)</b>: se nulla di tutto ciò si applica, viene calcolata la somiglianza
    del nome con tutti i pacchetti installati. Un nome simile è
    un indizio, ma non una prova - perciò riduce soltanto il punteggio.</li>
</ol>
<p>
Le voci con corrispondenza certa (da 1 a 6) <b>non vengono mostrate affatto</b>,
perché è provato che sono ancora in uso. La tabella contiene solo
candidati per i quali non è stata trovata alcuna associazione di questo tipo.
</p>

<a name="score"></a>
<h2>Il punteggio</h2>
<p>
Il punteggio va da <b>0 a 100</b> e significa: <i>quanto è sicuro il
programma che la voce sia orfana?</i>
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Punteggio</th><th>Significato</th></tr>
<tr><td><b>100</b></td><td>Nulla sul sistema fa riferimento a questo nome ed
    esso non somiglia nemmeno a un pacchetto installato. Molto probabilmente un
    vero residuo.</td></tr>
<tr><td><b>75</b></td><td>Debole somiglianza con un pacchetto installato
    (somiglianza del nome dal 75 %).</td></tr>
<tr><td><b>50</b></td><td>Somiglianza media (dall'85 %) - potrebbe appartenere a un
    programma installato.</td></tr>
<tr><td><b>20</b></td><td>Alta somiglianza (dal 92 %) - probabilmente solo un'altra
    grafia di un programma installato.</td></tr>
<tr><td><b>0</b></td><td>Corrispondenza certa - non viene mostrata.</td></tr>
</table>
<p>
Più alto è il punteggio, più facilmente puoi rimuovere la voce. Con valori
intermedi vale la pena dare un'occhiata attenta al campo dei dettagli prima di eliminare qualcosa.
Contribuiscono inoltre il <b>log dei pacchetti</b> e la <b>data di modifica</b>:
un pacchetto dimostrato come disinstallato alza il punteggio, una cartella modificata di recente
lo abbassa - dettagli nella sezione
<a href="#zusatz">Log dei pacchetti e data di modifica</a>. I valori indicati sopra
valgono per il solo confronto dei nomi.
</p>
<p>
<b>Il punteggio ordina, il livello decide:</b> non devi impostare alcuna soglia.
Dal punteggio e da altre verifiche il programma ricava automaticamente
un <a href="#stufen">livello</a> (Orfano accertato / Probabile / Incerto).
Il punteggio resta visibile come colonna e ordina all'interno del livello.
</p>

<a name="zusatz"></a>
<h2>Log dei pacchetti e data di modifica</h2>
<p>
Il solo confronto dei nomi è soltanto un'ipotesi. Per questo, dopo il confronto, il programma
si serve di altri due indizi che modificano il punteggio. Entrambi
agiscono solo sulle voci che non sono già state associate con certezza a un programma
installato.
</p>
<h3>1. Il log dei pacchetti (prova di una disinstallazione)</h3>
<p>
Il log dei pacchetti della distribuzione (Arch: <code>/var/log/pacman.log</code>, Debian/Ubuntu: <code>/var/log/dpkg.log</code> inclusi i file ruotati, openSUSE: <code>/var/log/zypp/history</code>, Fedora: <code>/var/log/dnf.rpm.log</code>) registra ogni installazione e rimozione
di pacchetti. Se una cartella ha il nome di un pacchetto che, secondo il log, è stato <b>rimosso
per ultimo</b> e oggi non è più installato (anche varianti come
<code>foo-bin</code> o <code>foo-git</code> per una cartella <code>foo</code>, e per
i file KDE il nome senza <code>rc</code>/<code>staterc</code>: <code>kjotsstaterc</code>
appartiene al pacchetto <code>kjots</code>), questa è
una prova diretta di un residuo:
</p>
<ul>
<li>Il punteggio viene portato ad <b>almeno 90</b> - ma solo se non è
    già molto basso (sotto 51). Un nome molto simile a un pacchetto
    <i>installato</i> può indicare un pacchetto rinominato; in tal caso il
    programma resta prudente.</li>
<li>Nel campo dei dettagli compare la motivazione, per esempio
    «Disinstallato secondo il log dei pacchetti: foo-bin (2026-03-05)».</li>
<li>A parità di punteggio, i residui accertati compaiono più in alto nella tabella.</li>
</ul>
<p>
Se il log manca o non è leggibile, il programma lavora come prima solo con il
confronto dei nomi.
</p>
<h3>2. La data di modifica (svalutazione delle cartelle modificate di recente)</h3>
<p>
Una cartella in cui si è scritto di recente è presumibilmente ancora usata da
qualcosa - per esempio da un programma che hai installato a mano e che il
programma non conosce. Conta il <b>file più recente della cartella</b>, non solo la data della
cartella stessa:
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Ultima modifica</th><th>Detrazione dal punteggio</th></tr>
<tr><td>negli ultimi 7 giorni</td><td>-40</td></tr>
<tr><td>negli ultimi 30 giorni</td><td>-25</td></tr>
<tr><td>negli ultimi 90 giorni</td><td>-10</td></tr>
<tr><td>più indietro</td><td>nessuna detrazione</td></tr>
</table>
<p>
Il punteggio non scende mai sotto 1, quindi la voce resta visibile con
un'impostazione di visualizzazione bassa. <b>Eccezione:</b> se il log dei pacchetti prova la
disinstallazione e la cartella non è stata modificata dopo, la detrazione
non si applica - l'ultima modifica è allora solo l'ultimo segno di vita del programma prima della
disinstallazione (tag «Non modificato dalla disinstallazione»). Se la
cartella è stata modificata <i>dopo</i> la disinstallazione, la detrazione si applica e il
campo dei dettagli lo segnala.
</p>
<p>
La colonna <b>Ultima modifica</b> usa la stessa data. La data di accesso
(atime) non viene volutamente usata: già il semplice elenco del contenuto di una cartella
- cosa che questo programma fa durante la scansione - può aggiornarla; dopo
la prima scansione tutto apparirebbe «appena usato».
</p>

<a name="stufen"></a>
<h2>Livelli: Accertato, Probabile, Incerto</h2>
<p>
Al posto di un cursore numerico, il programma <b>assegna automaticamente ogni candidato
a un livello durante la scansione</b>. La classificazione usa il punteggio e, per i
candidati rimanenti, controlla inoltre i processi in esecuzione, i file di avvio e i file di
configurazione. Il livello compare a colori nella colonna <b>Livello</b>; il
<b>punteggio</b> resta come colonna e ordina le voci all'interno di un
livello.
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Livello</th><th>Significato</th></tr>
<tr><td><b>Orfano accertato</b></td><td>Esiste una <b>prova concreta</b> di un
    residuo <i>e</i> nulla indica un utilizzo. Le prove sono: il log dei pacchetti mostra la disinstallazione; l'app Flatpak/Snap di una cartella di dati non è più installata; una voce di avvio punta a un programma che non esiste
    più; oppure i file di configurazione citano percorsi di sistema che non esistono
    più.</td></tr>
<tr><td><b>Probabile</b></td><td>Nessuna prova certa, ma neanche un programma installato
    con nome simile (punteggio almeno 80), non modificato
    di recente, non in uso.</td></tr>
<tr><td><b>Incerto</b></td><td>Indizi contrastanti: modificato negli ultimi 30 giorni
    o dopo la disinstallazione, nome simile a un
    programma installato, in esecuzione, oppure una voce attiva di avvio automatico/servizio
    punta a un programma esistente.</td></tr>
</table>
<h3>Visualizzazione ed eliminazione: il campo di selezione «Mostra»</h3>
<p>In alto nella barra stabilisci quali livelli vedi:</p>
<ul>
<li><b>Solo residui accertati</b> - il più sicuro.</li>
<li><b>Accertati + probabili</b> - predefinito.</li>
<li><b>Tutti i candidati</b> - mostra anche le voci incerte, così puoi controllarle
    tu stesso.</li>
</ul>
<p>
La scelta vale <b>anche per l'eliminazione</b>: ciò che vedi può essere eliminato;
le voci di un livello nascosto vengono saltate e il programma
te lo segnala con un avviso. Il valore iniziale proviene dal
<a href="#config">file di configurazione</a> (<code>default_view</code>).
</p>
<h3>Cosa viene controllato in aggiunta</h3>
<ul>
<li><b>File di avvio</b> in <code>~/.config/autostart</code>,
    <code>~/.local/share/applications</code> e
    <code>~/.config/systemd/user</code>: ogni file di avvio indica il programma che
    avvia. Se non esiste più, il file di avvio stesso è un residuo e
    prova la disinstallazione; tali file non contano <b>più</b> come «programma
    installato». Se il programma esiste ancora, ciò depone per un utilizzo
    (livello Incerto). Se la destinazione non può essere valutata con sicurezza (wrapper come
    <code>env</code> o <code>flatpak</code>, variabili nel percorso), il file di avvio non viene
    conteggiato né a favore né contro la voce.</li>
<li><b>Processi in esecuzione</b> (solo i tuoi): se un processo ha la propria
    cartella di lavoro o file aperti nella cartella, oppure è in esecuzione con lo
    stesso nome, la voce è in uso (livello Incerto).</li>
<li><b>Riferimenti nei file di configurazione</b>: fino a 150 piccoli file di testo per
    candidato vengono cercati per percorsi di sistema come <code>/usr/bin/foo</code> o
    <code>/opt/foo</code>. Se manca almeno la metà dei percorsi citati,
    ciò conta come prova di un residuo.</li>
<li><b>Cartelle di sistema e desktop note</b> come <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code>, <code>pulse</code>,
    <code>systemd</code> o <code>autostart</code> non appartengono a un singolo
    programma. Non vengono mai proposte.</li>
</ul>
<p>
Insieme a <a href="#zusatz">log dei pacchetti e data di modifica</a> ne risulta
una classificazione che fa a meno di soglie. Resta un
<b>aiuto alla decisione</b>: anche «Orfano accertato» significa solo «non appartiene più ad alcun
programma installato», non «eliminabile senza pensarci». Soprattutto le cartelle della
categoria <i>data</i> possono contenere dati personali - il programma avverte in proposito
nella finestra di conferma.
</p>

<a name="kategorien"></a>
<h2>Categorie</h2>
<ul>
<li><b>config</b> - impostazioni dei programmi (<code>~/.config</code>);
    <b>rischio medio</b>: con la reinstallazione le impostazioni vanno perse.</li>
<li><b>cache</b> - memoria temporanea; <b>rischio basso</b>, perché può essere ricostruita
    (<code>~/.cache</code>).</li>
<li><b>data</b> - dati dei programmi, per esempio database, cronologie,
    salvataggi di giochi (<code>~/.local/share</code>). <b>Rischio più alto</b>: qui è più probabile
    che ci sia qualcosa di prezioso. Durante l'eliminazione il programma avverte esplicitamente
    per le voci di <i>data</i>.</li>
<li><b>state</b> - stato di esecuzione come log e cronologie
    (<code>~/.local/state</code>).</li>
<li><b>flatpak</b> - dati delle app Flatpak (<code>~/.var/app</code>, una cartella per
    ID dell'app). Contiene impostazioni <i>e</i> dati utente dell'app; è un residuo solo se
    l'app non è più installata. Durante l'eliminazione il programma avverte come per
    <i>data</i>.</li>
<li><b>snap</b> - dati dei pacchetti Snap (<code>~/snap</code>, una cartella per
    nome del pacchetto); stesse regole di <i>flatpak</i>.</li>
</ul>

<a name="oberflaeche"></a>
<h2>L'interfaccia</h2>
<h3>Barra superiore</h3>
<ul>
<li><b>Campo di ricerca</b> - filtra la tabella dal vivo per nome o categoria.</li>
<li><b>Mostra</b> - sceglie i livelli visibili: solo residui accertati,
    accertati + probabili (predefinito) o tutti i candidati. La scelta vale anche
    per l'eliminazione. La barra di stato mostra quanti candidati ci sono per livello.</li>
<li><b>Seleziona tutti i visibili</b> - spunta tutte le voci attualmente visibili in base a
    ricerca e livello. Le voci protette vengono saltate.</li>
</ul>
<h3>Tabella</h3>
<ul>
<li><b>Casella di controllo</b> - contrassegna la voce per l'eliminazione.</li>
<li><b>Livello, Punteggio, Percorso, Categoria, Ultima modifica, Dimensione, Elementi</b> - un clic
    sull'intestazione della colonna ordina; se passi il mouse su
    un'intestazione, compare una breve spiegazione.</li>
<li>La colonna <b>Percorso</b> mostra la posizione; i percorsi molto lunghi vengono accorciati al
    centro, il percorso completo si trova nel suggerimento e nel campo dei dettagli.</li>
<li>Le <b>righe grigie</b> sono protette (lista bianca) e non possono essere
    spuntate.</li>
<li>Il <b>clic destro</b> su una voce apre il menu: <b>Verifica...</b> e
    <b>Proteggi</b>.</li>
</ul>
<h3>Barra laterale</h3>
<ul>
<li><b>Scansiona</b> - avvia la ricerca. Mentre è in corso, il pulsante è
    bloccato.</li>
<li><b>Verifica voce...</b> - esamina a fondo la voce selezionata,
    vedi <a href="#pruefen">Verificare le voci</a>.</li>
<li><b>Elimina (nel cestino)</b> - sposta le voci spuntate nel
    cestino. Se nulla è spuntato, viene usata la voce attualmente
    selezionata.</li>
<li><b>Cestino / Ripristina</b> - apre la vista del cestino.</li>
<li><b>Barra di avanzamento</b> (visibile solo durante una scansione) e <b>barra di stato</b> - mostrano lo stato e il risultato
    della scansione.</li>
<li><b>Selezionate: n voci (dimensione)</b> - numero e dimensione totale delle
    voci spuntate, cioè lo spazio che finisce nel
    cestino durante l'eliminazione.</li>
<li><b>Campo dei dettagli</b> - mostra nome, <b>posizione</b> (cartella) e percorso completo,
    <b>dimensione</b> con numero di elementi, livello, punteggio, categoria, ultima
    modifica e la <b>motivazione</b> della valutazione, per esempio
    «Il nome è simile al 88 % a un pacchetto installato» o «Disinstallato
    secondo il log dei pacchetti». Se c'è solo «Nessun programma installato con nome
    simile trovato», nulla depone per un utilizzo.</li>
</ul>

<a name="pruefen"></a>
<h2>Verificare le voci (Verifica...)</h2>
<p>
Il punteggio è una rapida preselezione su tutte le voci. Per le voci di cui
non sei sicuro esiste una <b>verifica singola</b> approfondita. Sostituisce
il controllo manuale nel terminale (<code>pacman -Qs</code>,
<code>grep</code> nel log dei pacchetti, <code>which</code>, <code>ls -la</code>).
</p>
<p>
<b>Come avviarla:</b> seleziona una voce e clicca su <b>Verifica voce...</b>, oppure
clic destro → <b>Verifica...</b>. La verifica viene eseguita in background; con cartelle
molto grandi può richiedere alcuni secondi.
</p>
<p>
<b>Cerca su Internet:</b> non sai cosa sia una cartella? Seleziona una voce e clicca su
<b>Cerca su Internet...</b> (oppure clic destro → <b>Cerca su Internet...</b>). Il programma interroga i
repository ufficiali di Arch e l'AUR con il nome della cartella e mostra nome, descrizione e link dei
risultati. Si può anche aprire una ricerca web nel browser. Viene trasmesso <b>solo il nome della cartella</b>
- nessun percorso, nessun nome di file, nessun contenuto - e solo quando richiami tu la funzione. Un
pacchetto con lo stesso nome è un indizio, non una prova.
</p>
<p>Cosa viene controllato:</p>
<ul>
<li><b>Pacchetti installati</b> (pacman/dpkg/rpm): esiste un pacchetto con esattamente questo nome
    o pacchetti con nomi simili?</li>
<li><b>Flatpak e Snap</b>: è installata un'app con questo nome?</li>
<li><b>Programma nel PATH</b>: esiste un programma eseguibile con questo nome?</li>
<li><b>Voce del menu di avvio</b> (file <code>.desktop</code>) con questo nome?</li>
<li><b>Log dei pacchetti</b>: prima installazione, ultimo evento e - se il
    pacchetto è stato rimosso per ultimo - la data della disinstallazione.</li>
<li><b>Contenuto della cartella</b>: numero di file, dimensione totale, le voci più grandi,
    il file più recente e la sua data.</li>
<li><b>Riferimenti nei file di configurazione</b>: i file di configurazione citano spesso
    percorsi di sistema del programma, come <code>/usr/bin/foo</code> o
    <code>/opt/foo</code>. Se questi percorsi non esistono più, è un
    forte indizio di un residuo. I percorsi esistenti, invece, non dicono nulla
    (<code>/usr/bin/env</code> esiste sempre) e vengono menzionati solo in modo
    neutro. Vengono letti fino a 150 piccoli file di testo.</li>
<li><b>Processi in esecuzione</b>: è in esecuzione un processo con questo nome, oppure uno di essi
    ha file o la propria cartella di lavoro in questa cartella? Allora la voce
    è attualmente in uso. (Si possono controllare solo i tuoi processi.)</li>
</ul>
<p>
Ogni riscontro è contrassegnato a colori come <b>A favore</b> (residuo), <b>Piuttosto a favore</b>,
<b>Piuttosto contro</b>, <b>Va contro</b> o <b>Info</b>. In alto
c'è una <b>valutazione complessiva</b>:
</p>
<ul>
<li><b>Meglio tenere</b> - almeno una prova forte di utilizzo attuale
    (pacchetto installato, Flatpak, programma nel PATH, voce del menu di avvio, processo
    in esecuzione).</li>
<li><b>Indica fortemente un residuo</b> - prove di disinstallazione o di
    percorsi di sistema mancanti, e nulla indica un utilizzo.</li>
<li><b>Indica piuttosto un residuo</b> - solo indizi deboli (nessun pacchetto
    corrispondente, non modificato da tempo).</li>
<li><b>Misto / Incerto</b> - indizi contrastanti o troppo pochi.</li>
</ul>
<p>
La valutazione è un <b>aiuto alla decisione, non una garanzia</b>. Con il
pulsante <b>Apri cartella</b> vedi il contenuto nel gestore di file.
</p>
<p>
C'è inoltre il <b>test pratico</b>: elimina (nel cestino) e fai
una nuova scansione dopo alcuni giorni. Se una cartella ricompare da sola,
un programma l'ha creata di nuovo - non era orfana e puoi
riportarla indietro dal cestino.
</p>

<a name="schutz"></a>
<h2>Protezione, lista bianca e lista nera</h2>
<p>
Con un <b>clic destro → «Proteggi (aggiungi alla lista bianca)»</b> inserisci il
nome della cartella nella <b>lista bianca</b>. Le voci protette
</p>
<ul>
<li>vengono mostrate in grigio,</li>
<li>non possono essere spuntate e vengono saltate da «Seleziona tutti i visibili»,</li>
<li>vengono <b>sempre</b> rifiutate durante l'eliminazione - indipendentemente dal punteggio.</li>
</ul>
<p>
La lista bianca viene salvata nel <a href="#config">file di configurazione</a>
e vale anche per tutte le scansioni future. Il nome della cartella viene confrontato in
minuscolo; una protezione per <code>Steam</code> vale quindi indipendentemente da
quale cartella di scansione contenga la voce.
</p>
<p>
La <b>lista nera</b> è la controparte: i nomi presenti possono essere elaborati durante l'eliminazione anche
se il loro livello è nascosto nella vista attuale. Si può
gestire solo a mano nel file di configurazione. La lista bianca ha sempre
la precedenza sulla lista nera.
</p>

<a name="loeschen"></a>
<h2>Eliminare e ripristinare</h2>
<p>
<b>Eliminare qui significa: spostare nel cestino.</b> Il programma non elimina
nulla in modo definitivo. La procedura:
</p>
<ol>
<li>Ogni voce selezionata viene controllata rispetto alle regole di protezione (lista bianca,
    lista nera, livello di visualizzazione scelto). Le voci rifiutate vengono elencate e
    saltate.</li>
<li>Per le altre compare una <b>finestra di conferma</b> con numero,
    dimensione totale e percorsi con livello (le prime 15). Solo dopo «Sì» accade
    qualcosa; è preselezionato «No». Se la selezione contiene voci di <i>data</i>,
    compare un chiaro <b>avviso</b> con la dimensione, così come per le
    voci «Incerto».</li>
<li>Le voci vengono spostate nel <b>cestino secondo lo standard Freedesktop</b>
    (<code>~/.local/share/Trash</code>). Per ogni voce viene salvato il
    percorso originale. Se nel cestino esiste già una voce
    con lo stesso nome, viene aggiunto automaticamente un contatore.</li>
<li>Poi la barra di stato mostra un riepilogo, anche degli eventuali
    errori.</li>
</ol>
<p>
Con <b>Cestino / Ripristina</b> vedi le voci eliminate con la
data di eliminazione. Seleziona una o più voci (Ctrl / Maiusc) e clicca su
<b>Ripristina</b>: tornano nella loro <b>posizione originale</b>.
Se lì nel frattempo esiste già qualcosa con lo stesso nome, <b>non viene
sovrascritto nulla</b> - la voce resta nel cestino e ricevi un
messaggio di errore. Quando sei sicuro di non aver più bisogno di qualcosa, svuoti
il cestino come di consueto con il tuo gestore di file - solo allora lo
spazio viene davvero liberato.
</p>

<a name="config"></a>
<h2>File di configurazione</h2>
<p>
Le impostazioni si trovano in <code>~/.config/orphan-detector/config.toml</code>.
Se il file manca o non è leggibile, vengono usati i valori predefiniti.
Le versioni precedenti si chiamavano <i>orphan-cleaner</i> e salvavano il file in
<code>~/.config/orphan-cleaner/</code>. Al primo avvio, se nella
nuova posizione non c'è ancora nulla, viene <b>copiato</b> automaticamente - lista bianca e
impostazioni vengono mantenute, la vecchia cartella resta invariata e non
viene scansionata.
Esempio:
</p>
<pre>
dry_run = true
confirm_delete = true
default_view = "likely"
language = "it"
appimage_dirs = ["~/Programmi"]
whitelist = ["steam", "wine"]
blacklist = []
</pre>
<ul>
<li><code>default_view</code> - livello di visualizzazione all'avvio del programma:
    <code>"confirmed"</code> (solo accertati), <code>"likely"</code> (accertati +
    probabili, predefinito) o <code>"all"</code>. La scelta nel programma
    vale per la sessione in corso.</li>
<li><code>language</code> - lingua dell'interfaccia:
    <code>"de"</code>, <code>"en"</code>, <code>"fr"</code>, <code>"it"</code>,
    <code>"es"</code> o <code>"pt_BR"</code>. Si imposta nel menu
    <i>Lingua</i> e viene salvata automaticamente.</li>
<li><code>appimage_dirs</code> - cartelle aggiuntive in cui si trovano i tuoi file
    AppImage, per esempio <code>["~/Programmi"]</code>. Le cartelle predefinite
    (vedi <a href="#erkennung">Riconoscimento</a>) vengono sempre esaminate.</li>
<li><code>min_delete_score</code> / <code>max_delete_score</code> - provengono dal
    precedente cursore del punteggio e non vengono più usati; i vecchi file con queste
    righe continuano a funzionare.</li>
<li><code>whitelist</code> - nomi che non vengono mai eliminati. Viene riempita anche da
    «Proteggi» nel menu del clic destro.</li>
<li><code>blacklist</code> - nomi che possono essere eliminati indipendentemente dal
    livello di visualizzazione.</li>
<li><code>dry_run</code> e <code>confirm_delete</code> sono opzioni di sicurezza
    della configurazione.</li>
</ul>
<p>
I valori al di fuori di 0-100 (per esempio da una vecchia versione) vengono reimpostati automaticamente ai
valori predefiniti al caricamento.
</p>

<a name="konsole"></a>
<h2>Modalità console</h2>
<p>Senza argomenti, <code>python orphan_detector.py</code> avvia l'interfaccia
grafica. Per script e test esistono inoltre modalità console pure che
non eliminano nulla:</p>
<ul>
<li><code>python orphan_detector.py --report</code> - rapporto di testo con riepilogo
    (numero per livello) e le prime 20 voci con livello, punteggio e motivazione.</li>
<li><code>python orphan_detector.py --json</code> - tutti i risultati come JSON.</li>
<li><code>--limit N</code> - limita l'output ai primi N risultati.</li>
<li><code>python orphan_detector.py --verify ~/.config/foo</code> - verifica una
    singola cartella a fondo (come <b>Verifica...</b> nella GUI) e restituisce il
    risultato come testo.</li>
<li><code>python orphan_detector.py --version</code> - mostra il numero di versione.</li>
</ul>

<a name="grenzen"></a>
<h2>Limiti e avvertenze</h2>
<ul>
<li><b>È un'euristica.</b> Il punteggio si basa sui nomi, sul log dei pacchetti e
    sulla data di modifica, non sul contenuto. Un punteggio alto significa «nulla
    di installato corrisponde al nome» - non «poco importante». I programmi
    che salvano i dati con un nome insolito possono essere valutati erroneamente
    in alto.</li>
<li><b>Non installato non significa inutile.</b> I programmi installati manualmente o
    compilati da sé che non compaiono in alcun gestore di pacchetti né nel
    <code>PATH</code> non vengono riconosciuti come installati. Gli AppImage vengono trovati solo se
    il file si trova in una delle cartelle esaminate (vedi <code>appimage_dirs</code>).
    I dati di altri programmi compaiono altrimenti come «orfani».</li>
<li><b>Fonti riconosciute:</b> il gestore di pacchetti della distribuzione (pacman, dpkg o rpm), Flatpak, Snap, file AppImage,
    voci desktop e <code>PATH</code>. Altri sistemi di pacchetti (per esempio cache degli
    helper AUR, Nix, Homebrew) non vengono considerati separatamente, finché i loro
    programmi non sono visibili tramite voci desktop o <code>PATH</code>.</li>
<li><b>Distribuzioni supportate:</b> Arch (anche Manjaro, EndeavourOS, CachyOS ...), Debian (anche Ubuntu, Linux Mint, Pop!_OS ...), Fedora (anche RHEL, Rocky, AlmaLinux ...) e openSUSE/SLES. La famiglia viene rilevata da <code>/etc/os-release</code> e determina la richiesta dei pacchetti (<code>pacman</code>, <code>dpkg</code>, <code>rpm</code>), il log dei pacchetti e le fonti della ricerca online (Arch/AUR o Repology). Su altre distribuzioni (ad esempio NixOS o Void) non esiste un elenco di pacchetti: contano solo Flatpak, Snap, voci del desktop e <code>PATH</code>, e il punteggio è meno significativo. I formati di log di Fedora (dnf) e openSUSE (zypp) sono stati provati solo in modo limitato; se un log non è leggibile, il programma prosegue senza questa prova.</li>
<li><b>Solo il livello più alto</b> delle cartelle di scansione viene valutato. Per
    <code>~/.var/app</code> e <code>~/snap</code> è una cartella per app;
    le loro sottocartelle non vengono considerate singolarmente.</li>
<li><b>Dati e salvataggi di giochi:</b> controlla le voci della categoria <i>data</i> con particolare
    cura prima di eliminare - vi si trovano spesso cose che non si possono
    ricreare.</li>
<li><b>Log dei pacchetti:</b> conosce solo i pacchetti installati tramite il gestore di pacchetti,
    e solo fin dove risale il log (se è stato cancellato o
    ruotato, mancano le disinstallazioni più vecchie). Un pacchetto che è stato solo <i>rinominato</i>
    vi compare come «rimosso» - per questo il programma non alza il punteggio per
    nomi molto simili.</li>
<li><b>Verifica...</b> è un aiuto alla decisione: anche con la valutazione «Indica
    fortemente un residuo», in caso di dubbio guarda il contenuto.</li>
<li><b>Prima di eliminare</b> controlla sempre l'elenco nella finestra di conferma. In caso
    di dubbio: prima proteggi, decidi più tardi - oppure elimina e annulla con
    il ripristino.</li>
</ul>

<a name="pakete"></a>
<h2>Pacchetti orfani</h2>
<p>Oltre alla ricerca nella directory home, il programma può trovare e rimuovere i
<b>pacchetti orfani</b>: pacchetti installati come dipendenza che nulla richiede più.
Si apre da <i>Pacchetti orfani...</i> o con il pulsante omonimo. Disponibile
solo sulle distribuzioni che usano pacman.</p>
<p>Poiché la rimozione dei pacchetti richiede i diritti di amministratore e non si può
annullare tramite un cestino, valgono regole più severe:</p>
<ol>
<li><b>Due livelli.</b> <i>Orfano sicuro</i>: nulla richiede il pacchetto, nemmeno come
    opzione. <i>Richiesto solo come opzione</i>: un programma installato lo usa per una
    funzione aggiuntiva (p. es. il supporto GPU). Questi pacchetti sono nascosti, mai
    preselezionati e vanno mostrati deliberatamente. I pacchetti esterni (AUR) sono
    contrassegnati e non preselezionati.</li>
<li><b>Controllo dettagliato.</b> Alla selezione il programma mostra descrizione,
    dimensione, motivo dell'installazione e chi richiede il pacchetto o lo usa come opzione.</li>
<li><b>A cascata (opzione).</b> Per impostazione predefinita viene rimosso esattamente ciò che è spuntato. Con «Rimuovi anche le dipendenze non più necessarie» se ne vanno anche le dipendenze che poi nulla richiede <i>strettamente</i> - l'uso opzionale non conta, quindi può sparire un intero stack (p. es. ROCm). La simulazione lo mostra prima.</li>
<li><b>Simulazione.</b> Prima della rimozione calcola cosa scomparirebbe <i>davvero</i>,
    comprese le dipendenze che diventano inutili. Se fosse coinvolto un pacchetto
    installato esplicitamente o del nucleo del sistema, la rimozione viene rifiutata.</li>
<li><b>Conferma.</b> Vedi l'elenco, gli avvisi e il comando esatto e devi confermare
    esplicitamente.</li>
<li><b>Salvataggio e ripristino.</b> L'elenco viene salvato prima
    (<code>~/.local/state/orphan-detector/removed-packages/</code>). <i>Ripristina...</i>
    reinstalla i pacchetti, contrassegnati come dipendenze; quelli esterni solo se il file è
    ancora nella cache dei pacchetti.</li>
<li><b>Verifica finale.</b> Poi il programma controlla che i pacchetti siano davvero spariti
    e propone una nuova scansione per trovare i resti nella directory home.</li>
</ol>
<p>Per guardare soltanto, senza modificare nulla: <code>orphan_detector.py --packages</code>.</p>

<a name="faq"></a>
<h2>Domande frequenti</h2>
<p><b>Perché dopo la scansione la tabella mostra solo poche voci?</b><br>
Per impostazione predefinita sono visibili «Accertati + probabili». Scegli in alto sotto
<b>Mostra</b> «Tutti i candidati» per vedere anche le voci incerte. La
barra di stato indica il numero di voci per livello. Attenzione: la scelta vale anche
per l'eliminazione - con «Tutti i candidati» dovresti controllare ogni voce con
particolare cura.</p>

<p><b>Posso eliminare «Orfano accertato» senza preoccupazioni?</b><br>
È il livello più sicuro, ma non una garanzia. «Orfano» significa solo: non appartiene più ad
alcun programma installato. La cartella può comunque contenere dati che
vuoi conservare - soprattutto in <i>data</i>. Il cestino permette di
correggere gli errori.</p>

<p><b>Perché una voce è «Incerto»?</b><br>
Il campo dei dettagli ne indica i motivi: per esempio modificato negli ultimi 30 giorni,
in esecuzione, una voce di avvio automatico punta a un programma
esistente oppure il nome è molto simile a un pacchetto installato. Con
<b>Verifica...</b> puoi esaminarlo più da vicino.</p>

<p><b>Un programma che uso compare come «orfano». Cosa fare?</b><br>
Clic destro → «Proteggi». Il nome finisce nella lista bianca e non viene mai più
proposto per l'eliminazione.</p>

<p><b>Manca nell'elenco una cartella di un programma disinstallato.</b><br>
Allora il programma ha trovato una corrispondenza certa, per esempio perché esiste un pacchetto con nome
simile, una voce desktop o un file nel <code>PATH</code>,
oppure il nome compare come parte di un nome installato. Tali
voci vengono nascoste di proposito per non proporre nulla di importante.</p>

<p><b>L'eliminazione è definitiva?</b><br>
No. Tutto finisce prima nel cestino e può essere recuperato tramite
«Cestino / Ripristina» finché non svuoti il cestino.</p>

<p><b>La scansione dura a lungo.</b><br>
Per ogni voce la dimensione viene calcolata ricorsivamente. Con cartelle molto grandi
(per esempio cache con molti file) può richiedere tempo. La scansione viene eseguita in
background, l'interfaccia resta utilizzabile.</p>

<p><b>Dove vedo perché una voce è stata valutata così?</b><br>
Nel campo dei dettagli a destra (sezione «Motivazione»), dopo aver cliccato sulla voce nella
tabella.</p>

<p><b>Come posso verificare un risultato?</b><br>
Seleziona la voce e clicca su <b>Verifica voce...</b> (oppure clic destro →
Verifica...). Il programma interroga quindi pacchetti, log dei pacchetti, processi in esecuzione,
contenuto della cartella e riferimenti nei file di configurazione e fornisce una
valutazione. Dettagli nella sezione <a href="#pruefen">Verificare le voci</a>.</p>

<p><b>Perché una voce riporta «modificato di recente» e il punteggio è
più basso del previsto?</b><br>
In quella cartella è stato scritto un file poco tempo fa. Ciò depone per un
utilizzo attuale e abbassa il punteggio. Se il pacchetto è stato disinstallato secondo il log dei pacchetti
in precedenza e la cartella non è stata modificata dopo, la
detrazione non si applica.</p>

<p><b>Come cambio la lingua?</b><br>
Menu <i>Lingua</i>. La modifica si applica subito e viene
memorizzata.</p>

<p><b>Il mio programma AppImage compare come «orfano».</b><br>
Il programma trova i file AppImage solo nelle cartelle consuete. Se il tuo file si trova
altrove, aggiungi la cartella in <code>appimage_dirs</code> nel
<a href="#config">file di configurazione</a> - oppure proteggi la voce con
clic destro → «Proteggi».</p>

<p><b>Perché il programma mostra cartelle di <code>~/.var/app</code> o <code>~/snap</code>?</b><br>
Lì si trovano i dati delle app Flatpak e dei pacchetti Snap. Se l'app viene
disinstallata, la cartella spesso rimane. La categoria si chiama <i>flatpak</i>
o <i>snap</i>; possono contenere dati utente, perciò il programma avverte durante
l'eliminazione.</p>
"""
