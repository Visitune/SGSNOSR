# PRD — SGS SHAMAR — Veille réglementaire tunisienne par sujets

| | |
|---|---|
| **Version** | **0.3** — Déc. 2026 (recentrage Tunisie par sujets + corpus de base) |
| **Statut** | MVP codé : ingestion + app ; points du §14 à valider avant diffusion |
| **Porteur** | SGS Tunisie |
| **Nom du produit** | **SGS SHAMAR** |
| **Étymologie** | Verbe phénicien et punique **šmr** (𐤔𐤌𐤓) : « garder, protéger », bien attesté dans l'onomastique, notamment avec *bʿl* : *šmrbʿl*, *bʿlšmr*. (Le nom précédent, SHAMAR, reposait sur une racine *nṣr* non retenue : c'est *šmr* qui est attesté pour « garder ».) **À faire valider par un épigraphiste avant publication.** |
| **Vocalisation** | *Cha-mar* |
| **Inspiration** | architecture de [Visitune/VISIwatch](https://github.com/Visitune/VISIwatch). **Licence à vérifier avant toute réutilisation de code.** Le code actuel est une réécriture. |

### Historique

| Version | Date | Éléments |
|---|---|---|
| 0.1 | Déc. 2026 | Draft initial |
| 0.2 | Déc. 2026 | Revue de pré-codage : ingestion CI, confidentialité, suivi de traitement, santé des sources, critères chiffrés, risques |
| **0.3** | **Déc. 2026** | **Recentrage.** La v0.2 avait dérivé vers un agrégateur export UE (321 alertes UE, aucun texte tunisien). La v0.3 en fait une **veille tunisienne par sujets**. Priorités : **rappels / alertes produit**, **nouveaux textes** et **mises à jour de textes**. Elle ajoute un **corpus de réglementation de base** (contaminants et pesticides dans les **aliments** et les **textiles**, résidus vétérinaires, référentiels privés textiles). L'international devient un volet secondaire filtré (Tunisie, watchlist UE, sujets prioritaires). |

---

## 1. Contexte et vision

SGS Tunisie accompagne des entreprises tunisiennes (agroalimentaire, textile, industrie) qui doivent suivre **la réglementation tunisienne** sur des **sujets précis** :
- sécurité sanitaire des aliments ;
- normes NT ;
- QHSE et environnement ;
- textile.

**SGS SHAMAR** répond à deux besoins :

1. **Veille (priorité n° 1).** Signaler rapidement, avec un lien vers la source officielle, sur les sujets suivis :
   - les **rappels et alertes produit** (RappelConso, RASFF, Safety Gate) ;
   - les **nouveaux textes** (lois, décrets, arrêtés, cahiers des charges, normes NT homologuées) ;
   - les **mises à jour** de textes existants (texte qui modifie, complète ou abroge un texte — en particulier un texte du corpus de base).
   
   Les **événements** (saisies, intoxications) viennent ensuite ; les simples informations sont masquées par défaut.
2. **Corpus de base.** Mettre à disposition, hors veille, les **textes de référence** d'un sujet. On commence par les **contaminants** et les **pesticides**, dans les **aliments** (puis résidus de médicaments vétérinaires) et dans les **textiles** (substances chimiques, pesticides, biocides).

C'est une **aide à la veille** qui avertit et oriente. Ce n'est ni un service d'information exhaustif, ni du conseil réglementaire.

## 2. Principes fondateurs (visibles côté client)

Bandeau d'accueil, page « À propos » et pied de page :

> **A1 — Avertir et orienter.** SHAMAR signale l'existence d'un texte ou d'un événement et fournit le lien vers la source officielle.

> **A2 — Non-garantie d'exhaustivité.** La couverture des sources n'est ni exhaustive ni en temps réel. SHAMAR complète la vérification réglementaire de l'utilisateur, sans la remplacer.

> **A3 — L'utilisateur obtient ses textes lui-même.** Pas de textes intégraux ni de normes payantes. Pour les normes NT, SHAMAR signale la parution de l'*Officiel de la normalisation* et renvoie à l'INNORPI.

> **A4 — Service d'information non contractuel.** **À faire relire par un juriste** : un disclaimer n'annule pas toute responsabilité.

Pour le JORT, **seul le texte arabe fait foi** (loi 93-64). L'app le rappelle sur chaque article JORT et Jortagri.

## 3. Utilisateurs

| Profil | Usage |
|---|---|
| Auditeurs et consultants **SGS Tunisie** | préparer les audits (IFS, BRCGS, FSSC, QHSE), informer les sites, **valider le statut de vigueur** des textes du corpus |
| Responsables **qualité / sécurité des aliments** (PME TN) | nouveaux textes et événements sur leurs sujets ; corpus contaminants et pesticides |
| Responsables **QHSE** des sites | environnement (EIE, rejets, déchets), SST, accréditation |
| Entreprises **textile** TN | textes sectoriels ; alertes et rappels UE sur la chimie textile (REACH, POP) ; corpus textile UE et référentiels privés (OEKO-TEX, ZDHC, GOTS) |

## 4. Fonctionnalités

| ID | Fonction | Phase | État |
|---|---|---|---|
| F1 | **App statique** : le navigateur lit `digest.json` et `corpus.json` ; toute l'ingestion passe par GitHub Actions (pas de CORS) | 1 | ✅ |
| F2 | **Filtres** : **périmètre** (Tunisie + international par défaut, pour voir les rappels / Tunisie / international), **nature** (*prioritaire* par défaut = rappels + nouveaux textes + mises à jour ; *prioritaire + événements* ; chaque nature seule), **période** (90 j par défaut), **sujet** (groupé par domaine), gravité, statut, source, recherche FR/AR | 1 | ✅ |
| F3 | **Profil JSON importé localement** : sujets suivis, `inclure_export`, mots-clés FR/EN/AR, sources incluses ou exclues, seuil de gravité. Validé contre la taxonomie du digest | 1 | ✅ |
| F4 | **Gravité avec motif affiché** (règles FR + AR, extrait déclencheur cité) ; correction manuelle possible | 1 | ✅ |
| F5 | **Suivi de traitement** : statut, responsable, commentaire ; **export JSON** pour preuve d'audit (avec sujets et périmètre) | 1 | ✅ |
| F6 | **Détail de l'article** : résumé, lien vers la source et le PDF officiel, version arabe du JORT | 1 | ✅ |
| F7 | Digest quotidien (CI) puis **digest e-mail hebdomadaire par client** (base légale, cf. §10) | 1 / 3 | CI ✅ · e-mail phase 3 |
| F8 | Mentions A1 à A4 visibles | 1 | ✅ |
| F9 | Extraction de références (« décret 2026-297 ») | 1 (JORT) / 3 | partiel |
| F10 | **Santé des sources** : `ok / stale / failed`, nombre collecté / retenu, dernière publication. **« Stale » si la source ne publie plus** (`max_age_days`) : « aucune alerte » ≠ « panne » | 1 | ✅ |
| F11 | **Déduplication** (empreinte source + URL) ; **historique** de 365 jours ; `collected_at` = date de **première** collecte (badge « Nouveau ») | 1 | ✅ |
| F12 | Validation humaine des alertes CRITICAL/HIGH par un consultant SGS | 3 | — |
| **F13** | **Tag par sujet avec motif affiché** (ex. « Pesticides — المبيدات ») ; taxonomie servie par le digest | 1 | ✅ |
| **F14** | **Nature de l'article** : *rappel / alerte produit*, *nouveau texte*, *mise à jour d'un texte*, *événement*, *information*. Vue par défaut = les **trois premières**. Une alerte produit n'est jamais classée en gravité « information » (minimum « moyenne ») | 1 | ✅ |
| **F15** | **Corpus de base** (onglet dédié) : socle vérifié, historique Jortagri, **référentiels privés** ; **statut de vigueur validé par un consultant** (stocké localement, exportable) ; sujet sans texte tunisien **signalé** (« à fournir par les consultants ») | 1 | ✅ |
| **F16** | **Détection des mises à jour** : un texte qui cite ou modifie un texte du corpus de base (« complétant la loi n° 92-72 », « قانون عدد 72 لسنة 1992 », « amending Regulation (EC) No 396/2005 ») est classé *mise à jour* et affiche le texte du corpus concerné | 1 | ✅ |
| **F17** | **Élimination du bruit JORT** : nominations, concours, foncier, délégations, etc. | 1 | ✅ |
| **F18** | **Contenu des bulletins INNORPI** : liste des normes NT extraite du PDF officiel (n°, intitulé, norme d'origine ISO/CEI/EN, norme remplacée, commission technique, statut) ; tableau filtrable ; la recherche de la veille porte aussi sur ces normes | 1 | ✅ |
| **F19** | **Onglet « Actualités & études »** (hors veille) : actualités (EFSA, ANSES, DGCCRF, presse spécialisée) et études scientifiques récentes, filtres *contaminants · pesticides & résidus · nouvelles réglementations UE · chimie textile · additifs · Tunisie* | 1 | ✅ |
| **F20** | **Ergonomie** : raccourcis par nature avec compteurs, santé des sources repliée (ouverte d'office en cas d'échec), résumés longs repliés, suivi de traitement replié, lien `?q=` pré-filtré, proposition d'élargir la période quand une recherche ne trouve que des éléments plus anciens | 1 | ✅ |

## 5. Sujets et sources

### 5.0 Taxonomie des sujets (source unique : `ingest/themes.py`)

Chaque sujet a un libellé FR, un libellé AR et des motifs FR/AR. Le texte est « plié » avant comparaison :
- accents FR et diacritiques AR retirés ;
- formes de alef normalisées (أ إ آ → ا) ;
- ة → ه et ى → ي.

| Domaine | Sujets |
|---|---|
| **Aliments TN** | sécurité sanitaire (loi 2019-25, INSSPA) · hygiène / HACCP / agrément · étiquetage · **contaminants** · **pesticides (homologation, LMR)** · **résidus vétérinaires / antimicrobiens** · additifs · contrôle à l'import / export · bio et signes de qualité |
| **Normes NT** | normes homologuées · normes d'application obligatoire · projets en enquête publique |
| **QHSE TN** | études d'impact / établissements classés · rejets, eaux usées, air · déchets, emballages, plastiques · SST · accréditation (TUNAC) |
| **Textile TN** | étiquetage et composition · **substances chimiques et contaminants** (azoïques, chrome VI, phtalates, PFAS, métaux, paraffines chlorées ; OEKO-TEX, ZDHC MRSL) · **pesticides et biocides** (coton biologique / GOTS, articles traités, POP) · textes sectoriels (CETTEX) |
| *International (secondaire)* | alertes et textes UE mentionnant la Tunisie · watchlist UE |

Pour le textile, le motif exige la **proximité** (≤ 250 caractères) d'un terme textile / cuir et d'un terme chimique ou pesticide : une alerte « jouet contenant des phtalates » n'est pas taguée textile.

Règles d'ingestion :
- une entrée tunisienne **sans sujet** est écartée ;
- une entrée internationale est retenue si elle **mentionne la Tunisie**, cite un texte de la **watchlist** (EUDR, PPWR, 2019/1793, LMR 396/2005, contaminants 2023/915, additifs, INCO, contact alimentaire, REACH annexe XVII, PFAS, ESPR, étiquetage textile 1007/2011) **ou**, quelle que soit l'origine, porte sur un **sujet prioritaire de la source** (`trend_themes` dans `config_sources.py`) :
  - RASFF : contaminants, pesticides (aliments) ;
  - Safety Gate : chimie, pesticides et biocides des textiles / cuir ;
  - RappelConso : les quatre sujets.
  
  Décision utilisateur du 2026-12-05 : ce que l'UE refoule ou rappelle sur ces dangers intéresse tout exportateur tunisien, même pour un produit d'une autre origine.
- « contaminants **biologiques** » (Listeria, botulisme… dans RappelConso) relève de la microbiologie et n'est **pas** tagué contaminants.

### 5.1 Sources Tunisie — phase 1 (accès vérifié le 2026-12-05)

| Source | Accès | Traitement | Limites |
|---|---|---|---|
| **JORT** | `jort.tn` : archive numérique **indépendante** des PDF officiels de l'Imprimerie Officielle (`iort.tn`) | sommaires structurés des 3 derniers numéros (4 requêtes par jour) ; lien vers la version arabe et le PDF officiel | **Seul l'arabe fait foi** ; source tierce, sans garantie. Sur les 3 numéros testés, 0 texte sur les sujets suivis (nominations, ratifications) : **le filtrage est nécessaire** |
| **JORTAGRI (ONAGRI)** | `onagri.nat.tn/Legislation-Jortagri` : ~5 400 textes du JORT agriculture, titres arabes et PDF | 60 dernières lignes pour la veille ; historique complet pour le corpus | page de ~5 Mo (1 requête par jour) |
| **INSSPA** | flux RSS officiel `insspa.tn/feed/` | actualités : saisies, intoxications, contrôles | Le « système d'alerte rapide » INSSPA est annoncé **« en cours de création »** : il n'y a pas encore d'alertes à collecter. **insspa.tn ne répond pas depuis GitHub Actions** (IP étrangères / cloud refusées) |
| **INSSPA (via presse)** | flux RSS publics Bing Actualités + Google Actualités (FR + AR) : « INSSPA » et nom complet | articles de presse citant l'INSSPA ou portant sur la sécurité des aliments en Tunisie (saisies, intoxications, avis) ; une même dépêche reprise par plusieurs médias est regroupée (« aussi relayé par ») | **Collecte indirecte** : la fiche le dit et renvoie à l'article de presse. Aucun contournement du blocage. Collecte directe possible via un runner GitHub auto-hébergé en Tunisie (§14) |
| **INNORPI** | `innorpi.tn/fr/officiel-de-la-normalisation` | parution de chaque *Officiel de la normalisation* (normes homologuées, enquêtes publiques) | contenu des bulletins (PDF) non analysé avant la phase 2 ; acquisition des normes à la charge de l'utilisateur (A3) |
| **CETTEX** | `cettex.com.tn/fr/veille-reglementaire` (HTTP uniquement) | bulletins de veille réglementaire | **Dernier bulletin : 04-2021**. La source est déclarée « stale » ; une autre source textile est à trouver |

Note technique : `innorpi.tn` et `insspa.tn` n'envoient pas leur certificat intermédiaire (Sectigo DV R36). L'intermédiaire **public** est fourni dans `ingest/certs/`, et la vérification TLS reste **toujours active**.

### 5.2 Sources Tunisie — phase 2 (accès vérifié, connecteur à écrire)

CTAA, ANPE, Ministère de l'environnement, ANGED, ISST, TUNAC. `legislation-securite.tn` est à évaluer (base juridique tierce).

### 5.3 International — volet secondaire, filtré

| Source | Filtre | Nature | Statut |
|---|---|---|---|
| **RASFF** | Tunisie, watchlist, contaminants / pesticides | rappel / alerte | flux non officiel : **CGU à confirmer** ; stale > 7 j |
| **Safety Gate** | pays d'origine Tunisie, watchlist, chimie / pesticides textiles | rappel / alerte | API XML officielle ; stale > 14 j |
| **EUR-Lex** | watchlist UE | nouveau texte / mise à jour | flux RSS officiels du JOUE ; stale > 7 j |
| **RappelConso** (V2) | 2 requêtes : recherche « tunisie » (origine TN) **et** 100 derniers rappels filtrés sur les 4 sujets prioritaires | rappel | stale > 7 j |

Mesure du 2026-12-05 : 361 entrées internationales collectées, **32 retenues** — RASFF 18, Safety Gate 3 (chaussures LED, bracelet cuir, imperméable : plomb, phtalates, SCCP), EUR-Lex 2 (dont une modification de l'annexe XVII de REACH, détectée comme *mise à jour* d'un texte du corpus), RappelConso 9 (aflatoxines, ochratoxine, patuline, glycoalcaloïdes, histamine, pesticides). Le digest compte 47 articles : 30 rappels / alertes, 6 nouveaux textes, 2 mises à jour, 6 événements, 3 informations.

### 5.3 bis Rappels mondiaux, actualités et études

| Source | Accès | Filtre | Remarque |
|---|---|---|---|
| **Food Safety Horizon Scan — rappels** | `recalls.json` publié (github.com/Visitune/FOOD-SAFETY-HORIZON-SCAN) | 90 derniers jours ; contaminants, pesticides, résidus ; RASFF et RappelConso exclus (collectés en direct) | ~90 autorités (FDA, CFIA, FSAI, FSA…) ; lien vers la fiche officielle |
| **Food Safety Horizon Scan — actualités** | `news.json` publié | contaminants, pesticides, résidus, additifs, chimie textile, **nouvelles réglementations UE** ; bruit écarté (commerce parallèle, réunions plénières…) | onglet Actualités & études |
| **Europe PMC** (EMBL-EBI) | API REST publique | 3 requêtes : études avec la Tunisie dans le titre (12 mois) ; avis **EFSA Journal** (60 j) ; chimie des textiles (6 mois) | titre, revue, auteurs, DOI seulement (pas de résumé : droit d'auteur) |

Le dépôt Horizon Scan n'a **pas de licence déclarée** : seules ses données publiées sont lues, aucun code n'est repris (§14). Une publication EFSA vue à la fois comme actualité et comme avis EFSA Journal n'est affichée qu'une fois (l'avis).

Mesure du 2026-12-05 : 28 actualités retenues sur 635, 6 études Tunisie, 41 avis EFSA sur 83, 10 études textile sur 15.

### 5.4 Corpus de réglementation de base

`ingest/build_corpus.py` → `corpus.json`, dans un onglet dédié :

- **Socle vérifié** (`ingest/corpus_seed.json`) : un texte n'y entre que si son URL officielle a été ouverte et contrôlée.
  - Tunisie : **loi n° 2019-25 du 26 février 2019** (sécurité sanitaire des denrées), **décret n° 2024-716 du 30 décembre 2024** (contrôle officiel).
  - UE, aliments : règlements **2023/915** (contaminants), **396/2005** (LMR pesticides), **1107/2009** (produits phytopharmaceutiques), **37/2010** (LMR vétérinaires), **2019/1793** (contrôles renforcés à l'import).
  - UE, textiles : **REACH 1907/2006 annexe XVII**, **2018/1513** (CMR dans les textiles), **2019/1021** (POP), **528/2012** (biocides, articles traités), **2023/1464** (formaldéhyde), **2024/2462** (PFHxA), **1007/2011** (étiquetage des fibres).
  - UE, socle alimentaire (ajout 2026-12-05) : **178/2002**, **852/2004**, **853/2004**, **2017/625**, **1169/2011**, **1333/2008**, **1334/2008**, **1935/2004**, **10/2011**, **2073/2005**, **2017/2158** (acrylamide), **2024/3190** (bisphénols), **2018/848** (bio).
  - Chaque texte UE est vérifié sur sa page EUR-Lex : intitulé officiel français et indicateur « En vigueur » lus le 2026-12-05 (les règlements 1881/2006 et ses modificatifs, « plus en vigueur », ont été écartés). Total : 39 textes.
- **Référentiels privés** (non réglementaires, vigueur « à vérifier ») : **OEKO-TEX Standard 100**, **ZDHC MRSL**, **GOTS**. Ils ne servent pas à détecter les mises à jour.
- **Historique Jortagri** : actes de l'archive complète portant sur les sujets du corpus, hors textes fiscaux et administratifs. Au 2026-12-05, 9 textes, dont :
  - **loi 92-72 du 3 août 1992** (protection des végétaux) et **loi 99-5** qui la complète ;
  - **loi 61-39** (contrôle des pesticides) ;
  - **arrêté du 4 juin 2008** (classification des pesticides) ;
  - **arrêtés du 9 novembre 2026** (antimicrobiens, plan de contrôle des résidus).
- **Statut de vigueur** : `à vérifier` par défaut pour l'historique, car l'outil ne détecte pas les abrogations. Le consultant le valide dans l'app (en vigueur / abrogé, nom, commentaire), et la validation est exportable.
- **Détection des mises à jour (F16)** : `build_digest.py` lit `corpus.json` (le corpus est donc généré **avant** le digest) et en tire des clés de références (`tn:1992-72`, `eu:396/2005`). Un article de veille qui cite l'une d'elles — hors sa propre référence en tête de titre — est classé *mise à jour* et affiche le texte du corpus concerné.
- **Textile tunisien** : **aucun texte tunisien** sur la chimie ou les pesticides textiles n'a été identifié dans les sources accessibles. L'app le signale dans l'onglet Corpus ; les textes sont **à fournir par les consultants SGS** (référence + URL officielle, dans `corpus_seed.json`). Rien n'est inventé.
- **Limite connue** : peu de textes tunisiens sur les **contaminants** dans Jortagri (3 au total, socle compris). Il faut compléter par :
  - les **NT INNORPI** sur les contaminants (payantes : signalement seulement) ;
  - les arrêtés du ministère de la santé et du commerce publiés au JORT (recherche dans l'archive jort.tn : **robots.txt interdit `?q=` et `/api/`**, donc à faire manuellement ou via un accord avec l'éditeur).

## 6. Hors périmètre

- ❌ Fourniture de textes intégraux ou de normes payantes (dont NT INNORPI)
- ❌ Conseil réglementaire ou décision de conformité (**veille ≠ conseil ≠ certification**)
- ❌ Garantie d'exhaustivité ou de mise à jour en temps réel
- ❌ Détection automatique des abrogations (validation par un consultant, F15)
- ❌ Remplacement des vérifications officielles (JORT arabe = seul texte légal)

## 7. Architecture

- **Ingestion 100 % côté CI** : GitHub Actions, chaque jour à 05:30 UTC.
  1. `test_sources.py` ;
  2. `build_corpus.py` → `app/public/data/corpus.json` ;
  3. `build_digest.py` → `app/public/data/digest.json` (schéma v4 : `domains`, `natures`, `themes`, `articles` avec `corpus_refs`, `sources_health`). Un article recollecté et désormais écarté par les règles est aussi retiré de l'historique.
- **Code** :
  - `ingest/themes.py` : taxonomie, normalisation FR/AR, bruit, origine TN ;
  - `ingest/http_client.py` : client HTTP commun, avec user-agent, timeout et bundle CA étendu ;
  - `ingest/sources/*.py` : un connecteur par source.
- **Stack** : React + Vite + TypeScript pour l'app ; Python (requests, beautifulsoup4, lxml, certifi) pour l'ingestion.
- **Politesse réseau** : quelques requêtes par source et par jour ; robots.txt respecté (jort.tn : pas de recherche `?q=` ni d'`/api/`).
- **Confidentialité (obligatoire)** :
  - **dépôt privé** ;
  - profils clients **importés localement**, jamais dans le dépôt ;
  - aucun e-mail ni donnée client dans le dépôt.
- **Hébergement** : vérifier les conditions d'usage commercial (offre gratuite Vercel exclue en principe). Alternatives : hébergement SGS ou statique interne.

## 8. Design et charte SGS

- Orange SGS `#FF6600`, gris `#999999`, fond blanc. **Jamais de texte blanc sur `#FF6600`.**
- Gravité, nature et vigueur sont toujours signalées par **une couleur, une icône et un libellé**.
- Titres arabes en `dir="auto"` (RTL automatique).
- **Accord du groupe SGS requis** (nom, logo, couleurs) avant diffusion externe.

## 9. Identité produit

```
SGS SHAMAR
Veille réglementaire Tunisie — Aliments · Normes NT · QHSE · Textile
« Celui qui garde » — 𐤔𐤌𐤓
```

L'explication de SHAMAR reste discrète : infobulle au survol du logo, encart dans « À propos », ligne de pied de page.

## 10. Données personnelles et conformité

- **E-mails (phase 3)** : base légale et information des personnes ; **loi tunisienne n° 2004-63**, et **RGPD** si des destinataires sont dans l'UE.
- **Profils clients** : données confidentielles (§7).
- **Impartialité** : la veille informe ; le conseil et la certification restent des services SGS distincts.

## 11. Risques

| Risque | Impact | Mitigation |
|---|---|---|
| jort.tn est une archive **tierce** (disparition, changement de structure) | perte de la source centrale | santé des sources (F10) ; **plan B : connecteur direct iort.tn** (le site officiel répond, mais avec une page applicative au contenu chargé dynamiquement : faisabilité à étudier) |
| Changement de mise en page (ONAGRI, INNORPI, CETTEX) | collecte cassée | chaque connecteur lève « structure modifiée ? » → `failed` visible |
| Source qui ne publie plus (CETTEX depuis 2021) | fausse impression de calme | `max_age_days` → `stale` visible |
| Motifs FR/AR trop larges ou trop étroits | bruit ou textes manqués | motif affiché (F13), jeu de référence (§12), revue mensuelle des rejets « hors sujets » (log CI) |
| PDF arabes scannés | pas de texte exploitable | phase 2 : OCR, ou analyse des sommaires seulement |
| RASFF : flux non officiel, CGU incertaines | perte d'une source export | volet secondaire ; Safety Gate et RappelConso en appui |
| Statut de vigueur du corpus erroné | usage d'un texte abrogé | « à vérifier » par défaut, validation et traçabilité par un consultant |
| Marque SGS non autorisée / A4 non relu par un juriste | juridique | accord du groupe et relecture d'un juriste (§14) |

## 12. Critères de succès chiffrés

- **Délai de détection < 48 h** après la mise en ligne d'un numéro du JORT
- **Rappel ≥ 95 %** sur un **jeu de référence de textes tunisiens** (≥ 30 textes JORT et Jortagri choisis par les consultants : pesticides, contaminants, hygiène, environnement, NT obligatoires)
- **Bruit < 20 %** dans la vue par défaut (rappels + nouveaux textes + mises à jour)
- **Mises à jour** : 100 % des modifications d'un texte du corpus publiées dans les sources suivies classées *mise à jour* (jeu de test : amendements de 396/2005, REACH annexe XVII, loi 92-72)
- **Santé** : collecte réussie ≥ 99 % des jours pour les sources de phase 1
- **Traitement** : 100 % des articles CRITICAL/HIGH avec un statut renseigné sous 5 jours ouvrés
- **Corpus** : 100 % des textes du corpus avec un statut de vigueur validé par un consultant sous 3 mois

## 13. Phasage

### Phase 1 — MVP Tunisie (livré)
- JORT, Jortagri, INSSPA, INNORPI, CETTEX
- Taxonomie de sujets FR/AR ; nature ; filtres
- Volet export filtré
- Rappels / alertes, nouveaux textes, mises à jour (détection par le corpus)
- Corpus de base contaminants et pesticides — aliments et textiles — résidus, référentiels privés
- Santé des sources ; suivi de traitement et export ; mentions A1 à A4

### Phase 2 — Profondeur Tunisie
- Connecteurs CTAA, ANPE, Ministère de l'environnement, ANGED, ISST, TUNAC
- Analyse des PDF de l'*Officiel de la normalisation* (une entrée par NT)
- Version arabe des sommaires JORT
- OCR ; plan B iort.tn
- Enrichissement du corpus (hygiène, étiquetage, additifs, environnement)

### Phase 3 — Service
- Digests e-mail (conformité §10)
- Validation humaine des CRITICAL/HIGH (F12)
- Extraction de références sur toutes les sources
- Référentiels privés (IFS, BRCGS, FSSC, GFSI)

### Phase 4 — Boîte à outils
- Multi-profils sur accès authentifié
- Synchronisation des validations (corpus, traitement) entre postes
- Rapport mensuel PDF

## 14. Points à valider avant mise en production

- [ ] Liste des **sujets** et des **mots-clés FR/AR** relue par les consultants SGS (aliments, NT, QHSE, textile)
- [ ] **Jeu de référence** de textes tunisiens pour mesurer le rappel (§12)
- [ ] Validation de vigueur du **corpus** (socle et historique Jortagri)
- [ ] Conditions d'utilisation de **jort.tn** (archive tierce) ; faisabilité d'un connecteur **iort.tn** (site officiel au contenu chargé dynamiquement)
- [ ] Source textile alternative à CETTEX (bulletins arrêtés en 2021)
- [ ] **INSSPA en direct** : insspa.tn refuse les serveurs GitHub (hors Tunisie). Options : runner GitHub auto-hébergé en Tunisie (PC ou serveur SGS Tunis) pour la collecte INSSPA, ou demande d'accès / de flux à l'INSSPA. D'ici là : collecte indirecte par la presse (Bing / Google Actualités) — conditions d'usage de ces flux à confirmer
- [ ] **Textes tunisiens** chimie / pesticides **textiles** à fournir par les consultants (avec URL officielle)
- [ ] Liste des **sujets prioritaires** retenus hors origine Tunisie (`trend_themes`) et volume acceptable (aujourd'hui ~30 alertes / semaine)
- [ ] Éditions en vigueur d'OEKO-TEX, ZDHC MRSL et GOTS
- [ ] Conditions de réutilisation des données **Food Safety Horizon Scan** (dépôt sans licence déclarée) — accord de l'auteur
- [ ] Usage raisonnable de l'API **Europe PMC** (quelques requêtes par jour) et pertinence des requêtes d'études (revue par un consultant)
- [ ] CGU du flux RASFF
- [ ] Épigraphiste : étymologie *šmr* « garder, protéger » et exemples onomastiques (*šmrbʿl*, *bʿlšmr*)
- [ ] Accord du groupe SGS (nom, logo, couleurs) ; relecture par un juriste de A4 et des mentions légales
- [ ] Conditions d'hébergement (usage commercial)
- [ ] Licence VISIwatch (ou maintien de la réécriture)
- [ ] Base légale des e-mails (loi 2004-63 / RGPD)
