# -*- coding: utf-8 -*-
"""En-tête commun (lien d'évitement, bandeau « Nouveau » (modèle mis en avant, PROMO) calculé depuis le relevé augment.eco, logo, menu : Catalogue et Augment
à sous-menus, isinwheel, guides et vidéos en liens directs), construit depuis le catalogue,
et pied de page commun (pied()).
    python tools/entete.py     -> réécrit l'en-tête, le pied de page et les versions CSS/JS des pages écrites à la main (PAGES_MAIN),
                                  régénère tools/partials/header.html, le pied de tools/partials/footer.html et les versions de head.html
Les générateurs (pages_produits, fiches_produits, build_articles, puis categories et accueil) appellent remplacer(html, chemin)
sur l'en-tête et remplacer_pied(html) sur le pied qu'ils reprennent d'une page écrite à la main."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, DOSSIERS, releve_augment, eur
from versions import remplacer_versions
from composants import url_page
from fichiers import ecrire_texte

PAGES_MAIN = ['index.html', 'location-trottinette-electrique.html', 'comparateur.html', 'configurateur.html', 'videos.html',
              'a-propos.html', 'mentions-legales.html', 'confidentialite.html']
BLOC = re.compile(r'<a class="skip" href="#contenu">.*?</header>', re.S)
PIED = re.compile(r'<footer class="footer">.*?</footer>', re.S)    # pas les <footer class="label"> des citations
AUGMENT = ('location-trottinette-electrique.html', 'configurateur.html', 'comparateur.html', 'circular-210-super.html', 'e-scooter-360.html')


def rubrique(chemin):
    """Rubrique du menu allumée pour une page (chemin relatif à site/), ou None."""
    nom = os.path.basename(chemin)
    if chemin.startswith('conseils/') or chemin.startswith('comparatif-'):
        return 'conseils'
    if nom == 'videos.html':
        return 'videos'
    if chemin == 'catalogue.html':
        return 'catalogue'
    if chemin.startswith(tuple(d + '/' for d in set(DOSSIERS.values()))):
        for p in charger():
            if chemin.endswith('/' + p['slug'] + '.html'):
                return p['marque']
        return 'catalogue'
    if chemin == 'marques/isinwheel.html' or nom.startswith('isinwheel-'):
        return 'isinwheel'
    if chemin == 'marques/elekwheels.html':
        return 'elekwheels'
    if chemin == 'marques/fiido.html':
        return 'fiido'
    if chemin == 'marques/engwe.html':
        return 'engwe'
    if chemin == 'marques/iscooter.html':
        return 'iscooter'
    if nom in AUGMENT or nom.startswith('agaru-'):
        return 'augment'
    return None


def _menus():
    return [
        ('catalogue', 'Catalogue', [('Tout le catalogue', '/catalogue'), ('Toutes les trottinettes', '/trottinettes'), ('Trottinettes urbaines', '/trottinettes/urbaines'),
                                    ('Trottinettes tout-terrain', '/trottinettes/tout-terrain'), ('Vélos électriques', '/velos-electriques'),
                                    ('Enfants', '/enfants'), ('Scooters électriques', '/scooters-electriques')]),
        ('augment', 'Gamme Augment', [('Présentation et location', '/location-trottinette-electrique'), ('Les modèles', '/location-trottinette-electrique#gamme'),
                                ('Simuler sa location', '/configurateur'), ('Service tout couvert', '/location-trottinette-electrique#service'), ('Comparatif Augment', '/comparateur')]),
        ('marques', 'Marques', [('isinwheel', '/marques/isinwheel'), ('Elekwheels', '/marques/elekwheels'), ('Fiido', '/marques/fiido'), ('Engwe', '/marques/engwe'), ('iScooter', '/marques/iscooter')]),
        ('conseils', 'Guides &amp; conseils', [('Tous les guides', '/conseils'), ('Comparatif des trottinettes', '/comparatif-trottinettes'),
                                              ('Comparatif des vélos', '/comparatif-velos')]),
    ]


# Ordre du menu (lot L) : catalogue, gammes des marques, puis guides et vidéos.
ORDRE_MENU = ('catalogue', 'augment', 'marques', 'conseils', 'videos')
PARTENAIRES = ('isinwheel', 'elekwheels', 'fiido', 'engwe', 'iscooter')


# Entrées sans sous-menu (lien direct) : (rubrique, libellé, adresse).
LIENS = (('videos', 'Vidéos', '/videos'),)


# Modèle mis en avant dans le bandeau du haut (lot I : la Circular 210 Super, nouvelle offre d'Augment)
PROMO = ('circular-210-super', 'Circular 210 Super', '/trottinettes/circular-210-super')


def prix_du_moment(releve=None, cle=PROMO[0]):
    """Mensualité minimale du modèle mis en avant dans la grille du relevé augment.eco, avec sa durée et son acompte :
    (mensualité, mois, acompte) en centimes, ou None si la grille manque ou si plusieurs couples durée/acompte donnent
    ce minimum (les conditions affichées seraient ambiguës)."""
    try:
        grille = (releve if releve is not None else releve_augment())[cle]['grille']
        cases = [(v, int(mois), int(acompte)) for mois, d in grille.items() for acompte, v in d.items()]
    except (KeyError, TypeError, ValueError, AttributeError, OSError):
        return None
    if not cases:
        return None
    mini = min(c[0] for c in cases)
    au_mini = [c for c in cases if c[0] == mini]
    return au_mini[0] if len(au_mini) == 1 else None


def bandeau(releve=None):
    """Lien du bandeau : mensualité minimale du modèle mis en avant (PROMO) et ses conditions, ou lien vers le catalogue si le calcul
    n'est pas fiable (prix_du_moment() renvoie None)."""
    p = prix_du_moment(releve)
    if p is None:
        return ('<a class="notice__promo" href="/catalogue"><span class="notice__tag">Le catalogue</span>'
                '<span>Trottinettes, vélos et scooters électriques comparés</span></a>')
    mensualite, mois, acompte = p
    return ('<a class="notice__promo" href="%s"><span class="notice__tag">Nouveau</span>'
            '<span><b>%s</b> reconditionnée, en abonnement dès %s/mois<span class="notice__txt-long"> · %d&nbsp;mois, acompte de %s</span></span>'
            '</a>' % (PROMO[2], PROMO[1], eur(mensualite), mois, eur(acompte)))


