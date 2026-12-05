# -*- coding: utf-8 -*-
"""Safety Gate (ex-RAPEX) — API XML officielle publique, sans clé (PRD §5.2).

Chaîne : index de tous les rapports hebdomadaires → détail du plus récent
(nouveau rapport chaque vendredi). 2 requêtes par exécution, sans clé.
Le niveau Safety Gate (« Serious risk » / « Alert » / « Notification »)
fournit la gravité explicite — jamais devinée (F4 : motif affiché).
"""
import xml.etree.ElementTree as ET

from http_client import get
from themes import fold, mentions_tunisia

SOURCE_NAME = "Safety Gate"
LIST_URL = "https://ec.europa.eu/safety-gate-alerts/api/download/weeklyReport/list/xml/en"

# Niveau Safety Gate → gravité SHAMAR (non-alimentaire : plafond HIGH)
LEVEL_MAP = {
    "serious risk": ("HIGH", "Niveau Safety Gate : risque sérieux"),
    "alert": ("MEDIUM", "Niveau Safety Gate : alerte"),
    "notification": ("LOW", "Niveau Safety Gate : notification informative"),
}


def _txt(el, tag: str) -> str:
    child = el.find(tag)
    return (child.text or "").strip() if child is not None else ""


def collect() -> dict:
    try:
        r = get(LIST_URL, accept="application/xml")
        root = ET.fromstring(r.content)

        # Premier <weeklyReport> = plus récent (liste triée décroissante)
        report = root.find("weeklyReport")
        if report is None:
            return {"source": SOURCE_NAME, "status": "failed",
                    "error": "index des rapports vide", "items": []}
        reference = _txt(report, "reference")
        pub = _txt(report, "publicationDate")  # jj/mm/aaaa
        detail_url = _txt(report, "URL").replace("&amp;", "&")

        d = get(detail_url, accept="application/xml")
        detail = ET.fromstring(d.content)

        # Chaque alerte = élément <notifications> (pluriel) racine Safety-Gate
        items = []
        for idx, note in enumerate(detail.findall("notifications"), start=1):
            level = _txt(note, "level") or "Notification"
            severity, reason = LEVEL_MAP.get(level.lower(), ("MEDIUM", f"Niveau Safety Gate : {level}"))
            name = _txt(note, "name") or _txt(note, "product")
            category = _txt(note, "category")
            brand = _txt(note, "brand")
            case = _txt(note, "caseNumber")
            title = f"{name}" + (f" — {brand}" if brand else "") + (f" [{case}]" if case else "")
            summary = " ".join(filter(None, [
                f"Catégorie : {category}." if category else "",
                _txt(note, "description"),
                f"Danger : {_txt(note, 'danger')}" if _txt(note, "danger") else "",
                f"Pays notifiant : {_txt(note, 'notifyingCountry')}. "
                f"Pays d'origine : {_txt(note, 'countryOfOrigin')}." if _txt(note, "countryOfOrigin") else "",
                f"Mesures : {_txt(note, 'measures')}" if _txt(note, "measures") else "",
            ]))
            # URL officielle : le XML de détail (fichier hebdomadaire) + ancre du dossier
            # (caseNumber unique → empreinte par alerte, pas par rapport)
            pub_iso = ""
            if "/" in pub:
                jj, mm, aaaa = pub.split("/")
                pub_iso = f"{aaaa}-{mm}-{jj}"
            items.append({
                "source": SOURCE_NAME,
                "source_type": "gov_eu",
                "url": f"{detail_url}#{case or idx}",
                "title": title or f"Alerte Safety Gate {case}",
                "summary": summary,
                "lang": "en",
                "published_at": pub_iso,
                "scope": "export",
                # Volet export : seule l'origine Tunisie compte (filtre build_digest.py)
                "countries_origin": ["TN"] if mentions_tunisia(fold(_txt(note, "countryOfOrigin"))) else [],
                "categories_produit": [category] if category else [],
                "dangers": [_txt(note, "riskType")] if _txt(note, "riskType") else [],
                "severity": severity,
                "severity_reason": reason,
                "refs": [f"Safety Gate {reference}"] if reference else [],
            })
        return {"source": SOURCE_NAME, "status": "ok", "error": None, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": SOURCE_NAME, "status": "failed",
                "error": f"{type(exc).__name__}: {exc}", "items": []}
