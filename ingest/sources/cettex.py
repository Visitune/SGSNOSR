# -*- coding: utf-8 -*-
"""CETTEX — bulletins « Veille réglementaire » (PDF) du Centre technique du textile.

Constat du 2026-12-05 : dernier bulletin publié = n° 04-2021. La collecte
réussit, mais build_digest.py déclarera la source « stale » (max_age_days) :
le badge de santé l'affiche, « aucune nouveauté » ne passe pas pour « à jour ».
Site en HTTP uniquement (HTTPS injoignable).
"""
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from http_client import get

SOURCE_NAME = "CETTEX"
URL = "http://www.cettex.com.tn/fr/veille-reglementaire"


def collect() -> dict:
    try:
        r = get(URL)
        soup = BeautifulSoup(r.text, "html.parser")
        items, seen = [], set()
        for a in soup.find_all("a", href=True):
            label = a.get_text(" ", strip=True)
            m = re.search(r"veille r[èée]g?l?ementaire\s*(?:n°\s*)?(\d{2})-(\d{4})", label, re.I)
            if not m or a["href"] in seen:
                continue
            seen.add(a["href"])
            numero, annee = m.group(1), m.group(2)
            items.append({
                "source": SOURCE_NAME,
                "source_type": "gov_tn",
                "scope": "tn",
                "url": urljoin(URL, a["href"]),
                "title": f"CETTEX — Veille réglementaire n° {numero}-{annee}",
                "summary": "Bulletin de veille législative et réglementaire du secteur textile-habillement (PDF CETTEX).",
                "lang": "fr",
                # Bulletins numérotés par année, sans date de parution : on retient l'année seule
                "published_at": annee,
                "refs": [f"CETTEX VR {numero}-{annee}"],
            })
        if not items:
            return {"source": SOURCE_NAME, "status": "failed",
                    "error": "aucun bulletin trouvé (structure CETTEX modifiée ?)", "items": []}
        return {"source": SOURCE_NAME, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": SOURCE_NAME, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
