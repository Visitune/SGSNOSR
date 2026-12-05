# -*- coding: utf-8 -*-
"""Génération de app/public/data/digest.json (PRD v0.3 §7, F1).

Usage : python ingest/build_digest.py

Veille réglementaire TUNISIENNE par sujets :
1. collecte des sources de phase 1 — Tunisie d'abord, puis volet export ;
2. qualification de chaque entrée :
   - périmètre « tn » : bruit éliminé (nominations, concours…), puis tag par
     SUJET (themes.py) ; une entrée sans sujet est écartée ;
   - périmètre « export » (secondaire) : retenue seulement si elle mentionne la
     Tunisie ou un texte de la watchlist UE ;
3. gravité avec motif explicite (F4), règles FR + AR ;
4. santé des sources (F10) : échec, ou « stale » si la source ne publie plus
   (max_age_days) — « aucune alerte » ≠ « panne » ;
5. historique conservé : les articles des digests précédents restent visibles
   RETENTION_DAYS jours (le suivi de traitement ne perd pas ses articles).

Sortie conservée si TOUT échoue (ne jamais effacer le digest existant).
"""
import collections
import datetime
import hashlib
import html
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from config_sources import SOURCE_BY_NAME  # noqa: E402
from sources.cettex import collect as collect_cettex  # noqa: E402
from sources.eu_feeds import collect_eurlex, collect_insspa, collect_rasff, collect_safetygate  # noqa: E402
from sources.insspa_presse import collect as collect_insspa_presse  # noqa: E402
from sources.innorpi import collect as collect_innorpi  # noqa: E402
from sources.jort import collect as collect_jort  # noqa: E402
from sources.jortagri import collect as collect_jortagri  # noqa: E402
from sources.horizon_scan import collect_news as collect_hs_news  # noqa: E402
from sources.horizon_scan import collect_recalls as collect_hs_recalls  # noqa: E402
from sources.rappelconso import collect as collect_rappelconso  # noqa: E402
from sources.science import collect_efsa, collect_textile, collect_tunisia  # noqa: E402
from themes import (  # noqa: E402
    DOMAINS, THEME_BY_ID, fold, is_news_noise, is_noise, mentions_tunisia, serialize, tag_themes,
)

OUT = os.path.join(ROOT, "app", "public", "data", "digest.json")
SCHEMA_VERSION = 4
RETENTION_DAYS = 365

# Ordre = priorité d'affichage dans les logs et la santé des sources : Tunisie d'abord
COLLECTORS = [
    collect_jort, collect_jortagri, collect_innorpi, collect_insspa, collect_insspa_presse, collect_cettex,  # Tunisie
    collect_rasff, collect_safetygate, collect_eurlex, collect_rappelconso,          # export (secondaire)
    collect_hs_recalls,                                                               # rappels mondiaux filtrés
    collect_hs_news, collect_tunisia, collect_efsa, collect_textile,                  # actualités & études
]

TN_DOMAINS = {"alim", "nt", "qhse", "tex"}
NEWS_ONLY_THEMES = {"exp.nouvelle_reglementation_ue"}