def entete(chemin=None):
    actif, ici = (rubrique(chemin), url_page(chemin)) if chemin else (None, None)
    cur = ' aria-current="page"'
    items = {}
    for cle, lib, liens in _menus():
        sous = ''.join('<li><a href="%s"%s>%s</a></li>' % (u, cur if u == ici else '', html.escape(l)) for l, u in liens)
        items[cle] = ('\n        <li class="nav__item"><button class="nav__btn" type="button" aria-expanded="false" aria-controls="sm-%s" data-sub%s>%s</button>'
                      '<ul class="nav__sub" id="sm-%s">%s</ul></li>' % (cle, cur if actif == cle or (cle == 'marques' and actif in PARTENAIRES) else '', lib, cle, sous))
    for cle, lib, u in LIENS:
        items[cle] = '\n        <li class="nav__item"><a href="%s"%s>%s</a></li>' % (u, cur if actif == cle else '', lib)
    items = [items[c] for c in ORDRE_MENU]
    return '''<a class="skip" href="#contenu">Aller au contenu</a>
<!-- BANDEAU : modèle mis en avant (PROMO), calculé par tools/entete.py (bandeau()) depuis le dernier relevé augment.eco. -->
<div class="notice" data-promo>
  <div class="wrap">
    %s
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
    </nav>
  </div>
</header>''' % (bandeau(), ''.join(items))


