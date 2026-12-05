# -*- coding: utf-8 -*-
"""Test d'accès réel des sources (PRD v0.3 §14). Affiche, pour chaque source,
le premier candidat d'URL qui répond correctement — Tunisie d'abord.
Utilise le client partagé (vérification TLS active, bundle CA étendu).

Usage : python ingest/test_sources.py [--phase 1]
"""
import sys
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config_sources import SOURCES  # noqa: E402
from http_client import get  # noqa: E402


def check_rss(url: str) -> str:
    r = get(url, accept="application/rss+xml,application/xml,*/*")
    ctype = r.headers.get("content-type", "")
    if "html" in ctype and "<rss" not in r.text[:2000].lower() and "<feed" not in r.text[:2000].lower():
        raise ValueError(f"HTTP {r.status_code} mais contenu HTML (pas de flux RSS/XML exploitable)")
    # Validation XML minimale
    ET.fromstring(r.content)
    return f"OK (XML valide, {len(r.content)} octets)"


def check_api(url: str) -> str:
    r = get(url, accept="application/json")
    data = r.json()
    n = len(data.get("results", data if isinstance(data, list) else []))
    return f"OK (JSON valide, {n} enregistrements au premier appel)"


def check_html(url: str) -> str:
    r = get(url)
    return f"OK (HTTP {r.status_code}, {len(r.content)} octets)"


CHECKS = {"rss": check_rss, "api": check_api, "html": check_html}


def main() -> int:
    phase = 1
    if "--phase" in sys.argv:
        phase = int(sys.argv[sys.argv.index("--phase") + 1])

    print(f"=== Test d'accès des sources — phase {phase} ===\n")
    validated, failed = [], []
    for src in SOURCES:
        if src["phase"] > phase:
            continue
        check = CHECKS[src["kind"]]
        result = None
        last_err = "aucun candidat"
        for url in src["candidates"]:
            try:
                detail = check(url)
                result = (url, detail)
                break
            except Exception as exc:  # noqa: BLE001 — on continue avec le candidat suivant
                last_err = f"{type(exc).__name__}: {exc}"
        if result:
            validated.append(src["name"])
            print(f"  [OK]   [{src['scope']:<6}] {src['name']:<40} {result[1]}\n         {result[0]}")
        else:
            failed.append(src["name"])
            print(f"  [FAIL] [{src['scope']:<6}] {src['name']:<40} {last_err}")

    print(f"\nValidées : {len(validated)} — Échecs : {len(failed)}")
    return 0 if validated else 1


if __name__ == "__main__":
    raise SystemExit(main())
