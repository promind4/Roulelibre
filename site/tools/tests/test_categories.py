# -*- coding: utf-8 -*-
"""Pages de catégories par type de véhicule (/trottinettes et ses filtres, /velos-electriques, /enfants, /scooters-electriques)
et page de marque /marques/isinwheel."""
import re, tempfile
import aide
from catalogue import charger, url_fiche, marques
from composants import url_page
from textes_structure import CATEGORIES, ISINWHEEL
import categories

P = charger()
TROT = [p for p in P if p['categorie'] == 'trottinette']
ATTENDU = {
    'trottinettes/index.html': TROT,
    'trottinettes/urbaines.html': [p for p in TROT if p['usage'] == 'urbaine'],
    'trottinettes/tout-terrain.html': [p for p in TROT if p['usage'] == 'tout-terrain'],
    'velos-electriques/index.html': [p for p in P if p['categorie'] == 'velo'],
    'enfants/index.html': [p for p in P if p['categorie'] in ('trottinette-enfant', 'moto-enfant')],
    'scooters-electriques/index.html': [p for p in P if p['categorie'] == 'scooter'],
    'marques/isinwheel.html': [p for p in P if p['marque'] == 'isinwheel'],
}
FILTRES = [c for c in ATTENDU if c != 'marques/isinwheel.html']
_CACHE = {}


def _gen():
    if 'd' not in _CACHE:
        d = tempfile.mkdtemp().replace(chr(92), '/') + '/'
        categories.generer(dossier=d)
        _CACHE['d'] = d
    return _CACHE['d']


def _main(d, chemin):
    """Contenu de <main> seulement : l'en-tête du site contient lui aussi des liens (menu)."""
    h = open(d + chemin, encoding='utf-8').read()
    return h, h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def test_url_page():
    assert url_page('trottinettes/index.html') == '/trottinettes'
    assert url_page('trottinettes/urbaines.html') == '/trottinettes/urbaines'
    assert url_page('velos-electriques/index.html') == '/velos-electriques'
    assert url_page('marques/isinwheel.html') == '/marques/isinwheel'
    assert url_page('index.html') == '/'


def test_aucune_categorie_vide_aujourd_hui():
    assert all(ATTENDU.values()), [c for c, v in ATTENDU.items() if not v]


def test_plus_de_pages_louer_acheter():
    import os
    assert [c for c, _, _ in categories.PAGES] == list(ATTENDU)
    assert 'a-louer' not in CATEGORIES and 'a-acheter' not in CATEGORIES
    d = _gen()
    for f in ('trottinettes/a-louer.html', 'trottinettes/a-acheter.html'):
        assert not os.path.exists(d + f) and not os.path.exists(aide.SITE + f), f


def test_sept_pages_et_cartes_exactes():
    d = _gen()
    for chemin, attendus in ATTENDU.items():
        h, m = _main(d, chemin)
        assert h.count('<h1') == 1, chemin
        cartes = re.findall(r'<article class="carte"><a class="carte__lien" href="([^"]+)"', m)
        assert cartes, chemin
        assert sorted(cartes) == sorted(url_fiche(p) for p in attendus), chemin
        assert not re.search(r'(href|src)="(?!/|https?:|#|mailto:)', h), 'lien relatif dans ' + chemin
        assert 'AggregateRating' not in h


def test_titres_et_faq(monkeypatch):
    # set_domain.py génère tout le site à l'import : ses fonctions sont chargées sans l'exécuter
    faq_from_page = aide.charger_set_domain(monkeypatch).faq_from_page
    d = _gen()
    for chemin in ATTENDU:
        t = ISINWHEEL if chemin == 'marques/isinwheel.html' else CATEGORIES[categories.cle(chemin)]
        h, m = _main(d, chemin)
        assert re.search(r'<title>(.*?)</title>', h).group(1) == t['titre'], chemin
        assert m.count('class="hfaq__item"') == len(t['faq']), chemin
        assert len(faq_from_page(h)) == len(t['faq']), chemin
        assert ('id="faq-t"' in m) == bool(t['faq']), chemin


def test_filtres_liens_et_page_courante():
    d = _gen()
    for chemin in FILTRES:
        h, m = _main(d, chemin)
        nav = re.search(r'<nav class="cat__filtres".*?</nav>', m, re.S).group(0)
        liens = re.findall(r'<a href="([^"]+)"', nav)
        assert sorted(liens) == sorted(url_page(c) for c in FILTRES), chemin
        assert re.findall(r'<a href="([^"]+)" aria-current="page"', nav) == [url_page(chemin)], chemin


