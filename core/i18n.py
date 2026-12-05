"""
core/i18n.py

Einfaches Übersetzungssystem für orphan-detector.

Der deutsche Originaltext ist zugleich der Schlüssel: tr("Text") liefert
den Text in der aktuell gewählten Sprache. Gibt es für einen Text in der
gewählten Sprache keine Übersetzung, wird der deutsche Originaltext
angezeigt. Platzhalter wie {n} werden mit tr("Text {n}", n=3) befüllt.

Sprachen: de, en, fr, it, es, pt_BR
"""

from __future__ import annotations

# (Sprachcode, Name in der Sprache selbst) - Reihenfolge = Reihenfolge im Menü
LANGUAGES = [
    ("de", "Deutsch"),
    ("en", "English"),
    ("fr", "Français"),
    ("it", "Italiano"),
    ("es", "Español"),
    ("pt_BR", "Português (Brasil)"),
]

LANGUAGE_CODES = [code for code, _name in LANGUAGES]

DEFAULT_LANGUAGE = "de"

_current = DEFAULT_LANGUAGE


def set_language(code: str) -> None:

    global _current

    _current = code if code in LANGUAGE_CODES else DEFAULT_LANGUAGE


def get_language() -> str:

    return _current


def tr(text: str, **kwargs) -> str:
    """Übersetzt text in die aktuelle Sprache und setzt Platzhalter ein."""

    if _current != "de":
        text_tr = _T.get(text, {}).get(_current)
        if text_tr is not None:
            text = text_tr

    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text

    return text


# Reihenfolge der Übersetzungen: en, fr, it, es, pt_BR
def _e(en, fr, it, es, pt):
    return {"en": en, "fr": fr, "it": it, "es": es, "pt_BR": pt}


