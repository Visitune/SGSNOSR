# -*- coding: utf-8 -*-
"""JORTAGRI (ONAGRI) — textes du JORT relevant du ministère de l'agriculture
(PRD v0.3 §5.1) : sécurité sanitaire, pesticides, résidus, médicaments
vétérinaires, agriculture biologique…

Page : tableau #example (Référence « رائد عدد : N بتاريخ jj/mm/aaaa », Type,
Titre arabe + lien PDF, Date). La page liste tout l'historique (~5 Mo) :
1 requête/jour, on ne parse que les MAX_ROWS premières lignes (les plus récentes).
"""
import re

from bs4 import BeautifulSoup

from http_client import get

SOURCE_NAME = "JORTAGRI (ONAGRI)"
URL = "https://www.onagri.nat.tn/Legislation-Jortagri/fr/146"
MAX_ROWS = 60


def _head_rows(html: str) -> str:
    """Tronque le HTML après MAX_ROWS lignes de tableau (évite de parser 5 Mo)."""
    start = html.find("<tbody")
    if start < 0:
        raise ValueError("tableau Jortagri introuvable (structure ONAGRI modifiée ?)")
    end = start
    for _ in range(MAX_ROWS):
        nxt = html.find("</tr>", end + 1)
        if nxt < 0:
            break
        end = nxt
    return "<table>" + html[start:end + 5] + "</tbody></table>"


def collect() -> dict:
    try:
        r = get(URL)
        soup = BeautifulSoup(_head_rows(r.text), "html.parser")
        items = []
        for tr in soup.find_all("tr"):
            tds = tr.find_all("td")
            if len(tds) < 3:
                continue
            reference = tds[0].get_text(" ", strip=True)
            type_acte = tds[1].get_text(" ", strip=True)
            link = tds[2].find("a", href=True)
            if link is None:
                continue
            title = link.get_text(" ", strip=True)
            m = re.search(r"(\d+)\D+(\d{2})/(\d{2})/(\d{4})", reference)
            num, date = (m.group(1), f"{m.group(4)}-{m.group(3)}-{m.group(2)}") if m else ("", "")
            summary = " · ".join(filter(None, [
                f"JORT n° {num} du {date}" if num else reference,
                type_acte,
                "Texte en arabe (seul le texte arabe fait foi) — PDF diffusé par l'ONAGRI",
            ]))
            items.append({
                "source": SOURCE_NAME,
                "source_type": "gov_tn",
                "scope": "tn",
                "url": link["href"].strip(),
                "title": title,
                "summary": summary,
                "lang": "ar",
                "published_at": date,
            })
        if not items:
            return {"source": SOURCE_NAME, "status": "failed",
                    "error": "aucune ligne exploitable (structure ONAGRI modifiée ?)", "items": []}
        return {"source": SOURCE_NAME, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": SOURCE_NAME, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
