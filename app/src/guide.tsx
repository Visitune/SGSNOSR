// Guide d'utilisation — écrit pour les utilisateurs finaux (consultants SGS, responsables qualité / QHSE).
// Lien direct : #guide

const SECTIONS: [string, string][] = [
  ['g-demarrer', 'Démarrer'], ['g-fiche', 'Lire une fiche'], ['g-filtres', 'Filtrer et chercher'],
  ['g-normes', 'Normes NT'], ['g-suivi', 'Suivi et preuve d\'audit'], ['g-profil', 'Profil client'],
  ['g-actus', 'Actualités & études'], ['g-corpus', 'Corpus de base'], ['g-mobile', 'Sur téléphone'],
  ['g-faq', 'Questions fréquentes'],
]

export function GuidePanel({ onGo }: { onGo: (tab: 'veille' | 'actualites' | 'corpus' | 'reglages') => void }) {
  return (
    <section className="guide">
      <h2>Guide d'utilisation</h2>
      <p>
        <strong>SGS SHAMAR</strong> vous signale chaque jour les <strong>rappels de produits</strong>, les{' '}
        <strong>nouveaux textes réglementaires</strong> et les <strong>mises à jour de textes</strong> sur vos sujets
        (sécurité des aliments, normes NT, QHSE, textile), avec un lien vers la source officielle. Il ne remplace pas
        votre vérification réglementaire : il vous avertit et vous oriente.
      </p>
      <nav aria-label="Sommaire du guide">
        <ul className="guide-toc">
          {SECTIONS.map(([id, label]) => <li key={id}><a href={`#guide`} onClick={(e) => { e.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' }) }}>{label}</a></li>)}
        </ul>
      </nav>

      <h3 id="g-demarrer">Démarrer en 2 minutes</h3>
      <ol className="guide-steps">
        <li>Le <strong>menu</strong> est à gauche sur ordinateur ; sur téléphone, touchez <strong>☰</strong> en haut à gauche. Ouvrez <button className="link-btn" onClick={() => onGo('veille')}>Veille</button>. Par défaut, il montre les éléments <strong>prioritaires</strong> des <strong>90 derniers jours</strong> : rappels / alertes, nouveaux textes, mises à jour.</li>
        <li>Touchez un <strong>raccourci</strong> (« Rappels / alertes », « Nouveaux textes »…) pour n'afficher qu'une catégorie. Le chiffre indique combien d'éléments correspondent.</li>
        <li>Tapez un mot dans la <strong>recherche</strong> : produit, danger, numéro de texte ou de norme (« aflatoxine », « 2019-25 », « NT 14 »), en français ou en arabe.</li>
        <li>Ouvrez la <strong>Voir la source</strong> pour lire le texte officiel. Pour le JORT, seul le texte arabe fait foi.</li>
        <li>Notez votre analyse dans <strong>Suivi</strong> (statut, responsable, commentaire), puis <strong>exportez</strong> le suivi comme preuve d'audit (menu → <em>Exporter le suivi</em>).</li>
      </ol>
      <p className="guide-note">
        La collecte a lieu <strong>chaque matin</strong> (vers 6 h 30, heure de Tunis). La date de la dernière collecte
        est rappelée en haut de page ; le badge <strong>Nouveau</strong> marque ce qui est apparu à la dernière collecte.
      </p>

      <h3 id="g-fiche">Lire une fiche</h3>
      <div className="guide-grid">
        <div className="guide-card">
          <strong>Gravité</strong> (pastille en haut à droite de la fiche)
          <p>Critique · Élevée · Moyenne · Information, avec une icône et une couleur. Le <strong>motif</strong> de la gravité est toujours affiché (« Gravité : … détecté : … »). Vous pouvez la corriger dans <em>Suivi</em>.</p>
        </div>
        <div className="guide-card">
          <strong>Nature</strong>
          <p>Le pictogramme en haut à gauche : rappel / alerte produit, nouveau texte, mise à jour d'un texte, événement (saisies, intoxications), information.</p>
        </div>
        <div className="guide-card">
          <strong>Mise à jour d'un texte du corpus</strong>
          <p>Un encadré violet indique quand un nouveau texte <strong>modifie ou cite</strong> un texte du corpus de base (ex. un règlement qui modifie les LMR du 396/2005). Vérifiez alors la version consolidée.</p>
        </div>
        <div className="guide-card">
          <strong>Sujets</strong>
          <p>Les pastilles (« Contaminants », « Pesticides »…) disent pourquoi l'élément vous est montré. Survolez-les (ordinateur) pour voir le mot qui a déclenché le classement.</p>
        </div>
        <div className="guide-card">
          <strong>Périmètre</strong>
          <p>Sans mention : source tunisienne. <em>International / export</em> : alertes et textes européens ou étrangers retenus parce qu'ils concernent la Tunisie, un texte suivi ou un sujet prioritaire (contaminants, pesticides, chimie textile).</p>
        </div>
      </div>

      <h3 id="g-filtres">Filtrer et chercher</h3>
      <dl>
        <dt>Périmètre</dt><dd>Tunisie, International / export, ou les deux (par défaut, pour voir aussi les rappels).</dd>
        <dt>Période</dt><dd>7 jours, 30 jours, 90 jours (par défaut), 12 mois ou tout l'historique. Si une recherche ne trouve rien sur la période, l'outil propose d'afficher tout l'historique.</dd>
        <dt>Bouton Filtres</dt><dd>À droite de la recherche : périmètre, période, nature, sujet, gravité, statut, source. Sur téléphone, les filtres s'ouvrent depuis le bas de l'écran ; « Voir N résultats » les referme. « Tout : … » sélectionne un domaine entier (ex. tout le textile).</dd>
        <dt>Filtres actifs</dt><dd>Chaque filtre modifié apparaît sous la recherche comme une pastille orange : touchez-la pour le retirer, ou « Tout effacer ».</dd>
        <dt>Lien prêt à partager</dt><dd>Ajoutez <code>?q=</code> à l'adresse pour ouvrir la veille déjà filtrée, par exemple <code>…/?q=aflatoxine#veille</code>.</dd>
        <dt>Réinitialiser</dt><dd>« Réinitialiser » dans le panneau Filtres revient à la vue prioritaire des 90 derniers jours.</dd>
      </dl>

      <h3 id="g-normes">Normes tunisiennes (INNORPI)</h3>
      <p>
        Chaque bulletin <em>Officiel de la normalisation</em> est une fiche « Nouveau texte ». Ouvrez <strong>Liste des
        normes NT</strong> : numéro, intitulé, norme d'origine (ISO, CEI, EN…), norme remplacée, regroupés par commission
        technique. Filtrez la liste (« lait », « ISO 22000 »…). La recherche générale cherche aussi dans ces normes.
        Les projets « en enquête publique » peuvent recevoir vos observations pendant la période indiquée. Les normes NT
        sont payantes : achat auprès de l'INNORPI.
      </p>

      <h3 id="g-suivi">Suivi de traitement et preuve d'audit</h3>
      <ul>
        <li><strong>Statut</strong> (pastille en bas à droite de chaque fiche) : Nouveau, Lu, Applicable, Non applicable, Action en cours.</li>
        <li><strong>Suivi</strong> (bouton au crayon, en bas de fiche) : responsable, commentaire (« applicable au site X, mise à jour du plan HACCP »), correction de gravité.</li>
        <li><strong>Exporter le suivi</strong> (menu, ou page <em>Profil &amp; export</em>) produit un fichier JSON daté (texte, source, gravité, statut, commentaire, dates) à joindre à votre dossier de veille pour l'audit (IFS, BRCGS, FSSC, ISO).</li>
      </ul>
      <p className="guide-note">
        Votre suivi est enregistré <strong>dans ce navigateur, sur cet appareil</strong> : il n'est envoyé nulle part.
        Il n'est donc pas partagé entre votre ordinateur et votre téléphone, et il disparaît si vous videz les données
        du navigateur. <strong>Exportez-le régulièrement.</strong>
      </p>

      <h3 id="g-profil">Profil client (facultatif)</h3>
      <p>
        Un profil limite la veille aux sujets et mots-clés d'un client. Récupérez le modèle{' '}
        <a href="profiles/_template.json" target="_blank" rel="noreferrer">profiles/_template.json</a>, adaptez-le
        (nom du client, sujets suivis, mots-clés en français, anglais et arabe, export oui/non, seuil de gravité), puis
        dans le menu <strong>Profil &amp; export</strong> → <strong>Importer mon fichier JSON</strong>. Le profil actif
        s'affiche au-dessus de la liste ; touchez-le pour le retirer. Le fichier reste sur votre appareil. « Changer » revient à la vue
        complète. En cas d'erreur, l'outil indique le champ à corriger (par exemple un sujet inconnu).
      </p>

      <h3 id="g-actus">Actualités &amp; études</h3>
      <p>
        L'onglet <button className="link-btn" onClick={() => onGo('actualites')}>Actualités &amp; études</button>{' '}
        rassemble, <strong>hors veille réglementaire</strong>, des actualités (EFSA, ANSES, DGCCRF, presse spécialisée)
        et des études scientifiques récentes (études portant sur la Tunisie, avis de l'EFSA, chimie des textiles).
        Utilisez les filtres <em>Contaminants</em>, <em>Pesticides &amp; résidus</em>, <em>Nouvelles réglementations
        UE</em>, <em>Chimie textile</em>, <em>Tunisie</em>. Ce sont des signaux pour anticiper (un avis EFSA précède
        souvent une nouvelle limite réglementaire), pas des obligations.
      </p>

      <h3 id="g-corpus">Corpus de base</h3>
      <p>
        L'onglet <button className="link-btn" onClick={() => onGo('corpus')}>Corpus de base</button> liste les textes
        de référence : contaminants et pesticides (aliments et textiles), résidus vétérinaires, et le socle européen
        (législation alimentaire, hygiène, étiquetage, additifs, matériaux au contact). Chaque texte indique son
        <strong> statut de vigueur</strong> :
      </p>
      <ul>
        <li><strong>Socle vérifié</strong> : URL officielle contrôlée ; statut à confirmer par un consultant.</li>
        <li><strong>Historique Jortagri</strong> : extrait automatiquement du JORT ; vigueur <em>à vérifier</em> (l'outil ne détecte pas les abrogations).</li>
        <li><strong>Référentiel privé</strong> : OEKO-TEX, ZDHC, GOTS — exigences de donneurs d'ordre, non réglementaires.</li>
      </ul>
      <p>
        Les consultants valident le statut (en vigueur / abrogé), indiquent leur nom et un commentaire, puis{' '}
        <strong>exportent le corpus et les validations</strong>. Un encadré jaune signale les sujets sans aucun texte
        tunisien identifié (chimie textile) : ces textes sont à fournir par les consultants, l'outil n'en invente pas.
      </p>

      <h3 id="g-mobile">Sur téléphone (iPhone, Android)</h3>
      <ul>
        <li>Le menu <strong>☰</strong> (en haut à gauche) donne accès à toutes les pages : Veille, Actualités, Corpus, Profil &amp; export, Santé des sources, Guide.</li>
        <li>Les nouvelles s'affichent juste sous la recherche ; les raccourcis (Rappels, Nouveaux textes…) défilent du doigt.</li>
        <li>Le bouton <strong>Filtres</strong> (entonnoir) ouvre les filtres depuis le bas de l'écran ; la liste des normes s'affiche en fiches.</li>
        <li><strong>Ajouter à l'écran d'accueil</strong> : sur iPhone (Safari) bouton Partager → « Sur l'écran d'accueil » ; sur Android (Chrome) menu ⋮ → « Ajouter à l'écran d'accueil ». SHAMAR s'ouvre alors comme une application.</li>
        <li>Le suivi saisi sur le téléphone reste sur le téléphone : exportez-le si vous l'utilisez pour l'audit.</li>
      </ul>

      <h3 id="g-faq">Questions fréquentes</h3>
      <dl>
        <dt>Aucun résultat : la veille est-elle en panne ?</dt>
        <dd>Pas forcément. Ouvrez <strong>Santé des sources</strong> (menu) : « à jour » = la source a été lue ce matin ; « plus mise à jour » = la source ne publie plus (ex. CETTEX depuis 2021) ; « échec » = la source n'a pas pu être lue. « Aucune alerte » ne signifie pas « panne ». Élargissez aussi la période ou la nature.</dd>
        <dt>Que signifie « INSSPA (via presse) » ?</dt>
        <dd>Le site de l'INSSPA n'accepte pas les connexions de nos serveurs de collecte (situés hors de Tunisie). SHAMAR
          suit donc aussi ce que la <strong>presse tunisienne</strong> publie sur l'INSSPA (saisies, intoxications,
          avis). Ces fiches sont <strong>indirectes</strong> : vérifiez l'information sur insspa.tn ou auprès de
          l'INSSPA avant d'agir. Une même nouvelle reprise par plusieurs médias n'apparaît qu'une fois (« aussi
          relayé par »).</dd>
        <dt>Pourquoi un texte du JORT n'apparaît-il pas ?</dt>
        <dd>Seuls les textes sur les sujets suivis sont retenus ; les nominations, concours, délégations, etc. sont écartés. Si un texte pertinent manque, signalez-le : les mots-clés seront complétés.</dd>
        <dt>La gravité me semble fausse.</dt>
        <dd>Elle est calculée par des règles, dont le motif est affiché. Corrigez-la dans <em>Suivi</em> : la correction est conservée et apparaît dans l'export.</dd>
        <dt>Puis-je me fier au texte affiché ?</dt>
        <dd>SHAMAR affiche un titre et un résumé ; seule la source officielle fait foi (pour le JORT, la version arabe). Les textes intégraux et les normes restent à obtenir auprès des organismes compétents.</dd>
      </dl>
    </section>
  )
}