_T: dict[str, dict[str, str]] = {

    # ---------- Spalten ----------
    "Stufe": _e("Level", "Niveau", "Livello", "Nivel", "Nível"),
    "Score": _e("Score", "Score", "Punteggio", "Puntuación", "Pontuação"),
    "Pfad": _e("Path", "Chemin", "Percorso", "Ruta", "Caminho"),
    "Kategorie": _e("Category", "Catégorie", "Categoria", "Categoría", "Categoria"),
    "Letzte Änderung": _e("Last modified", "Dernière modification", "Ultima modifica",
                          "Última modificación", "Última modificação"),
    "Größe": _e("Size", "Taille", "Dimensione", "Tamaño", "Tamanho"),
    "Elemente": _e("Items", "Éléments", "Elementi", "Elementos", "Elementos"),

    "Zum Löschen vormerken (geschützte Einträge können nicht ausgewählt werden)": _e(
        "Mark for deletion (protected entries cannot be selected)",
        "Marquer pour suppression (les entrées protégées ne peuvent pas être sélectionnées)",
        "Segna per l'eliminazione (le voci protette non possono essere selezionate)",
        "Marcar para eliminar (las entradas protegidas no se pueden seleccionar)",
        "Marcar para exclusão (entradas protegidas não podem ser selecionadas)"),
    "Einstufung: Belegt verwaist (konkreter Beleg), Wahrscheinlich (kein Beleg, aber keine Hinweise auf Nutzung) oder Unklar (widersprüchliche Hinweise)": _e(
        "Classification: Confirmed orphan (concrete evidence), Likely (no evidence, but no signs of use) or Unclear (conflicting signs)",
        "Classement : Orphelin avéré (preuve concrète), Probable (pas de preuve, mais aucun signe d'utilisation) ou Incertain (indices contradictoires)",
        "Classificazione: Orfano accertato (prova concreta), Probabile (nessuna prova, ma nessun segno di utilizzo) o Incerto (indizi contrastanti)",
        "Clasificación: Huérfano confirmado (prueba concreta), Probable (sin prueba, pero sin indicios de uso) o Poco claro (indicios contradictorios)",
        "Classificação: Órfão comprovado (prova concreta), Provável (sem prova, mas sem sinais de uso) ou Incerto (sinais contraditórios)"),
    "Score 0-100 aus Namensvergleich, Paketprotokoll und Änderungsdatum - ordnet die Einträge innerhalb einer Stufe": _e(
        "Score 0-100 from name comparison, package log and modification date - orders the entries within a level",
        "Score 0-100 issu de la comparaison des noms, du journal des paquets et de la date de modification - classe les entrées au sein d'un niveau",
        "Punteggio 0-100 da confronto dei nomi, log dei pacchetti e data di modifica - ordina le voci all'interno di un livello",
        "Puntuación 0-100 según comparación de nombres, registro de paquetes y fecha de modificación - ordena las entradas dentro de un nivel",
        "Pontuação 0-100 a partir da comparação de nomes, log de pacotes e data de modificação - ordena as entradas dentro de um nível"),
    "Vollständiger Pfad des Eintrags (Speicherort)": _e(
        "Full path of the entry (location)",
        "Chemin complet de l'entrée (emplacement)",
        "Percorso completo della voce (posizione)",
        "Ruta completa de la entrada (ubicación)",
        "Caminho completo da entrada (local)"),
    "Herkunft: config, cache, data, state (XDG-Ordner), flatpak (~/.var/app) oder snap (~/snap)": _e(
        "Origin: config, cache, data, state (XDG folders), flatpak (~/.var/app) or snap (~/snap)",
        "Origine : config, cache, data, state (dossiers XDG), flatpak (~/.var/app) ou snap (~/snap)",
        "Origine: config, cache, data, state (cartelle XDG), flatpak (~/.var/app) o snap (~/snap)",
        "Origen: config, cache, data, state (carpetas XDG), flatpak (~/.var/app) o snap (~/snap)",
        "Origem: config, cache, data, state (pastas XDG), flatpak (~/.var/app) ou snap (~/snap)"),
    "Zeitpunkt der letzten Änderung (neueste Datei im Ordner) - lange unveränderte Ordner sind stärkere Waisen-Kandidaten": _e(
        "Time of the last change (newest file in the folder) - folders unchanged for a long time are stronger orphan candidates",
        "Date de la dernière modification (fichier le plus récent du dossier) - les dossiers inchangés depuis longtemps sont de meilleurs candidats orphelins",
        "Momento dell'ultima modifica (file più recente nella cartella) - le cartelle non modificate da molto tempo sono candidati orfani più probabili",
        "Momento de la última modificación (archivo más reciente de la carpeta) - las carpetas sin cambios desde hace mucho son candidatas huérfanas más probables",
        "Momento da última modificação (arquivo mais recente da pasta) - pastas sem alterações há muito tempo são candidatas a órfãs mais fortes"),
    "Gesamtgröße des Ordners bzw. der Datei": _e(
        "Total size of the folder or file",
        "Taille totale du dossier ou du fichier",
        "Dimensione totale della cartella o del file",
        "Tamaño total de la carpeta o del archivo",
        "Tamanho total da pasta ou do arquivo"),
    "Anzahl der enthaltenen Dateien": _e(
        "Number of files contained",
        "Nombre de fichiers contenus",
        "Numero di file contenuti",
        "Número de archivos contenidos",
        "Número de arquivos contidos"),

    # ---------- Stufen / Anzeige ----------
    "Belegt verwaist": _e("Confirmed orphan", "Orphelin avéré", "Orfano accertato",
                          "Huérfano confirmado", "Órfão comprovado"),
    "Wahrscheinlich": _e("Likely", "Probable", "Probabile", "Probable", "Provável"),
    "Unklar": _e("Unclear", "Incertain", "Incerto", "Poco claro", "Incerto"),

    "Konkreter Beleg für einen Überrest (Deinstallation im Paketprotokoll, Flatpak-/Snap-App nicht mehr installiert, Starter ohne Programm oder fehlende Systempfade), keine Hinweise auf Nutzung.": _e(
        "Concrete evidence of a leftover (uninstall in the package log, Flatpak/Snap app no longer installed, launcher without program or missing system paths), no signs of use.",
        "Preuve concrète d'un reste (désinstallation dans le journal des paquets, application Flatpak/Snap plus installée, lanceur sans programme ou chemins système manquants), aucun signe d'utilisation.",
        "Prova concreta di un residuo (disinstallazione nel log dei pacchetti, app Flatpak/Snap non più installata, avviatore senza programma o percorsi di sistema mancanti), nessun segno di utilizzo.",
        "Prueba concreta de un resto (desinstalación en el registro de paquetes, aplicación Flatpak/Snap ya no instalada, lanzador sin programa o rutas del sistema inexistentes), sin indicios de uso.",
        "Prova concreta de um resquício (desinstalação no log de pacotes, aplicativo Flatpak/Snap não mais instalado, lançador sem programa ou caminhos do sistema ausentes), sem sinais de uso."),
    "Kein ähnlich benanntes installiertes Programm, nicht kürzlich verändert, nicht in Benutzung - aber ohne harten Beleg.": _e(
        "No similarly named installed program, not recently modified, not in use - but without hard evidence.",
        "Aucun programme installé de nom similaire, pas modifié récemment, pas utilisé - mais sans preuve formelle.",
        "Nessun programma installato con nome simile, non modificato di recente, non in uso - ma senza prova certa.",
        "Ningún programa instalado con nombre parecido, no modificado recientemente, sin uso - pero sin prueba firme.",
        "Nenhum programa instalado com nome parecido, não modificado recentemente, sem uso - mas sem prova firme."),
    "Widersprüchliche Hinweise: kürzlich verändert, ähnlicher Name zu einem installierten Programm, läuft gerade oder hat einen aktiven Starter.": _e(
        "Conflicting signs: recently modified, name similar to an installed program, currently running or has an active launcher.",
        "Indices contradictoires : modifié récemment, nom similaire à un programme installé, en cours d'exécution ou lanceur actif.",
        "Indizi contrastanti: modificato di recente, nome simile a un programma installato, in esecuzione o con un avviatore attivo.",
        "Indicios contradictorios: modificado recientemente, nombre parecido a un programa instalado, en ejecución o con un lanzador activo.",
        "Sinais contraditórios: modificado recentemente, nome parecido com um programa instalado, em execução ou com um lançador ativo."),

    "Nur belegte Überreste": _e("Confirmed leftovers only", "Uniquement les restes avérés",
                                "Solo residui accertati", "Solo restos confirmados",
                                "Somente resquícios comprovados"),
    "Belegte + wahrscheinliche": _e("Confirmed + likely", "Avérés + probables",
                                    "Accertati + probabili", "Confirmados + probables",
                                    "Comprovados + prováveis"),
    "Alle Kandidaten": _e("All candidates", "Tous les candidats", "Tutti i candidati",
                          "Todos los candidatos", "Todos os candidatos"),

    # ---------- Zeitangaben ----------
    "{date} (heute)": _e("{date} (today)", "{date} (aujourd'hui)", "{date} (oggi)",
                         "{date} (hoy)", "{date} (hoje)"),
    "{date} (gestern)": _e("{date} (yesterday)", "{date} (hier)", "{date} (ieri)",
                           "{date} (ayer)", "{date} (ontem)"),
    "{date} (vor {n} Tagen)": _e("{date} ({n} days ago)", "{date} (il y a {n} jours)",
                                 "{date} ({n} giorni fa)", "{date} (hace {n} días)",
                                 "{date} (há {n} dias)"),
    "{date} (vor {n} Monat)": _e("{date} ({n} month ago)", "{date} (il y a {n} mois)",
                                 "{date} ({n} mese fa)", "{date} (hace {n} mes)",
                                 "{date} (há {n} mês)"),
    "{date} (vor {n} Monaten)": _e("{date} ({n} months ago)", "{date} (il y a {n} mois)",
                                   "{date} ({n} mesi fa)", "{date} (hace {n} meses)",
                                   "{date} (há {n} meses)"),
    "{date} (vor {n} Jahr)": _e("{date} ({n} year ago)", "{date} (il y a {n} an)",
                                "{date} ({n} anno fa)", "{date} (hace {n} año)",
                                "{date} (há {n} ano)"),
    "{date} (vor {n} Jahren)": _e("{date} ({n} years ago)", "{date} (il y a {n} ans)",
                                  "{date} ({n} anni fa)", "{date} (hace {n} años)",
                                  "{date} (há {n} anos)"),

    # ---------- Tabelle ----------
    "Geschützt (Whitelist) - wird nie zum Löschen vorgeschlagen": _e(
        "Protected (whitelist) - is never suggested for deletion",
        "Protégé (liste blanche) - n'est jamais proposé à la suppression",
        "Protetto (lista bianca) - non viene mai proposto per l'eliminazione",
        "Protegido (lista blanca) - nunca se propone para eliminar",
        "Protegido (lista de permissões) - nunca é sugerido para exclusão"),
    "unbekannt": _e("unknown", "inconnu", "sconosciuto", "desconocido", "desconhecido"),

    # ---------- Scan ----------
    "Lade installierte Pakete...": _e("Loading installed packages...", "Chargement des paquets installés...",
                                      "Caricamento dei pacchetti installati...", "Cargando paquetes instalados...",
                                      "Carregando pacotes instalados..."),
    "Lese {log}...": _e("Reading {log}...", "Lecture du {log}...",
                             "Lettura del {log}...", "Leyendo el {log}...",
                             "Lendo o {log}..."),
    "Zähle Einträge...": _e("Counting entries...", "Comptage des entrées...", "Conteggio delle voci...",
                            "Contando entradas...", "Contando entradas..."),
    "Scanne Dateisystem... (0/{total})": _e("Scanning file system... (0/{total})",
                                            "Analyse du système de fichiers... (0/{total})",
                                            "Scansione del file system... (0/{total})",
                                            "Analizando el sistema de archivos... (0/{total})",
                                            "Varrendo o sistema de arquivos... (0/{total})"),
    "Vergleiche {total} Einträge mit installierten Paketen...": _e(
        "Comparing {total} entries with installed packages...",
        "Comparaison de {total} entrées avec les paquets installés...",
        "Confronto di {total} voci con i pacchetti installati...",
        "Comparando {total} entradas con los paquetes instalados...",
        "Comparando {total} entradas com os pacotes instalados..."),
    "Prüfe Kandidaten (Prozesse, Starter, Konfigurationsdateien)...": _e(
        "Checking candidates (processes, launchers, configuration files)...",
        "Vérification des candidats (processus, lanceurs, fichiers de configuration)...",
        "Verifica dei candidati (processi, avviatori, file di configurazione)...",
        "Comprobando candidatos (procesos, lanzadores, archivos de configuración)...",
        "Verificando candidatos (processos, lançadores, arquivos de configuração)..."),
    "Scanne... das kann etwas dauern": _e("Scanning... this may take a while",
                                          "Analyse en cours... cela peut prendre un moment",
                                          "Scansione in corso... potrebbe richiedere un po' di tempo",
                                          "Analizando... esto puede tardar un poco",
                                          "Varrendo... isso pode levar algum tempo"),
    "Scan fehlgeschlagen: {message}": _e("Scan failed: {message}", "Échec de l'analyse : {message}",
                                         "Scansione non riuscita: {message}", "Error en el análisis: {message}",
                                         "Falha na varredura: {message}"),
    "Keine Kandidaten gefunden": _e("No candidates found", "Aucun candidat trouvé",
                                    "Nessun candidato trovato", "No se encontraron candidatos",
                                    "Nenhum candidato encontrado"),
    "{shown} von {total} Kandidaten angezeigt (zusammen {size}) - {confirmed} belegt, {likely} wahrscheinlich, {unclear} unklar": _e(
        "{shown} of {total} candidates shown (together {size}) - {confirmed} confirmed, {likely} likely, {unclear} unclear",
        "{shown} candidats sur {total} affichés (ensemble {size}) - {confirmed} avérés, {likely} probables, {unclear} incertains",
        "{shown} candidati su {total} mostrati (insieme {size}) - {confirmed} accertati, {likely} probabili, {unclear} incerti",
        "{shown} de {total} candidatos mostrados (en total {size}) - {confirmed} confirmados, {likely} probables, {unclear} poco claros",
        "{shown} de {total} candidatos exibidos (juntos {size}) - {confirmed} comprovados, {likely} prováveis, {unclear} incertos"),

    # ---------- Papierkorb-Dialog ----------
    "Papierkorb - Wiederherstellen": _e("Trash - Restore", "Corbeille - Restaurer", "Cestino - Ripristina",
                                        "Papelera - Restaurar", "Lixeira - Restaurar"),
    "Gelöschte Einträge - Mehrfachauswahl mit Strg/Umschalt möglich": _e(
        "Deleted entries - multiple selection with Ctrl/Shift possible",
        "Entrées supprimées - sélection multiple possible avec Ctrl/Maj",
        "Voci eliminate - selezione multipla possibile con Ctrl/Maiusc",
        "Entradas eliminadas - selección múltiple posible con Ctrl/Mayús",
        "Entradas excluídas - seleção múltipla possível com Ctrl/Shift"),
    "Wiederherstellen": _e("Restore", "Restaurer", "Ripristina", "Restaurar", "Restaurar"),
    "Stellt die markierten Einträge an ihrem ursprünglichen Ort wieder her": _e(
        "Restores the selected entries to their original location",
        "Restaure les entrées sélectionnées à leur emplacement d'origine",
        "Ripristina le voci selezionate nella loro posizione originale",
        "Restaura las entradas seleccionadas en su ubicación original",
        "Restaura as entradas selecionadas para o local original"),
    "Aktualisieren": _e("Refresh", "Actualiser", "Aggiorna", "Actualizar", "Atualizar"),
    "Papierkorb-Liste neu einlesen": _e("Reload the trash list", "Recharger la liste de la corbeille",
                                        "Rileggi l'elenco del cestino", "Volver a leer la lista de la papelera",
                                        "Recarregar a lista da lixeira"),
    "Schließen": _e("Close", "Fermer", "Chiudi", "Cerrar", "Fechar"),
    "Dialog schließen": _e("Close dialog", "Fermer la boîte de dialogue", "Chiudi la finestra",
                           "Cerrar el diálogo", "Fechar a caixa de diálogo"),
    "Fehler": _e("Error", "Erreur", "Errore", "Error", "Erro"),
    "Papierkorb konnte nicht gelesen werden:\n{error}": _e(
        "The trash could not be read:\n{error}",
        "Impossible de lire la corbeille :\n{error}",
        "Impossibile leggere il cestino:\n{error}",
        "No se pudo leer la papelera:\n{error}",
        "Não foi possível ler a lixeira:\n{error}"),
    "Papierkorb ist leer.": _e("The trash is empty.", "La corbeille est vide.", "Il cestino è vuoto.",
                               "La papelera está vacía.", "A lixeira está vazia."),
    "{original}  (gelöscht: {deleted})": _e("{original}  (deleted: {deleted})",
                                            "{original}  (supprimé : {deleted})",
                                            "{original}  (eliminato: {deleted})",
                                            "{original}  (eliminado: {deleted})",
                                            "{original}  (excluído: {deleted})"),
    "Fehler beim Wiederherstellen": _e("Error while restoring", "Erreur lors de la restauration",
                                       "Errore durante il ripristino", "Error al restaurar",
                                       "Erro ao restaurar"),
    "Wiederhergestellt": _e("Restored", "Restauré", "Ripristinato", "Restaurado", "Restaurado"),
    "{n} Element(e) wiederhergestellt.": _e("{n} item(s) restored.", "{n} élément(s) restauré(s).",
                                            "{n} elemento/i ripristinato/i.", "{n} elemento(s) restaurado(s).",
                                            "{n} item(ns) restaurado(s)."),

    # ---------- Prüf-Dialog ----------
    "Spricht dagegen": _e("Speaks against", "Va à l'encontre", "Va contro", "En contra", "Contra"),
    "Eher dagegen": _e("Rather against", "Plutôt contre", "Piuttosto contro", "Más bien en contra", "Mais contra"),
    "Spricht dafür": _e("Speaks in favor", "Va dans ce sens", "A favore", "A favor", "A favor"),
    "Eher dafür": _e("Rather in favor", "Plutôt pour", "Piuttosto a favore", "Más bien a favor", "Mais a favor"),
    "Info": _e("Info", "Info", "Info", "Info", "Info"),
    "Eintrag prüfen": _e("Verify entry", "Vérifier l'entrée", "Verifica voce", "Verificar entrada", "Verificar entrada"),
    "{size} ({count} Elemente)": _e("{size} ({count} items)", "{size} ({count} éléments)",
                                    "{size} ({count} elementi)", "{size} ({count} elementos)",
                                    "{size} ({count} itens)"),
    "Speicherort": _e("Location", "Emplacement", "Posizione", "Ubicación", "Local"),
    "Prüfe... das kann bei großen Ordnern einige Sekunden dauern.": _e(
        "Verifying... this can take a few seconds for large folders.",
        "Vérification... cela peut prendre quelques secondes pour les gros dossiers.",
        "Verifica in corso... può richiedere alcuni secondi per le cartelle grandi.",
        "Comprobando... puede tardar unos segundos en carpetas grandes.",
        "Verificando... isso pode levar alguns segundos em pastas grandes."),
    "Ordner öffnen": _e("Open folder", "Ouvrir le dossier", "Apri cartella", "Abrir carpeta", "Abrir pasta"),
    "Öffnet den Ordner im Dateimanager, um den Inhalt selbst anzusehen": _e(
        "Opens the folder in the file manager so you can look at the contents yourself",
        "Ouvre le dossier dans le gestionnaire de fichiers pour consulter le contenu vous-même",
        "Apre la cartella nel gestore di file per vedere il contenuto di persona",
        "Abre la carpeta en el administrador de archivos para ver el contenido usted mismo",
        "Abre a pasta no gerenciador de arquivos para você ver o conteúdo por conta própria"),
    "Prüfung fehlgeschlagen:": _e("Verification failed:", "Échec de la vérification :",
                                  "Verifica non riuscita:", "Error en la comprobación:",
                                  "Falha na verificação:"),
    "Einschätzung": _e("Assessment", "Évaluation", "Valutazione", "Valoración", "Avaliação"),
    "Stufe im Scan:": _e("Level in the scan:", "Niveau dans l'analyse :", "Livello nella scansione:",
                         "Nivel en el análisis:", "Nível na varredura:"),
    "Begründung aus dem Scan:": _e("Reasons from the scan:", "Justification issue de l'analyse :",
                                   "Motivazione dalla scansione:", "Motivos del análisis:",
                                   "Justificativa da varredura:"),
    "Einzelne Prüfungen": _e("Individual checks", "Vérifications individuelles", "Verifiche singole",
                             "Comprobaciones individuales", "Verificações individuais"),
    "Hinweis: Die Prüfung ersetzt nicht deinen Blick auf den Inhalt. Bei Unklarheit: Ordner öffnen, ansehen, im Zweifel schützen statt löschen.": _e(
        "Note: the check does not replace looking at the contents yourself. If in doubt: open the folder, look at it, and protect rather than delete.",
        "Remarque : la vérification ne remplace pas votre propre examen du contenu. En cas de doute : ouvrez le dossier, regardez, et protégez plutôt que supprimer.",
        "Nota: la verifica non sostituisce il tuo sguardo sul contenuto. In caso di dubbio: apri la cartella, guarda e proteggi invece di eliminare.",
        "Nota: la comprobación no sustituye que usted mismo mire el contenido. En caso de duda: abra la carpeta, mírela y proteja en lugar de eliminar.",
        "Observação: a verificação não substitui você olhar o conteúdo. Em caso de dúvida: abra a pasta, veja e proteja em vez de excluir."),

    # ---------- Hilfe-Dialog ----------
    "orphan-detector - Hilfe": _e("orphan-detector - Help", "orphan-detector - Aide", "orphan-detector - Guida",
                                  "orphan-detector - Ayuda", "orphan-detector - Ajuda"),
    "Inhaltsverzeichnis - Klick springt zum Abschnitt": _e(
        "Table of contents - click jumps to the section",
        "Table des matières - un clic mène à la section",
        "Indice - un clic porta alla sezione",
        "Índice - un clic salta a la sección",
        "Índice - um clique leva à seção"),

    # ---------- Menüs ----------
    "&Hilfe": _e("&Help", "&Aide", "A&iuto", "A&yuda", "A&juda"),
    "Hilfe": _e("Help", "Aide", "Aiuto", "Ayuda", "Ajuda"),
    "&Einstellungen": _e("&Settings", "&Paramètres", "&Impostazioni", "&Configuración", "&Configurações"),
    "&Sprache": _e("&Language", "&Langue", "&Lingua", "&Idioma", "&Idioma"),
    "Sprache der Benutzeroberfläche wählen": _e(
        "Choose the language of the user interface",
        "Choisir la langue de l'interface",
        "Scegli la lingua dell'interfaccia",
        "Elegir el idioma de la interfaz",
        "Escolher o idioma da interface"),
    "Sprache": _e("Language", "Langue", "Lingua", "Idioma", "Idioma"),
    "Die Sprache kann nicht gewechselt werden, solange ein Scan oder Löschvorgang läuft.": _e(
        "The language cannot be changed while a scan or deletion is running.",
        "La langue ne peut pas être changée pendant une analyse ou une suppression.",
        "La lingua non può essere cambiata mentre è in corso una scansione o un'eliminazione.",
        "No se puede cambiar el idioma mientras se ejecuta un análisis o una eliminación.",
        "O idioma não pode ser alterado enquanto uma varredura ou exclusão estiver em andamento."),

    "&Anleitung und Funktionsweise": _e("&Manual and how it works", "&Mode d'emploi et fonctionnement",
                                        "&Guida e funzionamento", "&Manual y funcionamiento",
                                        "&Manual e funcionamento"),
    "Ausführliche Beschreibung, was das Programm macht und wie es funktioniert": _e(
        "Detailed description of what the program does and how it works",
        "Description détaillée de ce que fait le programme et de son fonctionnement",
        "Descrizione dettagliata di cosa fa il programma e come funziona",
        "Descripción detallada de lo que hace el programa y cómo funciona",
        "Descrição detalhada do que o programa faz e como funciona"),
    "&Schnellstart": _e("&Quick start", "&Démarrage rapide", "&Avvio rapido", "&Inicio rápido", "&Início rápido"),
    "Die wichtigsten Schritte in Kürze": _e("The most important steps in brief", "Les étapes essentielles en bref",
                                            "I passaggi principali in breve", "Los pasos más importantes en breve",
                                            "Os passos mais importantes em resumo"),
    "&Ergebnisse überprüfen (Prüfen...)": _e("&Verify results (Verify...)", "&Vérifier les résultats (Vérifier...)",
                                             "&Verificare i risultati (Verifica...)", "&Verificar resultados (Verificar...)",
                                             "&Verificar resultados (Verificar...)"),
    "Wie du die Treffer verifizierst": _e("How to verify the hits", "Comment vérifier les résultats",
                                          "Come verificare i risultati", "Cómo verificar los resultados",
                                          "Como verificar os resultados"),
    "S&tufen und Score verstehen": _e("Understanding &tiers and score", "Comprendre les &niveaux et le score",
                                      "Capire &livelli e punteggio", "Entender &niveles y puntuación",
                                      "Entender &níveis e pontuação"),
    "Was „Belegt“, „Wahrscheinlich“ und „Unklar“ bedeuten": _e(
        "What “Confirmed”, “Likely” and “Unclear” mean",
        "Ce que signifient « Avéré », « Probable » et « Incertain »",
        "Cosa significano «Accertato», «Probabile» e «Incerto»",
        "Qué significan «Confirmado», «Probable» y «Poco claro»",
        "O que significam “Comprovado”, “Provável” e “Incerto”"),
    "Sch&utz, Löschen und Wiederherstellen": _e("Pr&otection, deleting and restoring",
                                                "Pr&otection, suppression et restauration",
                                                "Pro&tezione, eliminazione e ripristino",
                                                "Pro&tección, eliminación y restauración",
                                                "Pro&teção, exclusão e restauração"),
    "Whitelist, Papierkorb und Wiederherstellung": _e("Whitelist, trash and restoration",
                                                      "Liste blanche, corbeille et restauration",
                                                      "Lista bianca, cestino e ripristino",
                                                      "Lista blanca, papelera y restauración",
                                                      "Lista de permissões, lixeira e restauração"),
    "&Über orphan-detector": _e("&About orphan-detector", "À pr&opos d'orphan-detector",
                                "&Informazioni su orphan-detector", "&Acerca de orphan-detector",
                                "&Sobre o orphan-detector"),
    "Über orphan-detector": _e("About orphan-detector", "À propos d'orphan-detector",
                               "Informazioni su orphan-detector", "Acerca de orphan-detector",
                               "Sobre o orphan-detector"),
    "Version {version}": _e("Version {version}", "Version {version}", "Versione {version}",
                            "Versión {version}", "Versão {version}"),
    "Findet verwaiste Konfigurations-, Cache- und Datenordner im Home-Verzeichnis von Programmen, die nicht mehr installiert sind, schlägt sie vor und verschiebt sie auf Wunsch in den Papierkorb. Verwaiste Pakete lassen sich über „Verwaiste Pakete...“ in der Menüleiste prüfen und entfernen.": _e(
        "Finds orphaned configuration, cache and data folders in the home directory belonging to programs that are no longer installed, suggests them and moves them to the trash on request. Orphaned packages can be checked and removed via \u201cOrphaned packages...\u201d in the menu bar.",
        "Trouve les dossiers de configuration, de cache et de donn\u00e9es orphelins dans le r\u00e9pertoire personnel, appartenant \u00e0 des programmes qui ne sont plus install\u00e9s, les propose et les d\u00e9place vers la corbeille sur demande. Les paquets orphelins se v\u00e9rifient et se suppriment via \u00ab Paquets orphelins... \u00bb dans la barre de menus.",
        "Trova le cartelle di configurazione, cache e dati orfane nella directory home appartenenti a programmi non pi\u00f9 installati, le propone e, su richiesta, le sposta nel cestino. I pacchetti orfani si controllano e si rimuovono da \u00abPacchetti orfani...\u00bb nella barra dei menu.",
        "Encuentra carpetas hu\u00e9rfanas de configuraci\u00f3n, cach\u00e9 y datos en el directorio personal que pertenecen a programas que ya no est\u00e1n instalados, las propone y, si se desea, las mueve a la papelera. Los paquetes hu\u00e9rfanos se pueden revisar y eliminar desde \u00abPaquetes hu\u00e9rfanos...\u00bb en la barra de men\u00fas.",
        "Encontra pastas \u00f3rf\u00e3s de configura\u00e7\u00e3o, cache e dados no diret\u00f3rio pessoal pertencentes a programas que n\u00e3o est\u00e3o mais instalados, sugere-as e, se desejado, move-as para a lixeira. Os pacotes \u00f3rf\u00e3os podem ser verificados e removidos por \u201cPacotes \u00f3rf\u00e3os...\u201d na barra de menus."),
    "Hilfe: Menü <i>{menu}</i> oder Taste F1.": _e(
        "Help: <i>{menu}</i> menu or the F1 key.",
        "Aide : menu <i>{menu}</i> ou touche F1.",
        "Guida: menu <i>{menu}</i> o tasto F1.",
        "Ayuda: menú <i>{menu}</i> o tecla F1.",
        "Ajuda: menu <i>{menu}</i> ou tecla F1."),

    # ---------- Hauptfenster ----------
    "Suche nach Name oder Kategorie...": _e("Search by name or category...", "Rechercher par nom ou catégorie...",
                                            "Cerca per nome o categoria...", "Buscar por nombre o categoría...",
                                            "Pesquisar por nome ou categoria..."),
    "Ergebnisse nach Name, Pfad oder Kategorie filtern": _e(
        "Filter results by name, path or category",
        "Filtrer les résultats par nom, chemin ou catégorie",
        "Filtra i risultati per nome, percorso o categoria",
        "Filtrar resultados por nombre, ruta o categoría",
        "Filtrar resultados por nome, caminho ou categoria"),
    "Anzeigen:": _e("Show:", "Afficher :", "Mostra:", "Mostrar:", "Exibir:"),
    "Welche Stufen in der Tabelle sichtbar sind - und damit gelöscht werden dürfen": _e(
        "Which levels are visible in the table - and may therefore be deleted",
        "Quels niveaux sont visibles dans le tableau - et peuvent donc être supprimés",
        "Quali livelli sono visibili nella tabella - e possono quindi essere eliminati",
        "Qué niveles son visibles en la tabla - y por tanto pueden eliminarse",
        "Quais níveis ficam visíveis na tabela - e portanto podem ser excluídos"),
    "Nur belegte Überreste: am sichersten. Belegte + wahrscheinliche: Standard. Alle Kandidaten: zeigt auch unklare Einträge. Die Auswahl gilt auch fürs Löschen.": _e(
        "Confirmed leftovers only: safest. Confirmed + likely: default. All candidates: also shows unclear entries. The selection also applies to deleting.",
        "Uniquement les restes avérés : le plus sûr. Avérés + probables : par défaut. Tous les candidats : affiche aussi les entrées incertaines. Le choix s'applique aussi à la suppression.",
        "Solo residui accertati: il più sicuro. Accertati + probabili: predefinito. Tutti i candidati: mostra anche le voci incerte. La scelta vale anche per l'eliminazione.",
        "Solo restos confirmados: lo más seguro. Confirmados + probables: predeterminado. Todos los candidatos: muestra también las entradas poco claras. La selección también se aplica al eliminar.",
        "Somente resquícios comprovados: o mais seguro. Comprovados + prováveis: padrão. Todos os candidatos: mostra também entradas incertas. A seleção vale também para a exclusão."),
    "Alle sichtbaren auswählen": _e("Select all visible", "Sélectionner tout ce qui est visible",
                                    "Seleziona tutti i visibili", "Seleccionar todo lo visible",
                                    "Selecionar todos os visíveis"),
    "Hakt alle aktuell sichtbaren (gefilterten) Einträge an - geschützte werden übersprungen": _e(
        "Ticks all currently visible (filtered) entries - protected ones are skipped",
        "Coche toutes les entrées actuellement visibles (filtrées) - les entrées protégées sont ignorées",
        "Spunta tutte le voci attualmente visibili (filtrate) - quelle protette vengono saltate",
        "Marca todas las entradas actualmente visibles (filtradas) - las protegidas se omiten",
        "Marca todas as entradas atualmente visíveis (filtradas) - as protegidas são ignoradas"),
    "Scan-Ergebnisse - Rechtsklick auf einen Eintrag zum Schützen": _e(
        "Scan results - right-click an entry to protect it",
        "Résultats de l'analyse - clic droit sur une entrée pour la protéger",
        "Risultati della scansione - clic destro su una voce per proteggerla",
        "Resultados del análisis - clic derecho en una entrada para protegerla",
        "Resultados da varredura - clique com o botão direito em uma entrada para protegê-la"),
    "Scan": _e("Scan", "Analyser", "Scansiona", "Analizar", "Varrer"),
    "Startet die Suche nach verwaisten Konfigurations-, Cache- und Datenordnern": _e(
        "Starts the search for orphaned configuration, cache and data folders",
        "Lance la recherche de dossiers de configuration, de cache et de données orphelins",
        "Avvia la ricerca di cartelle di configurazione, cache e dati orfane",
        "Inicia la búsqueda de carpetas huérfanas de configuración, caché y datos",
        "Inicia a busca por pastas órfãs de configuração, cache e dados"),
    "Eintrag prüfen...": _e("Verify entry...", "Vérifier l'entrée...", "Verifica voce...",
                            "Verificar entrada...", "Verificar entrada..."),
    "Untersucht den markierten Eintrag genauer: Pakete, Paketprotokoll, laufende Prozesse, Inhalt und letzte Änderung": _e(
        "Examines the selected entry more closely: packages, package log, running processes, contents and last modification",
        "Examine de plus près l'entrée sélectionnée : paquets, journal des paquets, processus en cours, contenu et dernière modification",
        "Esamina più da vicino la voce selezionata: pacchetti, log dei pacchetti, processi in esecuzione, contenuto e ultima modifica",
        "Examina más a fondo la entrada seleccionada: paquetes, registro de paquetes, procesos en ejecución, contenido y última modificación",
        "Examina mais de perto a entrada selecionada: pacotes, log de pacotes, processos em execução, conteúdo e última modificação"),
    "Löschen (in Papierkorb)": _e("Delete (to trash)", "Supprimer (vers la corbeille)", "Elimina (nel cestino)",
                                  "Eliminar (a la papelera)", "Excluir (para a lixeira)"),
    "Verschiebt die angehakten Einträge in den Papierkorb (nur Stufen, die unter \"Anzeigen\" gewählt sind) - sie können wiederhergestellt werden": _e(
        "Moves the ticked entries to the trash (only levels selected under \"Show\") - they can be restored",
        "Déplace les entrées cochées vers la corbeille (uniquement les niveaux choisis sous « Afficher ») - elles peuvent être restaurées",
        "Sposta le voci spuntate nel cestino (solo i livelli scelti in \"Mostra\") - possono essere ripristinate",
        "Mueve las entradas marcadas a la papelera (solo los niveles elegidos en \"Mostrar\") - se pueden restaurar",
        "Move as entradas marcadas para a lixeira (somente os níveis escolhidos em \"Exibir\") - elas podem ser restauradas"),
    "Papierkorb / Wiederherstellen": _e("Trash / Restore", "Corbeille / Restaurer", "Cestino / Ripristina",
                                        "Papelera / Restaurar", "Lixeira / Restaurar"),
    "Öffnet den Papierkorb, um gelöschte Einträge wiederherzustellen": _e(
        "Opens the trash to restore deleted entries",
        "Ouvre la corbeille pour restaurer les entrées supprimées",
        "Apre il cestino per ripristinare le voci eliminate",
        "Abre la papelera para restaurar entradas eliminadas",
        "Abre a lixeira para restaurar entradas excluídas"),
    "Fortschritt des laufenden Scans": _e("Progress of the running scan", "Progression de l'analyse en cours",
                                          "Avanzamento della scansione in corso", "Progreso del análisis en curso",
                                          "Progresso da varredura em andamento"),
    "Ausgewählt: {n} Einträge ({size})": _e("Selected: {n} entries ({size})", "Sélectionné : {n} entrées ({size})",
                                            "Selezionate: {n} voci ({size})", "Seleccionadas: {n} entradas ({size})",
                                            "Selecionadas: {n} entradas ({size})"),
    "Anzahl und Gesamtgröße der angehakten Einträge - so viel Speicherplatz wird beim Löschen (in den Papierkorb) bewegt": _e(
        "Number and total size of the ticked entries - this much storage space is moved when deleting (to the trash)",
        "Nombre et taille totale des entrées cochées - c'est l'espace qui est déplacé lors de la suppression (vers la corbeille)",
        "Numero e dimensione totale delle voci spuntate - questo spazio viene spostato durante l'eliminazione (nel cestino)",
        "Número y tamaño total de las entradas marcadas - este espacio se mueve al eliminar (a la papelera)",
        "Número e tamanho total das entradas marcadas - esse espaço é movido na exclusão (para a lixeira)"),
    "Details zum markierten Eintrag": _e("Details of the selected entry", "Détails de l'entrée sélectionnée",
                                         "Dettagli della voce selezionata", "Detalles de la entrada seleccionada",
                                         "Detalhes da entrada selecionada"),
    "Bereit": _e("Ready", "Prêt", "Pronto", "Listo", "Pronto"),

    # ---------- Detailfeld ----------
    "Name": _e("Name", "Nom", "Nome", "Nombre", "Nome"),
    "Voller Pfad": _e("Full path", "Chemin complet", "Percorso completo", "Ruta completa", "Caminho completo"),
    "Begründung": _e("Reasons", "Justification", "Motivazione", "Motivos", "Justificativa"),
    "Kein ähnlich benanntes installiertes Programm gefunden": _e(
        "No similarly named installed program found",
        "Aucun programme installé de nom similaire trouvé",
        "Nessun programma installato con nome simile trovato",
        "No se encontró ningún programa instalado con nombre parecido",
        "Nenhum programa instalado com nome parecido encontrado"),
    "Tipp: Rechtsklick -> Prüfen... untersucht diesen Eintrag genauer.": _e(
        "Tip: right-click -> Verify... examines this entry more closely.",
        "Astuce : clic droit -> Vérifier... examine cette entrée de plus près.",
        "Suggerimento: clic destro -> Verifica... esamina questa voce più da vicino.",
        "Consejo: clic derecho -> Verificar... examina esta entrada más a fondo.",
        "Dica: clique direito -> Verificar... examina esta entrada mais de perto."),
    "[Geschützt - wird nie zum Löschen vorgeschlagen]": _e(
        "[Protected - is never suggested for deletion]",
        "[Protégé - n'est jamais proposé à la suppression]",
        "[Protetto - non viene mai proposto per l'eliminazione]",
        "[Protegido - nunca se propone para eliminar]",
        "[Protegido - nunca é sugerido para exclusão]"),

    # ---------- Kontextmenü ----------
    "Prüfen...": _e("Verify...", "Vérifier...", "Verifica...", "Verificar...", "Verificar..."),
    "Untersucht diesen Eintrag genauer (Pakete, Paketprotokoll, Prozesse, Inhalt, letzte Änderung)": _e(
        "Examines this entry more closely (packages, package log, processes, contents, last modification)",
        "Examine cette entrée de plus près (paquets, journal des paquets, processus, contenu, dernière modification)",
        "Esamina questa voce più da vicino (pacchetti, log dei pacchetti, processi, contenuto, ultima modifica)",
        "Examina esta entrada más a fondo (paquetes, registro de paquetes, procesos, contenido, última modificación)",
        "Examina esta entrada mais de perto (pacotes, log de pacotes, processos, conteúdo, última modificação)"),
    "Bereits geschützt": _e("Already protected", "Déjà protégé", "Già protetto", "Ya protegido", "Já protegido"),
    "Dieser Eintrag steht bereits auf der Whitelist": _e(
        "This entry is already on the whitelist", "Cette entrée est déjà dans la liste blanche",
        "Questa voce è già nella lista bianca", "Esta entrada ya está en la lista blanca",
        "Esta entrada já está na lista de permissões"),
    "Schützen (zur Whitelist hinzufügen)": _e("Protect (add to whitelist)", "Protéger (ajouter à la liste blanche)",
                                              "Proteggi (aggiungi alla lista bianca)",
                                              "Proteger (añadir a la lista blanca)",
                                              "Proteger (adicionar à lista de permissões)"),
    "Nimmt den Ordnernamen in die Whitelist auf - er wird nie wieder zum Löschen vorgeschlagen": _e(
        "Adds the folder name to the whitelist - it will never be suggested for deletion again",
        "Ajoute le nom du dossier à la liste blanche - il ne sera plus jamais proposé à la suppression",
        "Aggiunge il nome della cartella alla lista bianca - non verrà mai più proposta per l'eliminazione",
        "Añade el nombre de la carpeta a la lista blanca - nunca volverá a proponerse para eliminar",
        "Adiciona o nome da pasta à lista de permissões - ela nunca mais será sugerida para exclusão"),
    "Prüfen": _e("Verify", "Vérifier", "Verifica", "Verificar", "Verificar"),
    "Bitte zuerst einen Eintrag in der Tabelle markieren.": _e(
        "Please select an entry in the table first.",
        "Veuillez d'abord sélectionner une entrée dans le tableau.",
        "Seleziona prima una voce nella tabella.",
        "Seleccione primero una entrada en la tabla.",
        "Selecione primeiro uma entrada na tabela."),
    "Geschützt: {name}": _e("Protected: {name}", "Protégé : {name}", "Protetto: {name}",
                            "Protegido: {name}", "Protegido: {name}"),

    # ---------- Löschen ----------
    "Löschen": _e("Delete", "Supprimer", "Elimina", "Eliminar", "Excluir"),
    "Keine Einträge ausgewählt.": _e("No entries selected.", "Aucune entrée sélectionnée.",
                                     "Nessuna voce selezionata.", "Ninguna entrada seleccionada.",
                                     "Nenhuma entrada selecionada."),
    "Geschützte Einträge übersprungen": _e("Protected entries skipped", "Entrées protégées ignorées",
                                           "Voci protette saltate", "Entradas protegidas omitidas",
                                           "Entradas protegidas ignoradas"),
    "{n} Eintrag/Einträge sind geschützt oder gehören zu einer Stufe, die in der aktuellen Anzeige ({view}) nicht enthalten ist, und werden übersprungen:\n\n{names}": _e(
        "{n} entry/entries are protected or belong to a level that is not included in the current view ({view}) and will be skipped:\n\n{names}",
        "{n} entrée(s) sont protégées ou appartiennent à un niveau absent de l'affichage actuel ({view}) et seront ignorées :\n\n{names}",
        "{n} voce/i sono protette o appartengono a un livello non incluso nella vista attuale ({view}) e verranno saltate:\n\n{names}",
        "{n} entrada(s) están protegidas o pertenecen a un nivel que no está incluido en la vista actual ({view}) y se omitirán:\n\n{names}",
        "{n} entrada(s) estão protegidas ou pertencem a um nível que não está incluído na exibição atual ({view}) e serão ignoradas:\n\n{names}"),
    "... und {n} weitere": _e("... and {n} more", "... et {n} autres", "... e altri {n}",
                              "... y {n} más", "... e mais {n}"),
    "ACHTUNG: {n} Eintrag/Einträge stammen aus dem Ordner 'data' (~/.local/share, zusammen {size}). Dort liegen oft persönliche Daten wie Spielstände, Profile oder Datenbanken. Wirf vorher einen Blick hinein (Rechtsklick -> Prüfen...).\n\n": _e(
        "WARNING: {n} entry/entries come from the 'data' folder (~/.local/share, together {size}). It often contains personal data such as save games, profiles or databases. Take a look inside first (right-click -> Verify...).\n\n",
        "ATTENTION : {n} entrée(s) proviennent du dossier 'data' (~/.local/share, ensemble {size}). Il contient souvent des données personnelles comme des sauvegardes de jeu, des profils ou des bases de données. Jetez-y d'abord un œil (clic droit -> Vérifier...).\n\n",
        "ATTENZIONE: {n} voce/i provengono dalla cartella 'data' (~/.local/share, insieme {size}). Contiene spesso dati personali come salvataggi di giochi, profili o database. Dai prima un'occhiata al contenuto (clic destro -> Verifica...).\n\n",
        "ATENCIÓN: {n} entrada(s) proceden de la carpeta 'data' (~/.local/share, en total {size}). Allí suele haber datos personales como partidas guardadas, perfiles o bases de datos. Eche antes un vistazo (clic derecho -> Verificar...).\n\n",
        "ATENÇÃO: {n} entrada(s) vêm da pasta 'data' (~/.local/share, juntas {size}). Ali costumam estar dados pessoais como jogos salvos, perfis ou bancos de dados. Dê uma olhada antes (clique direito -> Verificar...).\n\n"),
    "HINWEIS: {n} Eintrag/Einträge sind als 'Unklar' eingestuft - es gibt widersprüchliche Hinweise, ob sie noch gebraucht werden.\n\n": _e(
        "NOTE: {n} entry/entries are classified as 'Unclear' - there are conflicting signs as to whether they are still needed.\n\n",
        "REMARQUE : {n} entrée(s) sont classées « Incertain » - des indices contradictoires laissent douter qu'elles soient encore utiles.\n\n",
        "NOTA: {n} voce/i sono classificate come 'Incerto' - ci sono indizi contrastanti sul fatto che servano ancora.\n\n",
        "NOTA: {n} entrada(s) están clasificadas como 'Poco claro' - hay indicios contradictorios sobre si todavía se necesitan.\n\n",
        "OBSERVAÇÃO: {n} entrada(s) estão classificadas como 'Incerto' - há sinais contraditórios sobre se ainda são necessárias.\n\n"),
    "Löschen bestätigen": _e("Confirm deletion", "Confirmer la suppression", "Conferma eliminazione",
                             "Confirmar eliminación", "Confirmar exclusão"),
    "{n} Element(e) in den Papierkorb verschieben?\n\nGesamtgröße: {size}\n\n{warnings}{preview}": _e(
        "Move {n} item(s) to the trash?\n\nTotal size: {size}\n\n{warnings}{preview}",
        "Déplacer {n} élément(s) vers la corbeille ?\n\nTaille totale : {size}\n\n{warnings}{preview}",
        "Spostare {n} elemento/i nel cestino?\n\nDimensione totale: {size}\n\n{warnings}{preview}",
        "¿Mover {n} elemento(s) a la papelera?\n\nTamaño total: {size}\n\n{warnings}{preview}",
        "Mover {n} item(ns) para a lixeira?\n\nTamanho total: {size}\n\n{warnings}{preview}"),
    "Ja": _e("Yes", "Oui", "Sì", "Sí", "Sim"),
    "Nein": _e("No", "Non", "No", "No", "Não"),
    "Lösche...": _e("Deleting...", "Suppression...", "Eliminazione...", "Eliminando...", "Excluindo..."),
    "Fehler beim Löschen": _e("Error while deleting", "Erreur lors de la suppression",
                              "Errore durante l'eliminazione", "Error al eliminar", "Erro ao excluir"),
    "{n} Element(e) gelöscht": _e("{n} item(s) deleted", "{n} élément(s) supprimé(s)",
                                  "{n} elemento/i eliminato/i", "{n} elemento(s) eliminado(s)",
                                  "{n} item(ns) excluído(s)"),
    ", {n} Fehler": _e(", {n} error(s)", ", {n} erreur(s)", ", {n} errore/i", ", {n} error(es)", ", {n} erro(s)"),

    # ---------- Beschreibungen der Tags (core/evidence.py) ----------
    "Laut {log} deinstalliert: {value}": _e(
        "Uninstalled according to the {log}: {value}",
        "Désinstallé d'après le {log} : {value}",
        "Disinstallato secondo il {log}: {value}",
        "Desinstalado según el {log}: {value}",
        "Desinstalado de acordo com o {log}: {value}"),
    "Seit der Deinstallation nicht mehr verändert": _e(
        "Not modified since the uninstallation", "Non modifié depuis la désinstallation",
        "Non modificato dalla disinstallazione", "Sin modificar desde la desinstalación",
        "Não modificado desde a desinstalação"),
    "Nach der Deinstallation noch verändert - wird eventuell weiter benutzt": _e(
        "Modified after the uninstallation - may still be in use",
        "Modifié après la désinstallation - peut-être encore utilisé",
        "Modificato dopo la disinstallazione - forse ancora in uso",
        "Modificado tras la desinstalación - quizá se sigue usando",
        "Modificado após a desinstalação - talvez ainda esteja em uso"),
    "Zuletzt vor {value} Tag(en) verändert - Score abgewertet": _e(
        "Last modified {value} day(s) ago - score lowered",
        "Dernière modification il y a {value} jour(s) - score abaissé",
        "Ultima modifica {value} giorno/i fa - punteggio ridotto",
        "Última modificación hace {value} día(s) - puntuación reducida",
        "Última modificação há {value} dia(s) - pontuação reduzida"),
    "Starter-Datei zeigt auf ein nicht mehr vorhandenes Programm: {value}": _e(
        "Launcher file points to a program that no longer exists: {value}",
        "Le fichier lanceur pointe vers un programme qui n'existe plus : {value}",
        "Il file di avvio punta a un programma che non esiste più: {value}",
        "El archivo lanzador apunta a un programa que ya no existe: {value}",
        "O arquivo lançador aponta para um programa que não existe mais: {value}"),
    "Starter-Datei mit vorhandenem Programm (Autostart/Dienst): {value}": _e(
        "Launcher file with an existing program (autostart/service): {value}",
        "Fichier lanceur avec un programme existant (démarrage automatique/service) : {value}",
        "File di avvio con programma esistente (avvio automatico/servizio): {value}",
        "Archivo lanzador con programa existente (inicio automático/servicio): {value}",
        "Arquivo lançador com programa existente (inicialização automática/serviço): {value}"),
    "Konfigurationsdateien nennen Systempfade, die nicht mehr existieren ({value})": _e(
        "Configuration files name system paths that no longer exist ({value})",
        "Les fichiers de configuration mentionnent des chemins système qui n'existent plus ({value})",
        "I file di configurazione indicano percorsi di sistema che non esistono più ({value})",
        "Los archivos de configuración nombran rutas del sistema que ya no existen ({value})",
        "Os arquivos de configuração citam caminhos do sistema que não existem mais ({value})"),
    "Wird gerade benutzt: {value}": _e("Currently in use: {value}", "Actuellement utilisé : {value}",
                                       "Attualmente in uso: {value}", "En uso actualmente: {value}",
                                       "Em uso no momento: {value}"),
    "Bekannter System-/Desktop-Ordner": _e("Known system/desktop folder", "Dossier système/bureau connu",
                                           "Cartella di sistema/desktop nota", "Carpeta conocida del sistema/escritorio",
                                           "Pasta conhecida do sistema/desktop"),
    "Name ist zu {value} % ähnlich zu einem installierten Paket": _e(
        "Name is {value} % similar to an installed package",
        "Le nom est similaire à {value} % à un paquet installé",
        "Il nome è simile al {value} % a un pacchetto installato",
        "El nombre es un {value} % similar a un paquete instalado",
        "O nome é {value} % semelhante a um pacote instalado"),
    "Name enthält/ist enthalten in: {value}": _e(
        "Name contains / is contained in: {value}", "Le nom contient / est contenu dans : {value}",
        "Il nome contiene / è contenuto in: {value}", "El nombre contiene / está contenido en: {value}",
        "O nome contém / está contido em: {value}"),
    "Hersteller-Ordner von: {value}": _e("Vendor folder of: {value}", "Dossier d'éditeur de : {value}",
                                         "Cartella del produttore di: {value}", "Carpeta del fabricante de: {value}",
                                         "Pasta do fabricante de: {value}"),
}


# Übersetzungen der Einzelprüfung (core/verify.py) einbinden
from core.i18n_verify import VERIFY_T as _VERIFY_T  # noqa: E402

_T.update(_VERIFY_T)

# Übersetzungen der Internetabfrage (core/webinfo.py) einbinden
from core.i18n_web import WEB_T as _WEB_T  # noqa: E402

_T.update(_WEB_T)

from core.i18n_config import CONFIG_T as _CONFIG_T  # noqa: E402

_T.update(_CONFIG_T)

# Übersetzungen von "Verwaiste Pakete" (core/pkg_report.py, ui/pkg_dialog.py) einbinden
from core.i18n_pkgs import PKGS_T as _PKGS_T  # noqa: E402

_T.update(_PKGS_T)