# Règles de gravité sur texte PLIÉ (themes.fold : sans accents ni diacritiques arabes).
# Le premier niveau qui correspond l'emporte ; le motif est toujours affiché (F4).
RULES = [
    ("CRITICAL", re.compile(
        r"listeria|salmonell|rappel de produit|withdrawal|recall|danger pour la sant|ecart grave|toxine"
        r"|allergenes? non declare|undeclared allergen|allergens? not declared|aflatoxin|escherichia|e\. coli"
        r"|ethylene oxide|intoxications? alimentaires?|toxi-?infection|botulism"
        r"|تسمم|ليستيريا|سالمونيلا|سحب من السوق|سحب المنتوج"),
     "Danger sanitaire avéré ou rappel produit"),
    ("HIGH", re.compile(
        r"interdi|restriction|non conforme|non-conformite|fraude|fraud|pfas|colorants azo|formaldehyde"
        r"|retrait du march|bannissement|foreign object|glass fragment|metallic fragment|migration of|cadmium"
        r"|mercury|pesticide residue|residus? de pesticides|mycotoxin|histamine|pathogen|microbiological"
        r"|\bsaisi|\babroge|application obligatoire|rendant obligatoire|suspension|fermeture"
        # Mots arabes courts bornés (\b) : « منع » ne doit pas matcher à l'intérieur d'un autre mot
        r"|\b(و|ب)?(ال)?(منع|تحجير|حجز|غلق|الغاء)\b|اجباريه التطبيق"),
     "Interdiction, obligation nouvelle, abrogation ou non-conformité détectée"),
    ("MEDIUM", re.compile(
        r"projet de reglement|modifi|completant|nouvelle exigence|consultation publique|entry into force"
        r"|entre(ra)? en vigueur|limites? max|revision|\bfixant|portant (approbation|organisation)"
        r"|enquete publique|projets? de normes?|homolog"
        r"|تنقيح|اتمام|يتعلق ب(ضبط|تنظيم|تحديد)|البحث العمومي|مشاريع المواصفات"),
     "Évolution réglementaire à suivre"),
    ("LOW", re.compile(
        r"directive|reglement|\bloi\b|decret|arrete|norme|guide|information|circulaire|officiel"
        r"|\b(ال)?(قانون|امر|قرار|منشور)\b"),
     "Information réglementaire de contexte"),
]


# Nature de l'article. PRIORITÉ utilisateur (2026-12-05) : les RAPPELS, puis les NOUVEAUX TEXTES et les
# MISES À JOUR de textes existants ; viennent ensuite les autres événements, puis l'information.
NATURE_LABEL = {
    "rappel": "Rappel / alerte produit",
    "nouveau_texte": "Nouveau texte",
    "mise_a_jour": "Mise à jour d'un texte",
    "evenement": "Événement",
    "information": "Information",
    "actualite": "Actualité",
    "etude": "Étude scientifique",
}
ALERT_SOURCES = {"RASFF", "Safety Gate", "Horizon Scan — rappels mondiaux"}
ACT_SOURCES = {"EUR-Lex"}  # chaque entrée du flux est un acte publié au JOUE
# Bulletin INNORPI = liste de normes NT nouvellement homologuées (et projets en enquête publique)
NEW_TEXT_SOURCES = {"INNORPI (Officiel de la normalisation)"}
ACT_RE = re.compile(
    r"^(loi|decret|arrete|decision|circulaire|cahier des charges|ordonnance|regulation|directive|commission"
    r"|implementing|delegated|berichtigung|corrigendum)\b|\b(loi|decret|arrete)s? (n|du|conjoint)|cahier des charges"
    r"|^(قانون|امر|قرار|منشور|كراس الشروط)|كراس الشروط")
UPDATE_RE = re.compile(
    r"modifi|\bcomplet(ant|e)\b|abroge|abrogation|amending|amendment|corrigendum|rectificatif|berichtigung"
    r"|repealing|prorog|\bremplac"
    r"|تنقيح|اتمام|يتمم|ينقح|\b(ال)?الغاء\b")
RECALL_RE = re.compile(
    r"\brappel\b|rappel de produit|recall|withdrawal|retrait (du marche|des produits|de la vente)"
    r"|سحب (من السوق|المنتوج)")
EVENT_RE = re.compile(
    r"\bsaisi|intoxication|alerte|fermeture|foyer|epidemi|outbreak|border rejection"
    r"|تسمم|\b(ال)?(حجز|غلق)\b")

