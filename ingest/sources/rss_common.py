# -*- coding: utf-8 -*-
"""Collecteur RSS générique — INSSPA (flux WordPress officiel), EUR-Lex
(flux officiels JOUE), RASFF (flux non officiel — CGU à confirmer).
Les candidats d'URL viennent de config_sources.py ; seul le premier qui
répond est utilisé (un seul appel réseau par exécution)."""
import re
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

from config_sources import SOURCES
from http_client import get
from themes import detect_lang

NS = {"atom": "http://www.w3.org/2005/Atom", "content": "http://purl.org/rss/1.0/modules/content/"}


def _clean_title(title: str) -> str:
    """EUR-Lex : « CELEX:32026D2705: Commission Decision... » → titre réel.
    RASFF : « 2026.10808 - Sensory deviations... » → titre réel."""
    t = title or ""
    m = re.match(r"^CELEX:\S+:\s*(.+)$", t)
    if m:
        return m.group(1)
    t = re.sub(r"^\d{4}\.\d+\s*-\s*", "", t)
    return re.sub(r"^CELEX:", "", t).strip() or title


def _fallback_date(summary: str) -> str:
    """RASFF : pas de pubDate — date dans le description (« on 04/12/2026 »)."""
    m = re.search(r"\b(\d{2})/(\d{2})/(\d{4})\b", summary or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else ""


def _iso_date(raw: str) -> str:
    """RFC822 (pubDate) ou ISO (Atom) → jjjj-mm-jj. Retourne '' si illisible."""
    raw = (raw or "").strip()
    if not raw:
        return ""
    try:
        return parsedate_to_datetime(raw).date().isoformat()
    except Exception:  # noqa: BLE001
        return raw[:10] if raw[:4].isdigit() else ""


def _candidates(name: str) -> list[str]:
    for src in SOURCES:
        if src["name"] == name:
            return src["candidates"]
    return []


def _strip_ns(tag: str) -> str:
    return tag.split("}")[-1]


def _parse_feed(content: bytes) -> list[dict]:
    root = ET.fromstring(content)
    entries = []
    for el in root.iter():
        if _strip_ns(el.tag) in ("item", "entry"):
            fields = {_strip_ns(c.tag): (c.text or "").strip() for c in el}
            link = fields.get("link", "")
            entries.append({
                "title": fields.get("title", "(sans titre)"),
                "summary": fields.get("description") or fields.get("summary") or fields.get("content") or "",
                "url": link,
                "published_at": _iso_date(
                    fields.get("pubDate") or fields.get("updated") or fields.get("published") or ""
                ),
            })
    return entries


def collect_rss(name: str, source_type: str, scope: str) -> dict:
    last_err = "aucun candidat"
    for url in _candidates(name):
        try:
            r = get(url, accept="application/rss+xml,application/xml,*/*")
            entries = _parse_feed(r.content)
            items = [{
                "source": name,
                "source_type": source_type,
                "scope": scope,
                "url": e["url"],
                "title": _clean_title(e["title"]),
                "summary": e["summary"],
                "lang": detect_lang(e["title"]) if scope == "tn" else "en",
                "published_at": e["published_at"] or _fallback_date(e["summary"]),
            } for e in entries]
            return {"source": name, "status": "ok", "error": None, "items": items}
        except Exception as exc:  # noqa: BLE001
            last_err = f"{type(exc).__name__}: {exc}"
    return {"source": name, "status": "failed", "error": last_err, "items": []}
