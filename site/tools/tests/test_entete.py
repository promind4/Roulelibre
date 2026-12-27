# -*- coding: utf-8 -*-
"""En-tête commun (tools/entete.py) : menu à sous-menus construit depuis le catalogue, rubrique active, remplacement idempotent."""
import re
import aide
import entete


def test_menu_complet():
    h = entete.entete()
    for lib in ('Catalogue', 'Augment', 'isinwheel', 'Guides &amp; conseils', 'Vidéos'):
        assert lib in h, lib
    # lot F : plus de bouton « Voir le catalogue » en doublon de l'entrée « Catalogue », plus de flèche
    assert 'Voir le catalogue' not in h and 'header__cta' not in h and 'nav__cta' not in h
    assert '→' not in h and 'notice__arr' not in h
    for url in ('/trottinettes', '/trottinettes/urbaines', '/trottinettes/tout-terrain', '/velos-electriques', '/enfants',
                '/scooters-electriques', '/location-trottinette-electrique', '/configurateur', '/comparateur', '/marques/isinwheel',
                '/conseils', '/videos'):
        assert 'href="%s"' % url in h, url
    assert 'a-louer' not in h and 'a-acheter' not in h
    assert 'awin1' not in h.split('<header', 1)[1]          # plus de lien partenaire dans le menu
    assert 'Configurer sur Augment' not in h


def test_sous_menus_accessibles():
    h = entete.entete()
    boutons = re.findall(r'<button class="nav__btn"[^>]*>', h)
    assert len(boutons) == 4                                 # Catalogue, Augment, Marques (partenaires regroupés) et Guides
    for b in boutons:
        assert 'aria-expanded="false"' in b and 'aria-controls="' in b


def test_rubrique_active():
    assert entete.rubrique('trottinettes/isinwheel-s9.html') == 'isinwheel'
    assert entete.rubrique('trottinettes/agaru-ultra.html') == 'augment'
    assert entete.rubrique('trottinettes/urbaines.html') == 'catalogue'
    assert entete.rubrique('velos-electriques/index.html') == 'catalogue'
    assert entete.rubrique('enfants/index.html') == 'catalogue'
    assert entete.rubrique('enfants/isinwheel-mini.html') == 'isinwheel'
    assert entete.rubrique('velos-electriques/isinwheel-m60.html') == 'isinwheel'
    assert entete.rubrique('configurateur.html') == 'augment'
    assert entete.rubrique('conseils/index.html') == 'conseils'
    assert entete.rubrique('index.html') is None
    h = entete.entete('configurateur.html')
    assert h.count('aria-current="page"') == 2               # bouton Augment + lien Simuler sa location


def test_remplacer_entete():
    page = '<body>\n<a class="skip" href="#contenu">x</a>\n<div class="notice">y</div>\n<header class="header">z</header>\n<main id="contenu">m</main>'
    out = entete.remplacer(page, 'videos.html')
    assert out.count('<header') == 1 and 'z</header>' not in out and '<main id="contenu">m</main>' in out
    assert entete.remplacer(out, 'videos.html') == out          # idempotent


def test_bandeau_conserve():
    """Lot I : le bandeau met en avant la Circular 210 Super, prix calculé depuis le relevé (minimum unique : 36 mois, acompte maximal)."""
    h = entete.entete()
    assert ('<a class="notice__promo" href="/trottinettes/circular-210-super"><span class="notice__tag">Nouveau</span>'
            '<span><b>Circular 210 Super</b> reconditionnée, en abonnement dès 9,95&nbsp;€/mois<span class="notice__txt-long"> · 36&nbsp;mois, acompte de 96&nbsp;€</span></span>') in h


def test_bandeau_calcule_depuis_le_releve():
    """Mensualité minimale de l'Agaru Ultra et ses conditions, lues dans la grille ; lien vers le catalogue si le calcul
    n'est pas fiable (grille absente ou minimum atteint par plusieurs couples durée/acompte)."""
    grille = {'circular-210-super': {'grille': {'12': {'5900': 4495, '39900': 1295}, '24': {'5900': 3295, '39900': 1495}}}}
    assert entete.prix_du_moment(grille) == (1295, 12, 39900)
    assert '12,95&nbsp;€/mois' in entete.bandeau(grille) and '12&nbsp;mois, acompte de 399&nbsp;€' in entete.bandeau(grille)
    egalite = {'circular-210-super': {'grille': {'12': {'39900': 1295}, '24': {'39900': 1295}}}}
    for releve in ({}, {'circular-210-super': {}}, egalite):
        assert entete.prix_du_moment(releve) is None
        assert 'href="/catalogue"' in entete.bandeau(releve) and '€' not in entete.bandeau(releve)