# Références aux textes du CORPUS (ingest/build_corpus.py → corpus.json) : un nouveau texte qui cite un
# texte de base (« complétant la loi 92-72 », « amending Regulation (EC) No 396/2005 ») est une MISE À JOUR.
CORPUS_JSON = os.path.join(ROOT, "app", "public", "data", "corpus.json")
_TN_REF = re.compile(r"(loi|decret)[^0-9]{0,30}?\b(\d{2}|\d{4})-(\d{1,4})\b")
_TN_REF_AR = re.compile(r"(قانون|امر)[^0-9]{0,40}?عدد (\d{1,4}) لسنه (\d{4})")
_EU_REF = re.compile(r"\b(\d{1,4}/\d{4}|\d{4}/\d{1,4})\b")


def _tn_key(year: str, num: str) -> str:
    y = int(year)
    if y < 100:
        y += 1900 if y >= 50 else 2000
    return f"tn:{y}-{int(num)}"


def text_refs(folded: str, first_only: bool = False, head: int | None = None) -> list[str]:
    """Clés de textes cités : 'tn:1992-72' (loi n° 92-72 / قانون عدد 72 لسنة 1992), 'eu:396/2005'.
    head=N : seulement les références qui commencent dans les N premiers caractères
    (= numéro PROPRE du texte : « Décret n° 2026-297 du… », « Commission Regulation (EU) 2026/2593 »)."""
    hits = []
    for m in _TN_REF.finditer(folded):
        hits.append((m.start(), _tn_key(m.group(2), m.group(3))))
    for m in _TN_REF_AR.finditer(folded):
        hits.append((m.start(), _tn_key(m.group(3), m.group(2))))
    if re.search(r"reglement|regulation|directive|verordnung", folded):
        for m in _EU_REF.finditer(folded):
            hits.append((m.start(), f"eu:{m.group(1)}"))
    hits.sort()
    keys = [k for pos, k in hits if head is None or pos < head]
    return keys[:1] if first_only else list(dict.fromkeys(keys))


def load_corpus_keys() -> dict[str, str]:
    """{clé → référence lisible} pour chaque texte du corpus (sa PROPRE référence, la première citée)."""
    if not os.path.exists(CORPUS_JSON):
        return {}
    with open(CORPUS_JSON, encoding="utf-8") as fh:
        entries = json.load(fh).get("entries", [])
    keys = {}
    for e in entries:
        if e.get("origine") == "referentiel_prive":
            continue
        if e.get("origine") == "jortagri":
            # Référence de parution (« J.O.R.T, 4 Août 1992… ») peu lisible : libellé = début du titre
            text, label = fold(e.get("title", "")), re.split(r",| \(", e.get("title", ""))[0][:90]
        else:
            text, label = fold(f"{e.get('ref', '')} {e.get('title', '')}"), e.get("ref", "")
        for k in text_refs(text, first_only=True):
            keys.setdefault(k, label)
    return keys


CORPUS_KEYS: dict[str, str] = {}


def nature_of(source: str, title_folded: str, text_folded: str, corpus_refs: list[str]) -> str:
    group = SOURCE_BY_NAME.get(source, {}).get("group")
    if group == "science":
        return "etude"
    if group == "actualites":
        return "actualite"
    # Notification RASFF / Safety Gate = alerte produit, même priorité qu'un rappel (décision 2026-12-05)
    if source == "RappelConso" or source in ALERT_SOURCES:
        return "rappel"
    if source in NEW_TEXT_SOURCES:
        return "nouveau_texte"
    if source in ACT_SOURCES or ACT_RE.search(title_folded):
        return "mise_a_jour" if (UPDATE_RE.search(title_folded) or corpus_refs) else "nouveau_texte"
    if RECALL_RE.search(title_folded):
        return "rappel"
    if EVENT_RE.search(title_folded):
        return "evenement"
    return "information"


def classify(folded: str) -> tuple[str, str]:
    for level, pattern, reason in RULES:
        m = pattern.search(folded)
        if m:
            return level, f"{reason} (détecté : « {m.group(0)} »)"
    return "LOW", "Aucune règle déclenchée — classé information par défaut"


