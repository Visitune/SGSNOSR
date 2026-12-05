# SGS NOSR — Veille réglementaire Tunisie

> **« NOSR »** — du punique **N-Ṣ-R** (𐤑 = tsadé) : *veiller, garder*.
> Formule gravée à Carthage : *« Smr wnsr »* = « ait veillé et gardé » (RES 19–20).

Veille réglementaire **tunisienne par sujets** — sécurité sanitaire des aliments, normes NT (INNORPI), QHSE &
environnement, textile — avec un volet international secondaire, un onglet *Actualités & études* et un
**corpus de réglementation de base** (contaminants et pesticides, aliments et textiles).

**Aide à la veille — avertir et orienter (A1). Non garantie d'exhaustivité (A2). Les textes intégraux restent à
obtenir auprès des sources officielles (A3). Service d'information non contractuel (A4).**

📖 PRD : [`PRD-SGS-NOSR.md`](PRD-SGS-NOSR.md) (v0.3)

## Ce que fait l'outil

| Onglet | Contenu |
|---|---|
| **Veille** | Priorité aux **rappels / alertes produit**, **nouveaux textes** et **mises à jour** de textes (un texte qui modifie un texte du corpus est signalé). Sources : JORT (via jort.tn), Jortagri (ONAGRI), INSSPA (+ collecte indirecte par la presse, son site bloquant les serveurs étrangers), INNORPI (liste des normes NT de chaque bulletin), CETTEX ; international filtré : RASFF, Safety Gate, EUR-Lex, RappelConso, rappels mondiaux (Food Safety Horizon Scan) |
| **Actualités & études** | Actualités EFSA, ANSES, DGCCRF, presse spécialisée ; études récentes (Europe PMC : Tunisie, avis EFSA, chimie textile). Filtres : contaminants, pesticides, nouvelles réglementations UE, chimie textile, additifs |
| **Corpus de base** | Textes de référence (TN + UE, vérifiés sur la source officielle) et référentiels privés textiles ; statut de vigueur validé par un consultant, exportable |

## Structure

```
├── PRD-SGS-NOSR.md
├── vercel.json                 ← build de l'app (dossier app/) pour Vercel
├── app/                        ← React + Vite + TS, 100 % statique (aucun appel aux sources depuis le navigateur)
│   └── public/data/            ← digest.json + corpus.json, générés par la CI
├── ingest/                     ← collecte Python
│   ├── config_sources.py       ← catalogue des sources
│   ├── themes.py               ← taxonomie des sujets FR/AR/EN (source unique)
│   ├── build_corpus.py         ← corpus de base (corpus_seed.json + historique Jortagri)
│   ├── build_digest.py         ← collecte → sujets → nature → gravité → digest.json
│   └── sources/                ← un connecteur par source
├── profiles/_template.json     ← modèle de profil (à importer localement dans l'app)
└── .github/workflows/digest.yml ← collecte quotidienne 05:30 UTC, commit des JSON
```

## Démarrage local

```bash
cd app && npm install && npm run dev        # http://localhost:5173

pip install -r ingest/requirements.txt
python ingest/test_sources.py --phase 1     # test d'accès réel des sources
python ingest/build_corpus.py               # d'abord le corpus…
python ingest/build_digest.py               # …puis le digest (il repère les mises à jour du corpus)
```

Lien pré-filtré : `/?q=lait#veille` ; onglets : `#veille`, `#actualites`, `#corpus`, `#guide`, `#apropos`.

**Guide d'utilisation** : onglet *Guide* de l'app (`#guide`). Interface adaptée aux téléphones (iPhone, Android) et ajoutable à l'écran d'accueil.

## Déploiement

- **Vercel** : importer le dépôt, aucun réglage (le `vercel.json` à la racine construit `app/`).
- **Collecte** : GitHub Actions (`digest.yml`) commit chaque jour `digest.json` et `corpus.json` ; chaque commit
  redéploie le site.

## Confidentialité

Aucun profil client, e-mail ni secret dans le dépôt : les profils sont importés **localement** dans le navigateur ;
le suivi de traitement et les validations du corpus restent dans le navigateur (export JSON).

## À valider avant diffusion (PRD §14)

Accord du groupe SGS (nom, logo, couleurs) · relecture juriste (A4) · épigraphiste (« Smr wnsr ») · CGU RASFF ·
conditions de jort.tn · réutilisation des données Food Safety Horizon Scan · textes tunisiens textiles à fournir par
les consultants.
