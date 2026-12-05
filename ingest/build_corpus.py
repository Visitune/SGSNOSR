# -*- coding: utf-8 -*-
"""Corpus de RÉGLEMENTATION DE BASE (PRD v0.3 §5.4) → app/public/data/corpus.json

Au-delà de la veille (nouveautés), l'utilisateur dispose d'un corpus des textes
de base, en priorité CONTAMINANTS et PESTICIDES (puis résidus vétérinaires).

Deux origines, jamais de référence inventée :
1. corpus_seed.json : socle CURÉ (URL officielle ouverte et vérifiée) ;
2. historique complet JORTAGRI (ONAGRI, ~5 400 textes du JORT agriculture) :
   textes tagués sur les sujets du corpus — titre officiel arabe, n° et date
   du JORT, PDF. Statut de vigueur « à vérifier » : l'outil ne sait pas
   détecter une abrogation ; un consultant SGS valide (vigueur / verifie_par).

Usage : python ingest/build_corpus.py   (1 requête réseau, ~5 Mo)
"""
import datetime
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from bs4 import BeautifulSoup  # noqa: E402

from http_client import get  # noqa: E402
from sources.jortagri import URL as JORTAGRI_URL  # noqa: E402
from themes import THEME_BY_ID, fold, is_noise, serialize, tag_themes  # noqa: E402

OUT = os.path.join(ROOT, "app", "public", "data", "corpus.json")
SEED = os.path.join(HERE, "corpus_seed.json")

# Sujets couverts par le corpus (ordre = ordre d'affichage) : contaminants et pesticides,
# côté aliments ET côté textile / cuir (décision utilisateur 2026-12-05)
CORPUS_THEMES = ["alim.contaminants", "alim.pesticides", "alim.residus_veterinaires",
                 "tex.substances_chimiques", "tex.pesticides_biocides"]

# Un texte de corpus doit être un ACTE (loi, décret, arrêté, cahier des charges…), pas une liste ni un avis
ACT_RE = re.compile(r"^(قانون|امر|قرار|منشور|كراس|مرسوم)|^(loi|decret|arrete|cahier des charges)")

# Textes fiscaux / administratifs qui citent les pesticides sans en fixer les règles
CORPUS_EXCLUDE = re.compile(
    r"douane|lois? (de|des) finances|retraite|statut particulier|du personnel|portant creation de la societe"
    r"|الديوانه|قانون الماليه|التقاعد|النظام الاساسي")

MOIS = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "aout": 8,
        "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12,
        "جانفي": 1, "فيفري": 2, "مارس": 3, "افريل": 4, "ماي": 5, "جوان": 6, "جويليه": 7, "اوت": 8,
        "سبتمبر": 9, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12}


def date_from_title(folded: str) -> str:
    """Date de signature lue dans le titre (« du 3 aout 1992 », « du 04/06/2008 », « مؤرخ في 9 نوفمبر 2026 »)."""
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", folded)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.search(r"\b(\d{1,2})(?:er)? (" + "|".join(MOIS) + r") (\d{4})\b", folded)
    if m:
        return f"{m.group(3)}-{MOIS[m.group(2)]:02d}-{int(m.group(1)):02d}"
    return ""


def _id(*parts: str) -> str:
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:24]


def from_seed() -> list[dict]:
    with open(SEED, encoding="utf-8") as fh:
        seed = json.load(fh)
    out = []
    for e in seed["entries"]:
        unknown = [t for t in e["themes"] if t not in THEME_BY_ID]
        if unknown:
            raise ValueError(f"corpus_seed.json : sujet inconnu {unknown} pour {e['ref']}")
        out.append({"id": _id("seed", e["url"]), "origine": e.get("origine", "socle_cure"),
                    **{k: v for k, v in e.items() if k != "origine"}})
    return out


