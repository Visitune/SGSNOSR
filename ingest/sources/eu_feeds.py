# -*- coding: utf-8 -*-
"""Connecteurs RSS par source (thin wrappers).

Volet EXPORT (secondaire, PRD v0.3 §5.2) : build_digest.py ne retient que les
entrées qui concernent la Tunisie ou un texte de la watchlist UE.
"""
from . import safety_gate
from .rss_common import collect_rss


def collect_insspa() -> dict:
    # Flux WordPress officiel de l'INSSPA (actualités, saisies, avis) — périmètre Tunisie
    return collect_rss("INSSPA", "gov_tn", "tn")


def collect_eurlex() -> dict:
    # Flux OFFICIELS prédéfinis du JOUE — filtrés ensuite sur la watchlist UE
    return collect_rss("EUR-Lex", "gov_eu", "export")


def collect_safetygate() -> dict:
    # API XML officielle — filtrée ensuite sur l'origine Tunisie
    return safety_gate.collect()


def collect_rasff() -> dict:
    # Flux non officiel (CGU à confirmer) — filtré ensuite sur l'origine Tunisie
    return collect_rss("RASFF", "gov_eu", "export")
