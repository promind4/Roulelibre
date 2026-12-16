# -*- coding: utf-8 -*-
"""L'ancien accueil est devenu la page Augment (/location-trottinette-electrique)."""
import os, re, json
from aide import SITE, lire

PAGE = 'location-trottinette-electrique.html'


def _graph():
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', lire(SITE + PAGE), re.S)
    return json.loads(m.group(1))['@graph']


def test_page_augment_existe_et_parle_de_location():
    h = lire(SITE + PAGE)
    titre = re.search(r'<title>(.*?)</title>', h, re.S).group(1)
    h1 = re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1))
    assert 'location' in h1.lower() or 'Location' in titre
    assert 'Augment' in titre
    assert 'Augment : location et achat' in h and 'class="art__crumbs wrap"' in h


def test_canonical_de_la_page_augment():
    assert '<link rel="canonical" href="https://www.roulelibre.fr/location-trottinette-electrique">' in lire(SITE + PAGE)


def test_json_ld_itemlist_et_faq_de_l_ancien_accueil():
    from faq_accueil import FAQ
    g = _graph()
    assert [n for n in g if n['@type'] == 'ItemList' and 'Augment' in n['name']]
    faq = [n for n in g if n['@type'] == 'FAQPage']
    assert faq and len(faq[0]['mainEntity']) == len(FAQ)


def test_plus_de_lien_vers_les_ancres_de_l_ancien_accueil():
    interdit = re.compile(r'href="/#(gamme|service|location|avis|faq|souscrire|videos)"')
    for racine, dossiers, fichiers in os.walk(SITE):
        if 'reference' in racine.replace(os.sep, '/').split('/') or '/_prive' in racine.replace(os.sep, '/'):
            continue
        for f in fichiers:
            if f.endswith(('.html', '.py', '.js')):
                assert not interdit.search(lire(os.path.join(racine, f))), os.path.join(racine, f)
