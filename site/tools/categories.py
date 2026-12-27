# -*- coding: utf-8 -*-
"""Pages de catégories par type de véhicule et page de marque, générées depuis le catalogue :
    /trottinettes (trottinettes adultes : cartes Urbaines / Tout-terrain ; tableau comparatif désactivé, voir AFFICHER_TABLEAU), /trottinettes/urbaines,
    /trottinettes/tout-terrain, /velos-electriques, /enfants (trottinettes et motos pour enfant), /scooters-electriques,
    /marques/isinwheel et /marques/elekwheels (tous les modèles de la marque, groupés par type, ancre #modeles, filtres par type dans la page).
    python tools/categories.py      (après pages_produits.py, avant fiches_produits.py : les fils d'Ariane des fiches lient les catégories)
Textes : textes_structure.py (bruts, typographie par composants.typo). Produits, prix et caractéristiques : catalogue et relevés.
Une catégorie sans produit n'est pas générée."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, offre, lien_partenaire, marques, url_fiche, url_avis
from composants import prix_html, carte_produit, typo, valeur_spec, url_page, voie_privee, vignette_produit
from gabarit import gabarit, ecrire
from textes_structure import CATEGORIES, ISINWHEEL, ELEKWHEELS, FIIDO, ENGWE, ISCOOTER, CATALOGUE, COMPARATIFS
from textes_criteres import TEXTES_CRITERES, REPERES, GUIDES_CRITERES

ISIN = 'marques/isinwheel.html'
ELEK = 'marques/elekwheels.html'
FIID = 'marques/fiido.html'
ENGW = 'marques/engwe.html'
ISCO = 'marques/iscooter.html'
PAGES_MARQUE = {ISIN: 'isinwheel', ELEK: 'elekwheels', FIID: 'fiido', ENGW: 'engwe', ISCO: 'iscooter'}     # page de marque -> clé de marques.json
CAT = 'catalogue.html'          # /catalogue : tous les modèles, toutes marques, avec filtres (lot G, bouton de l'accueil)
# (chemin, libellé court : pastille et fil d'Ariane, filtre)
ENFANTS = ('trottinette-enfant', 'moto-enfant')
PAGES = [
    (CAT, 'Catalogue', lambda p: True),
    ('trottinettes/index.html', 'Toutes les trottinettes', lambda p: p['categorie'] == 'trottinette'),
    ('trottinettes/urbaines.html', 'Urbaines', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'urbaine'),
    ('trottinettes/tout-terrain.html', 'Tout-terrain', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'tout-terrain'),
    ('velos-electriques/index.html', 'Vélos électriques', lambda p: p['categorie'] == 'velo'),
    ('enfants/index.html', 'Enfants', lambda p: p['categorie'] in ENFANTS),
    ('scooters-electriques/index.html', 'Scooters électriques', lambda p: p['categorie'] == 'scooter'),
    (ISIN, 'isinwheel', lambda p: p['marque'] == 'isinwheel'),
    (ELEK, 'Elekwheels', lambda p: p['marque'] == 'elekwheels'),
    (FIID, 'Fiido', lambda p: p['marque'] == 'fiido'),
    (ENGW, 'Engwe', lambda p: p['marque'] == 'engwe'),
    (ISCO, 'iScooter', lambda p: p['marque'] == 'iscooter'),
    ('comparatif-trottinettes.html', 'Comparatif des trottinettes', lambda p: p['categorie'] in ('trottinette', 'scooter')),
    ('comparatif-velos.html', 'Comparatif des vélos', lambda p: p['categorie'] == 'velo'),
]


def nombre_spec(p, k):
    v = (p.get('specs', {}).get(k) or {}).get('valeur')
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def moteurs(p):
    """Nombre de moteurs : 2 si la fiche annonce « 2 × … W », sinon 1."""
    return 2 if re.match(r'\s*2\s*[×x]', str((p.get('specs', {}).get('moteur') or {}).get('valeur', ''))) else 1


def puissance(p):
    """Puissance la plus élevée annoncée (nominale ou en crête, deux moteurs comptés), en W ; None si la fiche n'en donne pas."""
    s = str((p.get('specs', {}).get('moteur') or {}).get('valeur', ''))
    w = [int(re.sub(r'\D', '', x)) for x in re.findall(r'(\d{1,3}(?:[\s  ]\d{3})+|\d+)\s*W', s)]
    if not w:
        return None
    return max([w[0] * moteurs(p)] + w[1:])


def pouces(p):
    """Diamètre des pneus en pouces (premier chiffre suivi de « × » ou de « pouces »), None si inconnu."""
    m = re.search(r'(\d+(?:,\d+)?)\s*(?:×|pouces)', str((p.get('specs', {}).get('pneus') or {}).get('valeur', '')))
    return float(m.group(1).replace(',', '.')) if m else None


def gros_pneus(p):
    return bool(re.search(r'×\s*4(?:,\d+)?\s*pouces', str((p.get('specs', {}).get('pneus') or {}).get('valeur', ''))))


def _au_moins(p, k, seuil):
    v = nombre_spec(p, k)
    return v is not None and v >= seuil


def _au_plus(p, k, seuil):
    v = nombre_spec(p, k)
    return v is not None and v <= seuil


