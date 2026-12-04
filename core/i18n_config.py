"""
core/i18n_config.py

Übersetzungen der Meldungen zur beschädigten Konfigurationsdatei (ui/gui.py).
Wird von core/i18n.py eingebunden. Reihenfolge: en, fr, it, es, pt_BR
"""


def _e(en, fr, it, es, pt):
    return {"en": en, "fr": fr, "it": it, "es": es, "pt_BR": pt}


CONFIG_T = {

    "Konfiguration beschädigt": _e(
        "Configuration damaged", "Configuration endommagée", "Configurazione danneggiata",
        "Configuración dañada", "Configuração danificada"),
    "Die Konfigurationsdatei konnte nicht gelesen werden:\n{path}\n\nFehler: {error}\n\nOhne sie sind die Whitelist (geschützte Ordner) und deine Einstellungen nicht verfügbar. Aus Sicherheitsgründen ist das Löschen deshalb gesperrt.": _e(
        "The configuration file could not be read:\n{path}\n\nError: {error}\n\nWithout it, the whitelist (protected folders) and your settings are not available. For safety, deleting is therefore locked.",
        "Le fichier de configuration n'a pas pu être lu :\n{path}\n\nErreur : {error}\n\nSans lui, la liste blanche (dossiers protégés) et vos paramètres ne sont pas disponibles. Par sécurité, la suppression est donc verrouillée.",
        "Il file di configurazione non può essere letto:\n{path}\n\nErrore: {error}\n\nSenza di esso, la whitelist (cartelle protette) e le tue impostazioni non sono disponibili. Per sicurezza, l'eliminazione è quindi bloccata.",
        "No se pudo leer el archivo de configuración:\n{path}\n\nError: {error}\n\nSin él, la lista blanca (carpetas protegidas) y tus ajustes no están disponibles. Por seguridad, la eliminación queda bloqueada.",
        "Não foi possível ler o arquivo de configuração:\n{path}\n\nErro: {error}\n\nSem ele, a lista de permissões (pastas protegidas) e suas configurações não estão disponíveis. Por segurança, a exclusão fica bloqueada."),
    "Eine Kopie der defekten Datei wurde gespeichert:\n{backup}": _e(
        "A copy of the damaged file was saved:\n{backup}",
        "Une copie du fichier endommagé a été enregistrée :\n{backup}",
        "È stata salvata una copia del file danneggiato:\n{backup}",
        "Se guardó una copia del archivo dañado:\n{backup}",
        "Uma cópia do arquivo danificado foi salva:\n{backup}"),
    "Mit leerer Konfiguration neu beginnen": _e(
        "Start over with an empty configuration", "Repartir avec une configuration vide",
        "Ricomincia con una configurazione vuota", "Empezar de nuevo con una configuración vacía",
        "Recomeçar com uma configuração vazia"),
    "Konfigurationsordner öffnen": _e(
        "Open configuration folder", "Ouvrir le dossier de configuration", "Apri la cartella di configurazione",
        "Abrir carpeta de configuración", "Abrir pasta de configuração"),
    "Gesperrt weiterarbeiten": _e(
        "Continue with deleting locked", "Continuer avec la suppression verrouillée",
        "Continua con l'eliminazione bloccata", "Continuar con la eliminación bloqueada",
        "Continuar com a exclusão bloqueada"),
    "Konfiguration wurde neu angelegt. Die defekte Datei bleibt als Sicherung erhalten.": _e(
        "Configuration was recreated. The damaged file is kept as a backup.",
        "La configuration a été recréée. Le fichier endommagé est conservé comme sauvegarde.",
        "La configurazione è stata ricreata. Il file danneggiato viene conservato come backup.",
        "Se volvió a crear la configuración. El archivo dañado se conserva como copia de seguridad.",
        "A configuração foi recriada. O arquivo danificado é mantido como backup."),
    "Löschen gesperrt": _e("Deleting locked", "Suppression verrouillée", "Eliminazione bloccata",
                           "Eliminación bloqueada", "Exclusão bloqueada"),
    "Das Löschen ist gesperrt, weil die Konfigurationsdatei beschädigt ist (die Whitelist ist nicht verfügbar).\n\nRepariere die Datei {path} und starte das Programm neu, oder wähle beim Start „Mit leerer Konfiguration neu beginnen“.": _e(
        "Deleting is locked because the configuration file is damaged (the whitelist is not available).\n\nRepair the file {path} and restart the program, or choose \"Start over with an empty configuration\" at startup.",
        "La suppression est verrouillée car le fichier de configuration est endommagé (la liste blanche n'est pas disponible).\n\nRépare le fichier {path} et redémarre le programme, ou choisis « Repartir avec une configuration vide » au démarrage.",
        "L'eliminazione è bloccata perché il file di configurazione è danneggiato (la whitelist non è disponibile).\n\nRipara il file {path} e riavvia il programma, oppure scegli «Ricomincia con una configurazione vuota» all'avvio.",
        "La eliminación está bloqueada porque el archivo de configuración está dañado (la lista blanca no está disponible).\n\nRepara el archivo {path} y reinicia el programa, o elige «Empezar de nuevo con una configuración vacía» al iniciar.",
        "A exclusão está bloqueada porque o arquivo de configuração está danificado (a lista de permissões não está disponível).\n\nRepare o arquivo {path} e reinicie o programa, ou escolha «Recomeçar com uma configuração vazia» ao iniciar."),
    "Geschützt, aber nur bis zum Beenden (Konfiguration beschädigt): {name}": _e(
        "Protected, but only until exit (configuration damaged): {name}",
        "Protégé, mais seulement jusqu'à la fermeture (configuration endommagée) : {name}",
        "Protetto, ma solo fino alla chiusura (configurazione danneggiata): {name}",
        "Protegido, pero solo hasta cerrar (configuración dañada): {name}",
        "Protegido, mas apenas até sair (configuração danificada): {name}"),
}
