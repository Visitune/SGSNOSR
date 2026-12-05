// Icônes SVG de l'application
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
  // nature des fiches
  rappel: 'M12 4l9 16H3z M12 10v4 M12 17v.01',
  nouveau_texte: 'M6 3h8l4 4v14H6z M14 3v4h4 M12 11v6 M9 14h6',
  mise_a_jour: 'M20 11a8 8 0 0 0-14.5-4.5L4 8 M4 4v4h4 M4 13a8 8 0 0 0 14.5 4.5L20 16 M20 20v-4h-4',
  evenement: 'M13 3L5 13h6l-1 8 9-11h-6z',
  information: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M12 11v6 M12 7.5v.01',
  actualite: 'M4 5h13v14H6a2 2 0 0 1-2-2z M17 9h3v8a2 2 0 0 1-2 2 M8 9h5 M8 13h5',
  etude: 'M9 3h6 M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3 M7.5 15h9',
  // gravité
  CRITICAL: 'M8 3h8l5 5v8l-5 5H8l-5-5V8z M9.5 9.5l5 5 M14.5 9.5l-5 5',
  HIGH: 'M6 13l6-6 6 6 M6 18l6-6 6 6',
  MEDIUM: 'M5 9h14 M5 15h14',
  LOW: 'M6 12h12',
  // statut, vigueur, actions
  nouveau: 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z',
  lu: 'M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z M12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
  applicable: 'M5 12.5l4.5 4.5L19 7.5',
  non_applicable: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M6 6l12 12',
  action: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M12 7v5l3 2',
  a_verifier: 'M9 9a3 3 0 1 1 4.2 2.7c-.8.4-1.2 1-1.2 1.8V14 M12 18v.01',
  externe: 'M14 4h6v6 M20 4l-9 9 M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5',
  suivi: 'M4 20h4L19 9l-4-4L4 16z M13.5 6.5l4 4',
  chevron: 'M6 9l6 6 6-6',
  sujet: 'M3 12V4h8l10 10-8 8z M7.5 8v.01',
  balance: 'M12 4v16 M7 20h10 M5 7h14 M5 7l-3 6a3 3 0 0 0 6 0z M19 7l-3 6a3 3 0 0 0 6 0z',
  globe: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M3 12h18 M12 3c3 3 3 15 0 18 M12 3c-3 3-3 15 0 18',
  lien: 'M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1 M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1',
  calendrier: 'M5 5h14v15H5z M5 10h14 M9 3v4 M15 3v4',
}

export function Icon({ name, size = 20 }: { name: string; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false">
      <path d={PATHS[name]} />
    </svg>
  )
}
