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


def test_images_de_exclut_les_cartes_alternatives(monkeypatch):
    """Les images des cartes « À comparer aussi » appartiennent à d'autres produits : hors du sitemap de la fiche."""
    import composants as K
    sd = charger_set_domain(monkeypatch)
    tous = {p['slug']: p for p in C.charger(publies_seulement=False)}
    page = ('<main id="contenu"><figure><img src="/img/propre.webp" alt="Produit"></figure>%s</main>'
            % K.cartes_alternatives(['isinwheel-s9max', 'agaru-ultra'], tous))
    assert sd.images_de(page) == [sd.SITE + '/img/propre.webp']


def test_images_de_exclut_les_bannieres_awin(monkeypatch):
    sd = charger_set_domain(monkeypatch)
    page = '<main><img src="https://www.awin1.com/cshow.php?foo=bar" alt="Bannière partenaire"></main>'
    assert sd.images_de(page) == []