def corpus(p):
    """Texte de la fiche du catalogue lu pour les critères « par mots » (freins, suspensions, pliage, siège…) : description, points forts,
    puis freins, suspensions et pneus des caractéristiques. Un critère n'est vrai que si la fiche le dit."""
    s = [p.get('description') or ''] + list(p.get('points_forts') or [])
    for k, lib in (('freins', 'Freins'), ('suspensions', 'Suspensions'), ('pneus', 'Pneus')):
        v = (p.get('specs', {}).get(k) or {}).get('valeur')
        if v:
            s.append('%s : %s' % (lib, v))
    return ' ¦ '.join(s)


def _mots(p, motif):
    return bool(re.search(motif, corpus(p), re.I))


def prix_achat(p):
    """Prix d'achat relevé chez le marchand, en centimes ; None sans prix d'achat (abonnement seul, prix inconnu)."""
    o = offre(p)
    return o.get('achat') if o else None


def _prix_max(p, euros):
    c = prix_achat(p)
    return c is not None and c <= euros * 100


def indice_eau(p):
    """Second chiffre de l'indice IP annoncé (IPX4 -> 4, IP54 -> 4) ; 0 sans indice."""
    m = re.search(r'IP[0-9X]([0-9])', str((p.get('specs', {}).get('etancheite') or {}).get('valeur', '')))
    return int(m.group(1)) if m else 0


TROTT = lambda p: p['categorie'] == 'trottinette'
VELO = lambda p: p['categorie'] == 'velo'
ENF = lambda p: p['categorie'] in ENFANTS
T, V, E = 'trottinettes/index.html', 'velos-electriques/index.html', 'enfants/index.html'
# Pages par critère (lot N, chantier 2) : (chemin, libellé court, filtre, page parente). Seuils sur les valeurs des fabricants (catalogue) ou
# sur ce que dit la fiche (corpus) ; un modèle sans la donnée n'y figure pas. Textes : textes_criteres.TEXTES_CRITERES. Une page n'est
# générée qu'avec MIN_CRITERE modèles ou plus. Libellés et mots-clés : suggestions de recherche de Google (21/12/2026).
CRITERES = [
    ('trottinettes/puissantes.html', '1000 W et plus', lambda p: TROTT(p) and (puissance(p) or 0) >= 1000, T),
    ('trottinettes/double-moteur.html', 'Double moteur', lambda p: TROTT(p) and moteurs(p) == 2, T),
    ('trottinettes/double-suspension.html', 'Double suspension',
     lambda p: TROTT(p) and _mots(p, r"double suspension|suspensions?[^¦]{0,50}?(?:avant et (?:à l.)?arri[èe]re|l.avant et (?:à )?l.arri[èe]re)|suspension int[ée]grale"), T),
    ('trottinettes/freins-disque.html', 'Freins à disque',
     lambda p: TROTT(p) and _mots(p, r"disques?[^¦]{0,60}?(?:avant et (?:à l.)?arri[èe]re|l.avant et (?:à )?l.arri[èe]re)"), T),
    ('trottinettes/freins-hydrauliques.html', 'Freins hydrauliques', lambda p: TROTT(p) and _mots(p, r"disques? hydrauliques?"), T),
    ('trottinettes/pneus-tubeless.html', 'Pneus tubeless', lambda p: TROTT(p) and _mots(p, r"tubeless"), T),
    ('trottinettes/grosses-roues.html', 'Grosses roues', lambda p: TROTT(p) and (pouces(p) or 0) >= 11, T),
    ('trottinettes/etanches.html', 'Étanches', lambda p: TROTT(p) and indice_eau(p) >= 4, T),
    ('trottinettes/pliables.html', 'Pliables', lambda p: TROTT(p) and bool(re.search(r'pliable|pliant', p.get('description') or '', re.I)), T),
    ('trottinettes/legeres.html', 'Légères', lambda p: TROTT(p) and _au_plus(p, 'poids', 17), T),
    ('trottinettes/grande-autonomie.html', 'Grande autonomie', lambda p: TROTT(p) and _au_moins(p, 'autonomie', 60), T),
    ('trottinettes/charge-120-kg.html', '120 kg et plus', lambda p: TROTT(p) and _au_moins(p, 'charge_max', 120), T),
    ('trottinettes/charge-150-kg.html', '150 kg et plus', lambda p: TROTT(p) and _au_moins(p, 'charge_max', 150), T),
    ('trottinettes/25-kmh.html', '25 km/h', lambda p: TROTT(p) and _au_plus(p, 'vitesse_max', 25), T),
    ('trottinettes/45-kmh.html', '45 km/h et plus', lambda p: TROTT(p) and _au_moins(p, 'vitesse_max', 45), T),
    ('trottinettes/moins-de-300-euros.html', 'Moins de 300 €', lambda p: TROTT(p) and _prix_max(p, 300), T),
    ('trottinettes/moins-de-500-euros.html', 'Moins de 500 €', lambda p: TROTT(p) and _prix_max(p, 500), T),
    ('trottinettes/avec-siege.html', 'Avec siège',
     lambda p: p['categorie'] in ('trottinette', 'scooter') and _mots(p, r"si[èe]ge|assise|selle"), T),
    ('velos-electriques/gros-pneus.html', 'Gros pneus', lambda p: VELO(p) and gros_pneus(p), V),
    ('velos-electriques/avec-suspension.html', 'Avec suspension', lambda p: VELO(p) and _mots(p, r"suspension|suspendue"), V),
    ('velos-electriques/suspension-integrale.html', 'Suspension intégrale', lambda p: VELO(p) and _mots(p, r"suspension int[ée]grale"), V),
    ('velos-electriques/freins-hydrauliques.html', 'Freins hydrauliques',
     lambda p: VELO(p) and _mots(p, r"disques? hydrauliques?|freins? hydrauliques?"), V),
    ('velos-electriques/pliables.html', 'Pliables', lambda p: VELO(p) and bool(re.search(r'pliable|pliant', p.get('description') or '', re.I)), V),
    ('velos-electriques/grande-autonomie.html', 'Grande autonomie', lambda p: VELO(p) and _au_moins(p, 'autonomie', 80), V),
    ('velos-electriques/charge-150-kg.html', '150 kg et plus', lambda p: VELO(p) and _au_moins(p, 'charge_max', 150), V),
    ('velos-electriques/moins-de-700-euros.html', 'Moins de 700 €', lambda p: VELO(p) and _prix_max(p, 700), V),
    ('enfants/trottinettes.html', 'Trottinettes', lambda p: p['categorie'] == 'trottinette-enfant', E),
    ('enfants/motos-electriques.html', 'Motos', lambda p: p['categorie'] == 'moto-enfant', E),
    ('enfants/des-3-ans.html', 'Dès 3 ans', lambda p: ENF(p) and _au_plus(p, 'age_min', 3), E),
    ('enfants/des-6-ans.html', 'Dès 6 ans', lambda p: ENF(p) and _au_plus(p, 'age_min', 6), E),
]
MIN_CRITERE = 2
PARENT_CRITERE = {c: parent for c, _, _, parent in CRITERES}
PAGES += [(c, lib, f) for c, lib, f, _ in CRITERES]
# Pages qui affichent la rangée « par critère » de leur famille, en bas de page (en plus des pages par critère elles-mêmes).
RANGEE_CRITERES = {T: T, 'trottinettes/urbaines.html': T, 'trottinettes/tout-terrain.html': T, V: V, E: E}
RANGEE_CRITERES.update(PARENT_CRITERE)
TITRE_RANGEE = {T: 'Trottinettes électriques par critère', V: 'Vélos électriques par critère', E: 'Électrique pour enfant par critère'}
# Dossier de la page -> famille (image de bannière img/banniere-<famille>.webp) et page parente du fil d'Ariane.
FAMILLE = {'trottinettes': 'trottinettes', 'velos-electriques': 'velos', 'enfants': 'enfants', 'scooters-electriques': 'scooters'}
PARENTS_FIL = {'trottinettes': ('Trottinettes', '/trottinettes'), 'velos-electriques': ('Vélos électriques', '/velos-electriques'),
               'enfants': ('Enfants', '/enfants'), 'scooters-electriques': ('Scooters électriques', '/scooters-electriques')}