def from_jortagri() -> tuple[list[dict], int]:
    r = get(JORTAGRI_URL)
    soup = BeautifulSoup(r.text, "lxml")
    table = soup.find("table", id="example")
    if table is None:
        raise ValueError("tableau Jortagri introuvable (structure ONAGRI modifiée ?)")
    rows = table.find_all("tr")
    out = []
    for tr in rows:
        tds = tr.find_all("td")
        if len(tds) < 3:
            continue
        link = tds[2].find("a", href=True)
        if link is None:
            continue
        title = link.get_text(" ", strip=True)
        folded = fold(title)
        if is_noise(folded) or CORPUS_EXCLUDE.search(folded) or not ACT_RE.search(folded):
            continue
        tags = [(t, why) for t, why in tag_themes(folded, {"alim"}) if t in CORPUS_THEMES]
        if not tags:
            continue
        reference = tds[0].get_text(" ", strip=True)
        m = re.search(r"(\d+)\D+(\d{2})/(\d{2})/(\d{4})", reference)
        num, jort_date = (m.group(1), f"{m.group(4)}-{m.group(3)}-{m.group(2)}") if m else ("", "")
        out.append({
            "id": _id("jortagri", link["href"].strip()),
            "origine": "jortagri",
            "ref": f"JORT n° {num} du {jort_date}" if num else (reference or "Jortagri"),
            "title": title,
            # Date de signature (titre) ; à défaut, date du JORT
            "date": date_from_title(folded) or jort_date,
            "scope": "tn",
            "themes": [t for t, _ in tags],
            "theme_reasons": [f"{THEME_BY_ID[t]['label_fr']} — {why}" for t, why in tags],
            "type": tds[1].get_text(" ", strip=True),
            "source": "JORTAGRI (ONAGRI)",
            "url": link["href"].strip(),
            "lang": "ar",
            "vigueur": "a_verifier",
            "verifie_le": None,
            "verifie_par": None,
            "note": "Texte arabe (seul le texte arabe fait foi). Vérifier les modifications et abrogations ultérieures.",
        })
    return out, len(rows)


def main() -> int:
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    entries = from_seed()
    health = {"source": "JORTAGRI (ONAGRI)", "status": "ok", "error": None, "scanned": 0}
    try:
        extracted, scanned = from_jortagri()
        entries += extracted
        health["scanned"] = scanned
        print(f"Jortagri : {scanned} lignes analysées, {len(extracted)} texte(s) retenu(s) pour le corpus")
    except Exception as exc:  # noqa: BLE001
        health.update(status="failed", error=f"{type(exc).__name__}: {exc}")
        print(f"Jortagri : ÉCHEC — {health['error']}")
        if os.path.exists(OUT):  # garder l'extraction précédente plutôt que de la perdre
            with open(OUT, encoding="utf-8") as fh:
                entries += [e for e in json.load(fh).get("entries", []) if e.get("origine") == "jortagri"]

    seen, unique = set(), []
    for e in entries:
        if e["id"] not in seen:
            seen.add(e["id"])
            unique.append(e)
    # Socle curé d'abord, puis Tunisie avant export, et du plus récent au plus ancien (tris stables)
    unique.sort(key=lambda e: e.get("date") or "", reverse=True)
    rank = {"socle_cure": 0, "jortagri": 1, "referentiel_prive": 2}
    unique.sort(key=lambda e: (e.get("scope") != "tn", rank.get(e["origine"], 3)))

    corpus = {
        "generated_at": now,
        # Sujets proposés dans l'onglet : prioritaires d'abord, puis ceux du socle (hygiène, étiquetage, additifs…)
        "corpus_themes": CORPUS_THEMES + sorted({t for e in unique for t in e["themes"]
                                                 if t not in CORPUS_THEMES and not t.startswith("exp.")}),
        # Sujets prioritaires : un manque de texte tunisien y est signalé
        "priority_themes": CORPUS_THEMES,
        "themes": serialize(),
        "health": health,
        "entries": unique,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(corpus, fh, ensure_ascii=False, indent=2)
    counts = {t: sum(1 for e in unique if t in e["themes"]) for t in CORPUS_THEMES}
    print(f"Corpus écrit : {OUT} — {len(unique)} texte(s) : "
          + ", ".join(f"{THEME_BY_ID[t]['label_fr'].split(' (')[0].split(' :')[0]} {n}" for t, n in counts.items()))
    return 0 if unique else 1


if __name__ == "__main__":
    raise SystemExit(main())
