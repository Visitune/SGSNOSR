# -*- coding: utf-8 -*-
"""INSSPA — collecte INDIRECTE par la presse tunisienne (recherche d'actualités Bing et Google News).

Pourquoi : insspa.tn ne répond pas depuis les serveurs de GitHub Actions (délai dépassé : le site semble
refuser les connexions venant de l'étranger ou d'hébergeurs cloud). On ne contourne pas ce blocage
(aucun relais ni proxy) : on lit ce que la presse publie sur l'INSSPA, via les flux RSS publics des moteurs
d'actualités. Pour une collecte DIRECTE : runner GitHub auto-hébergé en Tunisie (voir README).

Chaque fiche dit qu'elle est indirecte : l'article de presse n'est pas la source officielle.
Requêtes : « INSSPA » + nom complet en français et en arabe.
"""
import datetime as dt
import re
import urllib.parse as up
import xml.etree.ElementTree as ET

from http_client import get
from themes import detect_lang, fold, tag_themes

from .rss_common import _iso_date

SOURCE = "INSSPA (via presse)"
NAME_FR = "Instance nationale de la sécurité sanitaire des produits alimentaires"
NAME_AR = "الهيئة الوطنية للسلامة الصحية للمنتجات الغذائية"
FEEDS = [
    # Bing : URL réelle de l'article + extrait
    ("Bing", "https://www.bing.com/news/search?format=rss&q=" + up.quote("INSSPA")),
    ("Bing", "https://www.bing.com/news/search?format=rss&q=" + up.quote(f'"{NAME_AR}"')),
    # Google News : plus large, mais lien de redirection news.google.com
    ("Google", "https://news.google.com/rss/search?hl=fr&gl=TN&ceid=TN:fr&q="
     + up.quote(f'INSSPA OR "{NAME_FR}"')),
    ("Google", "https://news.google.com/rss/search?hl=ar&gl=TN&ceid=TN:ar&q=" + up.quote(f'"{NAME_AR}"')),
]
# L'article doit citer l'INSSPA (titre ou extrait) ou porter sur la sécurité des aliments (titre)
MENTION_RE = re.compile(
    r"\binsspa\b|instance nationale de la securite sanitaire|"
    r"(?:الهيئة الوطنية ل|هيئة )السلامة الصحية"
)


def _local(tag: str) -> str:
    return tag.split("}")[-1]


def _real_url(link: str) -> str:
    """Bing : http://www.bing.com/news/apiclick.aspx?...&url=<article> → URL de l'article."""
    if "bing.com/news/apiclick" in link:
        target = up.parse_qs(up.urlparse(link).query).get("url", [""])[0]
        if target.startswith("http"):
            return target
    return link


def _entries(engine: str, content: bytes) -> list[dict]:
    out = []
    for it in ET.fromstring(content).iter("item"):
        f = {_local(c.tag): (c.text or "").strip() for c in it}
        title, publisher = f.get("title", ""), f.get("Source") or f.get("source") or ""
        # Google News : « Titre - Média » → titre seul
        if engine == "Google" and publisher and title.endswith(f" - {publisher}"):
            title = title[: -len(publisher) - 3].strip()
        snippet = f.get("description", "") if engine == "Bing" else ""  # Google : description = lien HTML
        out.append({"title": title, "url": _real_url(f.get("link", "")), "snippet": snippet,
                    "publisher": publisher, "published_at": _iso_date(f.get("pubDate", ""))})
    return out


NUM_RE = re.compile(r"(?<![\d.,])\d[\d .,]*\d|(?<![\d.,])\d(?![\d.,])")
WINDOW_DAYS = 3


def _numbers(title: str) -> set[str]:
    """Chiffres clés d'une dépêche (« 94 intoxications », « 830 kg ») — années exclues."""
    nums = {re.sub(r"[ .,]", "", n) for n in NUM_RE.findall(title)}
    return {n for n in nums if len(n) >= 2 and not re.fullmatch(r"(19|20)\d\d", n)}


def _same_story(a: dict, b: dict) -> bool:
    """Même événement repris par plusieurs médias (FR ou AR) : un chiffre clé commun à ±3 jours."""
    try:
        gap = abs((dt.date.fromisoformat(a["published_at"]) - dt.date.fromisoformat(b["published_at"])).days)
    except ValueError:
        return False
    return gap <= WINDOW_DAYS and bool(a["_nums"] & b["_nums"])


def _group(items: list[dict]) -> list[dict]:
    kept: list[dict] = []
    for it in items:  # ordre des flux : Bing (URL réelle) d'abord
        twin = next((k for k in kept if _same_story(k, it)), None)
        if twin is None:
            kept.append(it)
        elif it["publisher"] not in twin["_relays"] and it["publisher"] != twin["publisher"]:
            twin["_relays"].append(it["publisher"])
    for k in kept:
        if k["_relays"]:
            k["summary"] += f" Aussi relayé par : {', '.join(k['_relays'][:6])}."
        del k["_relays"], k["_nums"]
    return kept


def collect() -> dict:
    seen, items, errors, ok = set(), [], [], 0
    for engine, url in FEEDS:
        try:
            entries = _entries(engine, get(url, accept="application/rss+xml,application/xml,*/*").content)
            ok += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{engine}: {type(exc).__name__}")
            continue
        for e in entries:
            key = fold(e["title"])[:70]
            if not e["title"] or not e["url"] or key in seen:
                continue  # même dépêche reprise par plusieurs flux
            ft = fold(e["title"])
            cites = MENTION_RE.search(ft) or MENTION_RE.search(fold(e["snippet"]))
            if not cites and not tag_themes(ft, {"alim"}):
                continue
            seen.add(key)
            media = e["publisher"] or "presse"
            items.append({
                "source": SOURCE,
                "source_type": "press",
                "scope": "tn",
                "url": e["url"],
                "title": e["title"],
                "summary": " ".join(filter(None, [
                    e["snippet"],
                    f"Article de presse ({media}) "
                    + ("citant l'INSSPA" if cites else "sur la sécurité des aliments en Tunisie")
                    + " — information INDIRECTE, à confirmer auprès de l'INSSPA (insspa.tn).",
                ])),
                "lang": detect_lang(e["title"]),
                "published_at": e["published_at"],
                "publisher": media,
                "_nums": _numbers(e["title"]),
                "_relays": [],
            })
    if not ok:
        return {"source": SOURCE, "status": "failed", "error": "; ".join(errors), "items": []}
    return {"source": SOURCE, "status": "ok", "error": "; ".join(errors) or None, "items": _group(items)}
