// Structure de l'application : menu vertical à gauche (ordinateur), barre d'application + menu « hamburger »
// en tiroir (téléphone, tablette). Les réglages (profil, export, santé des sources) sont dans le menu, pas
// au-dessus des nouvelles : la première fiche est visible sans défiler.
import { useEffect, type ReactNode } from 'react'

export type Tab = 'veille' | 'actualites' | 'corpus' | 'reglages' | 'sources' | 'guide' | 'apropos'

export const TAB_TITLE: Record<Tab, string> = {
  veille: 'Veille', actualites: 'Actualités & études', corpus: 'Corpus de base', reglages: 'Profil & export',
  sources: 'Santé des sources', guide: "Guide d'utilisation", apropos: 'À propos',
}

// Icônes SVG (trait 2 px, 24×24) — décoratives : le libellé est toujours présent
const PATHS: Record<string, string> = {
  veille: 'M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7z M9 12l2 2 4-4',
  actualites: 'M4 5h13v14H6a2 2 0 0 1-2-2z M17 9h3v8a2 2 0 0 1-2 2 M8 9h5 M8 13h5',
  corpus: 'M5 4h10l4 4v12H5z M15 4v4h4 M8 12h8 M8 16h6',
  reglages: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M4 21a8 8 0 0 1 16 0',
  sources: 'M3 12h4l3-8 4 16 3-8h4',
  guide: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14 M12 17.5v.01',
  apropos: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M12 11v6 M12 7.5v.01',
  menu: 'M4 6h16 M4 12h16 M4 18h16',
  close: 'M6 6l12 12 M18 6L6 18',
  filtre: 'M4 5h16l-6 8v6l-4-2v-4z',
  export: 'M12 4v11 M7 10l5 5 5-5 M5 20h14',
}

export function Icon({ name, size = 20 }: { name: string; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false">
      <path d={PATHS[name]} />
    </svg>
  )
}

/** Verrouille le défilement de la page et ferme sur Échap tant qu'un tiroir / panneau est ouvert. */
export function useOverlay(open: boolean, onClose: () => void) {
  useEffect(() => {
    if (!open) return
    const prev = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => {
      document.body.style.overflow = prev
      window.removeEventListener('keydown', onKey)
    }
  }, [open, onClose])
}

const GROUPS: [string, Tab[]][] = [
  ['Veille', ['veille', 'actualites', 'corpus']],
  ['Réglages', ['reglages', 'sources']],
  ['Aide', ['guide', 'apropos']],
]

export function Sidebar({
  tab, onNav, open, onClose, badges, healthNote, profileName, generatedAt, onExport,
}: {
  tab: Tab
  onNav: (t: Tab) => void
  open: boolean
  onClose: () => void
  badges: Partial<Record<Tab, number>>
  healthNote: { text: string; alert: boolean } | null
  profileName: string | null
  generatedAt: string
  onExport: () => void
}) {
  useOverlay(open, onClose)
  return (
    <>
      <div className={`scrim ${open ? 'show' : ''}`} onClick={onClose} aria-hidden="true" />
      <aside className={`sidebar ${open ? 'open' : ''}`} aria-label="Menu principal">
        <div className="side-head">
          <div className="side-logo" title="SHAMAR — du phénicien-punique šmr (𐤔𐤌𐤓) : « garder, protéger » (cf. le nom šmrbʿl)">
            <span className="logo-sgs">SGS</span> <span className="logo-name">SHAMAR</span>
            <span className="side-tag">Veille réglementaire Tunisie</span>
          </div>
          <button className="icon-btn side-close" onClick={onClose} aria-label="Fermer le menu"><Icon name="close" /></button>
        </div>
        <nav className="side-nav">
          {GROUPS.map(([label, tabs]) => (
            <div className="side-group" key={label}>
              <span className="side-group-title">{label}</span>
              {tabs.map((t) => (
                <button key={t} className={`side-link ${tab === t ? 'active' : ''}`} aria-current={tab === t ? 'page' : undefined}
                  onClick={() => onNav(t)}>
                  <Icon name={t} />
                  <span className="side-label">{TAB_TITLE[t]}</span>
                  {t === 'reglages' && profileName && <span className="side-sub">{profileName}</span>}
                  {t === 'sources' && healthNote && (
                    <span className={`side-sub ${healthNote.alert ? 'side-alert' : ''}`}>{healthNote.text}</span>
                  )}
                  {(badges[t] ?? 0) > 0 && <span className="side-badge" title="nouveaux depuis la dernière collecte">{badges[t]}</span>}
                </button>
              ))}
            </div>
          ))}
          <button className="side-action" onClick={onExport}>
            <Icon name="export" /> Exporter le suivi (preuve d'audit)
          </button>
        </nav>
        <div className="side-foot">
          {generatedAt && <p>Dernière collecte : <time>{generatedAt.slice(0, 16).replace('T', ' ')} UTC</time></p>}
          <p>Aide à la veille : avertir et orienter. Non exhaustif ; seule la source officielle fait foi (JORT : texte arabe).</p>
        </div>
      </aside>
    </>
  )
}

/** Barre d'application (téléphone / tablette) : menu, titre de la page, action contextuelle. */
export function AppBar({ title, onMenu, action }: { title: string; onMenu: () => void; action?: ReactNode }) {
  return (
    <header className="appbar">
      <button className="icon-btn" onClick={onMenu} aria-label="Ouvrir le menu"><Icon name="menu" size={24} /></button>
      <div className="appbar-title">
        <span className="appbar-brand"><span className="logo-sgs">SGS</span> <span className="logo-name">SHAMAR</span></span>
        <span className="appbar-page">{title}</span>
      </div>
      {action}
    </header>
  )
}
