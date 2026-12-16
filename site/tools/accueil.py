# -*- coding: utf-8 -*-
"""Accueil généraliste (index.html), généré depuis le catalogue.
    python tools/accueil.py      (après fiches_produits.py et categories.py, avant build_articles.py et set_domain.py)
Le <head>, le héros (même <picture>), le bloc des guides (hconseils) et le pied de page viennent de la page Augment
(location-trottinette-electrique.html, l'ancien accueil) ; l'en-tête vient d'entete.py. Textes : textes_structure.ACCUEIL.
Cartes, prix et nombre de modèles : catalogue et relevés, jamais écrits ici. Aucun lien partenaire dans <main>."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, marques
from composants import carte_produit, typo, url_page
from entete import remplacer as remplacer_entete, remplacer_pied
from gabarit import ecrire
from liens import absolutise
from textes_structure import ACCUEIL
from versions import remplacer_versions

SOURCE = 'location-trottinette-electrique.html'
TITRE = 'Trottinette électrique : louer ou acheter le bon modèle | Roulelibre'
# Page de chaque marque et ce qu'elle propose (phrase courte) ; le nombre de modèles est compté dans le catalogue.
MARQUES_PAGES = {
    'augment': ('location-trottinette-electrique.html', 'Location et achat, service tout couvert'),
    'isinwheel': ('marques/isinwheel.html', 'Achat, trottinettes urbaines et tout-terrain'),
}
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


def description(produits):
    return ('Comparez les trottinettes électriques %s à louer ou à acheter : prix relevés et datés, '
            'caractéristiques des fabricants et avis.' % noms_marques(produits))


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
        <h1 id="hero-title">Bien choisir sa trottinette électrique, <span class="hero__mark">à louer ou à acheter</span>.</h1>
        <p class="lead">%s</p>
        <div class="hero__ctas">
          <a class="btn btn--primary" href="/trottinettes/a-louer">Louer une trottinette %s</a>
          <a class="btn btn--ghost" href="/trottinettes/a-acheter">Acheter une trottinette</a>
        </div>
      </div>
    </div>
  </section>''' % (pic, typo(ACCUEIL['chapo']), ARR)


def reassurance():
    items = ''.join('''
      <li class="facts__item"><b class="facts__h">%s</b><span class="facts__t">%s</span></li>''' % (typo(t), typo(x))
                    for t, x in ACCUEIL['reassurance'])
    return '''<!-- ======================= RÉASSURANCE ======================= -->
  <section class="facts facts--texte" aria-label="Notre méthode">
    <ul class="wrap facts__list">%s
    </ul>
  </section>''' % items


def selections(produits):
    return '''<!-- ============================== NOS SÉLECTIONS ============================== -->
  <section class="section selection" id="selection" aria-labelledby="selection-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Nos sélections</p>
          <h2 id="selection-title">Les modèles comparés.</h2>
        </div>
        <p>Chaque carte mène à la fiche du modèle&nbsp;: caractéristiques du fabricant, prix daté, location ou achat.</p>
      </div>
      <div class="cat__grille">%s</div>
      <p class="selection__plus"><a class="btn btn--ghost" href="/trottinettes">Voir tout le catalogue %s</a></p>
    </div>
  </section>''' % (''.join(carte_produit(p) for p in produits), ARR)


def porte(cle, tag, titre, liens):
    lis = ''.join('<li><a class="link-arrow" href="%s">%s <span aria-hidden="true">→</span></a></li>' % (u, l) for l, u in liens)
    return ('<article class="porte"><p class="label porte__tag">%s</p><h3>%s</h3><p>%s</p><ul class="porte__liens">%s</ul></article>'
            % (tag, titre, typo(ACCUEIL[cle]), lis))


def portes():
    return '''<!-- ============================== LOUER OU ACHETER ============================== -->
  <section class="section section--white portes" id="louer-acheter" aria-labelledby="portes-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Louer ou acheter</p>
          <h2 id="portes-title">Deux façons d’avoir sa trottinette.</h2>
        </div>
        <p>Le coût sur plusieurs années, ce que chaque formule comprend&nbsp;: <a class="link-arrow" href="/conseils/louer-ou-acheter-trottinette-electrique">louer ou acheter, chiffres à l’appui <span aria-hidden="true">→</span></a></p>
      </div>
      <div class="portes__grille">
        %s
        %s
      </div>
    </div>
  </section>''' % (porte('louer', 'Location', 'Louer', [('Les trottinettes à louer', '/trottinettes/a-louer'), ('Simuler sa location', '/configurateur')]),
                   porte('acheter', 'Achat', 'Acheter', [('Les trottinettes à acheter', '/trottinettes/a-acheter'), ('Comparer toutes les trottinettes', '/trottinettes')]))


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
        <p>Chaque marque a sa page&nbsp;: ce qu’elle vend en France, à quelles conditions, et nos avis sur ses modèles.</p>
      </div>
      <div class="marques__grille">
        %s
      </div>
    </div>
  </section>''' % '\n        '.join(cartes)


def conseils(src):
    return ('<!-- ============================== GUIDES (repris de la page Augment) ============================== -->\n  '
            + extraire(src, r'<section class="section section--white hconseils".*?</section>'))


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
        [heros(src), reassurance(), selections(produits), portes(), cartes_marques(produits), conseils(src), faq()])
    ecrire(dossier, 'index.html', tete(src, produits), main, pied(src))


if __name__ == '__main__':
    generer()
