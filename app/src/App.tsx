// SGS SHAMAR — écran principal : veille Tunisie (nouveautés) + corpus de base + à propos.
// Règle architecture : aucune source appelée depuis le navigateur (PRD §7 F1) ;
// l'app lit seulement data/digest.json et data/corpus.json produits par la CI.
import { useCallback, useEffect, useMemo, useState } from 'react'
import type {
  Corpus, CorpusValidation, CorpusValidations, Digest, Profile, Severity, ThemeDef, Treatment, Treatments,
} from './types'
import { NEWS_NATURES, PRIORITY_NATURES, SEVERITY_ORDER } from './types'
import {
  AboutPanel, ArticleCard, CorpusPanel, FiltersBar, HealthBadges, NatureShortcuts, NewsPanel, ProfileBar,
} from './components'
import { AppBar, Icon, Sidebar, TAB_TITLE, type Tab } from './layout'
import { GuidePanel } from './guide'
import {
  DEFAULT_FILTERS, countByNature, effectiveSeverity, exportCorpus, exportTreatments, filterArticles, isNewSinceLastRun,
  loadCorpusValidations, loadTreatments, matchProfile, saveCorpusValidations, saveTreatments, sortArticles,
  validateProfile, type Filters,
} from './lib'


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
    return (Object.keys(TAB_TITLE) as Tab[]).includes(h as Tab) ? (h as Tab) : 'veille'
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

  const health = digest?.sources_health ?? []
  const failed = health.filter((h) => h.status === 'failed').length
  const healthNote = health.length
    ? failed ? { text: `${failed} en échec`, alert: true }
      : { text: `${health.filter((h) => h.status === 'ok').length}/${health.length} à jour`, alert: false }
    : null
  const suivis = Object.keys(treatments).length
  const doExport = () => exportTreatments(treatments, articles, themes)

  // Astuce « première visite » (masquée dès que le guide est ouvert ou l'astuce fermée)
  const [tipSeen, setTipSeen] = useState(() => localStorage.getItem('nosr-guide-seen') === '1')
  const hideTip = () => { localStorage.setItem('nosr-guide-seen', '1'); setTipSeen(true) }

  const [menuOpen, setMenuOpen] = useState(false)
  const closeMenu = useCallback(() => setMenuOpen(false), [])
  const go = (t: Tab) => {
    setTab(t)
    setMenuOpen(false)
    if (t === 'guide') hideTip()
    window.scrollTo(0, 0)
  }

  return (
    <div className="shell">
      <a className="skip" href="#contenu">Aller au contenu</a>
      <Sidebar
        tab={tab} onNav={go} open={menuOpen} onClose={closeMenu}
        badges={{ veille: nouveaux, actualites: nouvellesActus }}
        healthNote={healthNote} profileName={profile?.client ?? null} generatedAt={generatedAt} onExport={doExport}
      />
      <div className="main">
        <AppBar title={TAB_TITLE[tab]} onMenu={() => setMenuOpen(true)} />
        <main className="content" id="contenu" tabIndex={-1}>
          {(tab === 'veille' || tab === 'reglages' || tab === 'sources') && (
            <header className="pagehead">
              <h1>{tab === 'veille' ? 'Veille réglementaire' : TAB_TITLE[tab]}</h1>
              {tab === 'veille' && generatedAt && (
                <span className="pagehead-meta">Mise à jour chaque matin · dernière collecte {generatedAt.slice(0, 10)}</span>
              )}
            </header>
          )}

          {loadError && <p className="error">{loadError}</p>}

          {tab === 'apropos' && <AboutPanel />}

          {tab === 'guide' && <GuidePanel onGo={(t) => go(t)} />}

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

          {tab === 'sources' && (
            <section className="settings">
              <p>
                Chaque source est lue chaque matin. <strong>« À jour »</strong> : lue ce matin ;{' '}
                <strong>« plus mise à jour »</strong> : la source ne publie plus ; <strong>« échec »</strong> : elle
                n'a pas pu être lue (le détail s'affiche au survol ou à l'appui). « Aucune alerte » ne signifie pas
                « panne ». Quand le site officiel d'une source refuse nos serveurs de collecte (cas de l'INSSPA), ses
                actualités sont suivies par la presse : la source apparaît alors comme « relais », avec le motif.
              </p>
              {digest && <HealthBadges health={health} expanded />}
            </section>
          )}

          {tab === 'reglages' && (
            <section className="settings">
              <h2>Profil client</h2>
              <p>Un profil limite la veille aux sujets et mots-clés d'un client. Le fichier reste sur cet appareil.</p>
              <ProfileBar profile={profile} onImport={onImport} error={profileError} onClear={() => setProfile(null)} />

              <h2>Suivi de traitement (preuve d'audit)</h2>
              <p>
                {suivis} fiche{suivis > 1 ? 's' : ''} suivie{suivis > 1 ? 's' : ''} dans ce navigateur. Le suivi n'est
                envoyé nulle part et n'est pas partagé entre appareils : exportez-le régulièrement.
              </p>
              <button className="btn-primary" onClick={doExport}><Icon name="export" size={18} /> Exporter le suivi (JSON daté)</button>

              <h2>Corpus de base</h2>
              <p>Exporter le corpus et vos validations de vigueur.</p>
              <button className="btn-secondary" onClick={() => corpus && exportCorpus(corpus, validations, themes)} disabled={!corpus}>
                <Icon name="export" size={18} /> Exporter le corpus et les validations
              </button>

              <h2>Filtres de la veille</h2>
              <button className="btn-secondary" onClick={() => { setFilters(DEFAULT_FILTERS); go('veille') }}>
                Revenir à la vue par défaut (prioritaire, 90 jours)
              </button>
            </section>
          )}

          {tab === 'veille' && (
            <>
              {!tipSeen && (
                <p className="tip">
                  Première visite ? <button className="link-btn" onClick={() => go('guide')}>Lire le guide (2 min)</button>
                  <button className="icon-btn tip-close" onClick={hideTip} aria-label="Masquer l'astuce"><Icon name="close" size={16} /></button>
                </p>
              )}
              {digest && (
                <FiltersBar values={filters} sources={sources} themes={digest.themes} domains={digest.domains}
                  onChange={setFilters} resultCount={visible.length} />
              )}

              <NatureShortcuts counts={natureCounts} value={filters.nature} onChange={(nature) => setFilters({ ...filters, nature })} />

              <div className="listmeta">
                <span className="count">{visible.length} article{visible.length > 1 ? 's' : ''}</span>
                {generatedAt && <span className="listmeta-date">collecte du {generatedAt.slice(8, 10)}/{generatedAt.slice(5, 7)}</span>}
                {profile && (
                  <button className="active-chip" onClick={() => setProfile(null)} aria-label={`Retirer le profil ${profile.client}`}>
                    Profil : {profile.client} <Icon name="close" size={14} />
                  </button>
                )}
                {failed > 0 && (
                  <button className="link-btn listmeta-alert" onClick={() => go('sources')}>
                    {failed} source{failed > 1 ? 's' : ''} en échec
                  </button>
                )}
              </div>

              {!loadError && digest && visible.length === 0 && horsPeriode > 0 && (
                <p className="empty">
                  Aucun résultat sur la période choisie, mais {horsPeriode} plus ancien{horsPeriode > 1 ? 's' : ''}.{' '}
                  <button className="link-btn" onClick={() => setFilters({ ...filters, periode: '' })}>Afficher tout l'historique</button>
                </p>
              )}
              {!loadError && digest && visible.length === 0 && horsPeriode === 0 && (
                <p className="empty">
                  Aucun rappel ni texte pour ces filtres. Élargissez la période ou la nature, et consultez la{' '}
                  <button className="link-btn" onClick={() => go('sources')}>santé des sources</button> : « aucune
                  alerte » ne signifie pas « panne ».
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
        </main>

        <footer className="foot">
          <p className="foot-name">SHAMAR — « celui qui garde » (phénicien-punique šmr, « garder, protéger »)</p>
          <p>
            SGS SHAMAR est une aide à la veille réglementaire : il signale l'existence des textes et vous oriente
            vers les sources officielles (JORT, INSSPA, INNORPI, Jortagri…). Il ne garantit ni l'exhaustivité des sources,
            ni la mise à jour immédiate de tous les textes. L'obtention des textes intégraux reste à votre charge auprès
            des organismes compétents ; pour le JORT, seul le texte arabe fait foi. Service d'information non contractuel.
          </p>
        </footer>
      </div>
    </div>
  )
}
