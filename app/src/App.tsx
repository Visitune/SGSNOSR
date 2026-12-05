// SGS NOSR — écran principal : veille Tunisie (nouveautés) + corpus de base + à propos.
// Règle architecture : aucune source appelée depuis le navigateur (PRD §7 F1) ;
// l'app lit seulement data/digest.json et data/corpus.json produits par la CI.
import { useEffect, useMemo, useState } from 'react'
import type {
  Corpus, CorpusValidation, CorpusValidations, Digest, Profile, Severity, ThemeDef, Treatment, Treatments,
} from './types'
import { NEWS_NATURES, PRIORITY_NATURES, SEVERITY_ORDER } from './types'
import {
  AboutPanel, ArticleCard, CorpusPanel, FiltersBar, HealthBadges, Logo, NatureShortcuts, NewsPanel, ProfileBar,
} from './components'
import { GuidePanel } from './guide'
import {
  DEFAULT_FILTERS, countByNature, effectiveSeverity, exportCorpus, exportTreatments, filterArticles, isNewSinceLastRun,
  loadCorpusValidations, loadTreatments, matchProfile, saveCorpusValidations, saveTreatments, sortArticles,
  validateProfile, type Filters,
} from './lib'

type Tab = 'veille' | 'actualites' | 'corpus' | 'guide' | 'apropos'

function fetchJson<T>(url: string): Promise<T> {
  return fetch(url).then((r) => (r.ok ? (r.json() as Promise<T>) : Promise.reject(new Error(`HTTP ${r.status}`))))
}

