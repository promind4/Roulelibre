# -*- coding: utf-8 -*-
"""En-tête commun (lien d'évitement, bandeau « Le prix du moment », logo, menu à sous-menus), construit depuis le catalogue,
et pied de page commun (pied()).
    python tools/entete.py     -> réécrit l'en-tête, le pied de page et les versions CSS/JS des pages écrites à la main (PAGES_MAIN),
                                  régénère tools/partials/header.html, le pied de tools/partials/footer.html et les versions de head.html
Les générateurs (pages_produits, fiches_produits, build_articles, puis categories et accueil) appellent remplacer(html, chemin)
sur l'en-tête et remplacer_pied(html) sur le pied qu'ils reprennent d'une page écrite à la main."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, url_fiche
from versions import remplacer_versions
from composants import url_page

PAGES_MAIN = ['index.html', 'location-trottinette-electrique.html', 'comparateur.html', 'configurateur.html', 'videos.html',
              'a-propos.html', 'mentions-legales.html', 'confidentialite.html']
BLOC = re.compile(r'<a class="skip" href="#contenu">.*?</header>', re.S)
PIED = re.compile(r'<footer class="footer">.*?</footer>', re.S)    # pas les <footer class="label"> des citations
AUGMENT = ('location-trottinette-electrique.html', 'configurateur.html', 'comparateur.html', 'circular-210-super.html', 'e-scooter-360.html')


def rubrique(chemin):
    """Rubrique du menu allumée pour une page (chemin relatif à site/), ou None."""
    nom = os.path.basename(chemin)
    if chemin.startswith('conseils/'):
        return 'conseils'
    if nom == 'videos.html':
        return 'videos'
    if chemin.startswith(('trottinettes/', 'scooters-electriques/')):
        for p in charger():
            if chemin.endswith('/' + p['slug'] + '.html'):
                return p['marque']
        return 'trottinettes'
    if chemin == 'marques/isinwheel.html' or nom.startswith('isinwheel-'):
        return 'isinwheel'
    if nom in AUGMENT or nom.startswith('agaru-'):
        return 'augment'
    return None


def _menus():
    mod_isin = [(p['nom'].replace('isinwheel ', ''), url_fiche(p)) for p in charger() if p['marque'] == 'isinwheel']
    return [
        ('trottinettes', 'Trottinettes', [('Tout le catalogue', '/trottinettes'), ('À louer', '/trottinettes/a-louer'), ('À acheter', '/trottinettes/a-acheter'),
                                          ('Urbaines', '/trottinettes/urbaines'), ('Tout-terrain', '/trottinettes/tout-terrain'), ('Scooters électriques', '/scooters-electriques')]),
        ('augment', 'Augment', [('Présentation et location', '/location-trottinette-electrique'), ('Les modèles', '/location-trottinette-electrique#gamme'),
                                ('Simuler sa location', '/configurateur'), ('Service tout couvert', '/location-trottinette-electrique#service'), ('Comparatif Augment', '/comparateur')]),
        ('isinwheel', 'isinwheel', [('Présentation', '/marques/isinwheel')] + mod_isin),
    ]


def entete(chemin=None):
    actif, ici = (rubrique(chemin), url_page(chemin)) if chemin else (None, None)
    cur = ' aria-current="page"'
    items = []
    for cle, lib, liens in _menus():
        sous = ''.join('<li><a href="%s"%s>%s</a></li>' % (u, cur if u == ici else '', html.escape(l)) for l, u in liens)
        items.append('\n        <li class="nav__item"><button class="nav__btn" type="button" aria-expanded="false" aria-controls="sm-%s" data-sub%s>%s</button>'
                     '<ul class="nav__sub" id="sm-%s">%s</ul></li>' % (cle, cur if actif == cle else '', lib, cle, sous))
    for cle, lib, u in (('conseils', 'Guides &amp; conseils', '/conseils'), ('videos', 'Vidéos', '/videos')):
        items.append('\n        <li class="nav__item"><a href="%s"%s>%s</a></li>' % (u, cur if actif == cle else '', lib))
    return '''<a class="skip" href="#contenu">Aller au contenu</a>
<!-- BANDEAU OFFRES : promotions et nouveautés Augment. Sans promotion en cours, il met en avant
     un prix relevé (à mettre à jour avec la date de relevé). Source prévue : promotions AWIN
     d'Augment et veille des prix d'augment.eco. Texte tenu dans tools/entete.py. -->
<div class="notice" data-promo>
  <div class="wrap">
    <a class="notice__promo" href="/configurateur?model=ultra"><span class="notice__tag">Le prix du moment</span><span><b>Agaru Ultra</b> en abonnement dès 12,95&nbsp;€/mois<span class="notice__txt-long"> · 12&nbsp;mois, acompte de 399&nbsp;€</span></span><span class="notice__arr" aria-hidden="true">→</span></a>
    <span class="notice__fr"><i aria-hidden="true"></i>Édition France</span>
  </div>
</div>
<header class="header" data-header>
  <div class="wrap">
    <a class="brand" href="/">
      <img class="brand__mark" src="/img/logo-mark.svg" width="44" height="44" alt="">
      <span class="brand__txt"><b>Roule<span>libre</span></b><small>Mobilité électrique</small></span>
    </a>
    <button class="burger" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="nav" data-burger><span></span></button>
    <nav class="nav" id="nav" data-nav aria-label="Navigation principale">
      <ul class="nav__list">%s
      </ul>
      <a class="btn btn--primary nav__cta" href="/trottinettes">Voir le catalogue <span class="arr" aria-hidden="true">→</span></a>
    </nav>
    <a class="btn btn--primary btn--sm header__cta" href="/trottinettes">Voir le catalogue <span class="arr" aria-hidden="true">→</span></a>
  </div>
</header>''' % ''.join(items)


def pied():
    """Pied de page commun (texte de présentation revu au lot D)."""
    return '''<footer class="footer">
  <div class="wrap footer__top">
    <div>
      <a class="brand" href="/">
        <img class="brand__mark" src="/img/logo-mark.svg" width="44" height="44" alt="">
        <span class="brand__txt"><b>Roule<span>libre</span></b><small>Mobilité électrique</small></span>
      </a>
      <p class="footer__about">Site éditorial consacré aux trottinettes et scooters électriques Augment vendus en France : comparatif, simulateur de location et conseils.</p>
    </div>
    <div>
      <h4>Le site</h4>
      <ul>
        <li><a href="/trottinettes">Catalogue</a></li>
        <li><a href="/location-trottinette-electrique">Location Augment</a></li>
        <li><a href="/configurateur">Simuler sa location</a></li>
        <li><a href="/location-trottinette-electrique#service">Service tout couvert</a></li>
        <li><a href="/comparateur">Comparatif Augment</a></li>
        <li><a href="/videos">Nos vidéos</a></li>
        <li><a href="/conseils">Guides &amp; conseils</a></li>
        <li><a href="/conseils/trottinette-electrique-assurance-reglementation">Assurance et réglementation</a></li>
      </ul>
    </div>
    <div>
      <h4>Informations légales</h4>
      <ul>
        <li><a href="/a-propos">Qui sommes-nous</a></li>
        <li><a href="/mentions-legales">Mentions légales</a></li>
        <li><a href="mailto:contact@roulelibre.fr">Contact</a></li>
        <li><a href="/confidentialite">Politique de confidentialité</a></li>
        <li><button class="linklike" type="button" data-cookie-open>Gestion des cookies</button></li>
      </ul>
    </div>
    <div>
      <h4>Sources</h4>
      <ul>
        <li>augment.eco (version FR)</li>
        <li>help.augment.eco/fr</li>
      </ul>
    </div>
  </div>
  <div class="wrap footer__legal">
    <p>© 2026 Roulelibre. Augment, Agaru et 360 sont des marques de leur propriétaire respectif.</p>
  </div>
</footer>'''


def remplacer_pied(page):
    """Remplace le pied de page existant par le pied commun."""
    assert PIED.search(page), 'pied de page absent'
    return PIED.sub(lambda m: pied(), page, count=1)


def remplacer(page, chemin):
    """Remplace l'en-tête existant (du lien d'évitement à </header>) par l'en-tête commun, rubrique de `chemin` allumée."""
    assert BLOC.search(page), chemin
    return BLOC.sub(lambda m: entete(chemin), page, count=1)


def _reecrire(chemin, fonction):
    s = io.open(chemin, encoding='utf-8').read()
    n = fonction(s)
    if n != s:
        io.open(chemin, 'w', encoding='utf-8', newline='').write(n)


if __name__ == '__main__':
    for f in PAGES_MAIN:
        if os.path.exists(S + f):
            _reecrire(S + f, lambda s, f=f: remplacer_versions(remplacer_pied(remplacer(s, f))))
            print(f, 'ok')
    _reecrire(S + 'tools/partials/head.html', remplacer_versions)
    _reecrire(S + 'tools/partials/footer.html', lambda s: remplacer_versions(remplacer_pied(s)))
    io.open(S + 'tools/partials/header.html', 'w', encoding='utf-8', newline='').write(
        '<!-- EN-TÊTE COMMUN : généré par tools/entete.py (menu construit depuis le catalogue), ne pas modifier à la main. -->\n' + entete() + '\n')
