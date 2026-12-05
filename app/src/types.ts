// Modèle de données — SGS SHAMAR v0.3 : veille réglementaire TUNISIENNE par sujets
// + corpus de réglementation de base (PRD v0.3 §4, §5.4).

export type Severity = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW'

export type TreatmentStatus = 'nouveau' | 'lu' | 'applicable' | 'non_applicable' | 'action'

/** Domaines de veille ; « export » = volet UE secondaire, filtré « concerne la Tunisie » */
export type Domain = 'alim' | 'nt' | 'qhse' | 'tex' | 'export'

export type Scope = 'tn' | 'export'

/** Nature (PRD v0.3 F14) — priorité : rappels / alertes, nouveaux textes, mises à jour de textes */
export type Nature = 'rappel' | 'nouveau_texte' | 'mise_a_jour' | 'evenement' | 'information' | 'actualite' | 'etude'

/** Natures de l'onglet « Actualités & études » (jamais dans la veille) */
export const NEWS_NATURES: Nature[] = ['actualite', 'etude']

/** Ligne de contenu d'un bulletin (ex. une norme NT de l'Officiel de la normalisation INNORPI) */
export interface ContenuRow {
  ref: string
  titre: string
  origine?: string
  remplace?: string
  commission?: string
  statut?: string
  themes?: string[]
}

export type SourceType = 'gov_eu' | 'gov_fr' | 'gov_tn' | 'press' | 'standard' | 'other'

/** Sujet de veille — taxonomie servie par digest.json (source unique : ingest/themes.py) */
export interface ThemeDef {
  id: string
  domain: Domain
  label_fr: string
  label_ar: string
}

/** Article normalisé produit par l'ingestion (ingest/build_digest.py) */
export interface Article {
  /** sha256(source + url) — déduplication (F11) */
  id: string
  source: string
  source_type: SourceType
  scope: Scope
  nature: Nature
  /** Textes du corpus de base que l'article modifie ou cite (détection des mises à jour, F16) */
  corpus_refs: string[]
  url: string
  title: string
  summary: string
  lang: string
  /** Date de publication (source) */
  published_at: string
  /** Date de collecte (notre CI) */
  collected_at: string
  domains: Domain[]
  /** Ids de sujets (F13) */
  themes: string[]
  /** Motif du tag de sujet, affiché (F13) */
  theme_reasons: string[]
  severity: Severity
  /** Motif du classement — obligatoire, affiché dans l'UI (F4) */
  severity_reason: string
  countries_origin: string[]
  categories_produit?: string[]
  dangers?: string[]
  refs?: string[]
  /** Contenu détaillé (liste des normes d'un bulletin INNORPI…) */
  contenu?: ContenuRow[]
}

/** Santé des sources (F10) — « aucune alerte » ≠ « panne » */
export interface SourceHealth {
  source: string
  scope?: Scope
  /** tn | export | actualites | science */
  group?: string
  last_success: string | null
  status: 'ok' | 'stale' | 'failed'
  error?: string | null
  collected?: number
  retained?: number
  latest_publication?: string | null
  /** Source officielle remplacée ou complétée par ce relais (ex. INSSPA via la presse) */
  relais_de?: string | null
  note?: string | null
}

export interface Digest {
  schema_version: number
  generated_at: string
  daily_available: boolean
  domains: Record<Domain, string>
  natures: Record<Nature, string>
  themes: ThemeDef[]
  articles: Article[]
  sources_health: SourceHealth[]
}

/** Suivi de traitement (F5) — persisté localement, exportable pour preuve d'audit */
export interface Treatment {
  status: TreatmentStatus
  comment: string
  owner: string
  updated_at: string
  /** Correction manuelle de la gravité (F4) */
  severity_override?: Severity
}

export type Treatments = Record<string, Treatment>

/** Profil utilisateur — fichier JSON créé par l'utilisateur puis importé localement (F3) */
export interface Profile {
  client: string
  /** Ids de sujets suivis (cf. digest.themes) — vide = tous les sujets */
  sujets: string[]
  /** Afficher le volet export UE (alertes mentionnant la Tunisie, watchlist UE) */
  inclure_export: boolean
  mots_cles: { fr: string[]; en: string[]; ar: string[] }
  sources_include: string[]
  sources_exclude: string[]
  seuil_gravite: Severity
  langues: string[]
  frequence_digest: string
}

// ---------- Corpus de réglementation de base (§5.4) ----------

export type Vigueur = 'en_vigueur' | 'a_verifier' | 'abroge'

export interface CorpusEntry {
  id: string
  /** socle_cure = URL officielle vérifiée ; jortagri = extrait de l'historique Jortagri ;
   *  referentiel_prive = référentiel non réglementaire (OEKO-TEX, ZDHC, GOTS…) */
  origine: 'socle_cure' | 'jortagri' | 'referentiel_prive'
  ref: string
  title: string
  date: string
  scope: Scope
  themes: string[]
  theme_reasons?: string[]
  type?: string
  source: string
  url: string
  lang: string
  vigueur: Vigueur
  verifie_le: string | null
  verifie_par: string | null
  note: string
}

export interface Corpus {
  generated_at: string
  corpus_themes: string[]
  /** Sujets prioritaires : un manque de texte tunisien y est signalé */
  priority_themes?: string[]
  themes: ThemeDef[]
  health: { source: string; status: 'ok' | 'failed'; error: string | null; scanned: number }
  entries: CorpusEntry[]
}

/** Validation locale du statut de vigueur par un consultant (exportable) */
export interface CorpusValidation {
  vigueur: Vigueur
  verifie_par: string
  verifie_le: string
  commentaire: string
}

export type CorpusValidations = Record<string, CorpusValidation>

// ---------- Libellés ----------

export const SEVERITY_ORDER: Severity[] = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']

export const SEVERITY_LABEL: Record<Severity, string> = {
  CRITICAL: 'Critique',
  HIGH: 'Élevée',
  MEDIUM: 'Moyenne',
  LOW: 'Information',
}

export const STATUS_LABEL: Record<TreatmentStatus, string> = {
  nouveau: 'Nouveau',
  lu: 'Lu',
  applicable: 'Applicable',
  non_applicable: 'Non applicable',
  action: 'Action en cours',
}

export const NATURE_LABEL: Record<Nature, string> = {
  rappel: 'Rappel / alerte produit',
  nouveau_texte: 'Nouveau texte',
  mise_a_jour: "Mise à jour d'un texte",
  evenement: 'Événement',
  information: 'Information',
  actualite: 'Actualité',
  etude: 'Étude scientifique',
}

/** Natures prioritaires (décision utilisateur 2026-12-05) */
export const PRIORITY_NATURES: Nature[] = ['rappel', 'nouveau_texte', 'mise_a_jour']

export const ORIGINE_LABEL: Record<CorpusEntry['origine'], string> = {
  socle_cure: 'Socle vérifié',
  jortagri: 'Historique Jortagri',
  referentiel_prive: 'Référentiel privé (non réglementaire)',
}

export const VIGUEUR_LABEL: Record<Vigueur, string> = {
  en_vigueur: 'En vigueur',
  a_verifier: 'Vigueur à vérifier',
  abroge: 'Abrogé',
}

export const DOMAIN_ORDER: Domain[] = ['alim', 'nt', 'qhse', 'tex', 'export']
