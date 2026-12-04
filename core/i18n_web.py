"""
core/i18n_web.py

Übersetzungen der Internetabfrage (core/webinfo.py, WebInfoDialog in ui/gui.py).
Wird von core/i18n.py eingebunden. Reihenfolge: en, fr, it, es, pt_BR
"""


def _e(en, fr, it, es, pt):
    return {"en": en, "fr": fr, "it": it, "es": es, "pt_BR": pt}


WEB_T = {

    "Im Internet nachschlagen": _e(
        "Look up online", "Rechercher sur Internet", "Cerca su Internet",
        "Buscar en Internet", "Pesquisar na internet"),
    "Im Internet nachschlagen...": _e(
        "Look up online...", "Rechercher sur Internet...", "Cerca su Internet...",
        "Buscar en Internet...", "Pesquisar na internet..."),
    "Fragt Paket-Repositories, PyPI und npm nach diesem Namen und zeigt, was das Programm ist (es wird nur der Ordnername übertragen)": _e(
        "Queries package repositories, PyPI and npm for this name and shows what the program is (only the folder name is sent)",
        "Interroge les dépôts de paquets, PyPI et npm pour ce nom et montre de quel programme il s'agit (seul le nom du dossier est transmis)",
        "Interroga i repository di pacchetti, PyPI e npm per questo nome e mostra di che programma si tratta (viene trasmesso solo il nome della cartella)",
        "Consulta los repositorios de paquetes, PyPI y npm con este nombre y muestra qué programa es (solo se envía el nombre de la carpeta)",
        "Consulta os repositórios de pacotes, PyPI e npm com este nome e mostra que programa é (apenas o nome da pasta é enviado)"),
    "Fragt Paket-Repositories, PyPI und npm nach dem Namen des markierten Eintrags und zeigt, was das Programm ist (es wird nur der Ordnername übertragen)": _e(
        "Queries package repositories, PyPI and npm for the name of the selected entry and shows what the program is (only the folder name is sent)",
        "Interroge les dépôts de paquets, PyPI et npm pour le nom de l'entrée sélectionnée et montre de quel programme il s'agit (seul le nom du dossier est transmis)",
        "Interroga i repository di pacchetti, PyPI e npm per il nome della voce selezionata e mostra di che programma si tratta (viene trasmesso solo il nome della cartella)",
        "Consulta los repositorios de paquetes, PyPI y npm con el nombre de la entrada seleccionada y muestra qué programa es (solo se envía el nombre de la carpeta)",
        "Consulta os repositórios de pacotes, PyPI e npm com o nome da entrada selecionada e mostra que programa é (apenas o nome da pasta é enviado)"),
    "Übertragen wird nur der Ordnername - keine Pfade und keine Inhalte.": _e(
        "Only the folder name is sent - no paths and no contents.",
        "Seul le nom du dossier est transmis - ni chemins ni contenus.",
        "Viene trasmesso solo il nome della cartella - nessun percorso e nessun contenuto.",
        "Solo se envía el nombre de la carpeta - ni rutas ni contenidos.",
        "Apenas o nome da pasta é enviado - sem caminhos e sem conteúdos."),
    "Websuche im Browser": _e(
        "Web search in browser", "Recherche web dans le navigateur", "Ricerca web nel browser",
        "Búsqueda web en el navegador", "Pesquisa na web no navegador"),
    "Öffnet eine Websuche zu diesem Namen im Standardbrowser": _e(
        "Opens a web search for this name in the default browser",
        "Ouvre une recherche web pour ce nom dans le navigateur par défaut",
        "Apre una ricerca web per questo nome nel browser predefinito",
        "Abre una búsqueda web con este nombre en el navegador predeterminado",
        "Abre uma pesquisa na web com este nome no navegador padrão"),
    "Keine Internetverbindung oder Dienste nicht erreichbar.": _e(
        "No internet connection or services unreachable.",
        "Pas de connexion Internet ou services injoignables.",
        "Nessuna connessione a Internet o servizi non raggiungibili.",
        "Sin conexión a Internet o servicios inaccesibles.",
        "Sem conexão com a internet ou serviços inacessíveis."),
    "Das heißt nicht, dass der Ordner unwichtig ist - vielleicht stammt er von einem Programm mit anderem Paketnamen oder von einer Website/einem Spiel. Versuche die Websuche.": _e(
        "That does not mean the folder is unimportant - it may come from a program with a different package name, or from a website/game. Try the web search.",
        "Cela ne signifie pas que le dossier est sans importance - il peut provenir d'un programme dont le paquet porte un autre nom, ou d'un site web/jeu. Essayez la recherche web.",
        "Ciò non significa che la cartella sia irrilevante - potrebbe provenire da un programma con un altro nome di pacchetto o da un sito web/gioco. Prova la ricerca web.",
        "Eso no significa que la carpeta sea irrelevante - puede proceder de un programa con otro nombre de paquete o de un sitio web/juego. Prueba la búsqueda web.",
        "Isso não significa que a pasta seja irrelevante - pode vir de um programa com outro nome de pacote ou de um site/jogo. Tente a pesquisa na web."),
    "Genau passender Name gefunden:": _e(
        "Exactly matching name found:", "Nom correspondant exactement trouvé :",
        "Trovato nome esattamente corrispondente:", "Se encontró un nombre que coincide exactamente:",
        "Nome exatamente correspondente encontrado:"),
    "Kein Paket mit genau diesem Namen, aber ähnlich benannte Pakete:": _e(
        "No package with exactly this name, but similarly named packages:",
        "Aucun paquet portant exactement ce nom, mais des paquets aux noms similaires :",
        "Nessun pacchetto con esattamente questo nome, ma pacchetti con nomi simili:",
        "Ningún paquete con exactamente este nombre, pero sí paquetes con nombres parecidos:",
        "Nenhum pacote com exatamente este nome, mas pacotes com nomes parecidos:"),
    "Offizielle Arch-Repos": _e(
        "Official Arch repos", "Dépôts officiels d'Arch", "Repository ufficiali di Arch",
        "Repositorios oficiales de Arch", "Repositórios oficiais do Arch"),
    "Projektseite": _e("Project page", "Page du projet", "Pagina del progetto",
                       "Página del proyecto", "Página do projeto"),
    "Paketseite": _e("Package page", "Page du paquet", "Pagina del pacchetto",
                     "Página del paquete", "Página do pacote"),
    "Nicht alle Quellen waren erreichbar:": _e(
        "Not all sources were reachable:", "Toutes les sources n'étaient pas joignables :",
        "Non tutte le fonti erano raggiungibili:", "No todas las fuentes estaban accesibles:",
        "Nem todas as fontes estavam acessíveis:"),
    "Hinweis: Ein gleichnamiges Paket beweist nicht, dass dieser Ordner zu ihm gehört. Im Zweifel: Ordner ansehen und schützen statt löschen.": _e(
        "Note: A package of the same name does not prove that this folder belongs to it. When in doubt: look at the folder and protect it instead of deleting.",
        "Remarque : un paquet du même nom ne prouve pas que ce dossier lui appartient. En cas de doute : regardez le dossier et protégez-le plutôt que de le supprimer.",
        "Nota: un pacchetto con lo stesso nome non dimostra che questa cartella gli appartenga. Nel dubbio: guarda la cartella e proteggila invece di eliminarla.",
        "Nota: un paquete con el mismo nombre no demuestra que esta carpeta le pertenezca. En caso de duda: mira la carpeta y protégela en lugar de eliminarla.",
        "Nota: um pacote com o mesmo nome não prova que esta pasta pertence a ele. Na dúvida: veja a pasta e proteja-a em vez de excluí-la."),

    "Python-Pakete (PyPI)": _e("Python packages (PyPI)", "Paquets Python (PyPI)", "Pacchetti Python (PyPI)",
                               "Paquetes de Python (PyPI)", "Pacotes Python (PyPI)"),
    "JavaScript-Pakete (npm)": _e("JavaScript packages (npm)", "Paquets JavaScript (npm)", "Pacchetti JavaScript (npm)",
                                  "Paquetes de JavaScript (npm)", "Pacotes JavaScript (npm)"),
    "Kein Paket mit diesem Namen in den Paket-Repositories, auf PyPI oder npm gefunden.": _e(
        "No package with this name found in the package repositories, on PyPI or npm.",
        "Aucun paquet de ce nom trouvé dans les dépôts de paquets, sur PyPI ou npm.",
        "Nessun pacchetto con questo nome trovato nei repository di pacchetti, su PyPI o npm.",
        "No se encontró ningún paquete con este nombre en los repositorios de paquetes, en PyPI ni en npm.",
        "Nenhum pacote com este nome encontrado nos repositórios de pacotes, no PyPI nem no npm."),
    "Frage Paket-Repositories, PyPI und npm ab...": _e(
        "Querying package repositories, PyPI and npm...",
        "Interrogation des dépôts de paquets, de PyPI et de npm...",
        "Interrogazione dei repository di pacchetti, di PyPI e npm...",
        "Consultando repositorios de paquetes, PyPI y npm...",
        "Consultando repositórios de pacotes, PyPI e npm..."),
    "Gesucht wurde nach:": _e("Searched for:", "Termes recherchés :", "Termini cercati:",
                              "Se buscó:", "Termos pesquisados:"),
    "Suchbegriff": _e("Search term", "Terme de recherche", "Termine di ricerca",
                      "Término de búsqueda", "Termo de pesquisa"),
    "Websuche im Browser (Link anklicken):": _e(
        "Web search in browser (click a link):", "Recherche web dans le navigateur (cliquez sur un lien) :",
        "Ricerca web nel browser (clicca su un link):", "Búsqueda web en el navegador (haz clic en un enlace):",
        "Pesquisa na web no navegador (clique em um link):"),

    "&Protokoll-Ordner öffnen": _e("Open &log folder", "Ouvrir le dossier du &journal", "Apri la cartella del &registro",
                                   "Abrir carpeta del &registro", "Abrir pasta do &registro"),
    "Öffnet den Ordner mit der Logdatei (hilfreich bei der Fehlersuche)": _e(
        "Opens the folder containing the log file (useful for troubleshooting)",
        "Ouvre le dossier contenant le fichier journal (utile pour le dépannage)",
        "Apre la cartella con il file di registro (utile per la risoluzione dei problemi)",
        "Abre la carpeta con el archivo de registro (útil para solucionar problemas)",
        "Abre a pasta com o arquivo de registro (útil para solucionar problemas)"),
    "Paket-Repositories der Distributionen (Repology)": _e(
        "Distribution package repositories (Repology)",
        "Dépôts de paquets des distributions (Repology)",
        "Repository di pacchetti delle distribuzioni (Repology)",
        "Repositorios de paquetes de las distribuciones (Repology)",
        "Repositórios de pacotes das distribuições (Repology)"),
}
