# -*- coding: utf-8 -*-
import importlib, sys, types
import aide  # noqa: F401
import catalogue as C


charger_set_domain = aide.charger_set_domain


def test_durees_une_seule_duree(monkeypatch):
    sd = charger_set_domain(monkeypatch)
    assert sd.durees({'12': {}}) == '12'
    assert sd.durees({'12': {}, '24': {}, '36': {}}) == '12, 24 ou 36'


def test_product_sans_offre_n_emet_pas_d_offer(monkeypatch):
    sd = charger_set_domain(monkeypatch)
    p = {'slug': 'x', 'nom': 'X', 'marque': 'isinwheel', 'modes': ['achat'], 'description': 'D.', 'url_marchand': 'https://m/x',
         'source_prix': {'type': 'awin-flux'}, 'image': 'https://cdn.example/x.jpg'}
    monkeypatch.setattr(sd, 'offre', lambda produit, releve=None: None)
    ld = sd.product(p)
    assert 'offers' not in ld and ld['image'] == 'https://cdn.example/x.jpg' and ld['brand']['name'] == 'isinwheel'


def test_image_produit_locale_ou_distante():
    assert C.image_produit({'image': 'agaru.webp'}, 'https://www.roulelibre.fr') == 'https://www.roulelibre.fr/img/agaru.webp'
    assert C.image_produit({'image': 'https://cdn.example/x.jpg'}, 'https://www.roulelibre.fr') == 'https://cdn.example/x.jpg'
