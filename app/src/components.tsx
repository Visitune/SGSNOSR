// Composants SGS SHAMAR v0.3 — charte SGS (orange #FF6600, gris #999999, blanc)
// Accessibilité : texte foncé sur orange (jamais blanc sur #FF6600) ; gravité, nature et vigueur =
// couleur + icône + libellé. Titres arabes : dir="auto" (RTL automatique).
import { useCallback, useEffect, useMemo, useState, type ChangeEvent, type ReactNode } from 'react'
import type {
  Article, ContenuRow, Corpus, CorpusEntry, CorpusValidation, CorpusValidations, Domain, Nature, Profile, Severity,
  SourceHealth, ThemeDef, Treatment, TreatmentStatus, Vigueur,
} from './types'
import {
  DOMAIN_ORDER, NATURE_LABEL, ORIGINE_LABEL, PRIORITY_NATURES, SEVERITY_LABEL, STATUS_LABEL, VIGUEUR_LABEL,
} from './types'
import {
  DEFAULT_FILTERS, DEFAULT_NEWS_FILTERS, NEWS_FOCUS, dateValue, filterNews, isNewSinceLastRun, type Filters, type NewsFilters,
} from './lib'
import { Icon } from './icons'
import { useOverlay } from './layout'

// ---------- Bloc de marque + explication discrète de SHAMAR (PRD §9.2) ----------

export function Logo() {
  return (
    <div className="logo" title="SHAMAR — du phénicien-punique šmr (𐤔𐤌𐤓) : « garder, protéger » (cf. le nom šmrbʿl)">
      <span className="logo-sgs">SGS</span>
      <span className="logo-name">SHAMAR</span>
      <span className="logo-tag">Veille réglementaire Tunisie — Aliments · Normes NT · QHSE · Textile</span>
    </div>
  )
}

// ---------- Badges : couleur + icône + libellé (jamais la couleur seule) ----------

export function SeverityBadge({ severity, reason }: { severity: Severity; reason?: string }) {
  return (
    <span className={`badge badge-${severity.toLowerCase()}`} title={reason}>
      <Icon name={severity} size={14} />
      {SEVERITY_LABEL[severity]}
    </span>
  )
}

export function NatureBadge({ nature }: { nature: Nature }) {
  return (
    <span className={`nature nature-${nature}`}>
      <Icon name={nature} size={14} />
      {NATURE_LABEL[nature]}
    </span>
  )
}

export function VigueurBadge({ vigueur }: { vigueur: Vigueur }) {
  return (
    <span className={`vigueur vigueur-${vigueur}`}>
      <Icon name={vigueur === 'en_vigueur' ? 'applicable' : vigueur === 'abroge' ? 'close' : 'a_verifier'} size={14} />
      {VIGUEUR_LABEL[vigueur]}
    </span>
  )
}

export function ThemeChips({ ids, reasons, themes }: { ids: string[]; reasons?: string[]; themes: Map<string, ThemeDef> }) {
  return (
    <span className="chips">
      {ids.map((id, i) => {
        const t = themes.get(id)
        return (
          <span key={id} className={`chip chip-${t?.domain ?? 'alim'}`} title={reasons?.[i] ? `Motif : ${reasons[i]}` : t?.label_ar}>
            {t?.label_fr ?? id}
          </span>
        )
      })}
    </span>
  )
}

// ---------- Santé des sources (F10) ----------

const HEALTH_GROUPS: [string, string][] = [
  ['tn', 'Sources Tunisie'], ['export', 'International / export'],
  ['actualites', 'Actualités'], ['science', 'Études scientifiques'],
]

export function HealthBadges({ health, expanded = false }: { health: SourceHealth[]; expanded?: boolean }) {
  if (!health.length) return null
  const n = (st: SourceHealth['status']) => health.filter((h) => h.status === st).length
  const failed = n('failed')
  const badge = (h: SourceHealth) => (
    <span
      key={h.source}
      className={`health-badge health-${h.status}`}
      title={[
        h.note ?? '',
        h.error ?? '',
        h.latest_publication ? `Dernière publication : ${h.latest_publication}` : '',
        h.collected !== undefined ? `${h.collected} collecté(s), ${h.retained ?? 0} retenu(s) sur les sujets suivis` : '',
      ].filter(Boolean).join(' — ')}
    >
      <Icon name={h.status === 'ok' ? 'applicable' : h.status === 'stale' ? 'action' : 'close'} size={13} />{' '}
      {h.source} — {h.status === 'ok' ? 'ok' : h.status === 'stale' ? 'plus mise à jour' : 'échec'}
      {h.relais_de && !health.some((x) => x.source === h.relais_de) && <> (relais du site {h.relais_de})</>}
      {h.retained !== undefined && <> · {h.retained} retenu{h.retained > 1 ? 's' : ''}</>}
    </span>
  )
  return (
    <details className="health" open={expanded || failed > 0}>
      <summary title="« Aucune alerte » ne signifie pas « panne » (PRD F10)">
        <strong>Santé des sources</strong> — {n('ok')} à jour
        {n('stale') > 0 && <span className="health-stale-txt"> · {n('stale')} plus mise(s) à jour</span>}
        {failed > 0 && <span className="error"> · {failed} en échec</span>}
        <span className="hint"> (détail)</span>
      </summary>
      {HEALTH_GROUPS.map(([g, label]) => {
        const list = health.filter((h) => (h.group ?? h.scope ?? 'export') === g)
        if (!list.length) return null
        return (
          <div className="health-group" key={g}>
            <span className="health-title">{label} :</span>
            {list.map(badge)}
            {expanded && list.filter((h) => h.note).map((h) => (
              <p className="health-note" key={`${h.source}-note`}><strong>{h.source}</strong> — {h.note}</p>
            ))}
          </div>
        )
      })}
    </details>
  )
}

