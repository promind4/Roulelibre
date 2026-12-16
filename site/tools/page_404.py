# -*- coding: utf-8 -*-
"""Page 404 (site/404.html) : Vercel la sert pour toute adresse inconnue. En-tête et pied communs (gabarit.py), noindex,
absente du sitemap (set_domain.py ne l'y met pas à cause du noindex)."""
import re

from catalogue import S
from gabarit import gabarit, ecrire

LIENS = [('/', 'Accueil'), ('/trottinettes', 'Le catalogue de trottinettes électriques'), ('/velos-electriques', 'Les vélos électriques'),
         ('/enfants', 'Les modèles pour enfants'), ('/conseils', 'Les guides et conseils')]


def generer(dossier=S):
    head, foot = gabarit(None, 'Page introuvable', 'Cette page n’existe pas ou a changé d’adresse. Retrouvez le catalogue, les guides et l’accueil de Roulelibre.')
    head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', head, count=1)
    liens = ''.join('<li><a href="%s">%s</a></li>' % l for l in LIENS)
    main = '''<main id="contenu">
  <article class="cat">
    <div class="wrap">
      <header class="cat__head">
        <p class="eyebrow">Erreur 404</p>
        <h1>Page introuvable</h1>
        <p class="art__chapo">Cette adresse n’existe pas ou a changé. Voici de quoi repartir du bon pied.</p>
      </header>
      <section class="cat__bloc cat__voir" aria-labelledby="voir-t"><h2 id="voir-t">Où aller ensuite</h2><ul>%s</ul></section>
    </div>
  </article>
</main>''' % liens
    ecrire(dossier, '404.html', head, main, foot)


if __name__ == '__main__':
    generer()
