# -*- coding: utf-8 -*-
"""Food Safety Horizon Scan — jeux de données publiés (github.com/Visitune/FOOD-SAFETY-HORIZON-SCAN, docs/data).

On lit seulement les fichiers JSON publiés (aucun code repris : dépôt sans licence déclarée) :
- news.json : actualités (EFSA, ANSES, DGCCRF, Food Navigator, Food Safety News…) ;
- recalls.json : rappels de ~90 autorités dans le monde, vérifiés contre la source officielle (URL fournie).

Le filtrage (contaminants, pesticides, nouvelles réglementations UE, chimie textile) est fait dans
build_digest.py (config_sources.py : trend_themes). Les rappels RASFF et RappelConso sont ignorés ici :
ces sources sont déjà collectées directement.
"""
import datetime

from http_client import get

BASE = "https://raw.githubusercontent.com/Visitune/FOOD-SAFETY-HORIZON-SCAN/main/docs/data"
NEWS_URL = f"{BASE}/news.json"
RECALLS_URL = f"{BASE}/recalls.json"
NEWS_SOURCE = "Horizon Scan — actualités"
RECALLS_SOURCE = "Horizon Scan — rappels mondiaux"
RECALL_DAYS = 90
FR_SOURCES = {"ANSES", "DGCCRF"}
DIRECT_SOURCES = ("rasff", "rappelconso")  # déjà collectées par SHAMAR


def collect_news() -> dict:
    try:
        rows = get(NEWS_URL, accept="application/json").json()
        items = []
        for x in rows:
            title, link = (x.get("Title") or "").strip(), (x.get("Link") or "").strip()
            if not title or not link:
                continue
            src = x.get("Source") or "?"
            kind = " / ".join(v for v in (x.get("Event"), x.get("Category")) if v)
            items.append({
                "source": NEWS_SOURCE,
                "source_type": "news",
                "scope": "export",
                "url": link,
                "title": title,
                "summary": " ".join(filter(None, [
                    f"Publié par {src}" + (f" ({kind})." if kind else "."),
                    f"Danger cité : {x['Pathogen']}." if x.get("Pathogen") else "",
                    "Actualité relayée par Food Safety Horizon Scan — vérifier la source.",
                ])),
                "lang": "fr" if src in FR_SOURCES else "en",
                "published_at": (x.get("Published (UTC)") or "")[:10],
                "publisher": src,
            })
        return {"source": NEWS_SOURCE, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": NEWS_SOURCE, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}


def collect_recalls() -> dict:
    try:
        rows = get(RECALLS_URL, accept="application/json").json()
        since = (datetime.date.today() - datetime.timedelta(days=RECALL_DAYS)).isoformat()
        items = []
        for x in rows:
            src = x.get("Source") or "?"
            date, url = (x.get("Date") or "")[:10], (x.get("URL") or "").strip()
            if not url or not date or date < since or any(d in src.lower().replace(" ", "") for d in DIRECT_SOURCES):
                continue
            product = x.get("Product") or "produit non précisé"
            brand = x.get("Brand") or x.get("Company") or ""
            country = x.get("Country") or ""
            items.append({
                "source": RECALLS_SOURCE,
                "source_type": "recall",
                "scope": "export",
                "url": url,
                "title": f"Rappel — {product}" + (f" ({brand})" if brand else "") + (f" — {country}" if country else ""),
                "summary": " ".join(filter(None, [
                    f"Danger : {x['Pathogen']}." if x.get("Pathogen") else "",
                    f"Motif : {x['Reason']}." if x.get("Reason") else "",
                    f"Autorité : {src}.",
                    "Rappel relayé par Food Safety Horizon Scan — fiche officielle en lien.",
                ])),
                "lang": "en",
                "published_at": date,
                "categories_produit": [product],
                "dangers": [x["Pathogen"]] if x.get("Pathogen") else [],
            })
        return {"source": RECALLS_SOURCE, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": RECALLS_SOURCE, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