COMPARATIF = {    # page -> colonnes du tableau (clé de spec, libellé)
    'comparatif-trottinettes.html': (('vitesse_max', 'Vitesse'), ('autonomie', 'Autonomie'), ('poids', 'Poids'), ('charge_max', 'Charge max'),
                                     ('moteur', 'Moteur'), ('batterie', 'Batterie'), ('garantie', 'Garantie')),
    'comparatif-velos.html': (('vitesse_max', 'Vitesse'), ('autonomie', 'Autonomie'), ('poids', 'Poids'), ('charge_max', 'Charge max'),
                              ('moteur', 'Moteur'), ('batterie', 'Batterie'), ('pneus', 'Pneus'), ('garantie', 'Garantie')),
}
# Cartes groupées sous des intertitres : (identifiant, intertitre, filtre). Les autres pages : une seule grille.
GROUPES = {
    'trottinettes/index.html': [('urbaine', 'Urbaines', lambda p: p['usage'] == 'urbaine'),
                                ('tout-terrain', 'Tout-terrain', lambda p: p['usage'] == 'tout-terrain')],
    'enfants/index.html': [('trottinette-enfant', 'Trottinettes électriques pour enfant', lambda p: p['categorie'] == 'trottinette-enfant'),
                           ('moto-enfant', 'Motos électriques pour enfant', lambda p: p['categorie'] == 'moto-enfant')],
    CAT: [('urbaine', 'Trottinettes urbaines', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'urbaine'),
          ('tout-terrain', 'Trottinettes tout-terrain', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'tout-terrain'),
          ('scooter', 'Scooters électriques', lambda p: p['categorie'] == 'scooter'),
          ('velo', 'Vélos électriques', lambda p: p['categorie'] == 'velo'),
          ('trottinette-enfant', 'Trottinettes électriques pour enfant', lambda p: p['categorie'] == 'trottinette-enfant'),
          ('moto-enfant', 'Motos électriques pour enfant', lambda p: p['categorie'] == 'moto-enfant')],
    ISIN: [('urbaine', 'Trottinettes urbaines', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'urbaine'),
           ('tout-terrain', 'Trottinettes tout-terrain', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'tout-terrain'),
           ('velo', 'Vélos électriques', lambda p: p['categorie'] == 'velo'),
           ('trottinette-enfant', 'Trottinettes électriques pour enfant', lambda p: p['categorie'] == 'trottinette-enfant'),
           ('moto-enfant', 'Motos électriques pour enfant', lambda p: p['categorie'] == 'moto-enfant'),
           ('scooter', 'Scooters électriques', lambda p: p['categorie'] == 'scooter')],
}
GROUPES[ELEK] = [('velo-ville', 'Vélos de ville', lambda p: p['categorie'] == 'velo' and p.get('usage') == 'urbaine'),
                 ('velo-gros-pneus', 'Vélos à gros pneus', lambda p: p['categorie'] == 'velo' and p.get('usage') == 'tout-terrain')]
