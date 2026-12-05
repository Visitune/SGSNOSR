// Logique métier SGS SHAMAR v0.3 : pertinence par SUJET, filtres, persistance (PRD §4)
// Aucune règle de classement ici : sujets et gravité sont calculés à l'ingestion (ingest/).
import type {
  Article, Corpus, CorpusEntry, CorpusValidations, Profile, Severity, ThemeDef, Treatment, Treatments,
} from './types'
import { PRIORITY_NATURES, SEVERITY_ORDER } from './types'

// ---------- Dates ----------

/** '2026-12-04' ou '2021' (année seule) → timestamp ; NaN si illisible */
export function dateValue(s: string): number {
  if (/^\d{4}$/.test(s)) return Date.UTC(Number(s), 11, 31)
  return Date.parse((s || '').slice(0, 10))
}

const DAY = 86_400_000

/** Publié depuis moins de `days` jours (par rapport à la génération du digest) */
export function publishedWithin(a: Article, days: number, reference: string): boolean {
  const d = dateValue(a.published_at)
  if (Number.isNaN(d)) return true // date inconnue : ne jamais masquer
  return Date.parse(reference) - d <= days * DAY
}

/** Signalé pour la première fois lors de la dernière collecte */
export function isNewSinceLastRun(a: Article, generatedAt: string): boolean {
  return a.collected_at === generatedAt
}

// ---------- Pertinence vs profil (F3) ----------

export interface MatchResult {
  ok: boolean
  score: number
  matched: string[]
}

/** Un article est pertinent s'il porte un sujet du profil OU un mot-clé du profil. */
export function matchProfile(a: Article, p: Profile | null, themes: Map<string, ThemeDef>): MatchResult {
  if (!p) return { ok: true, score: 0, matched: [] }
  if (a.scope === 'export' && !p.inclure_export) return { ok: false, score: 0, matched: [] }
  if (p.sources_include.length > 0 && !p.sources_include.includes(a.source)) return { ok: false, score: 0, matched: [] }
  if (p.sources_exclude.includes(a.source)) return { ok: false, score: 0, matched: [] }

  const matched: string[] = []
  let score = 0
  const sujets = a.themes.filter((t) => p.sujets.length === 0 || p.sujets.includes(t))
  for (const t of sujets) {
    score += 4
    matched.push(themes.get(t)?.label_fr ?? t)
  }
  const title = a.title.toLowerCase()
  const text = `${title} ${a.summary.toLowerCase()}`
  for (const kw of [...p.mots_cles.fr, ...p.mots_cles.en, ...p.mots_cles.ar]) {
    const k = kw.toLowerCase().trim()
    if (!k) continue
    if (title.includes(k)) {
      score += 3
      matched.push(`« ${kw} »`)
    } else if (text.includes(k)) {
      score += 1
      matched.push(`« ${kw} »`)
    }
  }
  if (a.scope === 'tn') score += 1
  return { ok: score > (a.scope === 'tn' ? 1 : 0), score, matched }
}

// ---------- Gravité (F4) ----------

/** Gravité effective = correction manuelle si présente, sinon gravité calculée à l'ingestion. */
export function effectiveSeverity(a: Article, t: Treatment | undefined): Severity {
  return t?.severity_override ?? a.severity
}

// ---------- Filtres (F2) ----------

export interface Filters {
  q: string
  /** '' | 'dom:<domaine>' | id de sujet */
  sujet: string
  /** '' (tous) | 'tn' | 'export' */
  perimetre: string
  /** '' | 'prioritaire' (rappels + nouveaux textes + mises à jour) | 'prioritaire_evenements' | Nature */
  nature: string
  /** '' (tout) | nombre de jours */
  periode: string
  source: string
  severity: string
  status: string
}

export const DEFAULT_FILTERS: Filters = {
  q: '', sujet: '', perimetre: '', nature: 'prioritaire', periode: '90', source: '', severity: '', status: '',
}

