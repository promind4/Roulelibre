# -*- coding: utf-8 -*-
"""En-tête commun (tools/entete.py) : menu à sous-menus construit depuis le catalogue, rubrique active, remplacement idempotent."""
import re
import aide
import entete


def test_menu_complet():
    h = entete.entete()
    for lib in ('Trottinettes', 'Augment', 'isinwheel', 'Guides &amp; conseils', 'Vidéos', 'Voir le catalogue'):
        assert lib in h, lib
    for url in ('/trottinettes', '/trottinettes/a-louer', '/trottinettes/a-acheter', '/trottinettes/urbaines', '/trottinettes/tout-terrain',
                '/scooters-electriques', '/location-trottinette-electrique', '/configurateur', '/comparateur', '/marques/isinwheel',
                '/trottinettes/isinwheel-s9', '/conseils', '/videos'):
        assert 'href="%s"' % url in h, url
    assert 'awin1' not in h.split('<header', 1)[1]          # plus de lien partenaire dans le menu
    assert 'Configurer sur Augment' not in h


def test_sous_menus_accessibles():
    h = entete.entete()
    boutons = re.findall(r'<button class="nav__btn"[^>]*>', h)
    assert len(boutons) == 3
    for b in boutons:
        assert 'aria-expanded="false"' in b and 'aria-controls="' in b


def test_rubrique_active():
    assert entete.rubrique('trottinettes/isinwheel-s9.html') == 'isinwheel'
    assert entete.rubrique('trottinettes/agaru-ultra.html') == 'augment'
    assert entete.rubrique('trottinettes/a-louer.html') == 'trottinettes'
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
    """Le bandeau « Le prix du moment » est repris tel quel (aucun prix réécrit)."""
    h = entete.entete()
    assert ('<a class="notice__promo" href="/configurateur?model=ultra"><span class="notice__tag">Le prix du moment</span>'
            '<span><b>Agaru Ultra</b> en abonnement dès 12,95&nbsp;€/mois<span class="notice__txt-long"> · 12&nbsp;mois, acompte de 399&nbsp;€</span></span>') in h


def test_modeles_isinwheel_depuis_le_catalogue():
    from catalogue import charger, url_fiche
    h = entete.entete()
    sous = re.search(r'<ul class="nav__sub" id="sm-isinwheel">(.*?)</ul>', h).group(1)
    for p in charger():
        if p['marque'] == 'isinwheel':
            assert '<a href="%s">%s</a>' % (url_fiche(p), p['nom'].replace('isinwheel ', '')) in sous, p['slug']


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
    for url, lib in (('/trottinettes', 'Catalogue'), ('/location-trottinette-electrique', 'Location Augment'), ('/comparateur', 'Comparatif Augment')):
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
