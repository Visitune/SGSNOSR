# -*- coding: utf-8 -*-
"""JORT — Journal Officiel de la République Tunisienne (PRD v0.3 §5.1, cœur du produit).

Accès via jort.tn, archive numérique INDÉPENDANTE qui indexe les PDF officiels
de l'Imprimerie Officielle (iort.tn). Chaque article pointe vers le sommaire
jort.tn et cite le PDF officiel ; seule la version ARABE fait foi (loi 93-64).

Chaîne (1 + N requêtes/jour, N = ISSUES_PER_RUN) :
1. /browse/journal-officiel/<année>/ → numéros publiés (version fr) ;
2. pour les N derniers numéros : sommaire structuré (#sommaire : ministère en
   <h4>, puis un <li> par texte : acte, objet, page) + JSON-LD PublicationIssue
   (date, PDF officiel).
Le tri par SUJET (themes.py) et l'élimination du bruit (nominations,
concours…) sont faits dans build_digest.py, pas ici.
"""
import datetime
import json
import re
import time
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from http_client import get

SOURCE_NAME = "JORT"
BASE = "https://jort.tn"
ISSUES_PER_RUN = 3


def _issue_urls(year: int) -> list[tuple[int, str]]:
    r = get(f"{BASE}/browse/journal-officiel/{year}/")
    nums = {int(n) for n in re.findall(rf'href="/view/journal-officiel/fr/{year}/(\d+)/"', r.text)}
    return [(n, f"{BASE}/view/journal-officiel/fr/{year}/{n:03d}/") for n in sorted(nums, reverse=True)]


def _issue_meta(soup: BeautifulSoup) -> dict:
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except ValueError:
            continue
        for obj in data if isinstance(data, list) else [data]:
            if obj.get("@type") == "PublicationIssue":
                media = obj.get("associatedMedia") or {}
                return {
                    "date": obj.get("datePublished", ""),
                    "number": obj.get("issueNumber", ""),
                    "pdf": media.get("contentUrl", ""),
                }
    return {"date": "", "number": "", "pdf": ""}


def _parse_issue(url: str) -> list[dict]:
    r = get(url)
    soup = BeautifulSoup(r.text, "html.parser")
    meta = _issue_meta(soup)
    ar_url = url.replace("/fr/", "/ar/")
    sommaire = soup.find(id="sommaire")
    if sommaire is None:
        raise ValueError(f"sommaire introuvable dans {url} (structure jort.tn modifiée ?)")

    items = []
    ministere = ""
    for el in sommaire.find_all(["h4", "li"]):
        if el.name == "h4":
            ministere = el.get_text(" ", strip=True)
            continue
        link = el.find("a", href=True)
        if link is None:
            continue
        acte = link.get_text(" ", strip=True)
        spans = el.find_all("span")
        objet = ""
        page = ""
        for sp in spans:
            txt = sp.get_text(" ", strip=True)
            if txt.startswith("—"):
                objet = txt.lstrip("— ").strip()
            elif re.fullmatch(r"p\.\s*\d+", txt):
                page = txt
        title = f"{acte} — {objet}" if objet else acte
        summary = " · ".join(filter(None, [
            f"JORT n° {meta['number']} du {meta['date']}",
            ministere,
            page,
            "Traduction française pour information — seul le texte arabe fait foi (loi 93-64)",
            f"Version arabe : {ar_url}",
            f"PDF officiel : {meta['pdf']}" if meta["pdf"] else "",
        ]))
        ref = re.search(r"(Décret|Loi|Arrêté|Décision|Décret-loi)[^—]*?n° ?\d{4}-\d+", acte)
        items.append({
            "source": SOURCE_NAME,
            "source_type": "gov_tn",
            "scope": "tn",
            "url": urljoin(BASE, link["href"]),
            "title": title,
            "summary": summary,
            "lang": "fr",
            "published_at": meta["date"],
            "refs": [ref.group(0)] if ref else [],
        })
    return items


def collect() -> dict:
    try:
        year = datetime.date.today().year
        issues = _issue_urls(year)
        if len(issues) < ISSUES_PER_RUN:  # début d'année : compléter avec l'année précédente
            issues += _issue_urls(year - 1)
        if not issues:
            return {"source": SOURCE_NAME, "status": "failed",
                    "error": "aucun numéro trouvé (structure jort.tn modifiée ?)", "items": []}
        items = []
        for _, url in issues[:ISSUES_PER_RUN]:
            time.sleep(1)  # politesse
            items += _parse_issue(url)
        if not items:
            return {"source": SOURCE_NAME, "status": "failed",
                    "error": "sommaires vides (structure jort.tn modifiée ?)", "items": []}
        return {"source": SOURCE_NAME, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": SOURCE_NAME, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
