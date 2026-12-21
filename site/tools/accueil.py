# -*- coding: utf-8 -*-
"""Accueil généraliste (index.html), généré depuis le catalogue.
    python tools/accueil.py      (après fiches_produits.py et categories.py, avant build_articles.py et set_domain.py)
Le <head>, le héros (même <picture>), la section des vidéos, le bloc des guides (hconseils) et le pied de page viennent de la
page Augment (location-trottinette-electrique.html, l'ancien accueil) ; l'en-tête vient d'entete.py. Textes : textes_structure.ACCUEIL.
Sections : héros, encarts illustrés des catégories (nombre de modèles calculé), sélection courte (8 modèles au plus, au
moins un par catégorie, ordre du catalogue), vidéos (carrousel rempli par js/videos.js), guides, FAQ. Plus d'angle
« louer ou acheter » : la location est présentée sur la page Augment. Cartes, prix et nombres : catalogue et relevés,
jamais écrits ici. Aucun lien partenaire dans <main>."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, marques
from composants import carte_produit, image_carte, typo, url_page
import categories
from entete import remplacer as remplacer_entete, remplacer_pied
from gabarit import ecrire
from liens import absolutise
from textes_structure import ACCUEIL
from versions import remplacer_versions

SOURCE = 'location-trottinette-electrique.html'
TITRE = 'Trottinette électrique : bien choisir son modèle, comparatif et prix | Roulelibre'
MAX_SELECTION = 12
# Modèles Augment gardés dans la sélection de l'accueil (pas l'Agaru Ultra), intercalés entre les meilleures ventes.
AUGMENT_ACCUEIL = ['agaru-smart', 'circular-210-super', 'e-scooter-360']
# Encarts des catégories : (page de categories.py, libellé, image) ; le nombre de modèles vient du filtre de categories.PAGES.
# Images PROVISOIRES (lot F, en attendant les visuels dédiés) : photo du site ('photo', fichier de img/) ou photo de catalogue
# d'un modèle de la catégorie ('produit', slug ; repli sur le premier modèle de la catégorie si ce slug n'y est plus).
CATEGORIES_ACCUEIL = [('trottinettes/index.html', 'Trottinettes', ('photo', 'photo-quotidien-800.webp')),
                      ('velos-electriques/index.html', 'Vélos électriques', ('photo', 'produits/isinwheel-eb3-g3.webp')),
                      ('enfants/index.html', 'Enfants', ('produit', 'isinwheel-a12')),
                      ('scooters-electriques/index.html', 'Scooters électriques', ('photo', 'photo-360-ville-800.webp'))]
TYPES = (('trottinette', 'trottinettes'), ('velo', 'vélos électriques'), ('trottinette-enfant', 'véhicules pour enfant'),
         ('moto-enfant', 'véhicules pour enfant'), ('scooter', 'scooters électriques'))
SECURITE_ROUTIERE = 'https://www.securite-routiere.gouv.fr/reglementation-liee-aux-modes-de-deplacements/reglementation-des-edpm'
# Section Vidéos reprise de la page Augment (data-videos vide : toutes les vidéos), avec ce titre, sans surtitre.
TITRE_VIDEOS = 'Les essais en vidéo'


def esc(s):
    return html.escape(s, quote=True)


def extraire(src, motif):
    m = re.search(motif, src, re.S)
    if not m:
        raise ValueError('bloc introuvable dans %s : %s' % (SOURCE, motif))
    return m.group(0)


def noms_marques(produits):
    mq, noms = marques(), []
    for p in produits:
        if mq[p['marque']]['nom'] not in noms:
            noms.append(mq[p['marque']]['nom'])
    return noms[0] if len(noms) == 1 else ', '.join(noms[:-1]) + ' et ' + noms[-1]


def liste(mots):
    return mots[0] if len(mots) == 1 else ', '.join(mots[:-1]) + ' et ' + mots[-1]


def types_de(produits):
    """Types de véhicules présents, dans l'ordre de TYPES : ['trottinettes', 'vélos électriques', …]."""
    cats = {p['categorie'] for p in produits}
    out = []
    for c, lib in TYPES:
        if c in cats and lib not in out:
            out.append(lib)
    return out