def fingerprint(source: str, url: str) -> str:
    return hashlib.sha256(f"{source}|{url}".encode("utf-8")).hexdigest()[:24]


def _clean(text: str) -> str:
    """Les descriptions RSS sont souvent du HTML → texte brut lisible."""
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_date(value: str) -> datetime.date | None:
    """'2026-12-04' ou '2021' (année seule → 31/12) ; None si illisible."""
    v = (value or "").strip()
    try:
        if re.fullmatch(r"\d{4}", v):
            return datetime.date(int(v), 12, 31)
        return datetime.date.fromisoformat(v[:10])
    except ValueError:
        return None


def qualify(item: dict, collected_at: str) -> tuple[dict | None, str]:
    """Article normalisé, ou (None, motif de rejet)."""
    source = item.get("source", "?")
    cfg = SOURCE_BY_NAME.get(source, {})
    scope = item.get("scope") or cfg.get("scope") or "export"
    title = _clean(item.get("title", "")) or "(sans titre)"
    summary = _clean(item.get("summary", ""))
    folded = fold(f"{title} {summary}")
    # Contenu détaillé (ex. liste des normes d'un bulletin INNORPI) : sujets par ligne + sujets de l'article
    contenu = [dict(row) for row in (item.get("contenu") or [])]
    for row in contenu:
        row["themes"] = [t for t, _ in tag_themes(fold(row.get("titre", "")), TN_DOMAINS)]
    folded_tags = fold(" ".join([title, summary] + [row.get("titre", "") for row in contenu]))

    group = cfg.get("group")
    if group in ("science", "actualites"):
        # Actualités & études : retenues seulement sur les sujets prioritaires de la source (trend_themes)
        noise = is_news_noise(fold(title))
        if noise:
            return None, f"bruit « {noise} »"
        trend = set(cfg.get("trend_themes", []))
        tags = [(t, why) for t, why in tag_themes(folded) if t in trend]
        if scope == "export" and mentions_tunisia(folded):
            tags.insert(0, ("exp.alertes_origine_tn", "mention de la Tunisie"))
        if not tags:
            return None, "hors sujets prioritaires"
    elif scope == "tn":
        noise = is_noise(fold(title))
        if noise:
            return None, f"bruit « {noise} »"
        tags = tag_themes(folded_tags, TN_DOMAINS)
        present = {t for t, _ in tags}
        for forced in (item.get("themes") or []) + cfg.get("default_themes", []):
            if forced in THEME_BY_ID and forced not in present:
                tags.append((forced, f"sujet de la source {source}"))
                present.add(forced)
        if not tags:
            return None, "hors sujets suivis"
    else:
        tags = []
        if "TN" in item.get("countries_origin", []) or mentions_tunisia(folded):
            tags.append(("exp.alertes_origine_tn", "mention de la Tunisie"))
        # « Nouvelles réglementations UE » : sujet des ACTUALITÉS seulement (sinon toute alerte citant « Regulation » passe)
        tags += [(t, why) for t, why in tag_themes(folded, {"export"}) if t not in NEWS_ONLY_THEMES]
        # Sujets prioritaires (contaminants, pesticides, chimie textile) : retenus quelle que soit l'origine
        trend = set(cfg.get("trend_themes", []))
        tags += [(t, why) for t, why in tag_themes(folded) if t in trend]
        if not tags:
            return None, "export hors Tunisie, watchlist et sujets prioritaires"

    severity, reason = item.get("severity"), item.get("severity_reason")
    if severity not in ("CRITICAL", "HIGH", "MEDIUM", "LOW") or not reason:
        severity, reason = classify(folded)

    # Mise à jour d'un texte du corpus de base : jamais en simple « information »
    own = text_refs(fold(title), first_only=True, head=60)
    corpus_refs = [CORPUS_KEYS[k] for k in text_refs(folded) if k in CORPUS_KEYS and k not in own]
    nature = nature_of(source, fold(title), folded, corpus_refs)
    if nature == "etude":
        severity, reason = "LOW", "Étude scientifique — information, sans valeur réglementaire"
    if corpus_refs and severity == "LOW" and nature != "etude":
        severity, reason = "MEDIUM", f"Modifie ou cite un texte du corpus de base : {', '.join(corpus_refs)}"
    if nature == "rappel" and severity == "LOW":
        # Une alerte produit n'est jamais « information » : au minimum MOYENNE, à requalifier par le consultant
        severity, reason = "MEDIUM", f"Alerte produit {source} — aucune règle de gravité déclenchée, niveau minimal « moyenne »"

    themes = [t for t, _ in tags]
    return {
        "id": fingerprint(source, item.get("url", title)),
        "source": source,
        "source_type": item.get("source_type", "other"),
        "scope": scope,
        "nature": nature,
        "corpus_refs": corpus_refs,
        "url": item.get("url", ""),
        "title": title,
        "summary": summary,
        "lang": item.get("lang", "fr"),
        "published_at": item.get("published_at", ""),
        "collected_at": collected_at,
        "domains": sorted({THEME_BY_ID[t]["domain"] for t in themes}),
        "themes": themes,
        "theme_reasons": [f"{THEME_BY_ID[t]['label_fr']} — {why}" for t, why in tags],
        "severity": severity,
        "severity_reason": reason,
        "countries_origin": ["TN"] if "exp.alertes_origine_tn" in themes else item.get("countries_origin", []),
        "categories_produit": item.get("categories_produit", []),
        "dangers": item.get("dangers", []),
        "refs": item.get("refs", []),
        "contenu": contenu,
    }, ""