// ---------- Raccourcis par nature (veille) ----------

const SHORTCUTS: [string, string][] = [
  ['prioritaire', 'Prioritaire'], ['rappel', 'Rappels / alertes'], ['nouveau_texte', 'Nouveaux textes'],
  ['mise_a_jour', 'Mises à jour'], ['evenement', 'Événements'], ['information', 'Informations'], ['', 'Tout'],
]

export function NatureShortcuts({ counts, value, onChange }: {
  counts: Partial<Record<Nature, number>>
  value: string
  onChange: (nature: string) => void
}) {
  const count = (id: string) => {
    if (id === 'prioritaire') return PRIORITY_NATURES.reduce((s, k) => s + (counts[k] ?? 0), 0)
    if (id === '') return Object.values(counts).reduce((s, k) => s + (k ?? 0), 0)
    return counts[id as Nature] ?? 0
  }
  return (
    <div className="shortcuts" role="group" aria-label="Nature">
      {SHORTCUTS.map(([id, label]) => (
        <button
          key={id || 'tout'}
          className={`shortcut ${id ? `shortcut-${id}` : ''} ${value === id ? 'active' : ''}`}
          aria-pressed={value === id}
          onClick={() => onChange(id)}
        >
          {id && id !== 'prioritaire' && <span className="nature-icon"><Icon name={id} size={15} /></span>}
          {label} <span className="shortcut-count">{count(id)}</span>
        </button>
      ))}
    </div>
  )
}

// ---------- Sélecteur de sujets groupé par domaine ----------

function SujetOptions({ themes, domains }: {
  themes: ThemeDef[]
  domains: Record<Domain, string>
}) {
  return (
    <>
      {DOMAIN_ORDER.map((d) => {
        const list = themes.filter((t) => t.domain === d)
        if (!list.length) return null
        return (
          <optgroup key={d} label={domains[d] ?? d}>
            <option value={`dom:${d}`}>Tout : {domains[d] ?? d}</option>
            {list.map((t) => <option key={t.id} value={t.id}>{t.label_fr}</option>)}
          </optgroup>
        )
      })}
    </>
  )
}

// ---------- Filtres (F2) : recherche toujours visible, le reste dans un panneau ----------
// Ordinateur : panneau déroulant sous la recherche. Téléphone : feuille qui monte du bas de l'écran.

const PERIODE_LABEL: Record<string, string> = {
  '7': '7 derniers jours', '30': '30 derniers jours', '90': '90 derniers jours', '365': '12 derniers mois', '': "Tout l'historique",
}
const PERIMETRE_LABEL: Record<string, string> = { tn: 'Tunisie', export: 'International / export', '': 'Tunisie + international' }
const PANEL_KEYS = ['perimetre', 'periode', 'sujet', 'severity', 'status', 'source'] as const

function useMedia(query: string) {
  const [match, setMatch] = useState(() => window.matchMedia(query).matches)
  useEffect(() => {
    const m = window.matchMedia(query)
    const on = () => setMatch(m.matches)
    m.addEventListener('change', on)
    return () => m.removeEventListener('change', on)
  }, [query])
  return match
}

