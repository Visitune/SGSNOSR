# -*- coding: utf-8 -*-
"""Catalogue des sources SGS SHAMAR (PRD v0.3 §5).

Recentrage : veille réglementaire TUNISIENNE par sujets. Les sources UE
restent en volet SECONDAIRE (scope « export ») et ne passent le filtre de
build_digest.py que si elles concernent la Tunisie (origine TN) ou un texte
de la watchlist UE (themes.py → exp.watchlist_ue).

Champs :
- name, kind (rss | api | html), phase, scope (tn | export)
- candidates : URL testées par test_sources.py (accès vérifié le 2026-12-05)
- max_age_days : au-delà, la source est déclarée « stale » même si la collecte
  réussit (une veille qui ne publie plus ≠ « aucune alerte »)
- default_themes : sujets attribués d'office (source mono-thématique)
- trend_themes (volet export) : sujets retenus même sans lien avec la Tunisie
  (contaminants / pesticides alimentaires ; chimie / pesticides textiles)
- group : « actualites » ou « science » → onglet « Actualités & études », hors veille
"""

SOURCES = [
    # ===================== Tunisie — phase 1 (cœur du produit) =====================
    {
        "name": "JORT",
        "kind": "html",
        "phase": 1,
        "scope": "tn",
        # jort.tn = archive numérique INDÉPENDANTE (OCR des PDF officiels d'iort.tn) ;
        # éditeur officiel : Imprimerie Officielle (iort.tn). Seul l'arabe fait foi (loi 93-64).
        "candidates": ["https://jort.tn/browse/journal-officiel/"],
        "max_age_days": 10,
    },
    {
        "name": "JORTAGRI (ONAGRI)",
        "kind": "html",
        "phase": 1,
        "scope": "tn",
        # Extraits du JORT ministère de l'agriculture : sécurité sanitaire, pesticides, résidus, bio…
        "candidates": ["https://www.onagri.nat.tn/Legislation-Jortagri/fr/146"],
        "max_age_days": 90,
    },
    {
        "name": "INNORPI (Officiel de la normalisation)",
        "kind": "html",
        "phase": 1,
        "scope": "tn",
        # Bulletin « Officiel de la normalisation » (normes homologuées, enquêtes publiques).
        # Certificat serveur incomplet → bundle CA étendu (http_client.py), vérification active.
        "candidates": ["https://www.innorpi.tn/fr/officiel-de-la-normalisation"],
        "max_age_days": 150,
        "default_themes": ["nt.homologation"],
    },
    {
        "name": "INSSPA",
        "kind": "rss",
        "phase": 1,
        "scope": "tn",
        # Flux RSS WordPress officiel. Le « système d'alerte rapide » INSSPA est annoncé
        # « en cours de création » (déc. 2026) : pas d'alertes publiées à collecter.
        "candidates": ["https://insspa.tn/feed/"],
        "max_age_days": 120,
        "default_themes": ["alim.securite_sanitaire"],
    },
    {
        "name": "INSSPA (via presse)",
        "kind": "rss",
        "phase": 1,
        "scope": "tn",
        # Collecte INDIRECTE : insspa.tn ne répond pas depuis GitHub Actions (connexion refusée aux IP
        # étrangères / cloud). Articles de presse citant l'INSSPA, via les flux RSS publics Bing et
        # Google News (FR + AR). Aucun contournement du blocage. Voir sources/insspa_presse.py.
        "candidates": ["https://www.bing.com/news/search?format=rss&q=INSSPA",
                       "https://news.google.com/rss/search?q=INSSPA&hl=fr&gl=TN&ceid=TN:fr"],
        "max_age_days": 30,
        "default_themes": ["alim.securite_sanitaire"],
        # Relais : si le flux officiel INSSPA est injoignable mais la presse lue, l'app n'affiche pas
        # d'échec INSSPA — la santé de la source indique « collecte par la presse (relais) ».
        "relais_de": "INSSPA",
    },
    {
        "name": "CETTEX",
        "kind": "html",
        "phase": 1,
        "scope": "tn",
        # HTTP uniquement (HTTPS injoignable). Dernier bulletin de veille réglementaire : 04-2021.
        "candidates": ["http://www.cettex.com.tn/fr/veille-reglementaire"],
        "max_age_days": 365,
        "default_themes": ["tex.secteur"],
    },

    # ===================== Export UE — volet secondaire, filtré « concerne la Tunisie » =====================
    {
        "name": "RASFF",
        "kind": "rss",
        "phase": 1,
        "scope": "export",
        # Flux non officiel (backend RASFF Window) — CGU à confirmer (PRD §14)
        "candidates": ["https://webgate.ec.europa.eu/rasff-window/backend/public/consumer/rss/all/"],
        "max_age_days": 7,
        # Sujets prioritaires retenus QUELLE QUE SOIT l'origine (décision utilisateur 2026-12-05) :
        # ce que l'UE refoule sur ces dangers intéresse tout exportateur tunisien
        "trend_themes": ["alim.contaminants", "alim.pesticides"],
    },
    {
        "name": "Safety Gate",
        "kind": "rss",
        "phase": 1,
        "scope": "export",
        # API XML officielle publique (rapport hebdomadaire)
        "candidates": ["https://ec.europa.eu/safety-gate-alerts/api/download/weeklyReport/list/xml/en"],
        "max_age_days": 14,
        # Produits NON alimentaires : seuls les sujets textile / cuir sont retenus hors origine Tunisie
        "trend_themes": ["tex.substances_chimiques", "tex.pesticides_biocides"],
    },
    {
        "name": "EUR-Lex",
        "kind": "rss",
        "phase": 1,
        "scope": "export",
        # Flux OFFICIELS prédéfinis : 222 = JOUE série L ; 162 = législation PE+Conseil
        "candidates": [
            "https://eur-lex.europa.eu/EN/display-feed.rss?rssId=222",
            "https://eur-lex.europa.eu/EN/display-feed.rss?rssId=162",
        ],
        "max_age_days": 7,
        # Actes du JOUE retenus sur les sujets suivis, en plus de la watchlist (enrichissement UE, 2026-12-05)
        "trend_themes": ["alim.contaminants", "alim.pesticides", "alim.residus_veterinaires", "alim.additifs",
                         "alim.etiquetage", "alim.hygiene_haccp", "alim.bio_signes_qualite",
                         "tex.substances_chimiques", "tex.pesticides_biocides", "tex.etiquetage"],
    },
    {
        "name": "RappelConso",
        "kind": "api",
        "phase": 1,
        "scope": "export",
        # Jeu V2 — rappels mentionnant la Tunisie + derniers rappels filtrés sur les sujets prioritaires
        "candidates": [
            "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/rappelconso-v2-gtin-trie/records?limit=1",
        ],
        "max_age_days": 7,
        "trend_themes": ["alim.contaminants", "alim.pesticides", "tex.substances_chimiques", "tex.pesticides_biocides"],
    },

    {
        "name": "Horizon Scan — rappels mondiaux",
        "kind": "api",
        "phase": 1,
        "scope": "export",
        # Jeu publié par Food Safety Horizon Scan (~90 autorités) ; RASFF et RappelConso exclus (collectés en direct).
        # Dépôt SANS licence déclarée : seules les données publiées sont lues, avec lien vers la fiche officielle.
        "candidates": ["https://raw.githubusercontent.com/Visitune/FOOD-SAFETY-HORIZON-SCAN/main/docs/data/recalls.json"],
        "max_age_days": 7,
        "trend_themes": ["alim.contaminants", "alim.pesticides", "alim.residus_veterinaires",
                         "tex.substances_chimiques", "tex.pesticides_biocides"],
    },

    # ===================== Actualités & études (onglet dédié, hors veille) =====================
    {
        "name": "Horizon Scan — actualités",
        "kind": "api",
        "phase": 1,
        "scope": "export",
        "group": "actualites",
        # EFSA, ANSES, DGCCRF, Food Navigator, Food Safety News… (via Food Safety Horizon Scan)
        "candidates": ["https://raw.githubusercontent.com/Visitune/FOOD-SAFETY-HORIZON-SCAN/main/docs/data/news.json"],
        "max_age_days": 7,
        "trend_themes": ["alim.contaminants", "alim.pesticides", "alim.residus_veterinaires", "alim.additifs",
                         "tex.substances_chimiques", "tex.pesticides_biocides", "exp.nouvelle_reglementation_ue"],
    },
    {
        "name": "Études Tunisie (Europe PMC)",
        "kind": "api",
        "phase": 1,
        "scope": "tn",
        "group": "science",
        # Études avec la Tunisie dans le titre : contaminants, pesticides, résidus (aliments, eau, sols agricoles)
        "candidates": ["https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=Tunisia&format=json&pageSize=1"],
        "max_age_days": 120,
        "trend_themes": ["alim.contaminants", "alim.pesticides", "alim.residus_veterinaires",
                         "tex.substances_chimiques", "tex.pesticides_biocides"],
    },
    {
        "name": "EFSA Journal (Europe PMC)",
        "kind": "api",
        "phase": 1,
        "scope": "export",
        "group": "science",
        # Avis scientifiques EFSA (ISSN 1831-4732) — base des futures LMR et teneurs maximales UE
        "candidates": ["https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=ISSN:%221831-4732%22&format=json&pageSize=1"],
        "max_age_days": 21,
        "trend_themes": ["alim.contaminants", "alim.pesticides", "alim.residus_veterinaires", "alim.additifs"],
    },
    {
        "name": "Études textile (Europe PMC)",
        "kind": "api",
        "phase": 1,
        "scope": "export",
        "group": "science",
        "candidates": ["https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=textile&format=json&pageSize=1"],
        "max_age_days": 60,
        "trend_themes": ["tex.substances_chimiques", "tex.pesticides_biocides"],
    },

    # ===================== Tunisie — phase 2 (accès vérifié, connecteur à écrire) =====================
    {"name": "CTAA", "kind": "html", "phase": 2, "scope": "tn", "candidates": ["https://www.ctaa.com.tn/"]},
    {"name": "ANPE", "kind": "html", "phase": 2, "scope": "tn", "candidates": ["https://www.anpe.nat.tn/Fr/"]},
    {"name": "Ministère de l'environnement", "kind": "html", "phase": 2, "scope": "tn",
     "candidates": ["https://www.environnement.gov.tn/"]},
    {"name": "ANGED", "kind": "html", "phase": 2, "scope": "tn", "candidates": ["http://www.anged.nat.tn/"]},
    {"name": "ISST", "kind": "html", "phase": 2, "scope": "tn", "candidates": ["https://www.isst.nat.tn/fr/"]},
    {"name": "TUNAC", "kind": "html", "phase": 2, "scope": "tn", "candidates": ["https://www.tunac.tn/"]},
]

SOURCE_BY_NAME = {s["name"]: s for s in SOURCES}

# Politesse réseau (PRD §7) : quelques requêtes par source et par jour, timeout 30 s.
# ATTENTION : les en-têtes HTTP doivent être ASCII/latin-1 — pas de tiret long ni d'accents.
TIMEOUT = 30
USER_AGENT = "SGS-SHAMAR-veille/0.3 (veille reglementaire Tunisie - collecte quotidienne, robots.txt respecte)"