def description(produits):
    types = types_de(produits)
    autres = ', %s' % liste(types[1:]) if len(types) > 1 else ''
    return 'Comparez les trottinettes électriques %s%s. Prix, autonomie et conseils pour choisir.' % (noms_marques(produits), autres)


def meilleures_ventes():
    """Classement « meilleures ventes » relevé chez chaque marchand (tools/data/meilleures_ventes.json), par marque."""
    import json
    d = json.load(io.open(S + 'tools/data/meilleures_ventes.json', encoding='utf-8'))
    return {k: v for k, v in d.items() if not k.startswith('_')}


def selection(produits, n=MAX_SELECTION):
    """Sélection de l'accueil (décision de l'éditeur, 21/12/2026) : les meilleures ventes des marchands, une marque après l'autre
    (rang 1 de chaque marque, puis rang 2…), avec les modèles Augment retenus (AUGMENT_ACCUEIL) intercalés tous les 4 modèles.
    Repli sur l'ordre du catalogue si le classement manque."""
    par_slug = {p['slug']: p for p in produits}
    rangs = [[par_slug[s] for s in liste if s in par_slug] for liste in meilleures_ventes().values()]
    ventes = [r[i] for i in range(max([len(r) for r in rangs] or [0])) for r in rangs if i < len(r)]
    augment = [par_slug[s] for s in AUGMENT_ACCUEIL if s in par_slug]
    choisis = []
    while len(choisis) < n and (ventes or augment):
        if augment and len(choisis) % 4 == 3 or not ventes:
            choisis.append(augment.pop(0))
        else:
            choisis.append(ventes.pop(0))
    for p in produits:
        if len(choisis) >= n:
            break
        if p not in choisis:
            choisis.append(p)
    return choisis[:n]


def tete(src, produits):
    """<head> et en-tête de la page Augment : titre, description, feuilles (home.css + article.css pour les cartes)."""
    head = src.split('<main id="contenu">', 1)[0]
    head = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', head, flags=re.S)
    # Préconnexions propres à la page Augment (augment.eco, lien partenaire) ; celle des miniatures YouTube reste (vidéos).
    head = re.sub(r'<link rel="preconnect" href="https://(www\.awin1\.com|augment\.eco)">\n', '', head)
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(TITRE), head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  lambda m: '<meta name="description" content="%s">' % esc(description(produits)), head, count=1)
    head = re.sub(r'(<link rel="stylesheet" href="css/home\.css\?v=[0-9a-z]+">)',
                  r'\1\n<link rel="stylesheet" href="css/article.css?v=0">', head, count=1)
    head = re.sub(r'\n\s*\n+</head>', '\n</head>', head)
    return absolutise(remplacer_versions(remplacer_entete(head, 'index.html')), '/')


def pied(src):
    """Pied de la page Augment, scripts compris : main.js et videos.js (carrousel des vidéos), avec leurs versions."""
    foot = src.split('</main>', 1)[1]
    if not re.search(r'<script src="js/videos\.js\?v=[0-9a-z]+" defer></script>', foot):
        raise ValueError('videos.js absent du pied de %s' % SOURCE)
    return absolutise(remplacer_pied(remplacer_versions(foot)), '/')


def heros(src):
    pic = extraire(src, r'<picture class="hero__pic">.*?</picture>')
    return '''<!-- ============================== HÉROS (même image que la page Augment) ============================== -->
  <section class="hero hero--accueil" aria-labelledby="hero-title">
    %s
    <div class="hero__scrim" aria-hidden="true"></div>
    <div class="wrap hero__inner">
      <div class="hero__copy">
        <h1 id="hero-title">Bien choisir sa <span class="hero__mark">trottinette électrique</span></h1>
        <p class="lead">%s</p>
        <div class="hero__ctas">
          <a class="btn btn--primary" href="/catalogue">Voir le catalogue</a>
        </div>
      </div>
    </div>
  </section>''' % (pic, typo(ACCUEIL['chapo']))


