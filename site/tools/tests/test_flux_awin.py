# -*- coding: utf-8 -*-
import pytest
import aide  # noqa: F401
import flux_awin as F

LIGNES = [
    {'aw_product_id': '1', 'ean': '6938607375754', 'product_name': 'S9', 'search_price': '178.99', 'rrp_price': '399.99',
     'aw_deep_link': 'https://www.awin1.com/pclick.php?p=1&a=3099440&m=59757', 'merchant_image_url': 'https://x/s9.jpg', 'aw_image_url': ''},
    {'aw_product_id': '2', 'ean': '6938607375730', 'product_name': 'S9 lot de 2', 'search_price': '348.99', 'rrp_price': '',
     'aw_deep_link': 'https://www.awin1.com/pclick.php?p=2&a=3099440&m=59757', 'merchant_image_url': '', 'aw_image_url': 'https://y/s9.jpg'},
    {'aw_product_id': '3', 'ean': '1111111111111', 'product_name': 'JT52 Tapis de course', 'search_price': '189.99', 'rrp_price': '369.99',
     'aw_deep_link': 'z', 'merchant_image_url': '', 'aw_image_url': ''},
    {'aw_product_id': '4', 'ean': '2222222222222', 'product_name': 'GT2', 'search_price': '528.99', 'rrp_price': '749.99',
     'aw_deep_link': 'w', 'merchant_image_url': '', 'aw_image_url': ''},
]
CORR = {'6938607375754': 'isinwheel-s9', '6938607375730': 'isinwheel-s9', '1111111111111': ''}


def test_centimes():
    assert F.centimes('178.99') == 17899 and F.centimes('0') is None and F.centimes('') is None and F.centimes(None) is None


def test_regroupement_par_ean_ignore_et_a_classer():
    offres, a_classer = F.offres_depuis_lignes(LIGNES, CORR, 'awin:59757', '2026-12-15')
    assert list(offres) == ['isinwheel-s9']
    assert [o['prix'] for o in offres['isinwheel-s9']] == [17899, 34899]
    assert offres['isinwheel-s9'][0] == {'source': 'awin:59757', 'variante_id': '1', 'ean': '6938607375754', 'nom': 'S9', 'prix': 17899,
                                         'rrp': 39999, 'url_affiliee': 'https://www.awin1.com/pclick.php?p=1&a=3099440&m=59757',
                                         'image': 'https://x/s9.jpg', 'vu_le': '2026-12-15'}
    assert offres['isinwheel-s9'][1]['image'] == 'https://y/s9.jpg' and offres['isinwheel-s9'][1]['rrp'] is None
    assert a_classer == [{'ean': '2222222222222', 'nom': 'GT2', 'prix': 52899, 'variante_id': '4'}]


def test_lire_cle(tmp_path):
    f = tmp_path / 'cle.txt'
    f.write_text('Clé de flux\n' + 'a' * 32 + '\n', encoding='latin-1')
    assert F.lire_cle(str(f)) == 'a' * 32
    f.write_text('rien ici', encoding='latin-1')
    with pytest.raises(SystemExit):
        F.lire_cle(str(f))