GROUPES[FIID] = GROUPES[ELEK]
GROUPES[ENGW] = GROUPES[ELEK] + [('urbaine', 'Trottinettes urbaines', lambda p: p['categorie'] == 'trottinette')]
GROUPES[ISCO] = GROUPES[ISIN]
REG = 'conseils/trottinette-electrique-assurance-reglementation.html'
GUIDES = {
    'comparatif-trottinettes.html': [], 'comparatif-velos.html': [],
    CAT: [REG],
    'trottinettes/index.html': [REG],
    'velos-electriques/index.html': [],
    'enfants/index.html': [REG],
    'trottinettes/urbaines.html': [REG],
    'trottinettes/tout-terrain.html': [REG],
    'scooters-electriques/index.html': ['conseils/scooter-electrique-pliable-45-km-h.html',
                                        'conseils/trottinette-ou-scooter-electrique-choisir.html', REG],
    ISIN: [REG],
    ELEK: [],
    FIID: [],
    ENGW: [],
    ISCO: [],
}
# Liens posés dans le texte d'aide au choix là où il renvoie à une autre page :
# (passage exact du texte, ancre du lien dans ce passage, page visée)
LIENS_TEXTE = {
    'trottinettes/index.html': [('voir les trottinettes urbaines', 'les trottinettes urbaines', 'trottinettes/urbaines.html'),
                                ('une trottinette tout-terrain se juge', 'une trottinette tout-terrain', 'trottinettes/tout-terrain.html')],
    'trottinettes/tout-terrain.html': [('une trottinette urbaine sera', 'une trottinette urbaine', 'trottinettes/urbaines.html')],
}
# Tableau comparatif de /trottinettes : masqué au lot F (à redessiner). Passer à True pour le réafficher.
AFFICHER_TABLEAU = False
COLONNES = (('vitesse_max', 'Vitesse'), ('autonomie', 'Autonomie'), ('poids', 'Poids'), ('garantie', 'Garantie'))
SEP = '<span aria-hidden="true">/</span>'


def esc(s):
    return html.escape(s, quote=True)


def cle(chemin):
    """Clé de textes_structure.CATEGORIES : 'trottinettes/index.html' -> 'trottinettes', 'trottinettes/urbaines.html' -> 'urbaines'."""
    return url_page(chemin).rsplit('/', 1)[1]


def textes(chemin):
    if chemin in TEXTES_CRITERES:
        return dict(TEXTES_CRITERES[chemin], puces=[])
    return {ISIN: ISINWHEEL, ELEK: ELEKWHEELS, FIID: FIIDO, ENGW: ENGWE, ISCO: ISCOOTER, CAT: CATALOGUE}.get(chemin) or COMPARATIFS.get(cle(chemin)) or CATEGORIES[cle(chemin)]


def fil(chemin, libelle):
    morceaux = ['<a href="/">Accueil</a>']
    dossier = chemin.split('/')[0]
    if '/' in chemin and not chemin.endswith('/index.html') and dossier in PARENTS_FIL:
        nom, href = PARENTS_FIL[dossier]
        morceaux += ['<a href="%s">%s</a>' % (href, nom), '<span aria-current="page">%s</span>' % esc(libelle)]
    else:
        morceaux.append('<span aria-current="page">%s</span>' % esc({'trottinettes/index.html': 'Trottinettes'}.get(chemin, libelle)))
    return '<nav class="art__crumbs" aria-label="Fil d’Ariane">%s</nav>' % SEP.join(morceaux)


def filtres(chemin, generees):
    liens = ''.join('<li><a href="%s"%s>%s</a></li>' % (url_page(c), ' aria-current="page"' if c == chemin else '', esc(lib))
                    for c, lib, _ in PAGES if c not in FILTRABLES and c not in COMPARATIF and c not in PARENT_CRITERE and c in generees)
    return '<nav class="cat__filtres" aria-label="Filtrer le catalogue"><ul>%s</ul></nav>' % liens


def banniere(chemin, t):
    """Bandeau d'en-tête des catégories : le titre (h1) et le chapô au centre, sur la photo de la famille (img/banniere-<famille>.webp,
    16:9, recadrée sur la bande centrale) ou, tant qu'elle manque, sur un fond sombre dégradé. Remplace l'ancien en-tête sans image."""
    fam = 'catalogue' if chemin == CAT else FAMILLE.get(chemin.split('/')[0], '')
    fichier = 'img/banniere-%s.webp' % fam
    image, classe = '', ' cat__banniere--sans-image'
    if fam and os.path.exists(S + fichier):
        from PIL import Image
        with Image.open(S + fichier) as im:
            w, h = im.size
        image = ('<img class="cat__banniere-img" src="/%s" width="%d" height="%d" alt="" fetchpriority="high" decoding="async">' % (fichier, w, h))
        classe = ''
    return ('<header class="cat__banniere%s">%s<div class="cat__banniere-texte"><h1>%s</h1><p class="art__chapo">%s</p></div></header>'
            % (classe, image, typo(t['h1']), typo(t['chapo'])))


