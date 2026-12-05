# -*- coding: utf-8 -*-
"""Études scientifiques récentes — API REST Europe PMC (EMBL-EBI, publique, sans clé).

3 requêtes ciblées (titre) :
- « Études Tunisie » : contaminants / pesticides / résidus dans les aliments, l'eau, les sols agricoles, avec la
  Tunisie dans le TITRE (12 derniers mois) ;
- « EFSA Journal » : avis scientifiques EFSA (ISSN 1831-4732) des 60 derniers jours, retenus par sujet à l'ingestion ;
- « Études textile » : chimie des textiles / cuir (PFAS, phtalates, colorants azoïques, formaldéhyde, biocides…).

Seuls titre, revue, auteurs, date et DOI sont repris — jamais le résumé (droit d'auteur) : lien vers l'article.
"""
import datetime
import html
import re

from http_client import get

API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

TOPIC = ('(aflatoxin* OR mycotoxin* OR ochratoxin* OR patulin OR fumonisin* OR "pesticide residue*" OR pesticide* '
         'OR "heavy metal*" OR "trace metal*" OR "trace element*" OR cadmium OR mercury OR arsenic OR lead '
         'OR "veterinary drug*" OR "antibiotic residue*" OR histamine OR acrylamide OR "polycyclic aromatic" '
         'OR contaminant* OR contamination OR microplastic*)')
FOOD_CTX = ('(food* OR milk OR dairy OR cereal* OR wheat OR barley OR olive* OR fish OR seafood OR meat OR fruit* '
            'OR vegetable* OR spice* OR honey OR dates OR water OR feed OR consumer* OR dietary OR "risk assessment" '
            'OR soil* OR crop*)')
TEX = '(TITLE:textile* OR TITLE:clothing OR TITLE:garment* OR TITLE:apparel OR TITLE:fabric* OR TITLE:leather)'
TEX_CHEM = ('(TITLE:PFAS OR TITLE:perfluor* OR TITLE:phthalate* OR TITLE:azo OR TITLE:"hazardous chemical*" '
            'OR TITLE:formaldehyde OR TITLE:"heavy metal*" OR TITLE:biocide* OR TITLE:pesticide* OR TITLE:chromium '
            'OR TITLE:bisphenol* OR TITLE:"flame retardant*" OR TITLE:"restricted substance*")')
TEX_CTX = ('(exposure OR consumer* OR skin OR dermal OR "human health" OR regulat* OR leach* OR migration '
           'OR occurrence OR risk)')


def _since(days: int) -> str:
    return (datetime.date.today() - datetime.timedelta(days=days)).isoformat()


def _query(q: str, size: int) -> list[dict]:
    r = get(API, accept="application/json",
            params={"query": q, "format": "json", "pageSize": size, "sort": "P_PDATE_D desc", "resultType": "lite"})
    return r.json().get("resultList", {}).get("result", [])


def _clean(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(html.unescape(t or "")))).strip()


def _item(rec: dict, source: str, scope: str) -> dict:
    doi = rec.get("doi")
    url = f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/{rec.get('source', 'MED')}/{rec.get('id')}"
    authors = rec.get("authorString") or ""
    if len(authors) > 120:
        authors = authors[:117].rsplit(",", 1)[0] + ", et al."
    journal = rec.get("journalTitle") or rec.get("bookOrReportDetails", {}).get("publisher") or "revue non précisée"
    summary = " ".join(filter(None, [
        f"Étude publiée dans « {journal} ».",
        f"Auteurs : {authors}." if authors else "",
        "Accès libre." if rec.get("isOpenAccess") == "Y" else "",
        f"DOI {doi}." if doi else "",
        "Information scientifique : ni texte réglementaire ni obligation.",
    ]))
    return {
        "source": source,
        "source_type": "science",
        "scope": scope,
        "url": url,
        "title": _clean(rec.get("title", "")).rstrip("."),
        "summary": summary,
        "lang": "en",
        "published_at": (rec.get("firstPublicationDate") or str(rec.get("pubYear") or ""))[:10],
        "refs": [f"DOI {doi}"] if doi else [],
    }


def _collect(source: str, scope: str, query: str, size: int) -> dict:
    try:
        items = [_item(rec, source, scope) for rec in _query(query, size) if rec.get("title")]
        return {"source": source, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": source, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}


def collect_tunisia() -> dict:
    q = (f"(TITLE:Tunisia OR TITLE:Tunisian) AND TITLE:{TOPIC} AND TITLE_ABS:{FOOD_CTX} "
         f"AND FIRST_PDATE:[{_since(365)} TO 3000-01-01]")
    return _collect("Études Tunisie (Europe PMC)", "tn", q, 50)


def collect_efsa() -> dict:
    q = f'ISSN:"1831-4732" AND FIRST_PDATE:[{_since(60)} TO 3000-01-01]'
    return _collect("EFSA Journal (Europe PMC)", "export", q, 200)


def collect_textile() -> dict:
    q = f"{TEX} AND {TEX_CHEM} AND TITLE_ABS:{TEX_CTX} AND FIRST_PDATE:[{_since(180)} TO 3000-01-01]"
    return _collect("Études textile (Europe PMC)", "export", q, 60)
