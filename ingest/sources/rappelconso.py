# -*- coding: utf-8 -*-
"""RappelConso — jeu de données V2 (V1 dépréciée), data.economie.gouv.fr (ODS v2.1).

Les RAPPELS sont une priorité de la veille (décision utilisateur 2026-12-05). 2 requêtes par exécution :
1. recherche plein texte « tunisie » → rappels de produits mentionnant la Tunisie (marqués origine TN) ;
2. les RECENT_LIMIT derniers rappels → build_digest.py ne retient que les sujets prioritaires
   (contaminants et pesticides alimentaires, chimie textile — config_sources.py : trend_themes).
"""
from http_client import get

SOURCE_NAME = "RappelConso"
DATASET = "rappelconso-v2-gtin-trie"
BASE = f"https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/{DATASET}/records"
TUNISIA_URL = f"{BASE}?where=search(%22tunisie%22)&limit=40&order_by=date_publication%20DESC"
RECENT_LIMIT = 100
RECENT_URL = f"{BASE}?limit={RECENT_LIMIT}&order_by=date_publication%20DESC"


def _item(rec: dict, tunisia: bool) -> dict:
    libelle = rec.get("libelle") or ""
    marque = rec.get("marque_produit") or ""
    motif = rec.get("motif_rappel") or ""
    risque = rec.get("risques_encourus") or ""
    detail = rec.get("description_complementaire_risque") or ""
    categorie = rec.get("categorie_produit") or ""
    sous_categorie = rec.get("sous_categorie_produit") or ""
    title = "Rappel — " + (libelle or motif or "produit non précisé") + (f" ({marque})" if marque else "")
    summary = " ".join(filter(None, [
        f"Catégorie : {categorie}{' / ' + sous_categorie if sous_categorie else ''}." if categorie else "",
        f"Motif : {motif}." if motif else "",
        f"Risque : {risque}." if risque else "",
        detail,
    ])) or "Rappel de produit — détail non renseigné."
    return {
        "source": SOURCE_NAME,
        "source_type": "gov_fr",
        "url": rec.get("lien_vers_la_fiche_rappel") or "https://rappel.conso.gouv.fr/",
        "title": title,
        "summary": summary,
        "lang": "fr",
        "published_at": (rec.get("date_publication") or "")[:10],
        "scope": "export",
        "countries_origin": ["TN"] if tunisia else [],
        "categories_produit": [c for c in (categorie, sous_categorie) if c],
        # Chaque entrée du jeu est un rappel produit : gravité explicite, pas de devinette (F4)
        "severity": "CRITICAL",
        "severity_reason": "Rappel produit — chaque entrée du jeu RappelConso est un rappel (source officielle DGCCRF)",
    }


def collect() -> dict:
    try:
        tunisia = get(TUNISIA_URL, accept="application/json").json().get("results", [])
        recent = get(RECENT_URL, accept="application/json").json().get("results", [])
        items, seen = [], set()
        for rec, is_tn in [(r, True) for r in tunisia] + [(r, False) for r in recent]:
            it = _item(rec, is_tn)
            if it["url"] in seen:
                continue
            seen.add(it["url"])
            items.append(it)
        return {"source": SOURCE_NAME, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": SOURCE_NAME, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