def image_categorie(image, modeles, chemin=None):
    """(src, largeur, hauteur, photo ?) de l'image d'un panneau : visuel dédié img/panneau-<catégorie>-v2.webp s'il existe, sinon photo du
    site ou photo de catalogue d'un modèle (provisoire)."""
    if chemin:
        dedie = 'panneau-%s-v2.webp' % url_page(chemin).strip('/')
        if os.path.exists(S + 'img/' + dedie):
            image = ('photo', dedie)
    genre, val = image
    if genre == 'photo':
        from PIL import Image
        with Image.open(S + 'img/' + val) as im:
            return '/img/' + val, im.size[0], im.size[1], True
    p = next((p for p in modeles if p['slug'] == val), modeles[0])
    src, w, h = image_carte(p)
    return src, w, h, False


def bande_categories(produits):
    """Encarts illustrés vers chaque catégorie qui a des modèles : image (provisoire), nom, nombre de modèles (calculé)."""
    filtres = {c: f for c, _, f in categories.PAGES}
    cartes = []
    for chemin, lib, image in CATEGORIES_ACCUEIL:
        modeles = [p for p in produits if filtres[chemin](p)]
        if not modeles:
            continue
        src, w, h, photo = image_categorie(image, modeles, chemin)
        cartes.append('<a class="cats__carte" href="%s"><span class="cats__img%s"><img src="%s" width="%d" height="%d" alt="" '
                      'loading="lazy" decoding="async"%s></span><span class="cats__corps"><span class="cats__nom">%s</span>'
                      '</span></a>'
                      % (url_page(chemin), '' if photo else ' cats__img--produit', esc(src), w, h,
                         ' referrerpolicy="no-referrer"' if src.startswith('http') else '', esc(lib)))
    return '''<!-- ============================== CATÉGORIES ==============================
       Images provisoires (accueil.CATEGORIES_ACCUEIL), à remplacer par les visuels dédiés. -->
  <section class="section cats" id="categories" aria-labelledby="cats-title">
    <div class="wrap">
      <h2 class="cats__titre" id="cats-title">Le catalogue par type de véhicule</h2>
      <div class="cats__grille">
        %s
      </div>
    </div>
  </section>''' % '\n        '.join(cartes)


FLECHE = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>')


def selections(produits):
    return '''<!-- ============================== NOS SÉLECTIONS ============================== -->
  <section class="section selection" id="selection" aria-labelledby="selection-title">
    <div class="wrap">
      <div class="section-head">
        <h2 id="selection-title">Les modèles comparés</h2>
        <p>Chaque carte mène à la fiche du modèle&nbsp;: caractéristiques du fabricant et prix relevé chez le marchand.</p>
      </div>
      <div class="defile" data-defile>
        <button class="defile__fleche defile__fleche--prec" type="button" data-defile-prec aria-label="Modèles précédents">%s</button>
        <div class="defile__piste" data-defile-piste>%s</div>
        <button class="defile__fleche defile__fleche--suiv" type="button" data-defile-suiv aria-label="Modèles suivants">%s</button>
      </div>
      <p class="selection__plus"><a class="btn btn--primary" href="/catalogue">Voir le catalogue</a></p>
    </div>
  </section>''' % (FLECHE % 'm15 18-6-6 6-6', ''.join(carte_produit(p) for p in selection(produits)), FLECHE % 'm9 18 6-6-6-6')


def videos(src):
    """Section Vidéos de la page Augment (carrousel, liste data-videos vide = toutes les vidéos de js/videos.js),
    sans surtitre et avec un titre sobre (TITRE_VIDEOS)."""
    bloc = absolutise(extraire(src, r'<section class="section section--ink videos" id="videos".*?</section>'), '/')
    bloc = re.sub(r'<div class="section-head">\s*<div>\s*<p class="eyebrow">.*?</p>\s*<h2 id="videos-title">.*?</h2>\s*</div>',
                  lambda m: '<div class="section-head">\n        <h2 id="videos-title">%s</h2>' % TITRE_VIDEOS, bloc, count=1, flags=re.S)
    if 'id="videos-title">%s<' % TITRE_VIDEOS not in bloc or not re.search(r'data-videos[ >]', bloc):
        raise ValueError('section des vidéos de %s : en-tête ou liste data-videos inattendus' % SOURCE)
    return '<!-- ============================== VIDÉOS (reprises de la page Augment) ============================== -->\n  ' + bloc