def rangee_criteres(chemin, generees):
    """Pastilles des pages par critère de la famille (trottinettes, vélos, enfants), EN BAS de la page (décision de l'éditeur) ;
    sur une page par critère, les autres critères de la famille, la page en cours allumée. Libellés longs (mots-clés) : textes_criteres."""
    famille = RANGEE_CRITERES.get(chemin)
    liens = [(c, TEXTES_CRITERES[c]['ancre']) for c, _, _, parent in CRITERES if parent == famille and c in generees]
    if not famille or not liens:
        return ''
    return ('<section class="cat__bloc cat__criteres" aria-labelledby="criteres-t"><h2 id="criteres-t">%s</h2><ul>%s</ul></section>'
            % (typo(TITRE_RANGEE[famille]), ''.join('<li><a href="%s"%s>%s</a></li>'
                                                     % (url_page(c), ' aria-current="page"' if c == chemin else '', typo(lib)) for c, lib in liens)))


def eur(c):
    """Centimes -> « 398,99 € » (espace insécable) ; sans décimales quand le prix est rond."""
    return ('%d' % (c // 100) if c % 100 == 0 else '%d,%02d' % (c // 100, c % 100)) + '&nbsp;€'


def chiffres_critere(produits):
    """Bloc « en chiffres » d'une page par critère : fourchettes de prix, d'autonomie, de poids… calculées sur les modèles de la page, et
    les modèles qui ressortent. Chaque page a ainsi ses propres chiffres ; rien n'est écrit à la main."""
    def f(x):
        return ('%g' % x).replace('.', ',')

    def plage(vals, unite, fmt=f):
        v = sorted(set(vals))
        if not v:
            return None
        return ('%s&nbsp;%s' % (fmt(v[0]), unite)) if len(v) == 1 else 'de %s à %s&nbsp;%s' % (fmt(v[0]), fmt(v[-1]), unite)
    prix = [(prix_achat(p), p) for p in produits if prix_achat(p)]
    lignes = [('Prix d’achat relevés', None if not prix else ('de %s à %s' % (eur(min(c for c, _ in prix)), eur(max(c for c, _ in prix)))
                                                               if min(c for c, _ in prix) != max(c for c, _ in prix) else eur(prix[0][0]))),
              ('Autonomie annoncée', plage([nombre_spec(p, 'autonomie') for p in produits if nombre_spec(p, 'autonomie')], 'km')),
              ('Poids', plage([nombre_spec(p, 'poids') for p in produits if nombre_spec(p, 'poids')], 'kg')),
              ('Vitesse maximale', plage([nombre_spec(p, 'vitesse_max') for p in produits if nombre_spec(p, 'vitesse_max')], 'km/h')),
              ('Charge maximale', plage([nombre_spec(p, 'charge_max') for p in produits if nombre_spec(p, 'charge_max')], 'kg'))]
    lignes = [(k, v) for k, v in lignes if v]
    if len(produits) < MIN_CRITERE or not lignes:
        return ''
    liste = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in lignes)
    faits = []
    if prix:
        c, p = min(prix, key=lambda x: x[0])
        faits.append('Le moins cher : <a href="%s">%s</a> (%s).' % (url_fiche(p), esc(p['nom']), eur(c)))
    aut = [(nombre_spec(p, 'autonomie'), p) for p in produits if nombre_spec(p, 'autonomie')]
    if len(aut) > 1:
        v, p = max(aut, key=lambda x: x[0])
        faits.append('La plus grande autonomie annoncée : <a href="%s">%s</a> (%s&nbsp;km).' % (url_fiche(p), esc(p['nom']), f(v)))
    leg = [(nombre_spec(p, 'poids'), p) for p in produits if nombre_spec(p, 'poids')]
    if len(leg) > 1:
        v, p = min(leg, key=lambda x: x[0])
        faits.append('Le plus léger : <a href="%s">%s</a> (%s&nbsp;kg).' % (url_fiche(p), esc(p['nom']), f(v)))
    return ('<section class="cat__bloc cat__chiffres" aria-labelledby="chiffres-t"><h2 id="chiffres-t">Ces %d modèles en chiffres</h2>'
            '<dl class="cat__chiffres-liste">%s</dl><p class="cat__chiffres-note">%s Caractéristiques annoncées par les fabricants ; prix relevés chez les marchands.</p></section>'
            % (len(produits), liste, " ".join(faits)))


def compte_critere(produits):
    """Ligne sous l'en-tête d'une page par critère : nombre de modèles et marques, d'après les fiches des fabricants."""
    noms = []
    for p in produits:
        n = marques()[p['marque']]['nom']
        if n not in noms:
            noms.append(n)
    mq = noms[0] if len(noms) == 1 else ', '.join(noms[:-1]) + ' et ' + noms[-1]
    return '<p class="cat__compte">%d modèles %s, selon les caractéristiques annoncées par les fabricants.</p>' % (len(produits), esc(mq))


def chiffres_reperes(tous):
    """Chiffres calculés pour les repères ({poids_min}…) depuis le catalogue."""
    def borne(f, k, fn):
        v = [nombre_spec(p, k) for p in tous if f(p) and nombre_spec(p, k) is not None]
        return ('%g' % fn(v)).replace('.', ',') if v else '?'
    return {'poids_min': borne(TROTT, 'poids', min), 'poids_max': borne(TROTT, 'poids', max),
            'poids_velo_min': borne(VELO, 'poids', min), 'poids_velo_max': borne(VELO, 'poids', max),
            'autonomie_velo_max': borne(VELO, 'autonomie', max)}


def reperes(chemin, generees, tous):
    """Repères éditoriaux en texte courant (chantier 3) : une question en intertitre, une réponse avec des liens vers les pages par critère."""
    r = REPERES.get(chemin)
    if not r:
        return ''
    ch = chiffres_reperes(tous)

    def lien(m):
        ancre, cible = m.group(1), m.group(2)
        ok = cible in generees or (not cible.startswith(('trottinettes/', 'velos-electriques/')) and os.path.exists(S + cible))
        return '<a href="%s">%s</a>' % (url_page(cible), ancre) if ok else ancre
    items = ''.join('<div class="cat__repere"><h3>%s</h3><p>%s</p></div>'
                    % (typo(q), re.sub(r'\[\[(.+?)\|(.+?)\]\]', lien, typo(a.format(**ch)))) for q, a in r['items'])
    return ('<section class="cat__bloc cat__reperes" aria-labelledby="reperes-t"><h2 id="reperes-t">%s</h2><div class="cat__reperes-grille">%s</div></section>'
            % (typo(r['titre']), items))


def case(p, k):
    if k not in p.get('specs', {}):
        return '—'
    v = valeur_spec(p['specs'][k])
    return v + '<span class="cat__voie">voie privée</span>' if k == 'vitesse_max' and voie_privee(p) else v


def tableau(produits):
    """Comparatif des trottinettes adultes, toutes marques : une ligne par modèle publié ; « — » quand le catalogue n'a pas la donnée.
    Non affiché tant que AFFICHER_TABLEAU vaut False ; jamais de date de relevé dans la légende (lot F)."""
    tete = ''.join('<th scope="col">%s</th>' % t for t in ('Modèle', 'Prix') + tuple(l for _, l in COLONNES))
    lignes = []
    for p in produits:
        prix = prix_html(p, offre(p)).replace('<p class="decision__prix">', '<span class="cat__prix">').replace('</p>', '</span>')
        cases = ''.join('<td>%s</td>' % case(p, k) for k, _ in COLONNES)
        lignes.append('<tr>\n            <th scope="row"><a href="%s">%s</a></th><td>%s</td>%s</tr>'
                      % (url_fiche(p), esc(p['nom']), prix, cases))
    return ('''<section class="cat__bloc" aria-labelledby="comparatif-t">
        <h2 id="comparatif-t">Le comparatif</h2>
        <div class="art-table-wrap"><table class="art-table cat__table">
          <caption>Prix relevés sur les sites des marchands ; caractéristiques annoncées par les fabricants. « —&nbsp;» : donnée absente de notre catalogue.</caption>
          <thead><tr>%s</tr></thead>
          <tbody>
          %s
          </tbody>
        </table></div>
      </section>''' % (tete, '\n          '.join(lignes)))


def grille(produits):
    """Grille de cartes ; 3 colonnes sur grand écran quand le nombre de modèles tombe juste par 3 et pas par 4 (3, 6, 9 :
    rangées pleines, comme la page Elekwheels)."""
    trois = len(produits) % 4 and not len(produits) % 3
    return '<div class="cat__grille%s">%s</div>' % (' cat__grille--3' if trois else '', ''.join(carte_produit(p) for p in produits))


# Filtres de la page de marque (boutons, filtrage dans la page par main.js) : (clé, libellé, groupes de GROUPES[ISIN] montrés).
# Sans JS, la barre reste masquée (attribut hidden) et tous les modèles restent visibles, groupés par catégorie.
FILTRES_MARQUE = [('urbaine', 'Trottinettes urbaines', ('urbaine',)), ('tout-terrain', 'Trottinettes tout-terrain', ('tout-terrain',)),
                  ('scooter', 'Scooters électriques', ('scooter',)), ('velo', 'Vélos électriques', ('velo',)),
                  ('enfants', 'Enfants', ('trottinette-enfant', 'moto-enfant')),
                  ('velo-ville', 'Vélos de ville', ('velo-ville',)), ('velo-gros-pneus', 'Vélos à gros pneus', ('velo-gros-pneus',))]
FILTRABLES = (CAT, ISIN, ELEK, FIID, ENGW, ISCO)        # pages à boutons de filtre (les autres : liens vers les pages de catégorie)


def filtre_de(groupe):
    """Clé de filtre d'un groupe de la page de marque ('moto-enfant' -> 'enfants'), ou le groupe lui-même s'il n'a pas de filtre."""
    return next((k for k, _, gs in FILTRES_MARQUE if groupe in gs), groupe)


def barre_filtres(groupes):
    """Boutons Tous + un par filtre qui a des modèles (aria-pressed), pilotant #modeles."""
    presents = {filtre_de(u) for u in groupes}
    if len(presents) < 2:                    # un seul type de véhicule (Elekwheels : vélos) : pas de barre
        return ''
    boutons = [('tous', 'Tous')] + [(k, lib) for k, lib, _ in FILTRES_MARQUE if k in presents]
    return ('<div class="cat__tri" role="group" aria-label="Filtrer les modèles" data-filtres aria-controls="modeles" hidden>%s</div>'
            % ''.join('<button class="cat__tri-btn" type="button" data-filtre="%s" aria-pressed="%s">%s</button>'
                      % (k, 'true' if k == 'tous' else 'false', esc(lib)) for k, lib in boutons))


def titre_groupe(u, lib, n):
    """Intertitre d'un groupe de modèles (Trottinettes urbaines…), en grand, avec le nombre de modèles (lot N)."""
    return '<h2 id="g-%s" class="cat__groupe">%s <span class="cat__groupe-n">%d modèle%s</span></h2>' % (u, lib, n, 's' if n > 1 else '')


def cartes(chemin, produits):
    """Cartes des modèles ; groupées sous des intertitres pour /trottinettes, /enfants et la page de marque (GROUPES).
    Page de marque : chaque groupe et chaque carte portent leur clé de filtre (data-filtre), précédés de la barre de filtres."""
    if chemin in FILTRABLES:
        blocs, groupes = [], []
        for u, lib, f in GROUPES[chemin]:
            g = [p for p in produits if f(p)]
            if not g:
                continue
            groupes.append(u)
            k = filtre_de(u)
            cartes_g = grille(g).replace('<article class="carte">', '<article class="carte" data-filtre="%s">' % k)
            blocs.append('<section class="cat__bloc" aria-labelledby="g-%s" data-filtre="%s">%s%s</section>'
                         % (u, k, titre_groupe(u, lib, len(g)), cartes_g))
        return '%s<div class="cat__modeles" id="modeles">%s</div>' % (barre_filtres(groupes), '\n      '.join(blocs))
    if chemin in GROUPES:
        return '\n      '.join('<section class="cat__bloc" aria-labelledby="g-%s">%s%s</section>' % (u, titre_groupe(u, lib, len(g)), grille(g))
                                for u, lib, f in GROUPES[chemin] for g in [[p for p in produits if f(p)]] if g)
    return '<section class="cat__bloc" aria-label="Modèles">%s</section>' % grille(produits)


def encart_scooters(generees):
    if 'scooters-electriques/index.html' not in generees:
        return ''
    t = CATEGORIES['scooters-electriques']
    return ('<aside class="cat__encart" aria-labelledby="scoot-t"><div><h2 id="scoot-t">%s</h2><p>%s</p></div>'
            '<a class="btn btn--ghost" href="/scooters-electriques">Voir les scooters électriques</a></aside>'
            % (typo(t['h1']), typo(t['chapo'])))


def puce(t):
    """Puce « Thème : texte » -> <li><strong>Thème</strong>&nbsp;: texte</li> (t déjà passé par typo)."""
    theme, sep, reste = t.partition('&nbsp;: ')
    return '<li><strong>%s</strong>&nbsp;: %s</li>' % (theme, reste) if sep and len(theme) < 40 else '<li>%s</li>' % t


def texte(chemin, generees):
    """Aide au choix : paragraphes éventuels puis puces (textes_structure), avec les liens de LIENS_TEXTE."""
    t = textes(chemin)
    paras, puces = [typo(x) for x in t['texte']], [typo(x) for x in t.get('puces', [])]
    for passage, ancre, cible in LIENS_TEXTE.get(chemin, []):
        if cible not in generees and not os.path.exists(S + cible):
            continue
        passage, ancre = typo(passage), typo(ancre)
        for liste in (paras, puces):
            i = next((i for i, x in enumerate(liste) if passage in x), None)
            if i is not None:
                liste[i] = liste[i].replace(passage, passage.replace(ancre, '<a href="%s">%s</a>' % (url_page(cible), ancre), 1), 1)
                break
        else:
            raise ValueError('passage « %s » introuvable dans le texte de %s' % (passage, chemin))
    return ('<section class="cat__bloc cat__texte" aria-labelledby="choix-t"><h2 id="choix-t">%s</h2>%s%s</section>'
            % ('À savoir avant de choisir' if chemin in PARENT_CRITERE else 'Comment choisir', ''.join('<p>%s</p>' % x for x in paras), '<ul class="cat__puces">%s</ul>' % ''.join(puce(x) for x in puces) if puces else ''))


def faq(chemin):
    if not textes(chemin)['faq']:
        return ''
    return ('<section class="art__faq cat__bloc" aria-labelledby="faq-t"><h2 id="faq-t">Questions fréquentes</h2>%s</section>'
            % ''.join('<details class="hfaq__item"><summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary>'
                      '<p class="hfaq__a">%s</p></details>' % (typo(q), typo(r)) for q, r in textes(chemin)['faq']))


def titre_guide(chemin):
    src = io.open(S + chemin, encoding='utf-8').read()
    return typo(html.unescape(re.search(r'<title>(.*?)</title>', src, re.S).group(1).strip()))


def voir_aussi(chemin, produits):
    guides = GUIDES_CRITERES.get(chemin, [REG] if chemin.startswith('trottinettes/') else []) if chemin in PARENT_CRITERE else GUIDES.get(chemin, [])
    liens = [(url_page(g), titre_guide(g)) for g in guides]
    if chemin in FILTRABLES:
        liens = [(url_avis(p), 'Notre avis : %s' % esc(p['nom'])) for p in produits if p.get('page')] + liens
    if not liens:
        return ''
    return ('<section class="cat__bloc cat__voir" aria-labelledby="voir-t"><h2 id="voir-t">Voir aussi</h2><ul>%s</ul></section>'
            % ''.join('<li><a href="%s">%s</a></li>' % l for l in liens))


def entete_marque(marque):
    """Bouton secondaire vers la racine du marchand (rel="sponsored"), sans note sur le financement : une seule mention
    dans le pied de page (lot D). Plus de puces sous le chapo (lot F) : le catalogue de la marque passe en premier."""
    mq = marques()[marque]
    racine = {'marque': marque, 'slug': marque, 'url_marchand': mq['vendeur']['url']}
    site = mq['vendeur']['url'].split('//', 1)[1].split('/', 1)[0].replace('www.', '')
    return '<div class="cat__marque">%s</div>' % (lien_partenaire(racine, 'Voir %s' % site, classe='btn btn--ghost'))


def prix_tri(p):
    o = offre(p)
    return (o['achat'] or (o['mensuel_min'] or 0) * 24) if o else 10 ** 9


def comparatif(chemin, produits):
    """Tableau comparatif d'un type de véhicule (lot J) : miniature et nom du modèle en première colonne (fixe au défilement),
    puis le prix et les caractéristiques du catalogue ; « — » quand la donnée manque ; du moins cher au plus cher."""
    colonnes = COMPARATIF[chemin]
    tete = ''.join('<th scope="col">%s</th>' % t for t in ('Modèle', 'Prix') + tuple(l for _, l in colonnes))
    lignes = []
    for p in sorted(produits, key=prix_tri):
        prix = prix_html(p, offre(p)).replace('<p class="decision__prix">', '<span class="cmp__prix">').replace('</p>', '</span>')
        cases = ''.join('<td>%s</td>' % case(p, k) for k, _ in colonnes)
        lignes.append('<tr><th scope="row"><a class="cmp__modele" href="%s"><img src="%s" width="64" height="64" alt="" loading="lazy">'
                      '<span>%s</span></a></th><td>%s</td>%s</tr>' % (url_fiche(p), esc(vignette_produit(p)), esc(p['nom']), prix, cases))
    return ('<section class="cat__bloc" aria-label="Comparatif"><div class="art-table-wrap cmp"><table class="art-table cmp__table">'
            '<caption class="sr-only">Comparatif des modèles du catalogue</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            '<p class="cmp__note">Caractéristiques annoncées par les fabricants ; « — » : donnée absente du catalogue.</p></section>'
            % (tete, ''.join(lignes)))


def page(chemin, libelle, produits, generees, tous, dossier=S):
    t = textes(chemin)
    head, foot = gabarit(chemin, t['titre'], t['chapo'])
    if chemin in COMPARATIF:
        main = '<main id="contenu">\n  <article class="cat cat--comparatif">\n    <div class="wrap">\n      %s\n' \
               '      <header class="cat__head"><h1>%s</h1><p class="art__chapo">%s</p></header>\n      %s\n    </div>\n  </article>\n</main>' \
               % (fil(chemin, libelle), typo(t['h1']), typo(t['chapo']), comparatif(chemin, produits))
        ecrire(dossier, chemin, head, main, foot)
        return
    blocs = [filtres(chemin, generees) if chemin not in FILTRABLES else '']
    if chemin in PARENT_CRITERE:
        blocs.append(compte_critere(produits))
    if chemin == 'trottinettes/index.html' and AFFICHER_TABLEAU:
        blocs.append(tableau(produits))
    blocs.append(cartes(chemin, produits))
    if chemin in PARENT_CRITERE:
        blocs.append(chiffres_critere(produits))
    if chemin == 'trottinettes/index.html':
        blocs.append(encart_scooters(generees))
    # Ordre du bas de page : repères ou texte, FAQ, rangée « par critère » (en bas, décision de l'éditeur), voir aussi.
    blocs += [reperes(chemin, generees, tous) if chemin in REPERES else
              texte(chemin, generees) if chemin not in FILTRABLES and (textes(chemin)['texte'] or textes(chemin).get('puces')) else '',
              faq(chemin), rangee_criteres(chemin, generees), voir_aussi(chemin, produits)]
    marque = PAGES_MARQUE.get(chemin)
    if marque:
        import pages_marque as M
        nb = {u: len([p for p in produits if f(p)]) for u, lib, f in GROUPES[chemin]}
        main = '''<main id="contenu">
  <article class="cat mq">
    <div class="wrap">
      %(fil)s
      %(hero)s
      %(univers)s
      %(campagne)s
      %(catalogue)s
      %(clients)s
      %(videos)s
      %(conditions)s
      %(fin)s
    </div>
  </article>
</main>''' % dict(fil=fil(chemin, libelle), hero=M.hero(marque, t, produits), univers=M.univers(t, nb), campagne=M.campagne(marque, t),
                  catalogue=cartes(chemin, produits), clients=M.clients(marque, produits), videos=M.videos(marque),
                  conditions=M.conditions(marque), fin=chr(10).join(b for b in (faq(chemin), voir_aussi(chemin, produits)) if b))
        ecrire(dossier, chemin, head, main, foot)
        return
    main = '''<main id="contenu">
  <article class="cat">
    <div class="wrap">
      %(fil)s
      %(banniere)s
      %(blocs)s
    </div>
  </article>
</main>''' % dict(fil=fil(chemin, libelle), banniere=banniere(chemin, t), blocs=(chr(10) + '      ').join(b for b in blocs if b))
    ecrire(dossier, chemin, head, main, foot)


ANCIENNES = ('trottinettes/a-louer.html', 'trottinettes/a-acheter.html')   # supprimées au lot D (jamais mises en ligne)


def generer(dossier=S):
    tous = charger()
    contenu = [(c, lib, [p for p in tous if f(p)]) for c, lib, f in PAGES]
    contenu = [(c, lib, prods if c not in PARENT_CRITERE or len(prods) >= MIN_CRITERE else []) for c, lib, prods in contenu]
    generees = {c for c, _, prods in contenu if prods}
    for c, lib, prods in contenu:
        if prods:
            page(c, lib, prods, generees, tous, dossier)
        else:
            print(c, 'vide : non générée')
            if c in PARENT_CRITERE and os.path.exists(dossier + c):
                os.remove(dossier + c)
    for c in ANCIENNES:
        if os.path.exists(dossier + c):
            os.remove(dossier + c)
            print(c, 'supprimée')
    return generees


if __name__ == '__main__':
    generer()