export function filterArticles(
  articles: Article[],
  treatments: Treatments,
  f: Filters,
  themes: Map<string, ThemeDef>,
  generatedAt: string,
): Article[] {
  return articles.filter((a) => {
    const t = treatments[a.id]
    if (f.q) {
      const hay = `${a.title} ${a.summary} ${a.source} ${(a.refs ?? []).join(' ')} ${contenuText(a)}`.toLowerCase()
      if (!hay.includes(f.q.toLowerCase())) return false
    }
    if (f.sujet.startsWith('dom:')) {
      if (!a.themes.some((id) => themes.get(id)?.domain === f.sujet.slice(4))) return false
    } else if (f.sujet && !a.themes.includes(f.sujet)) return false
    if (f.perimetre && a.scope !== f.perimetre) return false
    if (f.nature === 'prioritaire' && !PRIORITY_NATURES.includes(a.nature)) return false
    if (f.nature === 'prioritaire_evenements' && a.nature === 'information') return false
    if (f.nature && !f.nature.startsWith('prioritaire') && a.nature !== f.nature) return false
    if (f.periode && !publishedWithin(a, Number(f.periode), generatedAt)) return false
    if (f.source && a.source !== f.source) return false
    if (f.severity && effectiveSeverity(a, t) !== (f.severity as Severity)) return false
    if (f.status && (t?.status ?? 'nouveau') !== f.status) return false
    return true
  })
}

/** Texte du contenu détaillé (normes d'un bulletin…) pour la recherche */
export function contenuText(a: Article): string {
  return (a.contenu ?? []).map((r) => `${r.ref} ${r.titre} ${r.origine ?? ''} ${r.remplace ?? ''}`).join(' ')
}

/** Lignes du contenu qui correspondent à la recherche (pour les mettre en avant) */
export function contenuMatches(a: Article, q: string): number {
  if (!q) return 0
  const k = q.toLowerCase()
  return (a.contenu ?? []).filter((r) => `${r.ref} ${r.titre} ${r.origine ?? ''}`.toLowerCase().includes(k)).length
}

/** Comptes par nature (pour les raccourcis de la veille) */
export function countByNature(articles: Article[]): Partial<Record<Article['nature'], number>> {
  const out: Partial<Record<Article['nature'], number>> = {}
  for (const a of articles) out[a.nature] = (out[a.nature] ?? 0) + 1
  return out
}

// ---------- Actualités & études ----------

export interface NewsFilters {
  q: string
  /** '' | 'contaminants' | 'pesticides' | 'reglementation' | 'textile' | 'actualites' | 'etudes' | 'tunisie' */
  focus: string
  periode: string
}

export const DEFAULT_NEWS_FILTERS: NewsFilters = { q: '', focus: '', periode: '365' }

export const NEWS_FOCUS: { id: string; label: string; test: (a: Article) => boolean }[] = [
  { id: 'contaminants', label: 'Contaminants', test: (a) => a.themes.includes('alim.contaminants') },
  { id: 'pesticides', label: 'Pesticides & résidus', test: (a) => a.themes.some((t) => t === 'alim.pesticides' || t === 'alim.residus_veterinaires') },
  { id: 'reglementation', label: 'Nouvelles réglementations UE', test: (a) => a.themes.includes('exp.nouvelle_reglementation_ue') },
  { id: 'textile', label: 'Chimie textile', test: (a) => a.themes.some((t) => t.startsWith('tex.')) },
  { id: 'additifs', label: 'Additifs', test: (a) => a.themes.includes('alim.additifs') },
  { id: 'actualites', label: 'Actualités', test: (a) => a.nature === 'actualite' },
  { id: 'etudes', label: 'Études scientifiques', test: (a) => a.nature === 'etude' },
  { id: 'tunisie', label: 'Tunisie', test: (a) => a.scope === 'tn' || a.themes.includes('exp.alertes_origine_tn') },
]

export function filterNews(articles: Article[], f: NewsFilters, generatedAt: string): Article[] {
  const focus = NEWS_FOCUS.find((x) => x.id === f.focus)
  const k = f.q.toLowerCase()
  return articles.filter((a) => {
    if (focus && !focus.test(a)) return false
    if (f.periode && !publishedWithin(a, Number(f.periode), generatedAt)) return false
    if (k && !`${a.title} ${a.summary} ${a.source}`.toLowerCase().includes(k)) return false
    return true
  })
}

/** Tri « nouveautés » : publication la plus récente d'abord, puis gravité décroissante. */
export function sortArticles(articles: Article[], treatments: Treatments): Article[] {
  return [...articles].sort((x, y) => {
    const dx = dateValue(x.published_at) || 0
    const dy = dateValue(y.published_at) || 0
    if (dx !== dy) return dy - dx
    return SEVERITY_ORDER.indexOf(effectiveSeverity(x, treatments[x.id]))
      - SEVERITY_ORDER.indexOf(effectiveSeverity(y, treatments[y.id]))
  })
}

// ---------- Persistance locale ----------

// Clés conservées depuis l'ancien nom (NOSR) : ne pas renommer, sinon le suivi déjà saisi serait perdu
const TREATMENTS_KEY = 'sgs-nosr:treatments'
const CORPUS_KEY = 'sgs-nosr:corpus-validations'