def test_fil_ariane():
    d = _gen()
    h, m = _main(d, 'trottinettes/urbaines.html')
    fil = re.search(r'<nav class="art__crumbs".*?</nav>', m, re.S).group(0)
    assert '<a href="/">Accueil</a>' in fil and '<a href="/trottinettes">Trottinettes</a>' in fil and 'aria-current="page">Urbaines' in fil
    for chemin, lib in (('velos-electriques/index.html', 'Vélos électriques'), ('enfants/index.html', 'Enfants')):
        fil = re.search(r'<nav class="art__crumbs".*?</nav>', _main(d, chemin)[1], re.S).group(0)
        assert fil.count('<a ') == 1 and 'aria-current="page">%s' % lib in fil, chemin


def test_enfants_sous_deux_intertitres():
    d = _gen()
    m = _main(d, 'enfants/index.html')[1]
    titres = re.findall(r'<h2 id="g-[^"]+">(.*?)</h2>', m)
    assert titres == ['Trottinettes électriques pour enfant', 'Motos électriques pour enfant']
    trot, moto = m.split('id="g-trottinette-enfant"')[1].split('id="g-moto-enfant"')
    assert all(url_fiche(p) in trot for p in P if p['categorie'] == 'trottinette-enfant')
    assert all(url_fiche(p) in moto for p in P if p['categorie'] == 'moto-enfant')


def test_tableau_comparatif_toutes_marques():
    d = _gen()
    h, m = _main(d, 'trottinettes/index.html')
    table = re.search(r'<table class="art-table cat__table">.*?</table>', m, re.S).group(0)
    assert '<div class="art-table-wrap">' in m
    lignes = re.findall(r'<tr>\s*<th scope="row">', table)
    assert len(lignes) == len(TROT)                       # trottinettes adultes seulement
    for p in TROT:
        assert 'href="%s"' % url_fiche(p) in table
    assert 'Formule' not in table and 'badge-mode' not in table
    assert 'class="price"' in table and 'Voir le prix sur isinwheel.fr' in table
    rapides = [p for p in TROT if p['specs']['vitesse_max']['valeur'] > 25]
    assert rapides and table.count('voie privée') == len(rapides)
    # le texte renvoie aux pages urbaines et tout-terrain
    assert 'href="/trottinettes/urbaines"' in m.split('class="cat__filtres"')[1].split('</nav>', 1)[1]
    assert 'href="/trottinettes/tout-terrain"' in m.split('class="cat__filtres"')[1].split('</nav>', 1)[1]
    assert 'href="/scooters-electriques"' in m.split('</nav>', 2)[2]      # encart scooters, hors filtres


def test_tableau_seulement_sur_le_catalogue():
    d = _gen()
    for chemin in ATTENDU:
        assert ('cat__table' in _main(d, chemin)[1]) == (chemin == 'trottinettes/index.html'), chemin


def test_pas_de_lien_partenaire_sur_les_categories():
    d = _gen()
    for chemin in FILTRES:
        assert 'sponsored' not in _main(d, chemin)[1], chemin


def test_pas_de_pastille_dans_les_listes():
    d = _gen()
    for chemin in ATTENDU:
        assert 'badge-mode' not in _main(d, chemin)[1], chemin


def test_page_isinwheel():
    d = _gen()
    h, m = _main(d, 'marques/isinwheel.html')
    assert 'bridés à 25' not in m                          # des modèles isinwheel dépassent 25 km/h
    modeles = m.split('id="modeles"', 1)[1]
    titres = re.findall(r'<h2 id="g-[^"]+">(.*?)</h2>', modeles)
    assert titres[:2] == ['Trottinettes urbaines', 'Trottinettes tout-terrain'] and 'Vélos électriques' in titres
    assert m.count('rel="sponsored noopener"') == 1
    assert 'isinwheel.fr' in re.search(r'<a [^>]*rel="sponsored noopener"[^>]*>', m).group(0) or \
        'isinwheel.fr' in re.search(r'<a [^>]*rel="sponsored noopener"[^>]*>.*?</a>', m, re.S).group(0)
    assert marques()['isinwheel']['awinmid']


def test_voir_aussi():
    d = _gen()
    for chemin in ATTENDU:
        if chemin != 'velos-electriques/index.html':
            assert 'href="/conseils/trottinette-electrique-assurance-reglementation"' in _main(d, chemin)[1], chemin
    m = _main(d, 'scooters-electriques/index.html')[1]
    assert 'href="/conseils/scooter-electrique-pliable-45-km-h"' in m
    assert 'href="/conseils/trottinette-ou-scooter-electrique-choisir"' in m
