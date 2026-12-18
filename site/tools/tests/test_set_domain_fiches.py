# -*- coding: utf-8 -*-
import io, json, re
import aide
from catalogue import charger, chemin_fiche, offre, releve_augment, url_fiche


def _ld(chemin):
    h = io.open(aide.SITE + chemin, encoding='utf-8').read()
    return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))['@graph']


def _a_une_offre(p):
    o = offre(p, releve_augment())
    return bool(o and (o['achat'] or o['mensuel_min']))


def test_product_sur_la_fiche_seulement_si_elle_a_une_offre():
    """Google exige offers : une fiche sans prix connu garde WebPage + BreadcrumbList (+ FAQPage), sans Product ; jamais deux Product."""
    aide.run('set_domain.py')
    avec = sans = 0
    for p in charger():
        fiche = _ld(chemin_fiche(p))
        produits = [g for g in fiche if g['@type'] == 'Product']
        if _a_une_offre(p):
            avec += 1
            assert len(produits) == 1 and 'offers' in produits[0], p['slug']
            if p['modes'] == ['location']:
                tarif = produits[0]['offers']
                assert 'price' not in tarif and tarif['priceSpecification']['referenceQuantity']['unitCode'] == 'MON'
        else:
            sans += 1
            assert produits == [], p['slug']
            assert {'WebPage', 'BreadcrumbList'} <= {g['@type'] for g in fiche}, p['slug']
        if not p['page']:
            continue
        assert 'Product' not in [g['@type'] for g in _ld(p['page'])], p['slug']
        art = next(g for g in _ld(p['page']) if g['@type'] == 'Article')
        assert art['about']['@id'] == 'https://www.roulelibre.fr' + url_fiche(p) + ('#produit' if produits else '#page'), p['slug']
        cible = [g for g in fiche if g.get('@id') == art['about']['@id']]
        assert len(cible) == 1, p['slug']       # l'about pointe vers un nœud qui existe sur la fiche
    assert avec          # lot G : toutes les fiches publiées ont un prix, donc un Product


def test_fil_ariane_fiche():
    # Lot C : les pages de catégories existent (categories.py, lancé avant set_domain.py), le fil les traverse.
    aide.run('set_domain.py')
    p = {x['slug']: x for x in charger()}['isinwheel-s9']
    bc = next(g for g in _ld(chemin_fiche(p)) if g['@type'] == 'BreadcrumbList')
    assert [i['name'] for i in bc['itemListElement']] == ['Accueil', 'Trottinettes', 'Urbaines', 'isinwheel S9']
    assert [i['position'] for i in bc['itemListElement']] == [1, 2, 3, 4]
    assert [i['item'] for i in bc['itemListElement']][1:3] == ['https://www.roulelibre.fr/trottinettes',
                                                               'https://www.roulelibre.fr/trottinettes/urbaines']
    m60 = {x['slug']: x for x in charger()}['isinwheel-m60']
    bc = next(g for g in _ld(chemin_fiche(m60)) if g['@type'] == 'BreadcrumbList')
    assert [i['item'] for i in bc['itemListElement']] == ['https://www.roulelibre.fr/', 'https://www.roulelibre.fr/velos-electriques',
                                                          'https://www.roulelibre.fr/velos-electriques/isinwheel-m60']


def test_fiches_dans_le_sitemap():
    aide.run('set_domain.py')
    sm = io.open(aide.SITE + 'sitemap.xml', encoding='utf-8').read()
    for p in charger():
        assert '<loc>https://www.roulelibre.fr%s</loc>' % url_fiche(p) in sm


def test_fiche_og_product_et_llms_vers_les_fiches():
    aide.run('set_domain.py')
    for p in charger():
        assert '<meta property="og:type" content="product">' in aide.lire(aide.SITE + chemin_fiche(p))
    llms = aide.lire(aide.SITE + 'llms.txt')
    assert 'https://www.roulelibre.fr/trottinettes/isinwheel-s9)' in llms