function load<T>(key: string): T {
  try {
    return JSON.parse(localStorage.getItem(key) ?? '{}') as T
  } catch {
    return {} as T
  }
}

export const loadTreatments = () => load<Treatments>(TREATMENTS_KEY)
export const saveTreatments = (t: Treatments) => localStorage.setItem(TREATMENTS_KEY, JSON.stringify(t))
export const loadCorpusValidations = () => load<CorpusValidations>(CORPUS_KEY)
export const saveCorpusValidations = (v: CorpusValidations) => localStorage.setItem(CORPUS_KEY, JSON.stringify(v))

function download(name: string, data: unknown): void {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${name}-${new Date().toISOString().slice(0, 10)}.json`
  link.click()
  URL.revokeObjectURL(url)
}

/** Export pour preuve d'audit (JSON) — F5 */
export function exportTreatments(t: Treatments, articles: Article[], themes: Map<string, ThemeDef>): void {
  download('sgs-shamar-traitement', articles.map((a) => ({
    id: a.id,
    titre: a.title,
    source: a.source,
    perimetre: a.scope === 'tn' ? 'Tunisie' : 'International / export',
    nature: a.nature,
    textes_du_corpus_modifies: a.corpus_refs?.join(' ; ') ?? '',
    sujets: a.themes.map((id) => themes.get(id)?.label_fr ?? id),
    url: a.url,
    publie_le: a.published_at,
    collecte_le: a.collected_at,
    gravite: effectiveSeverity(a, t[a.id]),
    gravite_initiale: a.severity,
    motif_gravite: a.severity_reason,
    statut: t[a.id]?.status ?? 'nouveau',
    commentaire: t[a.id]?.comment ?? '',
    responsable: t[a.id]?.owner ?? '',
    maj_le: t[a.id]?.updated_at ?? '',
  })))
}

/** Export du corpus avec les validations du consultant (vigueur confirmée / abrogée) */
export function exportCorpus(corpus: Corpus, v: CorpusValidations, themes: Map<string, ThemeDef>): void {
  download('sgs-shamar-corpus', corpus.entries.map((e: CorpusEntry) => ({
    reference: e.ref,
    titre: e.title,
    date: e.date,
    perimetre: e.scope === 'tn' ? 'Tunisie' : 'International / export',
    sujets: e.themes.map((id) => themes.get(id)?.label_fr ?? id),
    source: e.source,
    url: e.url,
    origine: e.origine,
    vigueur: v[e.id]?.vigueur ?? e.vigueur,
    verifie_par: v[e.id]?.verifie_par ?? e.verifie_par ?? '',
    verifie_le: v[e.id]?.verifie_le ?? e.verifie_le ?? '',
    commentaire: v[e.id]?.commentaire ?? '',
  })))
}

// ---------- Profil (F3) ----------

export function validateProfile(
  data: unknown,
  themes: Map<string, ThemeDef>,
): { ok: boolean; errors: string[]; profile?: Profile } {
  const errors: string[] = []
  const p = data as Partial<Profile>
  if (typeof p !== 'object' || p === null) return { ok: false, errors: ['Le fichier JSON est invalide.'] }
  if (!p.client || typeof p.client !== 'string') errors.push('« client » (chaîne) manquant')
  if (!Array.isArray(p.sujets)) errors.push('« sujets » (tableau d\'ids de sujets) manquant')
  else if (themes.size > 0) {
    const unknown = p.sujets.filter((s) => !themes.has(s))
    if (unknown.length) errors.push(`sujets inconnus : ${unknown.join(', ')}`)
  }
  if (typeof p.inclure_export !== 'boolean') errors.push('« inclure_export » (true/false) manquant')
  if (!p.mots_cles || typeof p.mots_cles !== 'object') errors.push('« mots_cles » (objet fr/en/ar) manquant')
  if (!Array.isArray(p.sources_include)) errors.push('« sources_include » (tableau) manquant')
  if (!p.seuil_gravite || !SEVERITY_ORDER.includes(p.seuil_gravite)) errors.push('« seuil_gravite » invalide')
  if (errors.length) return { ok: false, errors }
  const full = p as Profile
  const mk = (full.mots_cles ?? {}) as Partial<Profile['mots_cles']>
  const profile: Profile = {
    ...full,
    sources_exclude: full.sources_exclude ?? [],
    langues: full.langues ?? ['fr', 'ar'],
    frequence_digest: full.frequence_digest ?? 'quotidien',
    mots_cles: { fr: mk.fr ?? [], en: mk.en ?? [], ar: mk.ar ?? [] },
  }
  return { ok: true, errors: [], profile }
}