def source_health(res: dict, now: str, previous: dict, today: datetime.date) -> dict:
    name = res["source"]
    prev = next((h for h in previous.get("sources_health", []) if h.get("source") == name), {})
    health = {
        "source": name,
        "scope": SOURCE_BY_NAME.get(name, {}).get("scope", "export"),
        "group": SOURCE_BY_NAME.get(name, {}).get("group") or SOURCE_BY_NAME.get(name, {}).get("scope", "export"),
        "last_success": now if res["status"] == "ok" else prev.get("last_success"),
        "status": res["status"],
        "error": res.get("error") or None,
        "collected": len(res["items"]),
        "retained": res.get("retained", 0),
        "latest_publication": None,
    }
    dates = [d for d in (parse_date(i.get("published_at", "")) for i in res["items"]) if d]
    if dates:
        health["latest_publication"] = max(dates).isoformat()
    max_age = SOURCE_BY_NAME.get(name, {}).get("max_age_days")
    if res["status"] == "ok" and max_age and dates and (today - max(dates)).days > max_age:
        health["status"] = "stale"
        health["error"] = (f"Collecte OK mais dernière publication le {max(dates).isoformat()} "
                           f"(> {max_age} j sans nouveauté) — la source semble ne plus être mise à jour")
    return health


def apply_relays(health: list[dict]) -> list[dict]:
    """Source officielle injoignable mais relais (presse) lu : un seul état, « ok via relais », avec le motif.
    Si le relais échoue aussi, les deux échecs restent affichés (jamais d'« ok » à tort)."""
    by_name = {h["source"]: h for h in health}
    drop = set()
    for h in health:
        official = SOURCE_BY_NAME.get(h["source"], {}).get("relais_de")
        o = by_name.get(official or "")
        if not o:
            continue
        if o["status"] == "failed" and h["status"] in ("ok", "stale"):
            drop.add(official)
            h["relais_de"] = official
            h["note"] = (f"Site officiel {official} injoignable depuis les serveurs de collecte (hors Tunisie) : "
                         f"actualités suivies par la presse (relais). Information indirecte, à confirmer à la source. "
                         f"Dernière lecture directe réussie : {o.get('last_success') or 'aucune'}.")
        elif o["status"] in ("ok", "stale"):
            h["relais_de"] = official
            h["note"] = f"Complément presse du flux officiel {official} (lu directement)."
    return [h for h in health if h["source"] not in drop]


