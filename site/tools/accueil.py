# -*- coding: utf-8 -*-
"""Accueil généraliste (index.html), généré depuis le catalogue.
    python tools/accueil.py      (après fiches_produits.py et categories.py, avant build_articles.py et set_domain.py)
Le <head>, le héros (même <picture>), le bloc des guides (hconseils) et le pied de page viennent de la page Augment
(location-trottinette-electrique.html, l'ancien accueil) ; l'en-tête vient d'entete.py. Textes : textes_structure.ACCUEIL.
Sections : héros, bande des catégories (nombre de modèles calculé), sélection courte (8 modèles au plus, au moins un par
catégorie, ordre du catalogue), marques, guides, FAQ. Plus d'angle « louer ou acheter » : la location est présentée sur la
page Augment. Cartes, prix et nombres : catalogue et relevés, jamais écrits ici. Aucun lien partenaire dans <main>."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, marques
from composants import carte_produit, typo, url_page
import categories
from entete import remplacer as remplacer_entete, remplacer_pied
from gabarit import ecrire
from liens import absolutise
from textes_structure import ACCUEIL
from versions import remplacer_versions

SOURCE = 'location-trottinette-electrique.html'
TITRE = 'Trottinette électrique : bien choisir son modèle, comparatif et prix | Roulelibre'
MAX_SELECTION = 8
# Page de chaque marque et ce qu'elle propose ; None : la liste des types de véhicules est calculée depuis le catalogue.
MARQUES_PAGES = {
    'augment': ('location-trottinette-electrique.html', 'Location ou achat, réparations comprises en location'),
    'isinwheel': ('marques/isinwheel.html', None),
}
# Bande des catégories : (page de categories.py, libellé de la carte) ; le nombre de modèles vient du filtre de categories.PAGES.
CATEGORIES_ACCUEIL = [('trottinettes/index.html', 'Trottinettes'), ('velos-electriques/index.html', 'Vélos électriques'),
                      ('enfants/index.html', 'Enfants'), ('scooters-electriques/index.html', 'Scooters électriques')]
TYPES = (('trottinette', 'trottinettes'), ('velo', 'vélos électriques'), ('trottinette-enfant', 'véhicules pour enfant'),
         ('moto-enfant', 'véhicules pour enfant'), ('scooter', 'scooters électriques'))
SECURITE_ROUTIERE = 'https://www.securite-routiere.gouv.fr/reglementation-liee-aux-modes-de-deplacements/reglementation-des-edpm'
ARR = '<span class="arr" aria-hidden="true">→</span>'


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
    autres = ', ainsi que ' + liste(['les ' + t for t in types[1:]]) if len(types) > 1 else ''
    return ('Comparez les trottinettes électriques %s%s : prix relevés et datés, caractéristiques des fabricants.'
            % (noms_marques(produits), autres))


def selection(produits, n=MAX_SELECTION):
    """Sélection courte de l'accueil : le premier modèle de chaque catégorie, complétée dans l'ordre du catalogue
    jusqu'à n modèles, puis remise dans l'ordre du catalogue."""
    choisis = []
    for p in produits:
        if p['categorie'] not in {x['categorie'] for x in choisis}:
            choisis.append(p)
    for p in produits:
        if len(choisis) >= n:
            break
        if p not in choisis:
            choisis.append(p)
    return [p for p in produits if p in choisis][:n]


def tete(src, produits):
    """<head> et en-tête de la page Augment : titre, description, feuilles (home.css + article.css pour les cartes)."""
    head = src.split('<main id="contenu">', 1)[0]
    head = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', head, flags=re.S)
    # Préconnexions propres à la page Augment (augment.eco, vidéos, lien partenaire) : rien de tel sur l'accueil.
    head = re.sub(r'<link rel="preconnect" href="https://(www\.awin1\.com|augment\.eco|i\.ytimg\.com)">\n', '', head)
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(TITRE), head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  lambda m: '<meta name="description" content="%s">' % esc(description(produits)), head, count=1)
    head = re.sub(r'(<link rel="stylesheet" href="css/home\.css\?v=[0-9a-z]+">)',
                  r'\1\n<link rel="stylesheet" href="css/article.css?v=0">', head, count=1)
    head = re.sub(r'\n\s*\n+</head>', '\n</head>', head)
    return absolutise(remplacer_versions(remplacer_entete(head, 'index.html')), '/')


def pied(src):
    foot = src.split('</main>', 1)[1]
    foot = re.sub(r'<script src="js/videos\.js\?v=[0-9a-z]+" defer></script>\n', '', foot)   # pas de vidéo sur l'accueil
    return absolutise(remplacer_pied(remplacer_versions(foot)), '/')


def heros(src):
    pic = extraire(src, r'<picture class="hero__pic">.*?</picture>')
    return '''<!-- ============================== HÉROS (même image que la page Augment) ============================== -->
  <section class="hero hero--accueil" aria-labelledby="hero-title">
    %s
    <div class="hero__scrim" aria-hidden="true"></div>
    <div class="wrap hero__inner">
      <div class="hero__copy">
        <h1 id="hero-title">Bien choisir sa <span class="hero__mark">trottinette électrique</span>.</h1>
        <p class="lead">%s</p>
        <div class="hero__ctas">
          <a class="btn btn--primary" href="/trottinettes">Voir les trottinettes %s</a>
          <a class="btn btn--ghost" href="/velos-electriques">Vélos électriques</a>
        </div>
      </div>
    </div>
  </section>''' % (pic, typo(ACCUEIL['chapo']), ARR)


def bande_categories(produits):
    """Cartes-liens vers chaque catégorie qui a des modèles, avec leur nombre (calculé)."""
    filtres = {c: f for c, _, f in categories.PAGES}
    cartes = []
    for chemin, lib in CATEGORIES_ACCUEIL:
        n = len([p for p in produits if filtres[chemin](p)])
        if n:
            cartes.append('<a class="cats__carte" href="%s"><span class="cats__nom">%s</span>'
                          '<span class="cats__n">%d modèle%s</span><span class="cats__voir" aria-hidden="true">→</span></a>'
                          % (url_page(chemin), esc(lib), n, 's' if n > 1 else ''))
    return '''<!-- ============================== CATÉGORIES ============================== -->
  <section class="section cats" id="categories" aria-labelledby="cats-title">
    <div class="wrap">
      <h2 class="cats__titre" id="cats-title">Le catalogue par type de véhicule</h2>
      <div class="cats__grille">
        %s
      </div>
    </div>
  </section>''' % '\n        '.join(cartes)


def selections(produits):
    return '''<!-- ============================== NOS SÉLECTIONS ============================== -->
  <section class="section selection" id="selection" aria-labelledby="selection-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Nos sélections</p>
          <h2 id="selection-title">Les modèles comparés.</h2>
        </div>
        <p>Chaque carte mène à la fiche du modèle&nbsp;: caractéristiques du fabricant et prix daté.</p>
      </div>
      <div class="cat__grille">%s</div>
      <p class="selection__plus"><a class="btn btn--ghost" href="/trottinettes">Voir tout le catalogue %s</a></p>
    </div>
  </section>''' % (''.join(carte_produit(p) for p in selection(produits)), ARR)


def cartes_marques(produits):
    mq, ordre = marques(), []
    for p in produits:
        if p['marque'] not in ordre:
            ordre.append(p['marque'])
    cartes = []
    for m in ordre:
        if m not in MARQUES_PAGES:
            raise ValueError('marque « %s » sans page ni texte dans accueil.MARQUES_PAGES' % m)
        chemin, texte = MARQUES_PAGES[m]
        n = len([p for p in produits if p['marque'] == m])
        if texte is None:
            t = types_de([p for p in produits if p['marque'] == m])
            texte = liste(t)[0].upper() + liste(t)[1:]
        cartes.append('<a class="marque" href="%s"><span class="marque__nom">%s</span><span class="marque__t">%s</span>'
                      '<span class="marque__n">%d modèle%s sur le site</span><span class="marque__voir">Voir la page %s</span></a>'
                      % (url_page(chemin), esc(mq[m]['nom']), esc(texte), n, 's' if n > 1 else '', ARR))
    return '''<!-- ============================== LES MARQUES ============================== -->
  <section class="section marques" id="marques" aria-labelledby="marques-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Les marques</p>
          <h2 id="marques-title">Les marques du comparatif.</h2>
        </div>
        <p>Chaque marque a sa page&nbsp;: ce qu’elle vend en France et tous ses modèles.</p>
      </div>
      <div class="marques__grille">
        %s
      </div>
    </div>
  </section>''' % '\n        '.join(cartes)


# Bloc des guides repris de la page Augment, sans l'angle « louer ou acheter » (réservé à la page Augment) : la carte du guide
# « louer ou acheter » y est remplacée par celle d'un guide qui vaut pour toutes les marques.
GUIDE_RETIRE = 'louer-ou-acheter-trottinette-electrique'
GUIDE_ACCUEIL = 'batterie-trottinette-electrique-duree-de-vie'
INTRO_GUIDES = ('Location ou achat, règles et assurance, impact sur la planète&nbsp;:',
                'Règles et assurance, batterie, impact sur la planète&nbsp;:')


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
  <section class="section hfaq" id="faq" aria-labelledby="faq-title">
    <div class="wrap hfaq__grid">
      <div class="hfaq__head">
        <p class="eyebrow">Questions fréquentes</p>
        <h2 id="faq-title">Trottinette électrique&nbsp;: vos questions.</h2>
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
        [heros(src), bande_categories(produits), selections(produits), cartes_marques(produits), conseils(src), faq()])
    ecrire(dossier, 'index.html', tete(src, produits), main, pied(src))


if __name__ == '__main__':
    generer()