export function FiltersBar({
  values, sources, themes, domains, onChange, resultCount,
}: {
  values: Filters
  sources: string[]
  themes: ThemeDef[]
  domains: Record<Domain, string>
  onChange: (v: Filters) => void
  resultCount: number
}) {
  const [open, setOpen] = useState(false)
  const sheet = useMedia('(max-width: 640px)')
  const close = useCallback(() => setOpen(false), [])
  useOverlay(open && sheet, close)
  const set = (k: keyof Filters) => (e: ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    onChange({ ...values, [k]: e.target.value })

  const sujetLabel = (v: string) => (v.startsWith('dom:') ? `Tout : ${domains[v.slice(4) as Domain] ?? v}`
    : themes.find((t) => t.id === v)?.label_fr ?? v)
  const chipLabel: Record<(typeof PANEL_KEYS)[number], (v: string) => string> = {
    perimetre: (v) => PERIMETRE_LABEL[v] ?? v,
    periode: (v) => PERIODE_LABEL[v] ?? v,
    sujet: sujetLabel,
    severity: (v) => `Gravité : ${SEVERITY_LABEL[v as Severity] ?? v}`,
    status: (v) => `Statut : ${STATUS_LABEL[v as TreatmentStatus] ?? v}`,
    source: (v) => v,
  }
  const actifs = PANEL_KEYS.filter((k) => values[k] !== DEFAULT_FILTERS[k])

  const field = (label: string, k: keyof Filters, options: ReactNode) => (
    <label className="fp-field">
      <span>{label}</span>
      <select value={values[k]} onChange={set(k)}>{options}</select>
    </label>
  )

  return (
    <div className="filterbar">
      <div className="searchrow" role="search">
        <input type="search" placeholder="Rechercher : produit, danger, n° de texte, NT…" value={values.q}
          onChange={set('q')} aria-label="Rechercher" enterKeyHint="search" />
        <button type="button" className={`filter-btn ${actifs.length ? 'has' : ''}`} aria-expanded={open}
          aria-controls="filter-panel" onClick={() => setOpen(!open)}>
          <Icon name="filtre" size={18} /> <span className="filter-btn-txt">Filtres</span>
          {actifs.length > 0 && <span className="filter-count">{actifs.length}</span>}
        </button>
      </div>

      {actifs.length > 0 && (
        <div className="active-filters" aria-label="Filtres actifs">
          {actifs.map((k) => (
            <button key={k} className="active-chip" onClick={() => onChange({ ...values, [k]: DEFAULT_FILTERS[k] })}
              aria-label={`Retirer le filtre ${chipLabel[k](values[k])}`}>
              {chipLabel[k](values[k])} <Icon name="close" size={14} />
            </button>
          ))}
          <button className="link-btn" onClick={() => onChange({ ...DEFAULT_FILTERS, q: values.q, nature: values.nature })}>
            Tout effacer
          </button>
        </div>
      )}

      {sheet && <div className={`scrim scrim-sheet ${open ? 'show' : ''}`} onClick={close} aria-hidden="true" />}
      <div id="filter-panel" className={`filter-panel ${open ? 'open' : ''}`} role={sheet ? 'dialog' : undefined}
        aria-modal={sheet && open ? true : undefined} aria-label="Filtres" hidden={!open}>
        <div className="fp-head">
          <strong>Filtres</strong>
          <button className="icon-btn" onClick={close} aria-label="Fermer les filtres"><Icon name="close" /></button>
        </div>
        <div className="fp-grid">
          {field('Périmètre', 'perimetre', Object.entries(PERIMETRE_LABEL).map(([v, l]) => <option key={v} value={v}>{l}</option>))}
          {field('Période', 'periode', Object.entries(PERIODE_LABEL).map(([v, l]) => <option key={v} value={v}>{l}</option>))}
          {field('Nature', 'nature', <>
            <option value="prioritaire">Prioritaire : rappels, nouveaux textes, mises à jour</option>
            <option value="prioritaire_evenements">Prioritaire + événements</option>
            <option value="rappel">Rappels / alertes produit</option>
            <option value="nouveau_texte">Nouveaux textes</option>
            <option value="mise_a_jour">Mises à jour de textes</option>
            <option value="evenement">Événements</option>
            <option value="information">Informations</option>
            <option value="">Toutes natures</option>
          </>)}
          {field('Sujet', 'sujet', <><option value="">Tous les sujets</option><SujetOptions themes={themes} domains={domains} /></>)}
          {field('Gravité', 'severity', <>
            <option value="">Toutes gravités</option>
            {(Object.keys(SEVERITY_LABEL) as Severity[]).map((s) => <option key={s} value={s}>{SEVERITY_LABEL[s]}</option>)}
          </>)}
          {field('Statut de traitement', 'status', <>
            <option value="">Tous statuts</option>
            {(Object.keys(STATUS_LABEL) as TreatmentStatus[]).map((s) => <option key={s} value={s}>{STATUS_LABEL[s]}</option>)}
          </>)}
          {field('Source', 'source', <>
            <option value="">Toutes sources</option>
            {sources.map((s) => <option key={s} value={s}>{s}</option>)}
          </>)}
        </div>
        <div className="fp-foot">
          <button className="btn-secondary" onClick={() => onChange({ ...DEFAULT_FILTERS, q: values.q })}>Réinitialiser</button>
          <button className="btn-primary" onClick={close}>Voir {resultCount} résultat{resultCount > 1 ? 's' : ''}</button>
        </div>
      </div>
    </div>
  )
}

// ---------- Carte article + suivi de traitement (F5/F6) ----------

/** En-tête de fiche : pictogramme de nature, nature, source et date ; élément de droite (gravité…). */
function CardTop({ nature, source, date, isNew, scope, aside }: {
  nature: Nature
  source: string
  date: string
  isNew: boolean
  scope?: 'tn' | 'export' | null
  aside?: ReactNode
}) {
  const [y, m, d] = date.slice(0, 10).split('-')
  return (
    <header className="card-top">
      <span className={`tile nature-${nature}`}><Icon name={nature} size={22} /></span>
      <div className="card-id">
        <span className="card-kind">
          <span className={`kind kind-${nature}`}>{NATURE_LABEL[nature]}</span>
          {isNew && <span className="new-pill">Nouveau</span>}
        </span>
        <span className="card-meta">
          <span className="card-source">{source}</span>
          <time dateTime={date}>{d ? `${d}/${m}/${y}` : date}</time>
          {scope === 'export' && <span className="meta-scope"><Icon name="globe" size={13} /> International</span>}
          {scope === 'tn' && <span className="scope-tn">Tunisie</span>}
        </span>
      </div>
      {aside && <div className="card-aside">{aside}</div>}
    </header>
  )
}

/** Statut de traitement : pastille compacte ; la liste native (invisible, par-dessus) garde le sélecteur du téléphone. */
function StatusPill({ value, onChange }: { value: TreatmentStatus; onChange: (s: TreatmentStatus) => void }) {
  return (
    <span className={`status-pill status-${value}`}>
      <Icon name={value} size={15} />
      <span aria-hidden="true">{STATUS_LABEL[value]}</span>
      <Icon name="chevron" size={14} />
      <select value={value} onChange={(e) => onChange(e.target.value as TreatmentStatus)} aria-label="Statut de traitement">
        {(Object.keys(STATUS_LABEL) as TreatmentStatus[]).map((s) => <option key={s} value={s}>{STATUS_LABEL[s]}</option>)}
      </select>
    </span>
  )
}

function Themes({ ids, reasons, themes }: { ids: string[]; reasons?: string[]; themes: Map<string, ThemeDef> }) {
  return (
    <div className="card-themes">
      <span className="line-icon" title="Sujets"><Icon name="sujet" size={15} /></span>
      <span className="sr-only">Sujets : </span>
      <ThemeChips ids={ids} reasons={reasons} themes={themes} />
    </div>
  )
}

export function ArticleCard({
  article, treatment, matched, isNew, themes, query, onTreatment, onOverride,
}: {
  article: Article
  treatment?: Treatment
  matched: string[]
  isNew: boolean
  themes: Map<string, ThemeDef>
  query: string
  onTreatment: (t: Partial<Treatment>) => void
  onOverride: (s: Severity) => void
}) {
  const [expanded, setExpanded] = useState(false)
  const [suivi, setSuivi] = useState(Boolean(treatment?.owner || treatment?.comment || treatment?.severity_override))
  const long = article.summary.length > 320
  const status = treatment?.status ?? 'nouveau'
  const severity = treatment?.severity_override ?? article.severity
  const now = () => new Date().toISOString()
  return (
    <article className={`card card-${status}`} lang={article.lang}>
      <CardTop
        nature={article.nature} source={article.source} date={article.published_at} isNew={isNew}
        scope={article.scope === 'export' ? 'export' : null}
        aside={<SeverityBadge severity={severity} reason={treatment?.severity_override ? `Gravité corrigée manuellement (initiale : ${article.severity}) — ${article.severity_reason}` : article.severity_reason} />}
      />

      <h3 className="card-title" dir="auto">{article.title}</h3>
      <p className={`card-summary ${long && !expanded ? 'clamped' : ''}`} dir="auto">{article.summary}</p>
      {long && (
        <button className="link-btn" onClick={() => setExpanded(!expanded)} aria-expanded={expanded}>
          {expanded ? 'Réduire' : 'Lire la suite'}
        </button>
      )}
      {(article.contenu?.length ?? 0) > 0 && <ContenuList rows={article.contenu!} themes={themes} query={query} />}

      {article.corpus_refs?.length > 0 && (
        <p className="card-corpus-update">
          <Icon name="mise_a_jour" size={16} />
          <span>
            <strong>Modifie ou cite un texte du corpus de base :</strong> {article.corpus_refs.join(' ; ')}
            {' '}— vérifier la version consolidée et le statut de vigueur dans le Corpus.
          </span>
        </p>
      )}
      <Themes ids={article.themes} reasons={article.theme_reasons} themes={themes} />
      <p className="card-reason">
        <span className="line-icon" title="Motif de la gravité"><Icon name="balance" size={15} /></span>
        <span>
          <span className="sr-only">Gravité : </span>{article.severity_reason}
          {treatment?.severity_override && <> — <em>corrigée manuellement</em></>}
        </span>
      </p>
      {matched.length > 0 && (
        <p className="card-matched">Pertinence pour le profil : {matched.slice(0, 6).map((m) => <mark key={m}>{m}</mark>)}</p>
      )}
      {(article.source === 'JORT' || article.source.startsWith('JORTAGRI')) && (
        <p className="card-note">Seul le texte arabe du JORT fait foi.</p>
      )}
      {(article.refs?.length ?? 0) > 0 && <p className="card-ref">{article.refs!.join(' · ')}</p>}

      <footer className="card-foot">
        <a className="link-official" href={article.url} target="_blank" rel="noreferrer"
          title="L'obtention du texte intégral reste à votre charge (A3)">
          Voir la source <Icon name="externe" size={16} />
        </a>
        <button type="button" className={`foot-btn ${suivi ? 'on' : ''}`} aria-expanded={suivi} onClick={() => setSuivi(!suivi)}
          title="Responsable, commentaire, correction de gravité">
          <Icon name="suivi" size={16} /> <span className="foot-btn-txt">Suivi</span>
          {(treatment?.owner || treatment?.comment) && <span className="dot" aria-label="renseigné" />}
        </button>
        <StatusPill value={status} onChange={(st) => onTreatment({ status: st, updated_at: now() })} />
      </footer>

      {suivi && (
      <div className="card-treatment">
        <label>
          Responsable
          <input type="text" value={treatment?.owner ?? ''} placeholder="Ex. : consultant SGS"
            onChange={(e) => onTreatment({ owner: e.target.value, updated_at: now() })} />
        </label>
        <label>
          Commentaire
          <input type="text" value={treatment?.comment ?? ''} placeholder="Applicabilité pour ce client…"
            onChange={(e) => onTreatment({ comment: e.target.value, updated_at: now() })} />
        </label>
        <label>
          Gravité (correction)
          <select value={severity} onChange={(e) => onOverride(e.target.value as Severity)} aria-label="Correction de gravité">
            {(Object.keys(SEVERITY_LABEL) as Severity[]).map((s) => <option key={s} value={s}>{SEVERITY_LABEL[s]}</option>)}
          </select>
        </label>
      </div>
      )}
    </article>
  )
}

// ---------- Contenu détaillé d'un bulletin (ex. normes NT de l'Officiel de la normalisation) ----------

function ContenuList({ rows, themes, query }: { rows: ContenuRow[]; themes: Map<string, ThemeDef>; query: string }) {
  const [local, setLocal] = useState('')
  const k = (local || query).toLowerCase().trim()
  const shown = k ? rows.filter((r) => `${r.ref} ${r.titre} ${r.origine ?? ''} ${r.remplace ?? ''} ${r.commission ?? ''}`.toLowerCase().includes(k)) : rows
  const isNT = rows[0]?.ref.startsWith('NT')
  const replaced = rows.filter((r) => r.remplace).length
  const statuts = [...new Set(rows.map((r) => r.statut).filter(Boolean))]
  let lastCommission = ''
  return (
    <details className="contenu" open={Boolean(query) && shown.length > 0}>
      <summary>
        {isNT ? `Liste des ${rows.length} normes NT` : `Contenu (${rows.length} éléments)`}
        {statuts.length > 0 && <> — {statuts.join(', ')}</>}
        {replaced > 0 && <> — {replaced} en remplacent une ancienne</>}
        {query && <span className="contenu-hit"> · {shown.length} correspondent à « {query} »</span>}
      </summary>
      <input
        type="search" className="contenu-search" value={local} onChange={(e) => setLocal(e.target.value)}
        placeholder="Filtrer : n° NT, intitulé, ISO / CEI / EN…" aria-label="Filtrer les normes"
      />
      <div className="contenu-wrap">
        <table className="contenu-table">
          <thead>
            <tr><th scope="col">{isNT ? 'Norme NT' : 'Réf.'}</th><th scope="col">Intitulé</th><th scope="col">Norme d'origine</th><th scope="col">Remplace</th></tr>
          </thead>
          <tbody>
            {shown.flatMap((r) => {
              const out = []
              if (r.commission && r.commission !== lastCommission) {
                lastCommission = r.commission
                out.push(<tr key={`ct-${r.commission}-${r.ref}`} className="contenu-ct"><th colSpan={4} scope="rowgroup">{r.commission}</th></tr>)
              }
              out.push(
                <tr key={r.ref}>
                  <td className="nowrap">{r.ref}</td>
                  <td data-label="Intitulé">
                    {r.titre}
                    {(r.themes?.length ?? 0) > 0 && <> <ThemeChips ids={r.themes!} themes={themes} /></>}
                  </td>
                  <td className="nowrap" data-label="Norme d'origine">{r.origine || '—'}</td>
                  <td data-label="Remplace">{r.remplace || '—'}</td>
                </tr>,
              )
              return out
            })}
            {shown.length === 0 && <tr><td colSpan={4} className="empty-cell">Aucune norme ne correspond.</td></tr>}
          </tbody>
        </table>
      </div>
      <p className="hint">Liste extraite du PDF officiel INNORPI. Les normes NT sont payantes : acquisition auprès de l'INNORPI (A3).</p>
    </details>
  )
}

// ---------- Actualités & études scientifiques (hors veille réglementaire) ----------

export function NewsPanel({ articles, generatedAt, themes }: {
  articles: Article[]
  generatedAt: string
  themes: Map<string, ThemeDef>
}) {
  const [f, setF] = useState<NewsFilters>(DEFAULT_NEWS_FILTERS)
  const base = useMemo(() => filterNews(articles, { ...f, focus: '' }, generatedAt), [articles, f, generatedAt])
  const list = useMemo(
    () => filterNews(articles, f, generatedAt).sort((x, y) => (dateValue(y.published_at) || 0) - (dateValue(x.published_at) || 0)),
    [articles, f, generatedAt],
  )
  return (
    <section className="news">
      <h2>Actualités &amp; études scientifiques</h2>
      <details className="intro">
        <summary><strong>Hors veille réglementaire</strong> : informations pour anticiper, sans valeur d'obligation.</summary>
        Actualités (EFSA, ANSES, DGCCRF, Food Navigator, Food Safety News… via Food Safety Horizon Scan) et études
        récentes (Europe PMC : études portant sur la Tunisie, avis scientifiques de l'EFSA, chimie des textiles),
        retenues seulement sur les sujets suivis. Pour les études, seuls le titre, la revue, les auteurs et le DOI sont
        repris : lisez l'article à la source.
      </details>
      <div className="searchrow" role="search">
        <input type="search" placeholder="Rechercher (titre, revue, source…)" value={f.q}
          onChange={(e) => setF({ ...f, q: e.target.value })} aria-label="Rechercher dans les actualités" />
        <select className="searchrow-select" value={f.periode} onChange={(e) => setF({ ...f, periode: e.target.value })} aria-label="Période de publication">
          <option value="30">30 jours</option>
          <option value="90">90 jours</option>
          <option value="365">12 mois</option>
          <option value="">Tout</option>
        </select>
      </div>
      <div className="shortcuts" role="group" aria-label="Thème">
        {[{ id: '', label: 'Tout', test: () => true }, ...NEWS_FOCUS].map((x) => {
          const n = base.filter(x.test).length
          return (
            <button key={x.id || 'tout'} className={`shortcut ${f.focus === x.id ? 'active' : ''}`} aria-pressed={f.focus === x.id}
              disabled={n === 0 && x.id !== ''} onClick={() => setF({ ...f, focus: x.id })}>
              {x.label} <span className="shortcut-count">{n}</span>
            </button>
          )
        })}
      </div>
      <div className="listmeta">
        <span className="count">{list.length} élément{list.length > 1 ? 's' : ''}</span>
      </div>
      {list.length === 0 && <p className="empty">Rien pour ces filtres. Élargissez la période ou le thème.</p>}
      {list.map((a) => (
        <article key={a.id} className={`card news-card news-${a.nature}`} lang={a.lang}>
          <CardTop nature={a.nature} source={a.source} date={a.published_at} isNew={isNewSinceLastRun(a, generatedAt)}
            scope={a.scope === 'tn' || a.themes.includes('exp.alertes_origine_tn') ? 'tn' : null} />
          <h3 className="card-title" dir="auto">{a.title}</h3>
          <p className="card-summary" dir="auto">{a.summary}</p>
          <Themes ids={a.themes} reasons={a.theme_reasons} themes={themes} />
          <footer className="card-foot">
            <a className="link-official" href={a.url} target="_blank" rel="noreferrer">
              {a.nature === 'etude' ? "Lire l'étude" : "Lire l'article"} <Icon name="externe" size={16} />
            </a>
          </footer>
        </article>
      ))}
    </section>
  )
}

// ---------- Import de profil (F3) ----------

export function ProfileBar({
  profile, onImport, onClear, error,
}: {
  profile: Profile | null
  onImport: (f: File) => void
  onClear: () => void
  error: string
}) {
  return (
    <div className="profile-bar">
      <span className="profile-label">Profil :</span>
      {profile ? (
        <>
          <strong>{profile.client}</strong>
          <span className="profile-meta">
            {profile.sujets.length ? `${profile.sujets.length} sujet(s) suivi(s)` : 'tous les sujets'}
            {' — '}export UE {profile.inclure_export ? 'inclus' : 'masqué'} — seuil : {SEVERITY_LABEL[profile.seuil_gravite]}
          </span>
          <button onClick={onClear}>Changer</button>
        </>
      ) : (
        <>
          <label className="file-btn">
            Importer mon fichier JSON
            <input type="file" accept="application/json,.json"
              onChange={(e) => e.target.files?.[0] && onImport(e.target.files[0])} hidden />
          </label>
          <span className="hint">Aucun profil → tous les sujets sont affichés. Modèle : profiles/_template.json</span>
        </>
      )}
      {error && <span className="error">{error}</span>}
    </div>
  )
}

// ---------- Corpus de réglementation de base (§5.4) ----------

export function CorpusPanel({
  corpus, themes, validations, onValidate, onExport,
}: {
  corpus: Corpus | null
  themes: Map<string, ThemeDef>
  validations: CorpusValidations
  onValidate: (id: string, v: Partial<CorpusValidation>) => void
  onExport: () => void
}) {
  const [q, setQ] = useState('')
  const [perimetre, setPerimetre] = useState('')
  const [sujet, setSujet] = useState('')

  const entries = useMemo(() => (corpus?.entries ?? []).filter((e) => {
    if (perimetre && e.scope !== perimetre) return false
    if (sujet && !e.themes.includes(sujet)) return false
    if (q && !`${e.ref} ${e.title} ${e.note}`.toLowerCase().includes(q.toLowerCase())) return false
    return true
  }), [corpus, q, perimetre, sujet])

  // Sujets du corpus sans aucun texte tunisien (ex. chimie textile) : signalé, jamais comblé par l'outil
  const gaps = useMemo(() => (corpus?.priority_themes ?? corpus?.corpus_themes ?? []).filter(
    (id) => !(corpus?.entries ?? []).some((e) => e.scope === 'tn' && e.themes.includes(id)),
  ), [corpus])

  if (!corpus) return <p className="empty">Corpus introuvable. Lancez : python ingest/build_corpus.py</p>

  return (
    <section className="corpus">
      <h2>Corpus de réglementation de base</h2>
      <details className="intro">
        <summary>Textes de référence <strong>en dehors de la veille</strong> — mis à jour le {corpus.generated_at.slice(0, 10)}.</summary>
        En priorité <strong>contaminants</strong> et{' '}
        <strong>pesticides</strong> dans les <strong>aliments</strong> (puis résidus vétérinaires) et dans les{' '}
        <strong>textiles</strong> (substances chimiques, pesticides, biocides). <strong>Socle vérifié</strong> : textes
        dont l'URL officielle a été contrôlée. <strong>Référentiel privé</strong> : OEKO-TEX, ZDHC, GOTS — exigences de
        donneurs d'ordre, non réglementaires. <strong>Historique Jortagri</strong> : textes du JORT extraits automatiquement,
        statut de vigueur <em>à vérifier</em> par un consultant (l'outil ne détecte pas les abrogations).
      </details>
      {corpus.health.status === 'failed' && <p className="error">Extraction Jortagri en échec : {corpus.health.error}</p>}
      {gaps.length > 0 && (
        <p className="corpus-gap" role="note">
          <strong>Aucun texte tunisien</strong> dans le corpus pour : {gaps.map((id) => themes.get(id)?.label_fr ?? id).join(' ; ')}.
          Aucun n'a été identifié dans les sources accessibles : <strong>à fournir par les consultants SGS</strong>{' '}
          (référence + URL officielle, ajout dans ingest/corpus_seed.json). Rien n'est inventé.
        </p>
      )}

      <div className="filters" role="search">
        <input type="search" placeholder="Rechercher (référence, titre FR/AR…)" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Rechercher dans le corpus" />
        <select value={perimetre} onChange={(e) => setPerimetre(e.target.value)} aria-label="Périmètre">
          <option value="">Tunisie + international</option>
          <option value="tn">Tunisie</option>
          <option value="export">International / export</option>
        </select>
        <select value={sujet} onChange={(e) => setSujet(e.target.value)} aria-label="Sujet">
          <option value="">Tous les sujets du corpus</option>
          {corpus.corpus_themes.map((id) => (
            <option key={id} value={id}>{themes.get(id)?.label_fr ?? id}</option>
          ))}
        </select>
      </div>
      <div className="toolbar">
        <span className="count">{entries.length} texte{entries.length > 1 ? 's' : ''}</span>
        <button className="btn-secondary" onClick={onExport}>Exporter le corpus et les validations</button>
      </div>

      {entries.map((e) => (
        <CorpusCard key={e.id} entry={e} themes={themes} validation={validations[e.id]} onValidate={(v) => onValidate(e.id, v)} />
      ))}
    </section>
  )
}

function CorpusCard({ entry, themes, validation, onValidate }: {
  entry: CorpusEntry
  themes: Map<string, ThemeDef>
  validation?: CorpusValidation
  onValidate: (v: Partial<CorpusValidation>) => void
}) {
  const vigueur = validation?.vigueur ?? entry.vigueur
  return (
    <article className={`card corpus-card corpus-${vigueur}`} lang={entry.lang}>
      <header className="card-head">
        <VigueurBadge vigueur={vigueur} />
        <span className={`origine origine-${entry.origine}`}>{ORIGINE_LABEL[entry.origine] ?? entry.origine}</span>
        <span className="card-source">{entry.source}</span>
        {entry.scope === 'export' && <span className="scope-export">International / export</span>}
        <time dateTime={entry.date}>{entry.date || 'date non publiée'}</time>
      </header>
      <h3 className="card-title"><span className="corpus-ref">{entry.ref}</span></h3>
      <p className="card-summary" dir="auto">{entry.title}</p>
      <Themes ids={entry.themes} reasons={entry.theme_reasons} themes={themes} />
      {entry.note && <p className="card-reason">{entry.note}</p>}
      <footer className="card-foot">
        <a className="link-official" href={entry.url} target="_blank" rel="noreferrer">
          Texte officiel <Icon name="externe" size={16} />
        </a>
        <span className="hint">
          {entry.verifie_par ? `Statut indiqué le ${entry.verifie_le} (${entry.verifie_par}). ` : ''}
          Vérifiez la version consolidée avant tout usage.
        </span>
      </footer>
      <div className="card-treatment">
        <label>
          Statut de vigueur (consultant)
          <select value={vigueur} onChange={(e) => onValidate({ vigueur: e.target.value as Vigueur, verifie_le: new Date().toISOString().slice(0, 10) })}>
            {(Object.keys(VIGUEUR_LABEL) as Vigueur[]).map((v) => <option key={v} value={v}>{VIGUEUR_LABEL[v]}</option>)}
          </select>
        </label>
        <label>
          Vérifié par
          <input type="text" value={validation?.verifie_par ?? ''} placeholder="Nom du consultant"
            onChange={(e) => onValidate({ verifie_par: e.target.value })} />
        </label>
        <label>
          Commentaire
          <input type="text" value={validation?.commentaire ?? ''} placeholder="Ex. : modifié par l'arrêté du…"
            onChange={(e) => onValidate({ commentaire: e.target.value })} />
        </label>
      </div>
    </article>
  )
}

// ---------- À propos : étymologie + principes A1–A4 (PRD §9.2, §2) ----------

export function AboutPanel() {
  return (
    <section className="about">
      <h2>À propos de SGS SHAMAR</h2>

      <div className="about-name">
        <p className="about-etymo">
          <strong>SHAMAR</strong> — du verbe phénicien et punique <strong>šmr</strong> (𐤔𐤌𐤓)&nbsp;: « garder, protéger ».
          Bien attesté dans l'onomastique, notamment avec <em>bʿl</em>&nbsp;: <em>šmrbʿl</em>, <em>bʿlšmr</em>
          <span className="ref"> (à faire valider par un épigraphiste)</span>.
        </p>
        <p className="about-pron">Prononciation&nbsp;: <em>Cha-mar</em></p>
      </div>

      <h3>Ce que fait — et ne fait pas — cet outil</h3>
      <div className="principles">
        <div className="principle"><strong>A1 — Avertir et orienter.</strong> SHAMAR signale l'existence d'un texte ou d'un événement et fournit le lien vers la source officielle.</div>
        <div className="principle"><strong>A2 — Non-garantie d'exhaustivité.</strong> La couverture des sources n'est ni exhaustive ni en temps réel. SHAMAR est une <strong>aide à la veille</strong> : elle complète, mais ne remplace pas, votre vérification réglementaire.</div>
        <div className="principle"><strong>A3 — Vous obtenez vos textes vous-même.</strong> L'outil ne fournit pas les textes intégraux ni les normes payantes. Pour les normes tunisiennes (NT), SHAMAR signale la parution de l'Officiel de la normalisation et renvoie à l'INNORPI ; l'acquisition reste à votre charge.</div>
        <div className="principle"><strong>A4 — Service d'information non contractuel.</strong> Les contenus sont fournis à titre d'information.</div>
      </div>

      <h3>Périmètre</h3>
      <p>
        <strong>Veille Tunisie par sujets</strong> — sécurité sanitaire des aliments (dont contaminants et pesticides),
        normes NT, QHSE &amp; environnement, textile. Priorité aux <strong>rappels et alertes produit</strong>, aux{' '}
        <strong>nouveaux textes</strong> et aux <strong>mises à jour</strong> de textes (un texte qui modifie un texte
        du corpus de base est signalé). Sources : JORT (via l'archive jort.tn, PDF officiels de l'Imprimerie
        Officielle — seul le texte arabe fait foi), Jortagri (ONAGRI), INSSPA (son site ne répondant pas à nos serveurs, ses actualités sont aussi suivies
        indirectement par la presse tunisienne — fiches « INSSPA (via presse) »), INNORPI, CETTEX.
      </p>
      <p>
        <strong>Volet export (secondaire)</strong> — RASFF, Safety Gate, RappelConso et EUR-Lex, filtrés : seules les
        alertes mentionnant la Tunisie, les textes de la watchlist UE (EUDR, PPWR, 2019/1793, LMR, contaminants,
        REACH, étiquetage textile…) et, quelle que soit l'origine, les rappels et alertes portant sur les
        contaminants et pesticides des aliments ou la chimie des textiles sont retenus.
      </p>
      <p>
        <strong>Rappels mondiaux</strong> — rappels de ~90 autorités (FDA, CFIA, FSA, FSAI…) publiés par Food Safety
        Horizon Scan, retenus seulement s'ils portent sur les contaminants ou les pesticides.
      </p>
      <p>
        <strong>Actualités &amp; études</strong> (onglet dédié, hors veille) — actualités EFSA, ANSES, DGCCRF et presse
        spécialisée ; études récentes via Europe PMC (études sur la Tunisie, avis EFSA, chimie des textiles). Filtres :
        contaminants, pesticides, nouvelles réglementations UE, chimie textile.
      </p>
      <p>
        <strong>Corpus de base</strong> — textes de référence : contaminants, pesticides, résidus vétérinaires, chimie,
        pesticides et biocides des textiles, et socle UE (législation alimentaire générale, hygiène, contrôles officiels,
        étiquetage, additifs, matériaux au contact). Statut de vigueur à valider par un consultant SGS.
      </p>
    </section>
  )
}