def test_pied_une_seule_mention_commerciale():
    """Lot G : plus de phrase sur la commission dans le pied, un lien « Liens commerciaux » vers l'explication."""
    p = entete.pied()
    assert 'commission' not in p and '<a href="/a-propos#financement">Liens commerciaux</a>' in p
    for mot in ('flux', 'affiliation', 'partenaire'):
        assert mot not in p.lower(), mot
    assert 'Fiches des fabricants' in p and 'augment.eco (version FR)' not in p
    assert 'isinwheel' in re.search(r'<p class="footer__about">(.*?)</p>', p).group(1) or 'plusieurs marques' in p


def test_sous_menu_catalogue_et_lien_isinwheel():
    h = entete.entete()
    cat = re.search(r'<ul class="nav__sub" id="sm-catalogue">(.*?)</ul>', h).group(1)
    assert re.findall(r'<a href="([^"]+)">([^<]+)</a>', cat) == [
        ('/catalogue', 'Tout le catalogue'), ('/trottinettes', 'Toutes les trottinettes'), ('/trottinettes/urbaines', 'Trottinettes urbaines'),
        ('/trottinettes/tout-terrain', 'Trottinettes tout-terrain'), ('/velos-electriques', 'Vélos électriques'),
        ('/enfants', 'Enfants'), ('/scooters-electriques', 'Scooters électriques')]
    # Décembre 2026 : les marques partenaires sont regroupées sous « Marques », à côté de « Gamme Augment »
    assert '#modeles' not in h and 'data-sub>Gamme Augment</button>' in h and 'data-sub>Marques</button>' in h
    mq = re.search(r'<ul class="nav__sub" id="sm-marques">(.*?)</ul>', h).group(1)
    assert re.findall(r'<a href="([^"]+)">([^<]+)</a>', mq) == [
        ('/marques/isinwheel', 'isinwheel'), ('/marques/elekwheels', 'Elekwheels'), ('/marques/fiido', 'Fiido'), ('/marques/engwe', 'Engwe'), ('/marques/iscooter', 'iScooter')]
    assert entete.rubrique('velos-electriques/fiido-c11.html') == 'fiido'

def test_pages_ont_l_entete_commun():
    """Toutes les pages du site (écrites à la main et générées) portent l'en-tête commun, avec leur rubrique active."""
    import glob
    for f in glob.glob(aide.SITE + '**/*.html', recursive=True):
        rel = f.replace(chr(92), '/')[len(aide.SITE):]
        if rel.startswith('tools/'):
            continue
        bloc = entete.BLOC.search(aide.lire(f)).group(0)
        assert bloc == entete.entete(rel), rel


def test_pied_de_page_commun():
    """Pied de page : une seule source (entete.pied()) ; liens vers le catalogue et la page Augment, plus d'ancre vers l'ancien accueil."""
    p = entete.pied()
    for url, lib in (('/trottinettes', 'Toutes les trottinettes'), ('/velos-electriques', 'Vélos électriques'), ('/enfants', 'Enfants'), ('/location-trottinette-electrique', 'Gamme Augment'), ('/catalogue', 'Tout le catalogue'), ('/comparateur', 'Comparatif Augment')):
        assert '<a href="%s">%s</a>' % (url, lib) in p, url
    assert 'La gamme' not in p and 'href="/#' not in p
    assert entete.remplacer_pied(entete.remplacer_pied('<footer class="footer">x</footer>')) == p     # idempotent
    assert entete.PIED.search(aide.lire(aide.TOOLS + 'partials/footer.html')).group(0) == p


def test_pages_ont_le_pied_commun():
    """Toutes les pages du site (écrites à la main et générées) portent le même pied de page."""
    import glob
    for f in glob.glob(aide.SITE + '**/*.html', recursive=True):
        rel = f.replace(chr(92), '/')[len(aide.SITE):]
        if rel.startswith('tools/'):
            continue
        assert entete.PIED.findall(aide.lire(f)) == [entete.pied()], rel
