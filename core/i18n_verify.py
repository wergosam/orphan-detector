"""
core/i18n_verify.py

Übersetzungen der Texte aus core/verify.py (Einzelprüfung "Prüfen...").
Wird von core/i18n.py eingebunden. Reihenfolge: en, fr, it, es, pt_BR
"""


def _e(en, fr, it, es, pt):
    return {"en": en, "fr": fr, "it": it, "es": es, "pt_BR": pt}


VERIFY_T = {

    # ---------- Zeitangaben ----------
    "heute": _e("today", "aujourd'hui", "oggi", "hoy", "hoje"),
    "gestern": _e("yesterday", "hier", "ieri", "ayer", "ontem"),
    "vor {n} Tagen": _e("{n} days ago", "il y a {n} jours", "{n} giorni fa", "hace {n} días", "há {n} dias"),
    "vor {n} Monat": _e("{n} month ago", "il y a {n} mois", "{n} mese fa", "hace {n} mes", "há {n} mês"),
    "vor {n} Monaten": _e("{n} months ago", "il y a {n} mois", "{n} mesi fa", "hace {n} meses", "há {n} meses"),
    "vor {n} Jahr": _e("{n} year ago", "il y a {n} an", "{n} anno fa", "hace {n} año", "há {n} ano"),
    "vor {n} Jahren": _e("{n} years ago", "il y a {n} ans", "{n} anni fa", "hace {n} años", "há {n} anos"),

    # ---------- Pakete ----------
    "Paketverwaltung nicht verfügbar": _e(
        "Package manager not available", "Gestionnaire de paquets non disponible",
        "Gestore di pacchetti non disponibile", "Gestor de paquetes no disponible",
        "Gerenciador de pacotes não disponível"),
    "Die Paketliste der Distribution ({tool}) konnte nicht gelesen werden oder ist leer (nicht unterstützte Distribution?).": _e(
        "The distribution's package list ({tool}) could not be read or is empty (unsupported distribution?).",
        "La liste des paquets de la distribution ({tool}) n'a pas pu être lue ou est vide (distribution non prise en charge ?).",
        "L'elenco dei pacchetti della distribuzione ({tool}) non può essere letto o è vuoto (distribuzione non supportata?).",
        "No se pudo leer la lista de paquetes de la distribución ({tool}) o está vacía (¿distribución no compatible?).",
        "A lista de pacotes da distribuição ({tool}) não pôde ser lida ou está vazia (distribuição não suportada?)."),
    "Installiertes Paket mit diesem Namen": _e("Installed package with this name", "Paquet installé portant ce nom",
                                               "Pacchetto installato con questo nome", "Paquete instalado con este nombre",
                                               "Pacote instalado com este nome"),
    "Ähnlich benannte installierte Pakete": _e("Installed packages with similar names", "Paquets installés aux noms similaires",
                                               "Pacchetti installati con nomi simili", "Paquetes instalados con nombres parecidos",
                                               "Pacotes instalados com nomes parecidos"),
    "{shown} - der Ordner könnte zu einem davon gehören.": _e(
        "{shown} - the folder might belong to one of them.",
        "{shown} - le dossier pourrait appartenir à l'un d'eux.",
        "{shown} - la cartella potrebbe appartenere a uno di essi.",
        "{shown} - la carpeta podría pertenecer a uno de ellos.",
        "{shown} - a pasta pode pertencer a um deles."),
    "Kein installiertes Paket mit diesem oder ähnlichem Namen": _e(
        "No installed package with this or a similar name",
        "Aucun paquet installé portant ce nom ou un nom similaire",
        "Nessun pacchetto installato con questo nome o simile",
        "Ningún paquete instalado con este nombre ni uno parecido",
        "Nenhum pacote instalado com este nome ou parecido"),
    "Flatpak-App installiert": _e("Flatpak app installed", "Application Flatpak installée", "App Flatpak installata",
                                  "Aplicación Flatpak instalada", "Aplicativo Flatpak instalado"),
    "Snap-Paket installiert": _e("Snap package installed", "Paquet Snap installé", "Pacchetto Snap installato",
                                 "Paquete Snap instalado", "Pacote Snap instalado"),
    "Ausführbares Programm im PATH": _e("Executable program in PATH", "Programme exécutable dans le PATH",
                                        "Programma eseguibile nel PATH", "Programa ejecutable en el PATH",
                                        "Programa executável no PATH"),
    "Desktop-Eintrag (Startmenü) vorhanden": _e("Desktop entry (start menu) present", "Entrée de bureau (menu de démarrage) présente",
                                                "Voce desktop (menu di avvio) presente", "Entrada de escritorio (menú de inicio) presente",
                                                "Entrada de desktop (menu iniciar) presente"),
    "Ähnlich benannter Desktop-Eintrag": _e("Desktop entry with a similar name", "Entrée de bureau au nom similaire",
                                            "Voce desktop con nome simile", "Entrada de escritorio con nombre parecido",
                                            "Entrada de desktop com nome parecido"),

    # ---------- {log} ----------
    "{log} nicht lesbar": _e("{log} not readable", "{log} illisible", "{log} non leggibile",
                                  "{log} no legible", "{log} ilegível"),
    "{path} wurde nicht gefunden oder ist nicht lesbar.": _e(
        "{path} was not found or is not readable.",
        "{path} est introuvable ou illisible.",
        "{path} non è stato trovato o non è leggibile.",
        "{path} no se encontró o no es legible.",
        "{path} não foi encontrado ou não pode ser lido."),
    "Im {log} kein Paket dieses Namens": _e("No package of this name in the {log}",
                                                 "Aucun paquet de ce nom dans le {log}",
                                                 "Nessun pacchetto con questo nome nel {log}",
                                                 "Ningún paquete con este nombre en el {log}",
                                                 "Nenhum pacote com este nome no {log}"),
    "Das Programm wurde entweder nie über die Paketverwaltung installiert oder das Log reicht nicht so weit zurück.": _e(
        "The program was either never installed via the package manager or the log does not go back that far.",
        "Soit le programme n'a jamais été installé via le gestionnaire de paquets, soit le journal ne remonte pas aussi loin.",
        "Il programma non è mai stato installato tramite il gestore di pacchetti oppure il log non risale così indietro.",
        "O bien el programa nunca se instaló con el gestor de paquetes o bien el registro no llega tan atrás.",
        "Ou o programa nunca foi instalado pelo gerenciador de pacotes ou o log não retroage tanto."),
    "Erste Installation: {date} ({package})": _e("First installation: {date} ({package})",
                                                 "Première installation : {date} ({package})",
                                                 "Prima installazione: {date} ({package})",
                                                 "Primera instalación: {date} ({package})",
                                                 "Primeira instalação: {date} ({package})"),
    "Letztes Ereignis: {action} am {date} ({package})": _e("Last event: {action} on {date} ({package})",
                                                           "Dernier événement : {action} le {date} ({package})",
                                                           "Ultimo evento: {action} il {date} ({package})",
                                                           "Último evento: {action} el {date} ({package})",
                                                           "Último evento: {action} em {date} ({package})"),
    "Laut {log} am {date} deinstalliert": _e("Uninstalled on {date} according to the {log}",
                                                  "Désinstallé le {date} d'après le {log}",
                                                  "Disinstallato il {date} secondo il {log}",
                                                  "Desinstalado el {date} según el {log}",
                                                  "Desinstalado em {date} de acordo com o {log}"),
    "Das Paket ist heute nicht mehr installiert.": _e("The package is no longer installed today.",
                                                      "Le paquet n'est plus installé aujourd'hui.",
                                                      "Il pacchetto oggi non è più installato.",
                                                      "El paquete ya no está instalado hoy.",
                                                      "O pacote não está mais instalado hoje."),
    "Paket im {log} gefunden": _e("Package found in the {log}", "Paquet trouvé dans le {log}",
                                       "Pacchetto trovato nel {log}", "Paquete encontrado en el {log}",
                                       "Pacote encontrado no {log}"),

    # ---------- Ordnerinhalt ----------
    "Ordner ist leer oder nicht lesbar": _e("Folder is empty or not readable", "Le dossier est vide ou illisible",
                                            "La cartella è vuota o non leggibile", "La carpeta está vacía o no es legible",
                                            "A pasta está vazia ou não pode ser lida"),
    "{files} Dateien, {size}": _e("{files} files, {size}", "{files} fichiers, {size}", "{files} file, {size}",
                                  "{files} archivos, {size}", "{files} arquivos, {size}"),
    " (Prüfung nach Limit abgebrochen - Werte unvollständig)": _e(
        " (check stopped at the limit - values incomplete)",
        " (vérification interrompue à la limite - valeurs incomplètes)",
        " (verifica interrotta al limite - valori incompleti)",
        " (comprobación detenida en el límite - valores incompletos)",
        " (verificação interrompida no limite - valores incompletos)"),
    "Inhalt": _e("Contents", "Contenu", "Contenuto", "Contenido", "Conteúdo"),
    "Größte Einträge": _e("Largest entries", "Plus grosses entrées", "Voci più grandi", "Entradas más grandes",
                          "Maiores entradas"),
    "Neueste Datei: {name}": _e("Newest file: {name}", "Fichier le plus récent : {name}", "File più recente: {name}",
                                "Archivo más reciente: {name}", "Arquivo mais recente: {name}"),
    "Kürzlich verändert": _e("Recently modified", "Modifié récemment", "Modificato di recente",
                             "Modificado recientemente", "Modificado recentemente"),
    "Seit mehr als einem halben Jahr unverändert": _e("Unchanged for more than half a year",
                                                      "Inchangé depuis plus de six mois",
                                                      "Non modificato da più di sei mesi",
                                                      "Sin cambios desde hace más de medio año",
                                                      "Sem alterações há mais de meio ano"),

    # ---------- Verweise ----------
    "{missing} von {total} in den Dateien genannten Systempfaden existieren nicht mehr": _e(
        "{missing} of {total} system paths named in the files no longer exist",
        "{missing} des {total} chemins système cités dans les fichiers n'existent plus",
        "{missing} dei {total} percorsi di sistema citati nei file non esistono più",
        "{missing} de las {total} rutas del sistema citadas en los archivos ya no existen",
        "{missing} dos {total} caminhos do sistema citados nos arquivos não existem mais"),
    "Dateien nennen {n} Systempfade - alle vorhanden": _e("Files name {n} system paths - all present",
                                                          "Les fichiers citent {n} chemins système - tous présents",
                                                          "I file citano {n} percorsi di sistema - tutti presenti",
                                                          "Los archivos citan {n} rutas del sistema - todas existen",
                                                          "Os arquivos citam {n} caminhos do sistema - todos existem"),
    "Das ist neutral: Vorhandene Systempfade sagen nichts darüber, ob das Programm selbst noch installiert ist.": _e(
        "This is neutral: existing system paths say nothing about whether the program itself is still installed.",
        "Ceci est neutre : des chemins système existants ne disent rien sur la présence du programme lui-même.",
        "È un dato neutro: percorsi di sistema esistenti non dicono nulla sul fatto che il programma sia ancora installato.",
        "Esto es neutral: las rutas del sistema existentes no dicen nada sobre si el programa sigue instalado.",
        "Isso é neutro: caminhos do sistema existentes não dizem nada sobre o programa ainda estar instalado."),

    # ---------- Prozesse ----------
    "Prozessname {comm}": _e("Process name {comm}", "Nom du processus {comm}", "Nome del processo {comm}",
                             "Nombre del proceso {comm}", "Nome do processo {comm}"),
    "Programm {exe}": _e("Program {exe}", "Programme {exe}", "Programma {exe}", "Programa {exe}", "Programa {exe}"),
    "Arbeitsordner {cwd}": _e("Working folder {cwd}", "Dossier de travail {cwd}", "Cartella di lavoro {cwd}",
                              "Carpeta de trabajo {cwd}", "Pasta de trabalho {cwd}"),
    "hat Datei offen: {target}": _e("has file open: {target}", "a un fichier ouvert : {target}",
                                    "ha un file aperto: {target}", "tiene un archivo abierto: {target}",
                                    "tem arquivo aberto: {target}"),
    "Wird gerade von einem laufenden Prozess benutzt": _e("Currently used by a running process",
                                                          "Actuellement utilisé par un processus en cours",
                                                          "Attualmente usato da un processo in esecuzione",
                                                          "En uso por un proceso en ejecución",
                                                          "Em uso por um processo em execução"),

    # ---------- Gesamteinschätzung ----------
    "Eher behalten: Es gibt Belege, dass der Eintrag noch zu einem installierten oder laufenden Programm gehört.": _e(
        "Rather keep: there is evidence that the entry still belongs to an installed or running program.",
        "Plutôt à conserver : des éléments indiquent que l'entrée appartient encore à un programme installé ou en cours d'exécution.",
        "Meglio tenere: ci sono prove che la voce appartenga ancora a un programma installato o in esecuzione.",
        "Mejor conservar: hay pruebas de que la entrada aún pertenece a un programa instalado o en ejecución.",
        "Melhor manter: há provas de que a entrada ainda pertence a um programa instalado ou em execução."),
    "Spricht stark für einen Überrest: Es gibt konkrete Belege für eine Deinstallation oder fehlende Systempfade, und nichts deutet auf aktuelle Nutzung hin.": _e(
        "Strongly suggests a leftover: there is concrete evidence of an uninstallation or missing system paths, and nothing points to current use.",
        "Indique fortement un reste : il existe des preuves concrètes d'une désinstallation ou de chemins système manquants, et rien n'indique une utilisation actuelle.",
        "Indica fortemente un residuo: ci sono prove concrete di una disinstallazione o di percorsi di sistema mancanti e nulla indica un uso attuale.",
        "Indica con fuerza un resto: hay pruebas concretas de una desinstalación o de rutas del sistema inexistentes, y nada apunta a un uso actual.",
        "Indica fortemente um resquício: há provas concretas de uma desinstalação ou de caminhos do sistema ausentes, e nada aponta para uso atual."),
    "Gemischt: Belege für einen Überrest, aber auch Hinweise auf aktuelle Nutzung (zum Beispiel nach der Deinstallation oder kürzlich verändert). Inhalt vor dem Löschen ansehen.": _e(
        "Mixed: evidence of a leftover, but also signs of current use (for example modified after the uninstallation or recently). Look at the contents before deleting.",
        "Mitigé : des preuves d'un reste, mais aussi des signes d'utilisation actuelle (par exemple modifié après la désinstallation ou récemment). Consultez le contenu avant de supprimer.",
        "Misto: prove di un residuo, ma anche segni di uso attuale (ad esempio modificato dopo la disinstallazione o di recente). Guarda il contenuto prima di eliminare.",
        "Mixto: pruebas de un resto, pero también indicios de uso actual (por ejemplo modificado tras la desinstalación o recientemente). Mire el contenido antes de eliminar.",
        "Misto: provas de um resquício, mas também sinais de uso atual (por exemplo modificado após a desinstalação ou recentemente). Veja o conteúdo antes de excluir."),
    "Spricht eher für einen Überrest, aber nur durch schwache Hinweise (kein passendes Paket, lange unverändert). Inhalt vor dem Löschen ansehen.": _e(
        "Rather suggests a leftover, but only through weak signs (no matching package, unchanged for a long time). Look at the contents before deleting.",
        "Plutôt un reste, mais seulement par de faibles indices (aucun paquet correspondant, inchangé depuis longtemps). Consultez le contenu avant de supprimer.",
        "Indica piuttosto un residuo, ma solo con indizi deboli (nessun pacchetto corrispondente, non modificato da tempo). Guarda il contenuto prima di eliminare.",
        "Apunta más bien a un resto, pero solo con indicios débiles (ningún paquete coincidente, sin cambios desde hace mucho). Mire el contenido antes de eliminar.",
        "Indica mais um resquício, mas só por sinais fracos (nenhum pacote correspondente, sem alterações há muito tempo). Veja o conteúdo antes de excluir."),
    "Unklar: Die automatischen Prüfungen ergeben kein eindeutiges Bild. Sieh dir den Inhalt an, bevor du etwas löschst.": _e(
        "Unclear: the automatic checks give no clear picture. Look at the contents before you delete anything.",
        "Incertain : les vérifications automatiques ne donnent pas d'image claire. Consultez le contenu avant de supprimer quoi que ce soit.",
        "Incerto: le verifiche automatiche non danno un quadro chiaro. Guarda il contenuto prima di eliminare qualcosa.",
        "Poco claro: las comprobaciones automáticas no dan una imagen clara. Mire el contenido antes de eliminar nada.",
        "Incerto: as verificações automáticas não dão um quadro claro. Veja o conteúdo antes de excluir qualquer coisa."),

    # ---------- Fehler ----------
    "Teilprüfung fehlgeschlagen": _e("Partial check failed", "Échec d'une vérification partielle", "Verifica parziale non riuscita",
                                     "Falló una comprobación parcial", "Falha em uma verificação parcial"),
    "Inhaltsprüfung fehlgeschlagen": _e("Content check failed", "Échec de la vérification du contenu", "Verifica del contenuto non riuscita",
                                        "Falló la comprobación del contenido", "Falha na verificação do conteúdo"),
    "Prozessprüfung fehlgeschlagen": _e("Process check failed", "Échec de la vérification des processus", "Verifica dei processi non riuscita",
                                        "Falló la comprobación de procesos", "Falha na verificação de processos"),

    # ---------- Flatpak / Snap / AppImage ----------
    "{kind}-App ist nicht mehr installiert - übrig gebliebene Daten": _e(
        "{kind} app is no longer installed - leftover data",
        "L'application {kind} n'est plus installée - données restantes",
        "L'app {kind} non è più installata - dati rimasti",
        "La aplicación {kind} ya no está instalada - datos sobrantes",
        "O aplicativo {kind} não está mais instalado - dados remanescentes"),
    "AppImage-Datei vorhanden": _e("AppImage file present", "Fichier AppImage présent", "File AppImage presente",
                                   "Archivo AppImage presente", "Arquivo AppImage presente"),
    "{kind}: App ist nicht (mehr) installiert": _e(
        "{kind}: app is not (or no longer) installed", "{kind} : l'application n'est pas (ou plus) installée",
        "{kind}: l'app non è (più) installata", "{kind}: la aplicación no está (o ya no está) instalada",
        "{kind}: o aplicativo não está (ou não está mais) instalado"),
    "Der Ordner liegt in {where}, die zugehörige App ist aber nicht installiert.": _e(
        "The folder is located in {where}, but the corresponding app is not installed.",
        "Le dossier se trouve dans {where}, mais l'application correspondante n'est pas installée.",
        "La cartella si trova in {where}, ma l'app corrispondente non è installata.",
        "La carpeta está en {where}, pero la aplicación correspondiente no está instalada.",
        "A pasta está em {where}, mas o aplicativo correspondente não está instalado."),
    "{kind} ist auf diesem System nicht installiert": _e(
        "{kind} is not installed on this system", "{kind} n'est pas installé sur ce système",
        "{kind} non è installato su questo sistema", "{kind} no está instalado en este sistema",
        "{kind} não está instalado neste sistema"),
    "{kind}: Abfrage der installierten Apps fehlgeschlagen": _e(
        "{kind}: querying the installed apps failed", "{kind} : échec de la requête des applications installées",
        "{kind}: interrogazione delle app installate non riuscita", "{kind}: falló la consulta de las aplicaciones instaladas",
        "{kind}: falha ao consultar os aplicativos instalados"),
    "ACHTUNG: {n} Eintrag/Einträge stammen aus Flatpak-/Snap-Datenordnern (~/.var/app, ~/snap, zusammen {size}). Dort liegen oft persönliche Daten wie Spielstände, Profile oder Datenbanken. Wirf vorher einen Blick hinein (Rechtsklick -> Prüfen...).\n\n": _e(
        "WARNING: {n} entry/entries come from Flatpak/Snap data folders (~/.var/app, ~/snap, together {size}). They often contain personal data such as save games, profiles or databases. Take a look inside first (right-click -> Verify...).\n\n",
        "ATTENTION : {n} entrée(s) proviennent de dossiers de données Flatpak/Snap (~/.var/app, ~/snap, ensemble {size}). Ils contiennent souvent des données personnelles comme des sauvegardes de jeu, des profils ou des bases de données. Jetez-y d'abord un œil (clic droit -> Vérifier...).\n\n",
        "ATTENZIONE: {n} voce/i provengono da cartelle di dati Flatpak/Snap (~/.var/app, ~/snap, insieme {size}). Contengono spesso dati personali come salvataggi di giochi, profili o database. Dai prima un'occhiata al contenuto (clic destro -> Verifica...).\n\n",
        "ATENCIÓN: {n} entrada(s) proceden de carpetas de datos de Flatpak/Snap (~/.var/app, ~/snap, en total {size}). Suelen contener datos personales como partidas guardadas, perfiles o bases de datos. Eche antes un vistazo (clic derecho -> Verificar...).\n\n",
        "ATENÇÃO: {n} entrada(s) vêm de pastas de dados do Flatpak/Snap (~/.var/app, ~/snap, juntas {size}). Costumam conter dados pessoais como jogos salvos, perfis ou bancos de dados. Dê uma olhada antes (clique direito -> Verificar...).\n\n"),

    # ---------- Textausgabe (--verify) ----------
    "[dagegen] ": _e("[against] ", "[contre] ", "[contro] ", "[en contra] ", "[contra] "),
    "[eher dagegen] ": _e("[rather against] ", "[plutôt contre] ", "[piuttosto contro] ", "[más bien en contra] ", "[mais contra] "),
    "[dafür] ": _e("[in favor] ", "[pour] ", "[a favore] ", "[a favor] ", "[a favor] "),
    "[eher dafür] ": _e("[rather in favor] ", "[plutôt pour] ", "[piuttosto a favore] ", "[más bien a favor] ", "[mais a favor] "),
    "[Info] ": _e("[Info] ", "[Info] ", "[Info] ", "[Info] ", "[Info] "),
    "Prüfung: {path}": _e("Check: {path}", "Vérification : {path}", "Verifica: {path}", "Comprobación: {path}",
                          "Verificação: {path}"),
    "Einschätzung: {verdict}": _e("Assessment: {verdict}", "Évaluation : {verdict}", "Valutazione: {verdict}",
                                  "Valoración: {verdict}", "Avaliação: {verdict}"),
}
