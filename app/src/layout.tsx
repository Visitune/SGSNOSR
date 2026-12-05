// Structure de l'application : menu vertical à gauche (ordinateur), barre d'application + menu « hamburger »
// en tiroir (téléphone, tablette). Les réglages (profil, export, santé des sources) sont dans le menu, pas
// au-dessus des nouvelles : la première fiche est visible sans défiler.
import { useEffect, type ReactNode } from 'react'
import { Icon } from './icons'

export { Icon }

export type Tab = 'veille' | 'actualites' | 'corpus' | 'reglages' | 'sources' | 'guide' | 'apropos'

export const TAB_TITLE: Record<Tab, string> = {
  veille: 'Veille', actualites: 'Actualités & études', corpus: 'Corpus de base', reglages: 'Profil & export',
  sources: 'Santé des sources', guide: "Guide d'utilisation", apropos: 'À propos',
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
