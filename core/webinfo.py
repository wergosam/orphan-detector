"""
core/webinfo.py

Internetabfrage zu EINEM Eintrag: "Was ist das eigentlich?"

Es wird nur auf ausdrückliche Anforderung des Nutzers (Rechtsklick ->
"Im Internet nachschlagen...") ins Netz gegangen, und es wird nur der
Ordnername (bzw. daraus abgeleitete Suchbegriffe) übertragen - keine
Pfade, keine Dateinamen, keine Inhalte.

Ordnernamen sind oft nicht der Paketname ("bookmark15.pystaterc",
"org.mozilla.firefox", "foo-cache", "foorc"). Deshalb werden aus dem Namen
mehrere Suchbegriffe abgeleitet (siehe search_terms) und jeder Begriff
bei mehreren Quellen abgefragt:

    - Arch-Linux-Paketsuche (offizielle Repos)  archlinux.org
    - AUR (Arch User Repository)                aur.archlinux.org
    - PyPI (Python-Pakete)                      pypi.org
    - npm (JavaScript/Electron-Programme)       registry.npmjs.org

Zusätzlich werden Websuche-Adressen (DuckDuckGo) geliefert, die die GUI im
Browser öffnen kann.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple

from core import distro
from core.version import __version__
from core.log import get_logger

log = get_logger(__name__)

TIMEOUT_SECONDS = 8
MAX_HITS_PER_SOURCE = 5
MAX_TERMS = 5
REPOLOGY_MAX_TERMS = 3    # Repology bittet um wenige Anfragen: nur die wahrscheinlichsten Begriffe
MIN_TERM_LENGTH = 3

ARCH_SEARCH_URL = "https://archlinux.org/packages/search/json/?q={q}"
AUR_SEARCH_URL = "https://aur.archlinux.org/rpc/v5/search/{q}?by=name"
REPOLOGY_URL = "https://repology.org/api/v1/projects/?search={q}"
PYPI_URL = "https://pypi.org/pypi/{q}/json"
NPM_SEARCH_URL = "https://registry.npmjs.org/-/v1/search?text={q}&size=5"
WEB_SEARCH_URL = "https://duckduckgo.com/?q={q}"

# Namensbestandteile, die allein nichts über das Programm aussagen
_GENERIC = {
    "config", "cache", "share", "local", "data", "state", "app", "apps", "com", "org", "net", "io",
    "de", "www", "the", "user", "users", "settings", "default", "backup", "old", "new", "tmp", "temp",
    "log", "logs", "desktop", "flatpak", "snap", "var", "bin", "lib",
    # Dateiendungen
    "json", "conf", "cfg", "ini", "db", "sqlite", "bak", "dat", "xml", "yaml", "yml", "toml", "lock",
}

# Endungen, die vom eigentlichen Programmnamen abgezogen werden
_SUFFIXES = (
    "rc", "-bin", "-git", "-nightly", "-beta", "-dev", "-cache", "-data", "-config",
    "-settings", "-state", "-backup", "-old", "-new", "-gtk", "-qt",
)

# Dateiendungen, die Ordner-/Dateinamen oft tragen
_FILE_EXT = re.compile(r"\.(json|conf|cfg|ini|db|sqlite|log|bak|old|dat|xml|yaml|yml|toml|lock|tmp)$")


@dataclass(slots=True)
class WebHit:

    source: str            # "arch", "aur", "repology", "pypi" oder "npm"
    name: str
    description: str = ""
    version: str = ""
    url: str = ""          # Projektseite des Programms
    page_url: str = ""     # Seite des Pakets bei der Quelle
    repo: str = ""         # z. B. "extra" (nur Arch)
    exact: bool = False    # Name stimmt genau mit dem Suchbegriff überein
    term: str = ""         # Suchbegriff, mit dem der Treffer gefunden wurde


@dataclass(slots=True)
class WebInfo:

    query: str                                                      # Hauptsuchbegriff
    terms: List[str] = field(default_factory=list)                  # alle abgefragten Suchbegriffe
    hits: List[WebHit] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    search_urls: List[Tuple[str, str]] = field(default_factory=list)  # (Beschriftung, Adresse)
    search_url: str = ""                                            # erste Websuche (für den Button)
    offline: bool = False                                           # keine Anfrage war erfolgreich
    family: str = distro.UNKNOWN                                    # Distributionsfamilie, die die Quellen bestimmt


# -----------------------------
# Suchbegriffe aus dem Ordnernamen
# -----------------------------

def _normalize(text: str) -> str:

    return re.sub(r"[\s_]+", "-", text.strip().lower())


def _variants(token: str) -> List[str]:
    """Programmnamen-Varianten eines Namensteils: ohne Endung, Versionsnummer, rc/-git/..."""

    out = []

    def add(value: str):
        value = value.strip("-")
        if len(value) >= MIN_TERM_LENGTH and value not in _GENERIC and value not in out:
            out.append(value)

    add(token)

    current = _FILE_EXT.sub("", token)
    add(current)

    # Versionsnummern am Ende entfernen: "bookmark15" -> "bookmark", "foo-2.1" -> "foo"
    no_version = re.sub(r"[-]?v?\d+([.\-]\d+)*$", "", current)
    add(no_version)

    for base in {current, no_version}:
        for suffix in _SUFFIXES:
            if base.endswith(suffix) and len(base) - len(suffix) >= MIN_TERM_LENGTH:
                add(base[: -len(suffix)])

    return out


def search_terms(folder_name: str) -> List[str]:
    """
    Leitet aus einem Ordnernamen Suchbegriffe ab, der wahrscheinlichste zuerst:

        "bookmark15.pystaterc" -> pystaterc, pystate, bookmark15, bookmark ...
        ".config/vlc"          -> vlc
        "org.mozilla.firefox"  -> firefox, mozilla
        "Visual Studio_Code"   -> visual-studio-code

    Der vollständige Name kommt zuerst, danach die Namensteile von hinten nach
    vorn (bei "org.mozilla.firefox" oder "name.endung" steckt der Programmname
    meist hinten).
    """

    name = _normalize(folder_name.strip().lstrip("."))

    terms: List[str] = []

    def add_all(values):
        for value in values:
            if value not in terms:
                terms.append(value)

    if len(name) >= 2:
        add_all([name])

    # Versionsnummer am Ende ("foo-2.1") nicht an den Punkten zerlegen
    split_name = re.sub(r"[-]?v?\d+(\.\d+)+$", "", name) or name

    parts = [p for p in re.split(r"[./]+", split_name) if p]

    if len(parts) > 1:
        for part in reversed(parts):
            add_all(_variants(part))
    else:
        add_all(_variants(name))

    return terms[:MAX_TERMS]


def clean_query(folder_name: str) -> str:
    """Hauptsuchbegriff (erster Eintrag von search_terms)."""

    terms = search_terms(folder_name)

    return terms[0] if terms else ""


def web_search_urls(folder_name: str, terms: List[str], location: str = "") -> List[Tuple[str, str]]:
    """
    Websuche-Adressen: zuerst der exakte Ordnername mit Speicherort
    (\"name\" ~/.config), dann je Suchbegriff eine Suche nach dem Programm.
    """

    bare = folder_name.strip()
    urls = []

    exact_query = f'"{bare}" {location}'.strip()
    urls.append((exact_query, WEB_SEARCH_URL.format(q=urllib.parse.quote_plus(exact_query))))

    for term in terms:

        if term == bare.lstrip(".").lower():
            continue

        query = f'"{term}" linux program'
        urls.append((query, WEB_SEARCH_URL.format(q=urllib.parse.quote_plus(query))))

    return urls


def web_search_url(folder_name: str) -> str:
    """Einzelne Websuche-Adresse zu einem Ordnernamen (Rückfall für die GUI)."""

    return web_search_urls(folder_name, [])[0][1]


# -----------------------------
# HTTP
# -----------------------------

def _get_json(url: str):

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"orphan-detector/{__version__}",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8", errors="replace"))


def _error_text(exc: Exception) -> str:

    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"

    if isinstance(exc, urllib.error.URLError):
        return str(exc.reason)

    return str(exc) or exc.__class__.__name__


def _is_network_error(exc: Exception) -> bool:

    if isinstance(exc, urllib.error.HTTPError):
        return False   # Server antwortet - nur eben ohne Treffer (z. B. 404 bei PyPI)

    return isinstance(exc, (urllib.error.URLError, TimeoutError, OSError))


# -----------------------------
# Antworten auswerten
# -----------------------------

def parse_arch(data: dict, query: str) -> List[WebHit]:
    """Arch-Paketsuche; Treffer, die nur in der Beschreibung vorkommen, werden verworfen."""

    hits = []

    for entry in (data or {}).get("results", []):

        name = str(entry.get("pkgname", ""))

        if not name or query not in name.lower():
            continue

        repo = str(entry.get("repo", ""))
        arch = str(entry.get("arch", ""))

        hits.append(
            WebHit(
                source="arch",
                name=name,
                description=str(entry.get("pkgdesc", "")),
                version=str(entry.get("pkgver", "")),
                url=str(entry.get("url", "") or ""),
                page_url=f"https://archlinux.org/packages/{repo}/{arch}/{name}/" if repo and arch else "",
                repo=repo,
                exact=(name.lower() == query),
                term=query,
            )
        )

    return hits


def parse_aur(data: dict, query: str) -> List[WebHit]:

    hits = []

    for entry in (data or {}).get("results", []):

        name = str(entry.get("Name", ""))

        if not name:
            continue

        hits.append(
            WebHit(
                source="aur",
                name=name,
                description=str(entry.get("Description", "") or ""),
                version=str(entry.get("Version", "")),
                url=str(entry.get("URL", "") or ""),
                page_url=f"https://aur.archlinux.org/packages/{urllib.parse.quote(name)}",
                exact=(name.lower() == query),
                term=query,
            )
        )

    return hits


# Präfixe der Repology-Repositories je Distributionsfamilie (zum Hervorheben)
_REPO_PREFIXES = {
    distro.ARCH: ("arch",),
    distro.DEBIAN: ("debian_", "ubuntu_"),
    distro.FEDORA: ("fedora_", "epel_", "centos_"),
    distro.SUSE: ("opensuse_",),
}


def parse_repology(data: dict, query: str, family: str = distro.UNKNOWN) -> List[WebHit]:
    """
    Repology liefert {Projektname: [Paketeinträge verschiedener Repositories]}.
    Behalten werden Projekte, deren Name den Suchbegriff enthält; als Beschreibung
    dient die erste vorhandene Kurzbeschreibung, als Repo-Angabe die Repositories
    der eigenen Distributionsfamilie (falls vorhanden).
    """

    hits = []

    if not isinstance(data, dict):
        return hits

    prefixes = _REPO_PREFIXES.get(family, ())

    for project, packages in data.items():

        if not isinstance(project, str) or query not in project.lower() or not isinstance(packages, list):
            continue

        summary = ""
        version = ""
        own_repos: List[str] = []

        for pkg in packages:

            if not isinstance(pkg, dict):
                continue

            summary = summary or str(pkg.get("summary", "") or "")

            repo = str(pkg.get("repo", ""))

            if prefixes and repo.startswith(prefixes) and repo not in own_repos:
                own_repos.append(repo)
                version = version or str(pkg.get("version", ""))

        if not version and packages and isinstance(packages[0], dict):
            version = str(packages[0].get("version", ""))

        page = f"https://repology.org/project/{urllib.parse.quote(project)}/versions"

        hits.append(
            WebHit(
                source="repology",
                name=project,
                description=summary,
                version=version,
                page_url=page,
                repo=", ".join(own_repos[:3]),
                exact=(project.lower() == query),
                term=query,
            )
        )

    return hits


def parse_pypi(data: dict, query: str) -> List[WebHit]:
    """PyPI liefert bei einem existierenden Paketnamen genau einen Treffer."""

    info = (data or {}).get("info") or {}
    name = str(info.get("name", ""))

    if not name:
        return []

    urls = info.get("project_urls") or {}
    home = str(info.get("home_page") or urls.get("Homepage") or urls.get("Source") or "")

    return [
        WebHit(
            source="pypi",
            name=name,
            description=str(info.get("summary", "") or ""),
            version=str(info.get("version", "")),
            url=home,
            page_url=str(info.get("package_url") or f"https://pypi.org/project/{urllib.parse.quote(name)}/"),
            exact=(_normalize(name) == query),
            term=query,
        )
    ]


def parse_npm(data: dict, query: str) -> List[WebHit]:
    """npm-Suche; nur Pakete, deren Name den Suchbegriff enthält."""

    hits = []

    for obj in (data or {}).get("objects", []):

        pkg = obj.get("package") or {}
        name = str(pkg.get("name", ""))

        if not name or query not in name.lower():
            continue

        links = pkg.get("links") or {}

        hits.append(
            WebHit(
                source="npm",
                name=name,
                description=str(pkg.get("description", "") or ""),
                version=str(pkg.get("version", "")),
                url=str(links.get("homepage", "") or ""),
                page_url=str(links.get("npm", "") or ""),
                exact=(name.lower() == query),
                term=query,
            )
        )

    return hits


# (Beschriftung, URL-Vorlage, Parser, höchstens so viele Suchbegriffe)
Source = Tuple[str, str, Callable, int]


def sources_for(family: str) -> Tuple[Source, ...]:
    """
    Arch-Familie: offizielle Arch-Repos und AUR. Alle anderen Familien
    (Debian, Fedora, SUSE, unbekannt): Repology, das deren Repositories
    gesammelt durchsuchbar macht. PyPI und npm gibt es immer.
    """

    common = (
        ("PyPI", PYPI_URL, parse_pypi, MAX_TERMS),
        ("npm", NPM_SEARCH_URL, parse_npm, MAX_TERMS),
    )

    if family == distro.ARCH:
        return (
            ("Arch Linux", ARCH_SEARCH_URL, parse_arch, MAX_TERMS),
            ("AUR", AUR_SEARCH_URL, parse_aur, MAX_TERMS),
        ) + common

    def repology(data, term):
        return parse_repology(data, term, family)

    return (("Repology", REPOLOGY_URL, repology, REPOLOGY_MAX_TERMS),) + common


def _rank(hit: WebHit, term_order: dict):
    """Genaue Treffer zuerst, dann nach Wahrscheinlichkeit des Suchbegriffs, dann kurze Namen."""

    name = hit.name.lower()

    return (not hit.exact, term_order.get(hit.term, 99), not name.startswith(hit.term), len(name), name)


def _query_one(label: str, template: str, parser: Callable, term: str):
    """Eine Anfrage (Quelle x Suchbegriff). Gibt (Treffer, Fehlertext, Netzwerkfehler?) zurück."""

    url = template.format(q=urllib.parse.quote(term, safe=""))

    try:
        return parser(_get_json(url), term), "", False

    except Exception as exc:  # noqa: BLE001 - jede Störung soll nur gemeldet werden
        log.debug("Abfrage %s (%s) fehlgeschlagen: %s", label, term, exc)

        # 404 ist bei PyPI "gibt es nicht" und kein Fehler
        if isinstance(exc, urllib.error.HTTPError) and exc.code == 404:
            return [], "", False

        return [], f"{label}: {_error_text(exc)}", _is_network_error(exc)


# -----------------------------
# Einstieg
# -----------------------------

def lookup(folder_name: str, location: str = "", family: Optional[str] = None) -> WebInfo:
    """
    Fragt alle Quellen mit allen abgeleiteten Suchbegriffen ab (parallel).
    Wirft nie eine Ausnahme: Fehler stehen in WebInfo.errors, und wenn keine
    einzige Anfrage das Netz erreicht hat, ist WebInfo.offline gesetzt.

    location: Speicherort für die Websuche, z. B. "~/.config".
    family: Distributionsfamilie (Standard: dieses System); bestimmt die Quellen.
    """

    family = family or distro.current().family

    terms = search_terms(folder_name)
    info = WebInfo(query=terms[0] if terms else "", terms=terms, family=family)

    info.search_urls = web_search_urls(folder_name, terms, location)
    info.search_url = info.search_urls[0][1]

    if not terms:
        return info

    jobs = [
        (label, template, parser, term)
        for label, template, parser, max_terms in sources_for(family)
        for term in terms[:max_terms]
    ]

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda job: _query_one(*job), jobs))

    network_failures = 0
    seen_errors: List[str] = []
    all_hits: List[WebHit] = []

    for hits, error, is_network in results:

        all_hits.extend(hits)

        if error:
            if is_network:
                network_failures += 1
            if error not in seen_errors:
                seen_errors.append(error)

    info.errors = seen_errors
    info.offline = network_failures == len(jobs)

    # gleiche Pakete (Quelle + Name) nur einmal, den besten Suchbegriff behalten
    term_order = {term: i for i, term in enumerate(terms)}
    unique = {}

    for hit in sorted(all_hits, key=lambda h: _rank(h, term_order)):
        unique.setdefault((hit.source, hit.name.lower()), hit)

    per_source: dict = {}

    for hit in sorted(unique.values(), key=lambda h: _rank(h, term_order)):

        count = per_source.get(hit.source, 0)

        if count < MAX_HITS_PER_SOURCE:
            info.hits.append(hit)
            per_source[hit.source] = count + 1

    return info