export default function App() {
  const [digest, setDigest] = useState<Digest | null>(null)
  const [corpus, setCorpus] = useState<Corpus | null>(null)
  const [loadError, setLoadError] = useState('')
  const [profile, setProfile] = useState<Profile | null>(null)
  const [pendingProfile, setPendingProfile] = useState<unknown>(null)
  const [profileError, setProfileError] = useState('')
  const [treatments, setTreatments] = useState<Treatments>(() => loadTreatments())
  const [validations, setValidations] = useState<CorpusValidations>(() => loadCorpusValidations())
  // ?q=… : ouvrir la veille déjà filtrée (lien partageable, ex. ?q=NT%2014 pour les normes laitières)
  const [filters, setFilters] = useState<Filters>(() => ({
    ...DEFAULT_FILTERS, q: new URL(window.location.href).searchParams.get('q') ?? '',
  }))
  // Onglet lié à l'ancre (#veille, #corpus, #apropos) : lien partageable vers le corpus
  const [tab, setTabState] = useState<Tab>(() => {
    const h = window.location.hash.slice(1)
    return h === 'corpus' || h === 'apropos' || h === 'actualites' || h === 'guide' ? h : 'veille'
  })
  const setTab = (t: Tab) => {
    setTabState(t)
    window.history.replaceState(null, '', `#${t}`)
  }

  // Chargement des fichiers produits par la CI (pas d'appel externe)
  useEffect(() => {
    fetchJson<Digest>('data/digest.json')
      .then((d) => (d.schema_version >= 4 ? setDigest(d) : Promise.reject(new Error('schéma de digest obsolète'))))
      .catch((e) => setLoadError(`Digest indisponible (${e.message}). Lancez la collecte : python ingest/build_digest.py`))
    fetchJson<Corpus>('data/corpus.json').then(setCorpus).catch(() => setCorpus(null))
  }, [])

  useEffect(() => saveTreatments(treatments), [treatments])
  useEffect(() => saveCorpusValidations(validations), [validations])

  const themes = useMemo(() => new Map<string, ThemeDef>((digest?.themes ?? []).map((t) => [t.id, t])), [digest])

  // Profil : ?profile= (dépôt privé / accès authentifié) ou import local (F3).
  // La validation attend la taxonomie du digest (ids de sujets).
  useEffect(() => {
    const url = new URL(window.location.href).searchParams.get('profile')
    if (!url) return
    fetchJson<unknown>(url).then(setPendingProfile).catch((e) => setProfileError(`Profil inaccessible : ${e.message}`))
  }, [])

  useEffect(() => {
    if (pendingProfile === null || themes.size === 0) return
    const v = validateProfile(pendingProfile, themes)
    if (v.ok && v.profile) {
      setProfile(v.profile)
      setProfileError('')
    } else setProfileError(v.errors.join(' ; '))
    setPendingProfile(null)
  }, [pendingProfile, themes])

  const onImport = (f: File) => {
    f.text()
      .then((txt) => setPendingProfile(JSON.parse(txt)))
      .catch(() => setProfileError('Fichier JSON illisible.'))
  }

  const generatedAt = digest?.generated_at ?? ''
  // Veille réglementaire d'un côté, actualités et études (onglet dédié) de l'autre
  const [articles, news] = useMemo(() => {
    const all = digest?.articles ?? []
    return [all.filter((a) => !NEWS_NATURES.includes(a.nature)), all.filter((a) => NEWS_NATURES.includes(a.nature))]
  }, [digest])
  const sources = useMemo(() => [...new Set(articles.map((a) => a.source))].sort(), [articles])

  // Comptes par nature avec les autres filtres appliqués (raccourcis cliquables)
  const natureCounts = useMemo(
    () => countByNature(filterArticles(articles, treatments, { ...filters, nature: '' }, themes, generatedAt)),
    [articles, treatments, filters, themes, generatedAt],
  )

  const visible = useMemo(() => {
    const filtered = filterArticles(articles, treatments, filters, themes, generatedAt)
    const seuil = profile ? SEVERITY_ORDER.indexOf(profile.seuil_gravite) : SEVERITY_ORDER.length
    return sortArticles(filtered, treatments)
      .map((a) => ({ a, m: matchProfile(a, profile, themes) }))
      .filter(({ a, m }) => m.ok && SEVERITY_ORDER.indexOf(effectiveSeverity(a, treatments[a.id])) <= seuil)
  }, [articles, treatments, filters, profile, themes, generatedAt])

  // Recherche sans résultat dans la période : combien hors période ? (proposer d'élargir)
  const horsPeriode = useMemo(
    () => (visible.length === 0 && filters.periode
      ? filterArticles(articles, treatments, { ...filters, periode: '' }, themes, generatedAt).length : 0),
    [visible.length, articles, treatments, filters, themes, generatedAt],
  )

  const setTreatment = (id: string) => (patch: Partial<Treatment>) =>
    setTreatments((prev) => {
      const base: Treatment = prev[id] ?? { status: 'nouveau', comment: '', owner: '', updated_at: '' }
      return { ...prev, [id]: { ...base, ...patch } }
    })

  const override = (id: string) => (s: Severity) =>
    setTreatment(id)({ severity_override: s, updated_at: new Date().toISOString() })

  const validate = (id: string, patch: Partial<CorpusValidation>) =>
    setValidations((prev) => {
      const entry = corpus?.entries.find((e) => e.id === id)
      const base: CorpusValidation = prev[id] ?? {
        vigueur: entry?.vigueur ?? 'a_verifier', verifie_par: '', verifie_le: '', commentaire: '',
      }
      return { ...prev, [id]: { ...base, ...patch } }
    })

  const nouveaux = useMemo(
    () => articles.filter((a) => PRIORITY_NATURES.includes(a.nature) && isNewSinceLastRun(a, generatedAt)).length,
    [articles, generatedAt],
  )
  const nouvellesActus = useMemo(() => news.filter((a) => isNewSinceLastRun(a, generatedAt)).length, [news, generatedAt])

  return (
    <div className="app">
      <header className="top">
        <Logo />
        <nav>
          <button className={tab === 'veille' ? 'active' : ''} onClick={() => setTab('veille')}>
            Veille {nouveaux > 0 && <span className="pill">{nouveaux} nouveau{nouveaux > 1 ? 'x' : ''}</span>}
          </button>
          <button className={tab === 'actualites' ? 'active' : ''} onClick={() => setTab('actualites')}>
            Actualités &amp; études {nouvellesActus > 0 && <span className="pill">{nouvellesActus}</span>}
          </button>
          <button className={tab === 'corpus' ? 'active' : ''} onClick={() => setTab('corpus')}>Corpus de base</button>
          <button className={tab === 'guide' ? 'active' : ''} onClick={() => setTab('guide')}>Guide</button>
          <button className={tab === 'apropos' ? 'active' : ''} onClick={() => setTab('apropos')}>À propos</button>
        </nav>
      </header>

      {/* Bandeau principes (PRD §2) */}
      <div className="banner" role="note">
        <strong>Aide à la veille — avertir et orienter.</strong> Non garantie d'exhaustivité (A2) ;
        les textes intégraux restent à obtenir auprès des sources officielles (A3) ; pour le JORT, seul le texte arabe fait foi.
        {digest && <> Dernière collecte : <time>{generatedAt.slice(0, 16).replace('T', ' ')} UTC</time>.</>}
        {tab !== 'guide' && <> <button className="link-btn" onClick={() => setTab('guide')}>Première visite ? Lire le guide</button></>}
      </div>

      {tab === 'apropos' && <AboutPanel />}

      {tab === 'guide' && <GuidePanel onGo={(t) => { setTab(t); window.scrollTo(0, 0) }} />}

      {tab === 'actualites' && digest && <NewsPanel articles={news} generatedAt={generatedAt} themes={themes} />}

      {tab === 'corpus' && (
        <CorpusPanel
          corpus={corpus}
          themes={themes.size ? themes : new Map((corpus?.themes ?? []).map((t) => [t.id, t]))}
          validations={validations}
          onValidate={validate}
          onExport={() => corpus && exportCorpus(corpus, validations, themes)}
        />
      )}

      {tab === 'veille' && (
        <>
          <ProfileBar profile={profile} onImport={onImport} error={profileError} onClear={() => setProfile(null)} />
          {digest && <HealthBadges health={digest.sources_health} />}
          {digest && (
            <FiltersBar values={filters} sources={sources} themes={digest.themes} domains={digest.domains} onChange={setFilters} />
          )}

          <NatureShortcuts counts={natureCounts} value={filters.nature} onChange={(nature) => setFilters({ ...filters, nature })} />

          <div className="toolbar">
            <span className="count">{visible.length} article{visible.length > 1 ? 's' : ''}</span>
            <button onClick={() => exportTreatments(treatments, articles, themes)}>
              Exporter le suivi de traitement (preuve d'audit)
            </button>
            <button onClick={() => setFilters(DEFAULT_FILTERS)}>Réinitialiser les filtres</button>
          </div>

          {loadError && <p className="error">{loadError}</p>}
          {!loadError && digest && visible.length === 0 && horsPeriode > 0 && (
            <p className="empty">
              Aucun résultat sur la période choisie, mais {horsPeriode} plus ancien{horsPeriode > 1 ? 's' : ''}.{' '}
              <button className="link-btn" onClick={() => setFilters({ ...filters, periode: '' })}>Afficher tout l'historique</button>
            </p>
          )}
          {!loadError && digest && visible.length === 0 && horsPeriode === 0 && (
            <p className="empty">
              Aucun rappel ni texte pour ces filtres. Élargissez la période ou la nature, et vérifiez la santé
              des sources ci-dessus : « aucune alerte » ne signifie pas « panne ».
            </p>
          )}

          {visible.map(({ a, m }) => (
            <ArticleCard
              key={a.id}
              article={a}
              treatment={treatments[a.id]}
              matched={m.matched}
              isNew={isNewSinceLastRun(a, generatedAt)}
              themes={themes}
              query={filters.q}
              onTreatment={setTreatment(a.id)}
              onOverride={override(a.id)}
            />
          ))}
        </>
      )}

      <footer className="foot">
        <p className="foot-nosr">NOSR — « Celui qui veille » (punique N-Ṣ-R, Carthage)</p>
        <p>
          SGS NOSR est une aide à la veille réglementaire : il signale l'existence des textes et vous oriente
          vers les sources officielles (JORT, INSSPA, INNORPI, Jortagri…). Il ne garantit ni l'exhaustivité des sources,
          ni la mise à jour immédiate de tous les textes. L'obtention des textes intégraux reste à votre charge auprès
          des organismes compétents. Service d'information non contractuel.
        </p>
      </footer>
    </div>
  )
}