def pied():
    """Pied de page commun : présentation multi-marques, liens par catégorie, page Augment, et la seule mention du
    lien « Liens commerciaux » vers l'explication du financement (Qui sommes-nous), sans phrase dans le pied (lot G)."""
    return '''<footer class="footer">
  <div class="wrap footer__top">
    <div>
      <a class="brand" href="/">
        <img class="brand__mark" src="/img/logo-mark.svg" width="44" height="44" alt="">
        <span class="brand__txt"><b>Roule<span>libre</span></b><small>Mobilité électrique</small></span>
      </a>
      <p class="footer__about">Site éditorial qui compare des trottinettes, vélos et scooters électriques de plusieurs marques vendus en France.</p>
    </div>
    <details class="footer__col" open data-pied>
      <summary><h4>Catalogue</h4></summary>
      <ul>
        <li><a href="/catalogue">Tout le catalogue</a></li>
        <li><a href="/trottinettes">Toutes les trottinettes</a></li>
        <li><a href="/trottinettes/urbaines">Trottinettes urbaines</a></li>
        <li><a href="/trottinettes/tout-terrain">Trottinettes tout-terrain</a></li>
        <li><a href="/velos-electriques">Vélos électriques</a></li>
        <li><a href="/enfants">Enfants</a></li>
        <li><a href="/scooters-electriques">Scooters électriques</a></li>
      </ul>
    </details>
    <details class="footer__col" open data-pied>
      <summary><h4>Le site</h4></summary>
      <ul>
        <li><a href="/location-trottinette-electrique">Gamme Augment</a></li>
        <li><a href="/comparateur">Comparatif Augment</a></li>
        <li><a href="/marques/isinwheel">Gamme isinwheel</a></li>
        <li><a href="/marques/elekwheels">Gamme Elekwheels</a></li>
        <li><a href="/marques/fiido">Gamme Fiido</a></li>
        <li><a href="/marques/engwe">Gamme Engwe</a></li>
        <li><a href="/marques/iscooter">Gamme iScooter</a></li>
        <li><a href="/conseils">Guides &amp; conseils</a></li>
        <li><a href="/comparatif-trottinettes">Comparatif des trottinettes</a></li>
        <li><a href="/comparatif-velos">Comparatif des vélos</a></li>
        <li><a href="/conseils/trottinette-electrique-assurance-reglementation">Assurance et réglementation</a></li>
        <li><a href="/videos">Nos vidéos</a></li>
      </ul>
    </details>
    <details class="footer__col" open data-pied>
      <summary><h4>Informations légales</h4></summary>
      <ul>
        <li><a href="/a-propos">Qui sommes-nous</a></li>
        <li><a href="/mentions-legales">Mentions légales</a></li>
        <li><a href="mailto:contact@roulelibre.fr">Contact</a></li>
        <li><a href="/confidentialite">Politique de confidentialité</a></li>
        <li><a href="/a-propos#financement">Liens commerciaux</a></li>
        <li><button class="linklike" type="button" data-cookie-open>Gestion des cookies</button></li>
      </ul>
    </details>
    <details class="footer__col" open data-pied>
      <summary><h4>Sources</h4></summary>
      <ul>
        <li>Fiches des fabricants</li>
        <li>Prix relevés chez les marchands</li>
        <li>service-public.fr</li>
      </ul>
    </details>
  </div>
  <div class="wrap footer__legal">
    <p>© 2026 Roulelibre. Augment, Agaru, 360, isinwheel, Elekwheels, Fiido, Engwe et iScooter sont des marques de leurs propriétaires respectifs.</p>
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
        ecrire_texte(chemin, newline='', texte=n)


if __name__ == '__main__':
    for f in PAGES_MAIN:
        if os.path.exists(S + f):
            _reecrire(S + f, lambda s, f=f: remplacer_versions(remplacer_pied(remplacer(s, f))))
            print(f, 'ok')
    _reecrire(S + 'tools/partials/head.html', remplacer_versions)
    _reecrire(S + 'tools/partials/footer.html', lambda s: remplacer_versions(remplacer_pied(s)))
    ecrire_texte(S + 'tools/partials/header.html', newline='', texte=
        '<!-- EN-TÊTE COMMUN : généré par tools/entete.py (menu construit depuis le catalogue), ne pas modifier à la main. -->\n' + entete() + '\n')
