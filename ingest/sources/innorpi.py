# -*- coding: utf-8 -*-
"""INNORPI — « Officiel de la normalisation » (PRD v0.3 §5.1, principe A3).

SHAMAR SIGNALE la parution de chaque bulletin et en LISTE le contenu : pour chaque
norme NT, numéro, intitulé français, norme d'origine (ISO, CEI, EN…), norme
remplacée et commission technique, extraits du PDF officiel. Aucune norme n'est
fournie : l'acquisition des normes NT reste à la charge de l'utilisateur (A3).

Certificat serveur incomplet → bundle CA étendu (http_client.py), vérification active.
"""
import re
from urllib.parse import urljoin

import pymupdf
from bs4 import BeautifulSoup

from http_client import get

SOURCE_NAME = "INNORPI (Officiel de la normalisation)"
URL = "https://www.innorpi.tn/fr/officiel-de-la-normalisation"
MAX_ITEMS = 6

MOIS = {"janvier": 1, "fevrier": 2, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "aout": 8, "août": 8, "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12, "décembre": 12}

NT_LINE = re.compile(r"^NT\s?[\d.\-]+\s?\(\d{4}\)$")
# Norme d'origine : « CEI 62990-1:2019 », « EN 50291-1:2018+AC:2021 », « ISO 22000:2018 », « CODEX STAN 192-1995 »…
ORIGIN_LINE = re.compile(r"^(ISO|CEI|IEC|EN|NF|CODEX|CXS|CAC|UIT|ITU|ETSI|ASTM|OIML|IDF|AOAC|ISO/CEI|ISO/IEC|ISO/TS|CEN|CISPR)\b"
                         r"|^(Idt|Mod|Eqv|Neq|Nat)$", re.I)
TITLE_ORIGIN = re.compile(r"\s((?:CISPR|ISO|CEI|IEC|EN)(?:/[A-Z]+)?\s[\w.\- ]+:\s?\d{4}\S*)$")
STATUS_SECTIONS = [  # (motif de titre de section, statut des normes qui suivent)
    (re.compile(r"enqu[êe]te publique", re.I), "projet en enquête publique"),
    (re.compile(r"normes? (tunisiennes? )?homologu[ée]es?", re.I), "norme homologuée"),
    (re.compile(r"normes? (tunisiennes? )?annul[ée]es?", re.I), "norme annulée"),
]


def parse_bulletin(pdf_bytes: bytes) -> tuple[list[dict], str]:
    """Normes du bulletin + période d'enquête publique (texte libre, vide si absente)."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    lines = [ln.strip() for page in doc for ln in page.get_text().splitlines()]
    doc.close()
    periode = ""
    dates = re.findall(r"\b(\d{2}/\d{2}/\d{4})\b", "\n".join(lines[:400]))
    if len(dates) >= 2:
        periode = f"du {dates[0]} au {dates[1]}"

    normes, status, committee = [], "", ""
    i = 0
    while i < len(lines):
        ln = lines[i]
        for pat, st in STATUS_SECTIONS:
            if pat.search(ln) and not NT_LINE.match(ln):
                status = st
        if ln.startswith("Commission technique de normalisation") and i + 2 < len(lines):
            committee = f"CT {lines[i + 1]} — {lines[i + 2]}"
        if NT_LINE.match(ln):
            ref = re.sub(r"\s+", " ", ln)
            title_parts, origin, replaces = [], "", ""
            j = i + 1
            while j < len(lines) and not ORIGIN_LINE.match(lines[j]) and not NT_LINE.match(lines[j]) \
                    and len(title_parts) < 8:
                if lines[j]:
                    title_parts.append(lines[j])
                j += 1
            if j < len(lines) and ORIGIN_LINE.match(lines[j]) and not re.match(r"^(Idt|Mod|Eqv|Neq|Nat)$", lines[j], re.I):
                origin = lines[j]
                if origin.endswith("-") and j + 1 < len(lines):  # référence coupée en fin de ligne
                    origin += lines[j + 1]
            # « Remplace / Replace : NT 90.01(2001) » dans les lignes suivantes, avant la norme suivante
            k = j
            while k < len(lines) and not NT_LINE.match(lines[k]) and k < j + 30:
                mr = re.match(r"^Remplace\s*/\s*Replace\s*:\s*(.*)$", lines[k])
                if mr:
                    replaces = mr.group(1).strip()
                    break
                k += 1
            titre = re.sub(r"\s+", " ", " ".join(title_parts)).strip(" -")
            # Norme d'origine collée en fin d'intitulé (« … CISPR/TR 16-4-4:2025 »)
            tail = TITLE_ORIGIN.search(titre)
            if tail and not origin:
                origin, titre = tail.group(1).strip(), titre[:tail.start()].strip(" -")
            normes.append({
                "ref": ref,
                "titre": titre,
                "origine": origin,
                "remplace": replaces,
                "commission": committee,
                "statut": status or "non précisé",
            })
            i = j
            continue
        i += 1
    return normes, periode


def collect() -> dict:
    try:
        r = get(URL)
        soup = BeautifulSoup(r.text, "html.parser")
        items, seen, parse_errors = [], set(), []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if not href.lower().endswith(".pdf"):
                continue
            label = re.sub(r"\s+", " ", a.get_text(" ", strip=True).replace("\xa0", " "))
            m = re.search(r"([A-Za-zéûè]+)\s+(\d{4})\s*\(\s*num[ée]ro\s*(\d+)\s*\)", label, re.I)
            if not m:
                continue
            mois, annee, numero = m.group(1), m.group(2), m.group(3)
            if numero in seen:
                continue
            seen.add(numero)
            mm = MOIS.get(mois.lower(), 1)
            pdf_url = urljoin(URL, href)
            enquete = "EP" in href.upper().split("/")[-1]

            normes, periode = [], ""
            try:
                normes, periode = parse_bulletin(get(pdf_url, accept="application/pdf").content)
            except Exception as exc:  # noqa: BLE001 — le bulletin reste signalé même si le PDF est illisible
                parse_errors.append(f"n° {numero} : {type(exc).__name__}")

            statuts = sorted({n["statut"] for n in normes})
            commissions = sorted({n["commission"] for n in normes if n["commission"]})
            remplacements = sum(1 for n in normes if n["remplace"])
            if normes:
                summary = (f"{len(normes)} norme(s) NT — {', '.join(statuts)}"
                           + (f" ({periode})" if periode and any('enquête' in s for s in statuts) else "")
                           + f". Commissions : {' ; '.join(commissions) or 'non précisées'}."
                           + (f" {remplacements} norme(s) en remplacent une ancienne." if remplacements else "")
                           + " L'acquisition des normes NT reste à votre charge (A3).")
            else:
                summary = ("Bulletin officiel INNORPI : normes tunisiennes homologuées"
                           + (" et projets de normes en enquête publique" if enquete else "")
                           + ". Liste des normes non extraite du PDF — consulter le bulletin. "
                           "L'acquisition des normes NT reste à votre charge (A3).")
            items.append({
                "source": SOURCE_NAME,
                "source_type": "gov_tn",
                "scope": "tn",
                "url": pdf_url,
                "title": f"Officiel de la normalisation n° {numero} — {mois.capitalize()} {annee}",
                "summary": summary,
                "lang": "fr",
                # Date = 1er du mois indiqué sur le bulletin (pas de jour publié)
                "published_at": f"{annee}-{mm:02d}-01",
                "themes": ["nt.homologation"] + (["nt.enquete_publique"] if enquete else []),
                "refs": [f"Officiel de la normalisation n° {numero}"],
                "contenu": normes,
            })
            if len(items) >= MAX_ITEMS:
                break
        if not items:
            return {"source": SOURCE_NAME, "status": "failed",
                    "error": "aucun bulletin trouvé (structure INNORPI modifiée ?)", "items": []}
        error = ("PDF non analysé : " + ", ".join(parse_errors)) if parse_errors else None
        return {"source": SOURCE_NAME, "status": "ok", "error": error, "items": items}
    except Exception as exc:  # noqa: BLE001
        return {"source": SOURCE_NAME, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
