"""
core/i18n_pkgs.py

Übersetzungen der Texte zu "Verwaiste Pakete" (core/pkg_report.py, ui/pkg_dialog.py
und die neuen Einträge in ui/gui.py). Wird von core/i18n.py eingebunden.
Reihenfolge: en, fr, it, es, pt_BR

Hinweis: In allgemeinen Texten steht bewusst nichts über einzelne
Paketverwaltungen (siehe tests/test_i18n.py).
"""


def _e(en, fr, it, es, pt):
    return {"en": en, "fr": fr, "it": it, "es": es, "pt_BR": pt}


PKGS_T = {

    # ---------- Menü und Knöpfe ----------
    "Verwaiste &Pakete...": _e("Orphaned &packages...", "&Paquets orphelins...", "&Pacchetti orfani...",
                               "&Paquetes huérfanos...", "&Pacotes órfãos..."),
    "Verwaiste Pakete...": _e("Orphaned packages...", "Paquets orphelins...", "Pacchetti orfani...",
                              "Paquetes huérfanos...", "Pacotes órfãos..."),
    "Verwaiste Pakete": _e("Orphaned packages", "Paquets orphelins", "Pacchetti orfani",
                           "Paquetes huérfanos", "Pacotes órfãos"),
    "Findet Pakete, die niemand mehr braucht, prüft sie und entfernt sie nach Bestätigung": _e(
        "Finds packages nobody needs any more, checks them and removes them after confirmation",
        "Trouve les paquets dont plus personne n'a besoin, les vérifie et les supprime après confirmation",
        "Trova i pacchetti che nessuno usa più, li controlla e li rimuove dopo la conferma",
        "Encuentra paquetes que ya nadie necesita, los revisa y los elimina tras la confirmación",
        "Encontra pacotes de que ninguém mais precisa, verifica-os e remove-os após a confirmação"),
    "Es wurden Pakete entfernt. Jetzt neu scannen, um Überreste dieser Programme im Home-Verzeichnis zu finden?": _e(
        "Packages were removed. Scan again now to find leftovers of these programs in the home directory?",
        "Des paquets ont été supprimés. Relancer un scan pour trouver les restes de ces programmes dans le répertoire personnel ?",
        "Sono stati rimossi dei pacchetti. Eseguire ora una nuova scansione per trovare i resti di questi programmi nella directory home?",
        "Se eliminaron paquetes. ¿Escanear de nuevo para encontrar restos de estos programas en el directorio personal?",
        "Pacotes foram removidos. Escanear novamente para encontrar restos desses programas no diretório pessoal?"),
    "Neuer Scan?": _e("New scan?", "Nouveau scan ?", "Nuova scansione?", "¿Nuevo escaneo?", "Novo escaneamento?"),

    # ---------- Fenster ----------
    "Pakete, die als Abhängigkeit installiert wurden und die nichts mehr braucht. Vor dem Entfernen wird simuliert, was wirklich verschwindet, und die Liste gesichert.": _e(
        "Packages that were installed as a dependency and that nothing needs any more. Before removal, the program simulates what will really disappear and saves the list.",
        "Paquets installés comme dépendance et dont plus rien n'a besoin. Avant la suppression, le programme simule ce qui disparaîtra réellement et sauvegarde la liste.",
        "Pacchetti installati come dipendenza che nulla richiede più. Prima della rimozione viene simulato ciò che scompare davvero e l'elenco viene salvato.",
        "Paquetes instalados como dependencia que ya nada necesita. Antes de eliminarlos se simula lo que desaparecerá realmente y se guarda la lista.",
        "Pacotes instalados como dependência de que nada mais precisa. Antes da remoção, simula-se o que realmente desaparecerá e a lista é salva."),
    "Auch nur optional benötigte Pakete anzeigen (riskanter)": _e(
        "Also show packages that are only optionally needed (riskier)",
        "Afficher aussi les paquets seulement requis en option (plus risqué)",
        "Mostra anche i pacchetti richiesti solo come opzione (più rischioso)",
        "Mostrar también paquetes solo necesarios de forma opcional (más arriesgado)",
        "Mostrar também pacotes necessários apenas de forma opcional (mais arriscado)"),
    "Zeigt Pakete, die ein installiertes Programm nur für eine Zusatzfunktion nutzt. Sie sind nie vorausgewählt - ein Entfernen kann diese Funktion abschalten.": _e(
        "Shows packages that an installed program only uses for an extra feature. They are never preselected - removing them can switch that feature off.",
        "Affiche les paquets qu'un programme installé n'utilise que pour une fonction supplémentaire. Ils ne sont jamais présélectionnés : les supprimer peut désactiver cette fonction.",
        "Mostra i pacchetti che un programma installato usa solo per una funzione aggiuntiva. Non sono mai preselezionati: rimuoverli può disattivare quella funzione.",
        "Muestra paquetes que un programa instalado solo usa para una función adicional. Nunca están preseleccionados: eliminarlos puede desactivar esa función.",
        "Mostra pacotes que um programa instalado usa apenas para um recurso extra. Nunca vêm pré-selecionados: removê-los pode desativar esse recurso."),
    "Alle sicheren auswählen": _e("Select all safe", "Sélectionner tous les sûrs", "Seleziona tutti i sicuri",
                                  "Seleccionar todos los seguros", "Selecionar todos os seguros"),
    "Hakt alle sicher verwaisten Repository-Pakete an": _e(
        "Ticks all safely orphaned repository packages",
        "Coche tous les paquets de dépôt sûrement orphelins",
        "Spunta tutti i pacchetti dei repository sicuramente orfani",
        "Marca todos los paquetes de repositorio huérfanos con seguridad",
        "Marca todos os pacotes de repositório órfãos com segurança"),
    "Auswahl aufheben": _e("Clear selection", "Tout désélectionner", "Deseleziona tutto",
                           "Quitar la selección", "Limpar seleção"),
    "Entfernt alle Häkchen": _e("Removes all ticks", "Retire toutes les coches", "Rimuove tutte le spunte",
                                "Quita todas las marcas", "Remove todas as marcas"),
    "Kandidaten - Häkchen setzen, dann „Prüfen und entfernen...“ wählen": _e(
        "Candidates - tick entries, then choose \u201cCheck and remove...\u201d",
        "Candidats - cochez des entrées, puis choisissez « Vérifier et supprimer... »",
        "Candidati: spunta le voci, poi scegli «Controlla e rimuovi...»",
        "Candidatos: marque entradas y elija «Comprobar y eliminar...»",
        "Candidatos - marque entradas e escolha \u201cVerificar e remover...\u201d"),
    "Einzelprüfung des markierten Pakets": _e(
        "Detailed check of the selected package", "Vérification détaillée du paquet sélectionné",
        "Controllo dettagliato del pacchetto selezionato", "Comprobación detallada del paquete seleccionado",
        "Verificação detalhada do pacote selecionado"),
    "Ausgabe des Entfernens erscheint hier": _e(
        "Output of the removal appears here", "La sortie de la suppression apparaît ici",
        "L'output della rimozione appare qui", "La salida de la eliminación aparece aquí",
        "A saída da remoção aparece aqui"),
    "Ausgewählt: {n} Pakete ({size})": _e(
        "Selected: {n} packages ({size})", "Sélectionnés : {n} paquets ({size})",
        "Selezionati: {n} pacchetti ({size})", "Seleccionados: {n} paquetes ({size})",
        "Selecionados: {n} pacotes ({size})"),
    "Prüfen und entfernen...": _e("Check and remove...", "Vérifier et supprimer...", "Controlla e rimuovi...",
                                  "Comprobar y eliminar...", "Verificar e remover..."),
    "Simuliert das Entfernen, zeigt alles, was verschwinden würde, und fragt vor dem Ausführen nach": _e(
        "Simulates the removal, shows everything that would disappear and asks before running it",
        "Simule la suppression, montre tout ce qui disparaîtrait et demande confirmation avant l'exécution",
        "Simula la rimozione, mostra tutto ciò che scomparirebbe e chiede conferma prima di eseguirla",
        "Simula la eliminación, muestra todo lo que desaparecería y pregunta antes de ejecutarla",
        "Simula a remoção, mostra tudo o que desapareceria e pergunta antes de executá-la"),
    "Wiederherstellen...": _e("Restore...", "Restaurer...", "Ripristina...", "Restaurar...", "Restaurar..."),
    "Installiert Pakete einer früheren Entfernung wieder (aus dem Repository oder dem Paketcache)": _e(
        "Reinstalls packages from an earlier removal (from the repository or the package cache)",
        "Réinstalle les paquets d'une suppression précédente (depuis le dépôt ou le cache de paquets)",
        "Reinstalla i pacchetti di una rimozione precedente (dal repository o dalla cache dei pacchetti)",
        "Vuelve a instalar paquetes de una eliminación anterior (desde el repositorio o la caché de paquetes)",
        "Reinstala pacotes de uma remoção anterior (do repositório ou do cache de pacotes)"),
    "Neu einlesen": _e("Reload", "Recharger", "Ricarica", "Recargar", "Recarregar"),
    "Fragt die Paketverwaltung erneut nach verwaisten Paketen": _e(
        "Asks the package manager again for orphaned packages",
        "Interroge de nouveau le gestionnaire de paquets sur les paquets orphelins",
        "Interroga di nuovo il gestore di pacchetti sui pacchetti orfani",
        "Vuelve a consultar al gestor de paquetes por paquetes huérfanos",
        "Consulta novamente o gerenciador de pacotes sobre pacotes órfãos"),
    "Suche läuft...": _e("Searching...", "Recherche en cours...", "Ricerca in corso...",
                         "Buscando...", "Pesquisando..."),
    "Simulation läuft...": _e("Simulation running...", "Simulation en cours...", "Simulazione in corso...",
                              "Simulación en curso...", "Simulação em andamento..."),
    "Pakete werden entfernt...": _e("Removing packages...", "Suppression des paquets...",
                                    "Rimozione dei pacchetti...", "Eliminando paquetes...", "Removendo pacotes..."),
    "Pakete werden installiert...": _e("Installing packages...", "Installation des paquets...",
                                       "Installazione dei pacchetti...", "Instalando paquetes...",
                                       "Instalando pacotes..."),
    "Keine verwaisten Pakete gefunden.": _e(
        "No orphaned packages found.", "Aucun paquet orphelin trouvé.", "Nessun pacchetto orfano trovato.",
        "No se encontraron paquetes huérfanos.", "Nenhum pacote órfão encontrado."),
    "Das Entfernen verwaister Pakete wird auf dieser Distribution noch nicht unterstützt.": _e(
        "Removing orphaned packages is not yet supported on this distribution.",
        "La suppression des paquets orphelins n'est pas encore prise en charge sur cette distribution.",
        "La rimozione dei pacchetti orfani non è ancora supportata su questa distribuzione.",
        "La eliminación de paquetes huérfanos aún no es compatible con esta distribución.",
        "A remoção de pacotes órfãos ainda não é suportada nesta distribuição."),
    "Die Paketliste konnte nicht gelesen werden. Details stehen im Protokoll (Hilfe → Protokoll-Ordner öffnen).": _e(
        "The package list could not be read. Details are in the log (Help → Open log folder).",
        "La liste des paquets n'a pas pu être lue. Les détails figurent dans le journal (Aide → Ouvrir le dossier du journal).",
        "Non è stato possibile leggere l'elenco dei pacchetti. I dettagli sono nel registro (Guida → Apri cartella del registro).",
        "No se pudo leer la lista de paquetes. Los detalles están en el registro (Ayuda → Abrir carpeta del registro).",
        "Não foi possível ler a lista de pacotes. Os detalhes estão no log (Ajuda → Abrir pasta do log)."),

    "Nicht mehr benötigte Abhängigkeiten mitentfernen (Kaskade)": _e(
        "Also remove dependencies that are no longer needed (cascade)",
        "Supprimer aussi les dépendances devenues inutiles (cascade)",
        "Rimuovi anche le dipendenze non più necessarie (a cascata)",
        "Eliminar también las dependencias que ya no se necesitan (en cascada)",
        "Remover também as dependências que não são mais necessárias (cascata)"),
    "Aus: es wird genau das Angehakte entfernt. An: zusätzlich auch Abhängigkeiten, die danach nichts mehr zwingend braucht - optionale Nutzung zählt dabei nicht, es kann also deutlich mehr verschwinden. Die Simulation zeigt es vorher.": _e(
        "Off: exactly what is ticked is removed. On: also dependencies that nothing strictly needs afterwards - optional use does not count, so considerably more can disappear. The simulation shows it beforehand.",
        "Désactivé : exactement ce qui est coché est supprimé. Activé : aussi les dépendances dont plus rien n'a strictement besoin ensuite - l'usage optionnel ne compte pas, bien plus peut donc disparaître. La simulation l'affiche au préalable.",
        "Disattivato: viene rimosso esattamente ciò che è spuntato. Attivato: anche le dipendenze che poi nulla richiede strettamente - l'uso opzionale non conta, quindi può scomparire molto di più. La simulazione lo mostra prima.",
        "Desactivado: se elimina exactamente lo marcado. Activado: también las dependencias que después nada necesita de forma estricta; el uso opcional no cuenta, así que puede desaparecer mucho más. La simulación lo muestra antes.",
        "Desligado: remove-se exatamente o que está marcado. Ligado: também as dependências de que depois nada precisa estritamente - o uso opcional não conta, então pode sumir bem mais. A simulação mostra isso antes."),

    # ---------- Spalten und Stufen ----------
    "Paket": _e("Package", "Paquet", "Pacchetto", "Paquete", "Pacote"),
    "Version": _e("Version", "Version", "Versione", "Versión", "Versão"),
    "Herkunft": _e("Origin", "Origine", "Origine", "Origen", "Origem"),
    "Repository": _e("Repository", "Dépôt", "Repository", "Repositorio", "Repositório"),
    "Fremdpaket (AUR)": _e("Foreign package (AUR)", "Paquet externe (AUR)", "Pacchetto esterno (AUR)",
                           "Paquete externo (AUR)", "Pacote externo (AUR)"),
    "Sicher verwaist": _e("Safely orphaned", "Orphelin sûr", "Orfano sicuro", "Huérfano seguro", "Órfão seguro"),
    "Nur optional benötigt": _e("Only optionally needed", "Requis seulement en option",
                                "Richiesto solo come opzione", "Solo necesario de forma opcional",
                                "Necessário apenas de forma opcional"),
    "Optional benötigt von": _e("Optionally needed by", "Requis en option par", "Richiesto come opzione da",
                                "Necesario de forma opcional para", "Necessário de forma opcional por"),

    # ---------- Einzelprüfung ----------
    "Beschreibung": _e("Description", "Description", "Descrizione", "Descripción", "Descrição"),
    "Installiert am": _e("Installed on", "Installé le", "Installato il", "Instalado el", "Instalado em"),
    "Installationsgrund": _e("Install reason", "Raison de l'installation", "Motivo dell'installazione",
                             "Motivo de la instalación", "Motivo da instalação"),
    "ausdrücklich installiert": _e("explicitly installed", "installé explicitement", "installato esplicitamente",
                                   "instalado explícitamente", "instalado explicitamente"),
    "als Abhängigkeit installiert": _e("installed as a dependency", "installé comme dépendance",
                                       "installato come dipendenza", "instalado como dependencia",
                                       "instalado como dependência"),
    "Benötigt von": _e("Required by", "Requis par", "Richiesto da", "Requerido por", "Requerido por"),
    "keines": _e("none", "aucun", "nessuno", "ninguno", "nenhum"),
    "Als Abhängigkeit installiert und von nichts mehr benötigt, auch nicht optional.": _e(
        "Installed as a dependency and no longer needed by anything, not even optionally.",
        "Installé comme dépendance et plus nécessaire à rien, même pas en option.",
        "Installato come dipendenza e non più richiesto da nulla, nemmeno come opzione.",
        "Instalado como dependencia y ya no lo necesita nada, ni siquiera de forma opcional.",
        "Instalado como dependência e não mais necessário a nada, nem mesmo de forma opcional."),
    "Ein installiertes Paket nutzt dieses Paket nur optional (Zusatzfunktion). Das Entfernen kann diese Funktion abschalten.": _e(
        "An installed package uses this package only optionally (extra feature). Removing it can switch that feature off.",
        "Un paquet installé n'utilise ce paquet qu'en option (fonction supplémentaire). Le supprimer peut désactiver cette fonction.",
        "Un pacchetto installato usa questo pacchetto solo come opzione (funzione aggiuntiva). Rimuoverlo può disattivare quella funzione.",
        "Un paquete instalado solo usa este paquete de forma opcional (función adicional). Eliminarlo puede desactivar esa función.",
        "Um pacote instalado usa este pacote apenas de forma opcional (recurso extra). Removê-lo pode desativar esse recurso."),
    "Fremdpaket: Es steht in keinem Repository. Nach dem Entfernen lässt es sich nur aus dem Paketcache oder durch erneutes Bauen wieder installieren.": _e(
        "Foreign package: it is in no repository. After removal it can only be reinstalled from the package cache or by building it again.",
        "Paquet externe : il n'est dans aucun dépôt. Après suppression, il ne peut être réinstallé que depuis le cache de paquets ou en le recompilant.",
        "Pacchetto esterno: non è in nessun repository. Dopo la rimozione si può reinstallare solo dalla cache dei pacchetti o ricompilandolo.",
        "Paquete externo: no está en ningún repositorio. Tras eliminarlo solo puede reinstalarse desde la caché de paquetes o volviendo a compilarlo.",
        "Pacote externo: não está em nenhum repositório. Após a remoção, só pode ser reinstalado a partir do cache de pacotes ou compilando-o novamente."),

    # ---------- Bestätigung ----------
    "Pakete entfernen - bitte prüfen": _e("Remove packages - please check", "Supprimer des paquets - à vérifier",
                                          "Rimuovi pacchetti - controlla", "Eliminar paquetes: compruebe",
                                          "Remover pacotes - verifique"),
    "Alles, was entfernt würde - die Simulation ändert nichts am System": _e(
        "Everything that would be removed - the simulation does not change the system",
        "Tout ce qui serait supprimé - la simulation ne modifie rien sur le système",
        "Tutto ciò che verrebbe rimosso - la simulazione non modifica il sistema",
        "Todo lo que se eliminaría: la simulación no modifica el sistema",
        "Tudo o que seria removido - a simulação não altera o sistema"),
    "Befehl, der ausgeführt wird:": _e("Command that will be run:", "Commande qui sera exécutée :",
                                       "Comando che verrà eseguito:", "Comando que se ejecutará:",
                                       "Comando que será executado:"),
    "Derselbe Befehl lässt sich auch im Terminal ausführen": _e(
        "The same command can also be run in a terminal", "La même commande peut aussi être exécutée dans un terminal",
        "Lo stesso comando può essere eseguito anche in un terminale",
        "El mismo comando también puede ejecutarse en una terminal",
        "O mesmo comando também pode ser executado em um terminal"),
    "Ich habe die Liste geprüft und möchte diese Pakete entfernen": _e(
        "I have checked the list and want to remove these packages",
        "J'ai vérifié la liste et je veux supprimer ces paquets",
        "Ho controllato l'elenco e voglio rimuovere questi pacchetti",
        "He revisado la lista y quiero eliminar estos paquetes",
        "Verifiquei a lista e quero remover estes pacotes"),
    "Erst nach dem Anhaken lässt sich das Entfernen starten": _e(
        "Removal can only be started after ticking this", "La suppression ne peut démarrer qu'après avoir coché cette case",
        "La rimozione può essere avviata solo dopo aver spuntato questa casella",
        "La eliminación solo puede iniciarse después de marcar esta casilla",
        "A remoção só pode ser iniciada depois de marcar esta caixa"),
    "Entfernen": _e("Remove", "Supprimer", "Rimuovi", "Eliminar", "Remover"),
    "Entfernt die Pakete nach Anmeldung als Administrator": _e(
        "Removes the packages after authenticating as administrator",
        "Supprime les paquets après authentification en tant qu'administrateur",
        "Rimuove i pacchetti dopo l'autenticazione come amministratore",
        "Elimina los paquetes tras autenticarse como administrador",
        "Remove os pacotes após autenticação como administrador"),
    "Befehl kopieren": _e("Copy command", "Copier la commande", "Copia comando", "Copiar comando", "Copiar comando"),
    "Kopiert den Befehl in die Zwischenablage, um ihn selbst im Terminal auszuführen": _e(
        "Copies the command to the clipboard so you can run it yourself in a terminal",
        "Copie la commande dans le presse-papiers pour l'exécuter vous-même dans un terminal",
        "Copia il comando negli appunti per eseguirlo da soli in un terminale",
        "Copia el comando al portapapeles para ejecutarlo usted mismo en una terminal",
        "Copia o comando para a área de transferência para executá-lo você mesmo em um terminal"),
    "Abbrechen": _e("Cancel", "Annuler", "Annulla", "Cancelar", "Cancelar"),
    "Es werden {n} Pakete entfernt (zusammen {size}).": _e(
        "{n} packages will be removed ({size} in total).", "{n} paquets seront supprimés ({size} au total).",
        "Verranno rimossi {n} pacchetti ({size} in totale).", "Se eliminarán {n} paquetes ({size} en total).",
        "{n} pacotes serão removidos ({size} no total)."),
    "Deine Auswahl ({n}):": _e("Your selection ({n}):", "Votre sélection ({n}) :", "La tua selezione ({n}):",
                               "Tu selección ({n}):", "Sua seleção ({n}):"),
    "Zusätzlich ({n}) - Abhängigkeiten, die danach niemand mehr braucht:": _e(
        "Additionally ({n}) - dependencies that nobody needs afterwards:",
        "En plus ({n}) - dépendances dont plus personne n'a besoin ensuite :",
        "In aggiunta ({n}) - dipendenze che poi nessuno userà più:",
        "Además ({n}): dependencias que después nadie necesita:",
        "Além disso ({n}) - dependências de que depois ninguém precisa:"),
    "Die Simulation war nicht möglich - es können mehr Pakete entfernt werden als aufgelistet.": _e(
        "The simulation was not possible - more packages may be removed than listed.",
        "La simulation n'a pas été possible - plus de paquets que ceux listés peuvent être supprimés.",
        "La simulazione non è stata possibile: potrebbero essere rimossi più pacchetti di quelli elencati.",
        "No fue posible la simulación: pueden eliminarse más paquetes de los listados.",
        "A simulação não foi possível - mais pacotes do que os listados podem ser removidos."),
    "Bitte beachten:": _e("Please note:", "À noter :", "Da notare:", "Tenga en cuenta:", "Observe:"),
    "Die Liste wird vor dem Entfernen gesichert. Über „Wiederherstellen...“ lassen sich die Pakete wieder installieren.": _e(
        "The list is saved before removal. Use \u201cRestore...\u201d to install the packages again.",
        "La liste est sauvegardée avant la suppression. Avec « Restaurer... », les paquets peuvent être réinstallés.",
        "L'elenco viene salvato prima della rimozione. Con «Ripristina...» i pacchetti possono essere reinstallati.",
        "La lista se guarda antes de eliminar. Con «Restaurar...» los paquetes pueden volver a instalarse.",
        "A lista é salva antes da remoção. Com \u201cRestaurar...\u201d os pacotes podem ser instalados novamente."),
    "„{name}“ wurde ausdrücklich installiert und würde mit entfernt - das wird nicht ausgeführt.": _e(
        "\u201c{name}\u201d was installed explicitly and would be removed as well - this will not be carried out.",
        "« {name} » a été installé explicitement et serait supprimé aussi - cela ne sera pas exécuté.",
        "«{name}» è stato installato esplicitamente e verrebbe rimosso anch'esso: non verrà eseguito.",
        "«{name}» se instaló explícitamente y también se eliminaría: no se llevará a cabo.",
        "\u201c{name}\u201d foi instalado explicitamente e também seria removido - isso não será executado."),
    "„{name}“ gehört zum Systemkern und würde mit entfernt - das wird nicht ausgeführt.": _e(
        "\u201c{name}\u201d is part of the system core and would be removed as well - this will not be carried out.",
        "« {name} » fait partie du cœur du système et serait supprimé aussi - cela ne sera pas exécuté.",
        "«{name}» fa parte del nucleo del sistema e verrebbe rimosso anch'esso: non verrà eseguito.",
        "«{name}» forma parte del núcleo del sistema y también se eliminaría: no se llevará a cabo.",
        "\u201c{name}\u201d faz parte do núcleo do sistema e também seria removido - isso não será executado."),
    "„{name}“ wird von {users} nur optional genutzt - ohne das Paket fehlt dort eine Zusatzfunktion.": _e(
        "\u201c{name}\u201d is only used optionally by {users} - without it an extra feature is missing there.",
        "« {name} » n'est utilisé qu'en option par {users} - sans lui, une fonction supplémentaire y manquera.",
        "«{name}» è usato solo come opzione da {users}: senza di esso lì mancherà una funzione aggiuntiva.",
        "«{name}» solo lo usa de forma opcional {users}: sin el paquete faltará allí una función adicional.",
        "\u201c{name}\u201d é usado apenas de forma opcional por {users} - sem o pacote, falta ali um recurso extra."),
    "„{name}“ ist ein Fremdpaket (AUR) und lässt sich später nur aus dem Paketcache wieder installieren.": _e(
        "\u201c{name}\u201d is a foreign package (AUR) and can later only be reinstalled from the package cache.",
        "« {name} » est un paquet externe (AUR) et ne pourra être réinstallé plus tard que depuis le cache de paquets.",
        "«{name}» è un pacchetto esterno (AUR) e in seguito si può reinstallare solo dalla cache dei pacchetti.",
        "«{name}» es un paquete externo (AUR) y más tarde solo puede reinstalarse desde la caché de paquetes.",
        "\u201c{name}\u201d é um pacote externo (AUR) e depois só pode ser reinstalado a partir do cache de pacotes."),
    "Die Auswahl wird nicht entfernt:": _e("The selection will not be removed:", "La sélection ne sera pas supprimée :",
                                           "La selezione non verrà rimossa:", "La selección no se eliminará:",
                                           "A seleção não será removida:"),
    "Entfernen nicht möglich": _e("Removal not possible", "Suppression impossible", "Rimozione non possibile",
                                  "No se puede eliminar", "Remoção não possível"),

    # ---------- Ausführung ----------
    "Keine Administrator-Anmeldung möglich": _e(
        "Administrator login not possible", "Authentification administrateur impossible",
        "Autenticazione come amministratore non possibile", "No es posible autenticarse como administrador",
        "Autenticação de administrador não possível"),
    "pkexec wurde nicht gefunden. Führe diesen Befehl selbst im Terminal aus:": _e(
        "pkexec was not found. Run this command yourself in a terminal:",
        "pkexec est introuvable. Exécutez cette commande vous-même dans un terminal :",
        "pkexec non è stato trovato. Esegui tu stesso questo comando in un terminale:",
        "No se encontró pkexec. Ejecute usted mismo este comando en una terminal:",
        "O pkexec não foi encontrado. Execute este comando você mesmo em um terminal:"),
    "Die Sicherung der Liste ist fehlgeschlagen, deshalb wird nichts entfernt:\n{error}": _e(
        "Saving the list failed, so nothing will be removed:\n{error}",
        "La sauvegarde de la liste a échoué, rien ne sera donc supprimé :\n{error}",
        "Il salvataggio dell'elenco non è riuscito, quindi non verrà rimosso nulla:\n{error}",
        "Falló el guardado de la lista, por eso no se eliminará nada:\n{error}",
        "Falha ao salvar a lista, por isso nada será removido:\n{error}"),
    "Abgebrochen": _e("Cancelled", "Annulé", "Annullato", "Cancelado", "Cancelado"),
    "Die Anmeldung als Administrator wurde abgebrochen oder nicht erlaubt. Es wurde nichts entfernt.": _e(
        "The administrator login was cancelled or denied. Nothing was removed.",
        "L'authentification administrateur a été annulée ou refusée. Rien n'a été supprimé.",
        "L'autenticazione come amministratore è stata annullata o negata. Non è stato rimosso nulla.",
        "La autenticación como administrador fue cancelada o denegada. No se eliminó nada.",
        "A autenticação de administrador foi cancelada ou negada. Nada foi removido."),
    "Die Anmeldung als Administrator wurde abgebrochen oder nicht erlaubt.": _e(
        "The administrator login was cancelled or denied.",
        "L'authentification administrateur a été annulée ou refusée.",
        "L'autenticazione come amministratore è stata annullata o negata.",
        "La autenticación como administrador fue cancelada o denegada.",
        "A autenticação de administrador foi cancelada ou negada."),
    "Fehler beim Entfernen": _e("Error while removing", "Erreur lors de la suppression",
                                "Errore durante la rimozione", "Error al eliminar", "Erro ao remover"),
    "Der Vorgang endete mit Fehlercode {code}. Die Ausgabe steht im Fenster; die Liste wurde gesichert.": _e(
        "The operation ended with error code {code}. The output is shown in the window; the list was saved.",
        "L'opération s'est terminée avec le code d'erreur {code}. La sortie est affichée dans la fenêtre ; la liste a été sauvegardée.",
        "L'operazione è terminata con il codice di errore {code}. L'output è mostrato nella finestra; l'elenco è stato salvato.",
        "La operación terminó con el código de error {code}. La salida se muestra en la ventana; la lista se guardó.",
        "A operação terminou com o código de erro {code}. A saída é mostrada na janela; a lista foi salva."),
    "Der Vorgang endete mit Fehlercode {code}. Die Ausgabe steht im Fenster.": _e(
        "The operation ended with error code {code}. The output is shown in the window.",
        "L'opération s'est terminée avec le code d'erreur {code}. La sortie est affichée dans la fenêtre.",
        "L'operazione è terminata con il codice di errore {code}. L'output è mostrato nella finestra.",
        "La operación terminó con el código de error {code}. La salida se muestra en la ventana.",
        "A operação terminou com o código de erro {code}. A saída é mostrada na janela."),
    "Nicht alles entfernt": _e("Not everything removed", "Tout n'a pas été supprimé", "Non tutto è stato rimosso",
                               "No se eliminó todo", "Nem tudo foi removido"),
    "{n} Pakete sind noch installiert:": _e("{n} packages are still installed:", "{n} paquets sont encore installés :",
                                            "{n} pacchetti sono ancora installati:",
                                            "{n} paquetes siguen instalados:", "{n} pacotes ainda estão instalados:"),
    "Fertig": _e("Done", "Terminé", "Fatto", "Listo", "Concluído"),
    "{n} Pakete wurden entfernt und ihre Entfernung bestätigt.": _e(
        "{n} packages were removed and the removal was confirmed.",
        "{n} paquets ont été supprimés et leur suppression a été vérifiée.",
        "{n} pacchetti sono stati rimossi e la rimozione è stata verificata.",
        "Se eliminaron {n} paquetes y se comprobó su eliminación.",
        "{n} pacotes foram removidos e a remoção foi verificada."),

    # ---------- Wiederherstellen ----------
    "Es gibt noch keine Sicherung einer Entfernung.": _e(
        "There is no backup of a removal yet.", "Il n'existe pas encore de sauvegarde d'une suppression.",
        "Non esiste ancora alcun salvataggio di una rimozione.", "Todavía no hay copia de una eliminación.",
        "Ainda não há backup de uma remoção."),
    "{date} - {n} Pakete": _e("{date} - {n} packages", "{date} - {n} paquets", "{date} - {n} pacchetti",
                              "{date} - {n} paquetes", "{date} - {n} pacotes"),
    "Welche Entfernung rückgängig machen?": _e("Which removal should be undone?", "Quelle suppression annuler ?",
                                               "Quale rimozione annullare?", "¿Qué eliminación deshacer?",
                                               "Qual remoção desfazer?"),
    "Keines der Pakete lässt sich wieder installieren (Fremdpakete fehlen im Paketcache):": _e(
        "None of the packages can be reinstalled (foreign packages are missing from the package cache):",
        "Aucun des paquets ne peut être réinstallé (les paquets externes sont absents du cache de paquets) :",
        "Nessuno dei pacchetti può essere reinstallato (i pacchetti esterni mancano nella cache dei pacchetti):",
        "Ninguno de los paquetes puede reinstalarse (los paquetes externos faltan en la caché de paquetes):",
        "Nenhum dos pacotes pode ser reinstalado (os pacotes externos estão ausentes do cache de pacotes):"),
    "Es werden {n} Pakete wieder installiert.": _e(
        "{n} packages will be installed again.", "{n} paquets seront réinstallés.",
        "{n} pacchetti verranno reinstallati.", "Se volverán a instalar {n} paquetes.",
        "{n} pacotes serão instalados novamente."),
    "Nicht möglich (nicht im Paketcache):": _e("Not possible (not in the package cache):",
                                               "Impossible (absents du cache de paquets) :",
                                               "Non possibile (non nella cache dei pacchetti):",
                                               "No es posible (no están en la caché de paquetes):",
                                               "Não possível (não estão no cache de pacotes):"),
    "Fortfahren?": _e("Continue?", "Continuer ?", "Continuare?", "¿Continuar?", "Continuar?"),
    "Die Pakete wurden wieder installiert.": _e("The packages were installed again.", "Les paquets ont été réinstallés.",
                                                "I pacchetti sono stati reinstallati.",
                                                "Los paquetes se volvieron a instalar.",
                                                "Os pacotes foram instalados novamente."),
}