# Bloc des guides repris de la page Augment, sans l'angle « louer ou acheter » (réservé à la page Augment) : la carte du guide
# « louer ou acheter » y est remplacée par celle d'un guide qui vaut pour toutes les marques.
GUIDE_RETIRE = 'louer-ou-acheter-trottinette-electrique'
GUIDE_ACCUEIL = 'batterie-trottinette-electrique-duree-de-vie'
GUIDES_RETIRES_ACCUEIL = ['forfait-mobilites-durables-trottinette-electrique']
INTRO_GUIDES = ('Location ou achat, règles et assurance, impact sur la planète&nbsp;:',
                'Règles et assurance, batterie&nbsp;:')


def carte_guide(slug):
    """Carte hcard d'un guide, au format du bloc de la page Augment (titre, catégorie et image : articles_contenu)."""
    from articles_contenu import ARTICLES
    a = next(a for a in ARTICLES if a['slug'] == slug)
    nom = a['image'][0][5:] if a['image'][0].startswith('anim-') else a['image'][0]
    return ('<li class="hcard"><a href="/conseils/%s"><img src="/img/conseils/fixe-%s.svg" data-animation-src="/img/conseils/anim-%s.svg" '
            'width="800" height="533" alt="" loading="lazy" decoding="async"><span class="hcard__body"><span class="label hcard__cat">%s</span>'
            '<span class="hcard__t">%s</span></span></a></li>' % (slug, nom, nom, a['categorie'], a['h1']))


def conseils(src):
    bloc = absolutise(extraire(src, r'<section class="section section--white hconseils".*?</section>'), '/')
    carte = re.search(r'<li class="hcard"><a href="/conseils/%s">.*?</li>' % GUIDE_RETIRE, bloc, re.S)
    if carte:
        bloc = bloc.replace(carte.group(0), carte_guide(GUIDE_ACCUEIL), 1)
    # Deux guides seulement sur l'accueil (décision de l'éditeur, 21/12/2026) : GUIDES_RETIRES_ACCUEIL sortent du bloc.
    for slug in GUIDES_RETIRES_ACCUEIL:
        bloc = re.sub(r'<li class="hcard"><a href="/conseils/%s">.*?</li>' % slug, '', bloc, count=1, flags=re.S)
    bloc = bloc.replace('class="hcards"', 'class="hcards hcards--2"', 1)
    bloc = bloc.replace(*INTRO_GUIDES)
    return '<!-- ============================== GUIDES (repris de la page Augment) ============================== -->\n  ' + bloc


def faq():
    items = ''.join('''
        <details class="hfaq__item">
          <summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary>
          <p class="hfaq__a">%s</p>
        </details>''' % (typo(q), typo(r)) for q, r in ACCUEIL['faq'])
    return '''<!-- ============================== FAQ ==============================
       Textes : textes_structure.ACCUEIL['faq']. Reprises en JSON-LD (FAQPage) par set_domain.py. -->
  <section class="section hfaq hfaq--centre" id="faq" aria-labelledby="faq-title">
    <div class="wrap hfaq__grid">
      <div class="hfaq__head">
        <p class="hfaq__surtitre">FAQ</p>
        <h2 id="faq-title">Trottinette électrique&nbsp;: vos questions</h2>
      </div>
      <div class="hfaq__list">%s
        <p class="hfaq__src">Sources&nbsp;: règles des engins de déplacement personnels motorisés sur <a href="%s" rel="noopener" target="_blank">securite-routiere.gouv.fr</a>, prix et conditions sur les sites des marchands. <a href="/a-propos">Notre méthode</a>.</p>
      </div>
    </div>
  </section>''' % (items, SECURITE_ROUTIERE)


def generer(dossier=S):
    produits = charger()
    src = io.open(S + SOURCE, encoding='utf-8').read()
    main = '<main id="contenu">\n\n  %s\n</main>' % '\n\n  '.join(
        [heros(src), bande_categories(produits), selections(produits), videos(src), conseils(src), faq()])
    ecrire(dossier, 'index.html', tete(src, produits), main, pied(src))


if __name__ == '__main__':
    generer()
