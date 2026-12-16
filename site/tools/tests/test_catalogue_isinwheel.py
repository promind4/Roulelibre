# -*- coding: utf-8 -*-
import aide  # noqa: F401
import catalogue as C


def test_trois_modeles_isinwheel_complets():
    tous = {p['slug']: p for p in C.charger(publies_seulement=False)}
    for slug, vmax in (('isinwheel-s9', 25), ('isinwheel-s9max', 25), ('isinwheel-gt2', 25)):
        p = tous[slug]
        assert p['marque'] == 'isinwheel' and p['modes'] == ['achat'] and p['famille'] == 'adulte-25'
        assert p['source_prix'] == {'type': 'awin-flux'} and p['page'] == slug + '.html'
        assert p['specs']['vitesse_max']['valeur'] == vmax
        assert p['image'].startswith('https://') and p['image_l'] > 0 and p['image_h'] > 0
        assert C.offre(p)['achat'] > 0, slug
    assert tous['isinwheel-s9']['specs']['vitesse_debridee']['valeur'] == 30
    assert tous['isinwheel-s9max']['specs']['vitesse_debridee']['valeur'] == 35
    assert tous['isinwheel-gt2']['specs']['vitesse_debridee']['valeur'] == 45


def test_images_du_marchand():
    """Photo principale de la fiche produit du site marchand (choix de l'éditeur, 16/12/2026), servie par son CDN."""
    tous = {p['slug']: p for p in C.charger(publies_seulement=False)}
    assert 'S9-BTS-1' in tous['isinwheel-s9']['image']
    assert 's9max_1994cee0' in tous['isinwheel-s9max']['image']
    assert 'GT2-3.webp' in tous['isinwheel-gt2']['image']
    for slug in ('isinwheel-s9', 'isinwheel-s9max', 'isinwheel-gt2'):
        assert tous[slug]['image'].startswith('https://cdn.shopify.com/s/files/1/0594/3469/6868/'), slug
