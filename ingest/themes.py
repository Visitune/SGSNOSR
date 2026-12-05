# -*- coding: utf-8 -*-
"""Taxonomie des SUJETS de veille SGS SHAMAR — source unique (PRD v0.3 §5.0).

L'unité de veille est le sujet, pas la source : chaque article est tagué
par un ou plusieurs sujets tunisiens ; le motif déclencheur est conservé
et affiché (F13), comme pour la gravité (F4).

Les motifs s'appliquent au texte « plié » par fold() :
- minuscules, accents français retirés (é → e) ;
- diacritiques arabes retirés (harakat, hamza portée : أ إ آ → ا, ؤ → و, ئ → ي),
  tatweel retiré, ة → ه, ى → ي.
=> écrire les motifs SANS accents ni diacritiques.

Pour l'arabe, pas de \\b en début de mot : les préfixes (ال، و، ب، ل)
sont collés au mot ; on cherche donc des sous-chaînes explicites.
"""
import re
import unicodedata

# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------

_TATWEEL = "ـ"


def fold(text: str) -> str:
    """Texte → forme comparable FR/AR (voir docstring du module)."""
    t = unicodedata.normalize("NFKD", (text or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace(_TATWEEL, "").replace("ة", "ه").replace("ى", "ي")
    t = t.replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", t).strip()


ARABIC_RE = re.compile(r"[؀-ۿ]")


def detect_lang(text: str) -> str:
    """'ar' si l'écriture arabe domine le titre, sinon 'fr'."""
    t = text or ""
    ar = len(ARABIC_RE.findall(t))
    latin = len(re.findall(r"[A-Za-zÀ-ÿ]", t))
    return "ar" if ar > latin else "fr"


# ---------------------------------------------------------------------------
# Domaines et sujets
# ---------------------------------------------------------------------------

DOMAINS = {
    "alim": "Sécurité sanitaire des aliments",
    "nt": "Normes tunisiennes (NT — INNORPI)",
    "qhse": "QHSE & environnement",
    "tex": "Textile & habillement",
    "export": "Export UE (volet secondaire)",
}

# Textile : un motif chimique ou pesticide n'est retenu qu'à proximité (250 car.) d'un mot textile / cuir.
# « lead » seul est exclu (« may lead to… ») ; « pop » seul aussi.
_TEX = (r"(textiles?|vetements?|habillement|cuirs?|chaussures?|clothing|garments?|apparel|leather|footwear|shoes?"
        r"|fabrics?|coton|cotton|costumes?|jackets?|t-shirts?|trousers|المنسوجات|الملابس|الجلود|الاحذيه)")
_TEX_CHEM = (r"(colorants? azoiques?|\bazo\b|amines? aromatiques|aromatic amines?|chrome ?(vi|hexavalent)|chromium"
             r"|\bnickel\b|\bplomb\b|lead (content|levels?)|concentration of lead|cadmium|phtalates?|phthalates?"
             r"|\b(dehp|dbp|bbp|dinp|didp)\b|chlorinated paraffins|\bsccps?\b|formaldehyde|\bpfas\b"
             r"|\bpfoa\b|\bpfhxa\b|perfluor|alkylphenol|nonylphenol|\bnpe\b|\bhap\b|\bpahs?\b|polycyclic"
             r"|dimethylformamide|\bdmf\b|organostanni|organotin|\bcmr\b|\breach\b|annexe? xvii"
             r"|substances? chimiques?|chemical|الملونات|المواد الكيميائيه)")
_TEX_PEST = (r"(pesticides?|biocides?|fumarate de dimethyle|dimethyl ?fumarate|\bdmfu\b|permethrine?|triclosan"
             r"|nano-?argent|antimicrobiens?|antibacteri|anti-?acariens?|polluants organiques persistants"
             r"|persistent organic pollutants|\bpfos\b|المبيدات)")

# (id, domaine, libellé FR, libellé AR, [motifs pliés])
_THEMES_RAW = [
    # --- Sécurité sanitaire des aliments (Tunisie) ---
    ("alim.securite_sanitaire", "alim",
     "Sécurité sanitaire des aliments (loi 2019-25, INSSPA)", "السلامة الصحية للأغذية",
     [r"securite sanitaire", r"\binsspa\b", r"2019-25", r"denrees? alimentaires?", r"produits? alimentaires?",
      r"intoxications? alimentaires?", r"toxi-?infections?", r"controle officiel", r"chaine alimentaire",
      r"aliments? (pour|des) animaux", r"eaux? (minerales?|de source|conditionnees?)", r"food safety",
      "السلامه الصحيه", "المواد الغذائيه", "المنتجات الغذائيه", "الاغذيه", "تسمم غذائي",
      "الهيئه الوطنيه للسلامه", "اغذيه الحيوانات", "المراقبه الرسميه", "المياه المعلبه"]),
    ("alim.hygiene_haccp", "alim",
     "Hygiène, HACCP, agrément des établissements", "حفظ الصحة والممارسات الحسنة",
     [r"hygiene", r"\bhaccp\b", r"bonnes pratiques", r"agrement (des|d'?un|de l'?) ?etablissements?",
      r"enregistrement des etablissements", r"restauration collective", r"abattoirs?", r"chaine du froid",
      r"food hygiene", r"microbiological criteria",
      "حفظ الصحه", "الشروط الصحيه", "الممارسات الحسنه", "حسن الممارسات", "المسالخ", "المذابح", "سلسله التبريد"]),
    ("alim.etiquetage", "alim",
     "Étiquetage et information du consommateur", "التأشير وإعلام المستهلك",
     [r"etiquetage", r"allegations? (nutritionnelles?|de sante)", r"information (du|des) consommateurs?",
      r"date limite", r"denomination de vente", r"mentions? obligatoires?",
      r"food information to consumers", r"nutrition(al)? (and health )?claims?", r"front-of-pack", r"nutri-?score",
      r"allergen labell?ing", r"origin labell?ing",
      "التاشير", r"(ال|بال)وسم\b", "اعلام المستهلك", "البيانات الاجباريه"]),
    ("alim.contaminants", "alim",
     "Contaminants (mycotoxines, métaux lourds, contaminants chimiques)", "الملوثات",
     # « contaminants biologiques » (RappelConso : Listeria, botulisme…) = microbiologie, hors sujet
     [r"contaminants?\b(?! (biologiques?|microbiologiques?))", r"contamination chimique",
      r"oxyde d'?ethylene", r"glyco-?alcaloides?", r"alcaloides? (tropaniques|de l'ergot)",
      r"materiaux? (et objets )?(au|en) contact", r"food contact materials?", r"\bbisphenols?\b", r"\bbpa\b",
      r"semicarbazide", r"fumonisins?", r"deoxynivalenol", r"zearalenone", r"ergot alkaloids?",
      r"\bpfas\b.{0,60}\bfood\b|\bfood\b.{0,60}\bpfas\b", r"chloropropanols?|\b3-mcpd\b|glycidyl esters?",
      r"perchlorate", r"\bchlorate\b", r"microplastics?.{0,60}(food|fish|seafood|salt|water)", r"mycotoxines?", r"aflatoxines?", r"ochratoxine",
      r"patuline", r"metaux lourds", r"\bplomb\b", r"cadmium", r"mercure", r"arsenic", r"dioxines?",
      r"\bpcb\b", r"hydrocarbures aromatiques", r"\bhap\b", r"nitrates?", r"acrylamide", r"histamine",
      r"teneurs? maximales?",
      # Anglais (RASFF) — « lead » seul est exclu (« may lead to… »)
      r"aflatoxins?", r"mycotoxins?", r"ochratoxin", r"patulin", r"heavy metals?", r"lead (content|levels?|migration)",
      r"migration of (lead|cadmium|nickel|chromium|primary aromatic amines)", r"\bmercury\b", r"\bcadmium\b",
      r"\barsenic\b", r"dioxins?", r"polycyclic aromatic", r"\bpahs?\b", r"ethylene oxide", r"2-chloroethanol",
      r"\bsulphites?\b", r"\bsulfites?\b", r"tropane alkaloids?", r"\bmosh\b|\bmoah\b|mineral oil",
      "الملوثات", "التلوث الكيميائي", "السموم الفطريه", "الافلاتوكسين", "المعادن الثقيله", "الرصاص",
      "الكادميوم", "الزيبق", "الديوكسين", "النترات"]),
    ("alim.pesticides", "alim",
     "Pesticides : homologation, usages, limites maximales de résidus (LMR)", "المبيدات وبقاياها",
     [r"pesticides?", r"produits? phytosanitaires?", r"phytopharmaceutiques?", r"limites? maximales? de residus",
      r"\blmr\b", r"residus? de pesticides", r"insecticides?", r"herbicides?", r"fongicides?",
      r"protection des vegetaux",
      # Anglais (RASFF)
      r"pesticide residues?", r"maximum residue levels?", r"unauthori[sz]ed (substance|active substance)",
      r"chlorpyrifos", r"\bdimethoate\b", r"\bacetamiprid\b", r"\bimidacloprid\b", r"\bcarbendazim\b",
      r"\bchlormequat\b", r"\bglyphosate\b",
      "المبيدات", "مبيدات", "بقايا المبيدات", "الحدود القصوي لبقايا", "حمايه النباتات", "مبيدات الافات"]),
    ("alim.residus_veterinaires", "alim",
     "Résidus de médicaments vétérinaires, antimicrobiens", "بقايا الأدوية البيطرية ومضادات الميكروبات",
     [r"medicaments? veterinaires?", r"antimicrobiens?", r"antibiotiques?", r"residus? de medicaments",
      r"substances? pharmacologiquement actives?", r"anabolisants?",
      r"veterinary (medicinal products?|drugs?|medicines?)", r"antimicrobials?", r"antibiotic residues?",
      r"maximum residue limits?", r"pharmacologically active substances?", r"antimicrobial resistance",
      "الادويه البيطريه", "للميكروبات", "المضاده الحيويه", "المواد الفعاله دوائيا"]),
    ("alim.additifs", "alim",
     "Additifs, auxiliaires technologiques, arômes", "المضافات الغذائية",
     [r"additifs?", r"auxiliaires? technologiques?", r"aromes?", r"colorants? alimentaires?", r"edulcorants?",
      r"conservateurs?", r"food additives?", r"flavourings?", r"food enzymes?", r"sweeteners?",
      r"colou?rs? (in|for) food", r"\btitanium dioxide\b",
      "الاضافات الغذائيه", "المضافات الغذائيه", "المنكهات", "الملونات الغذائيه"]),
    ("alim.controle_import_export", "alim",
     "Contrôle sanitaire et technique à l'import / export", "المراقبة عند التوريد والتصدير",
     [r"controle technique a l'?(importation|exportation)", r"certificats? (sanitaires?|phytosanitaires?|veterinaires?)",
      r"controle.{0,40}a l'?(importation|exportation)", r"phytosanitaire",
      r"produits? (agricoles|alimentaires|de la peche).{0,60}(export|import)",
      r"(exportation|importation).{0,60}produits? (agricoles|alimentaires|de la peche)",
      "المراقبه الفنيه عند التوريد", "المراقبه الفنيه عند التصدير", "شهاده صحيه", "الصحه النباتيه",
      r"(تصدير|توريد).{0,60}(المنتجات|المواد) (الفلاحيه|الغذائيه|البحريه)"]),
    ("alim.bio_signes_qualite", "alim",
     "Agriculture biologique, signes de qualité (AOC / IGP)", "الفلاحة البيولوجية وعلامات الجودة",
     [r"agriculture biologique", r"mode de production biologique", r"appellations? d'?origine",
      r"indications? (geographiques?|de provenance)", r"signes? de qualite",
      "الفلاحه البيولوجيه", "تسميات المنشا", "بيانات المصدر", "علامه الجوده"]),

    # --- Normes NT (INNORPI) ---
    ("nt.homologation", "nt",
     "Normes tunisiennes homologuées", "المواصفات التونسية المصادق عليها",
     [r"normes? tunisiennes?", r"\bnt ?\d{2,3}\.\d{2,3}", r"homologation (des|de la|d'?une) normes?",
      r"\binnorpi\b", r"normalisation",
      "المواصفات التونسيه", "المواصفه التونسيه", "المعهد الوطني للمواصفات"]),
    ("nt.application_obligatoire", "nt",
     "Normes d'application obligatoire", "المواصفات الإجبارية التطبيق",
     [r"application obligatoire", r"rendant obligatoire", r"obligatoire.{0,40}normes?", r"normes?.{0,60}obligatoires?",
      r"اجباري(ه)? التطبيق", r"المواصفات.{0,40}اجباري"]),
    ("nt.enquete_publique", "nt",
     "Projets de normes en enquête publique", "مشاريع المواصفات في البحث العمومي",
     [r"enquete publique", r"projets? de normes?", "البحث العمومي", "مشاريع المواصفات", "مشروع مواصفه"]),

    # --- QHSE & environnement (Tunisie) ---
    ("qhse.eie", "qhse",
     "Études d'impact, établissements classés, protection de l'environnement", "دراسة المؤثرات على المحيط",
     [r"etudes? d'?impact", r"impact sur l'?environnement", r"\beie\b",
      r"etablissements? (dangereux|insalubres|incommodes|classes)", r"installations? classees?",
      r"protection de l'?environnement", r"ministre de l'?environnement", r"\banpe\b",
      "دراسه المؤثرات", "المؤثرات علي المحيط", "المؤسسات الخطره", "المخله بالصحه", "حمايه المحيط", "البيئه"]),
    ("qhse.rejets", "qhse",
     "Rejets, eaux usées, air, pollution", "السكب والمياه المستعملة والتلوث",
     [r"rejets? (d'?eaux|dans|hydriques|atmospheriques|liquides|industriels)", r"valeurs? limites? (de rejet|d'?emission)",
      r"effluents?", r"eaux? usees", r"assainissement", r"\bonas\b", r"qualite de l'?air", r"pollution",
      "المياه المستعمله", "التطهير", "الانبعاثات", "التلوث", "السكب", "جوده الهواء"]),
    ("qhse.dechets_emballages", "qhse",
     "Déchets, emballages, plastiques", "النفايات والتعليب والبلاستيك",
     [r"dechets?", r"\banged\b", r"eco-?lef", r"emballages?", r"sacs? (en )?plastiques?",
      r"plastiques? a usage unique", r"recyclage",
      "النفايات", "الفضلات", "الاكياس البلاستيكيه", "البلاستيك", "التعليب", "الاغلفه", "رسكله", "اعاده التدوير"]),
    ("qhse.sst", "qhse",
     "Santé et sécurité au travail", "الصحة والسلامة المهنية",
     [r"securite au travail", r"medecine du travail", r"accidents? du travail", r"maladies? professionnelles?",
      r"\bisst\b", r"risques? professionnels?", r"code du travail", r"hygiene et (de la )?securite",
      r"inspection du travail",
      "السلامه المهنيه", "طب الشغل", "حوادث الشغل", "الامراض المهنيه", "مجله الشغل", "تفقديه الشغل"]),
    ("qhse.accreditation", "qhse",
     "Accréditation, évaluation de la conformité, certification", "الاعتماد وتقييم المطابقة",
     [r"accreditation", r"\btunac\b", r"evaluation de la conformite", r"organismes? de (certification|controle)",
      "المجلس الوطني للاعتماد", "تقييم المطابقه", "هياكل المراقبه والتصديق"]),

    # --- Textile & habillement (Tunisie) ---
    ("tex.etiquetage", "tex",
     "Étiquetage et composition des textiles", "تأشير المنسوجات وتركيبتها",
     [r"etiquetage.{0,60}(textiles?|habillement|chaussures?)", r"(textiles?|habillement).{0,60}etiquetage",
      r"fibres? textiles?", r"composition (en )?fibres?", r"symboles? d'?entretien",
      r"المنسوجات.{0,60}(التاشير|الوسم)", "الالياف النسيجيه"]),
    ("tex.substances_chimiques", "tex",
     "Textile / cuir : substances chimiques et contaminants (azoïques, chrome VI, phtalates, PFAS…)",
     "المنسوجات والجلود: المواد الكيميائية والملوثات",
     [rf"{_TEX}.{{0,250}}{_TEX_CHEM}", rf"{_TEX_CHEM}.{{0,250}}{_TEX}",
      r"oeko-?tex", r"\bzdhc\b", r"\bmrsl\b", r"\brsl\b.{0,40}(textile|clothing|apparel)"]),
    ("tex.pesticides_biocides", "tex",
     "Textile / cuir : pesticides, biocides, polluants organiques persistants",
     "المنسوجات والجلود: المبيدات والمبيدات الحيوية",
     [rf"{_TEX}.{{0,250}}{_TEX_PEST}", rf"{_TEX_PEST}.{{0,250}}{_TEX}",
      r"coton biologique", r"organic cotton", r"\bgots\b", r"global organic textile"]),
    ("tex.secteur", "tex",
     "Textile & habillement — textes sectoriels (dont veille CETTEX)", "النسيج والملابس",
     [r"textiles?", r"habillement", r"\bconfection\b", r"\bcettex\b", r"cuirs? et chaussures?", r"bonneterie",
      r"filature", r"tissage", r"ennoblissement",
      "النسيج", "الملابس", "الاكساء", "الجلود والاحذيه", "المنسوجات"]),

    # --- Export UE : volet SECONDAIRE, filtré « concerne la Tunisie » ---
    ("exp.alertes_origine_tn", "export",
     "Alertes et textes UE mentionnant la Tunisie", "تنبيهات ونصوص أوروبية تخص تونس",
     []),  # attribué automatiquement (ORIGIN_TN), pas de motif propre
    ("exp.watchlist_ue", "export",
     "Watchlist UE pour les exportateurs tunisiens", "قائمة متابعة التشريعات الأوروبية",
     [r"deforestation", r"2023/1115", r"\beudr\b", r"packaging (and packaging )?waste", r"2025/40\b", r"\bppwr\b",
      r"2019/1793", r"increase of official controls", r"1007/2011", r"textile fibre", r"annex xvii",
      r"\bpfas\b", r"per- and polyfluoro", r"ecodesign", r"2024/1781", r"\bespr\b",
      r"396/2005", r"maximum residue levels?", r"1881/2006", r"2023/915", r"contaminants? in food",
      r"1333/2008", r"food additives?", r"1169/2011", r"food information to consumers", r"1935/2004",
      r"food contact", r"\b10/2011\b"]),
    ("exp.nouvelle_reglementation_ue", "export",
     "Nouvelles réglementations UE (adoptions, modifications, entrées en vigueur)", "تشريعات أوروبية جديدة",
     [r"commission (implementing |delegated )?regulation", r"\bnew (eu |european )?(rules?|regulation|law|limits?)\b",
      r"\beu (bans?|restricts?|limits?|approves?|adopts?|tightens?|sets?)\b", r"european commission (adopts?|proposes?|publishes?)",
      r"entry into force", r"enters? into force", r"comes? into force", r"transition(al)? period", r"official journal",
      r"\bmrls?\b", r"maximum (residue )?levels?", r"non-?renewal", r"withdrawal of approval", r"\brestriction\b",
      r"nouve(au|lle)s? (reglement|reglementation|regles?|limites?)", r"entree en vigueur", r"journal officiel de l'?union",
      r"(adopte|publie|modifie)e?s? .{0,40}(reglement|directive)", r"teneurs? maximales?",
      r"\blmrs?\b", r"interdiction (europeenne|dans l'?ue|de l'?ue)"]),
]


def _compile(pattern: str) -> re.Pattern:
    r"""Motif plié comme le texte (ئ → ي, أ → ا…) : un motif saisi avec hamza ou
    diacritiques trouve quand même le texte plié. Aucun motif n'utilise
    d'échappement majuscule (\D, \S, \W) : le passage en minuscules est sûr."""
    return re.compile(fold(pattern))


THEMES = [
    {"id": tid, "domain": dom, "label_fr": lfr, "label_ar": lar,
     "_patterns": [_compile(p) for p in pats]}
    for tid, dom, lfr, lar, pats in _THEMES_RAW
]
THEME_BY_ID = {t["id"]: t for t in THEMES}

# Sujets qui ne s'appliquent qu'au volet export (pas de tag sur les sources TN, et inversement)
EXPORT_THEMES = {t["id"] for t in THEMES if t["domain"] == "export"}

# ---------------------------------------------------------------------------
# Bruit (sources TN) : nominations, concours, foncier… jamais pertinent pour la veille QHSE
# ---------------------------------------------------------------------------

NOISE = _compile("|".join([
    r"\best nommee?\b", r"\bsont nommes\b", r"\bnomination\b", r"\best chargee? (des fonctions|de )", r"\bsont charges\b",
    r"delegation de signature", r"\bconcours\b", r"promotion au grade", r"a la retraite", r"cessation de fonctions",
    r"maintenue? en activite", r"liste (preliminaire|definitive) des", r"candidats? (admis|retenus)", r"recrutement",
    r"expropriation", r"utilite publique", r"appels? d'?offres?", r"consultation n", r"^test\d*$", r"titularisation",
    r"detachement", r"reamenagement foncier", r"terrains de parcours", r"delimitation", r"distraction",
    r"declassement", r"medaille", r"ordre (national|de la republique)", r"mis fin aux fonctions",
    r"classe exceptionnelle", r"est designee?\b", r"est dechargee?", r"tirage au sort", r"formation continue pour l'?acces",
    "مناظره", "انتداب", "تفويض في الامضاء", "طلب العروض", "التقاعد", r"سمي(ت)? (السيد|السيده)",
    r"تسميه (السيد|السيده)", r"قائمه (المترشحين|الناجحين)", "الانتزاع",
]))

# Bruit des ACTUALITÉS internationales (Horizon Scan) : procédures sans portée réglementaire nouvelle
NEWS_NOISE = _compile("|".join([
    r"commerce parallele", r"permis de commerce", r"plenary meeting", r"open for observers", r"call for (data|experts|tenders)",
    r"conclusions d'?evaluation", r"\bwebinar\b", r"\bpodcast\b", r"vacanc(y|ies)", r"stakeholder (meeting|event)",
    r"minutes of",
]))


def is_news_noise(folded: str) -> str | None:
    m = NEWS_NOISE.search(folded)
    return m.group(0) if m else None


# « Concerne la Tunisie » (volet export) : mention de la Tunisie dans l'alerte
ORIGIN_TN = re.compile(r"\btunisi(a|e|an|en|enne|ens|ennes)?\b|تونس")


def is_noise(folded: str) -> str | None:
    m = NOISE.search(folded)
    return m.group(0) if m else None


def mentions_tunisia(folded: str) -> bool:
    return bool(ORIGIN_TN.search(folded))


def tag_themes(folded: str, allowed_domains: set[str] | None = None) -> list[tuple[str, str]]:
    """Retourne [(id_sujet, motif)] — motif = extrait déclencheur, pour l'affichage (F13)."""
    out = []
    for t in THEMES:
        if allowed_domains is not None and t["domain"] not in allowed_domains:
            continue
        for p in t["_patterns"]:
            m = p.search(folded)
            if m:
                out.append((t["id"], m.group(0)[:60]))
                break
    return out


def serialize() -> list[dict]:
    """Taxonomie exportée dans digest.json (l'app n'a aucune copie des règles)."""
    return [{k: v for k, v in t.items() if not k.startswith("_")} for t in THEMES]