def main() -> int:
    now_dt = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    now = now_dt.isoformat().replace("+00:00", "Z")
    today = now_dt.date()

    CORPUS_KEYS.update(load_corpus_keys())
    print(f"Corpus de base : {len(CORPUS_KEYS)} texte(s) suivis pour détecter leurs mises à jour")

    previous = {"articles": [], "sources_health": []}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as fh:
            previous = json.load(fh)

    results, collected = [], []
    # Recollecté et écarté par les règles ACTUELLES → retiré aussi de l'historique (règles corrigées)
    rejected_ids: set[str] = set()
    for fn in COLLECTORS:
        try:
            res = fn()
        except Exception as exc:  # noqa: BLE001
            res = {"source": fn.__name__, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "items": []}
        rejects = collections.Counter()
        kept = 0
        for item in res["items"]:
            art, why = qualify(item, now)
            if art is None:
                rejected_ids.add(fingerprint(item.get("source", res["source"]), item.get("url", item.get("title", ""))))
                rejects[why.split(" «")[0]] += 1
            else:
                collected.append(art)
                kept += 1
        res["retained"] = kept
        results.append(res)
        detail = ", ".join(f"{n} {w}" for w, n in rejects.most_common(3))
        print(f"[{res['status'].upper():6}] {res['source']:<40} {len(res['items']):>3} collecté(s), "
              f"{kept:>3} retenu(s)" + (f" — écartés : {detail}" if detail else "")
              + (f" — {res['error']}" if res.get("error") else ""))

    if not any(r["status"] == "ok" for r in results):
        print("\nAUCUNE source collectée — digest existant conservé (ne jamais effacer).")
        return 1

    # Historique : nouveaux articles + articles précédents (même schéma), dédupliqués, fenêtre de rétention
    limit = today - datetime.timedelta(days=RETENTION_DAYS)
    previous_articles = [a for a in previous.get("articles", [])
                         if "themes" in a and a.get("nature") in NATURE_LABEL and "corpus_refs" in a
                         and a["id"] not in rejected_ids]
    # collected_at = date de PREMIÈRE collecte (preuve d'audit + badge « nouveau depuis la dernière collecte »)
    first_seen = {a["id"]: a.get("collected_at") for a in previous_articles}
    for a in collected:
        a["collected_at"] = first_seen.get(a["id"]) or a["collected_at"]
    seen, articles = set(), []
    for a in collected + previous_articles:
        d = parse_date(a.get("published_at", ""))
        if a["id"] in seen or (d and d < limit):
            continue
        seen.add(a["id"])
        articles.append(a)
    articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)
    # Même publication EFSA vue comme actualité (Horizon Scan) ET comme étude (EFSA Journal) : garder l'étude
    study_titles = {fold(a["title"])[:90] for a in articles if a.get("nature") == "etude"}
    articles = [a for a in articles if not (a.get("nature") == "actualite" and fold(a["title"])[:90] in study_titles)]

    # « retenus » = présents dans le digest final (après fenêtre de rétention)
    final_ids = {a["id"] for a in articles}
    for r in results:
        r["retained"] = sum(1 for a in collected if a["source"] == r["source"] and a["id"] in final_ids)
    health = [source_health(r, now, previous, today) for r in results]
    health = apply_relays(health)

    digest = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": now,
        "daily_available": True,
        "domains": DOMAINS,
        "natures": NATURE_LABEL,
        "themes": serialize(),
        "articles": articles,
        "sources_health": health,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(digest, fh, ensure_ascii=False, indent=2)

    by_domain = collections.Counter(d for a in articles for d in a["domains"])
    print(f"\nDigest écrit : {OUT}")
    print(f"{len(articles)} article(s) — par domaine : " + ", ".join(f"{DOMAINS[k]} {v}" for k, v in by_domain.most_common()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
