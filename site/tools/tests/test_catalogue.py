# -*- coding: utf-8 -*-
import aide  # noqa: F401  (ajoute tools/ au chemin d'import)
import catalogue as C

RELEVE = {
    'agaru-ultra': {'achat': 54900, 'stock': 'in-stock', 'grille': {'12': {'5900': 4495, '39900': 1295}, '36': {'5900': 2995, '39900': 1695}}},
    'circular-210-super': {'achat': None, 'stock': 'in-stock', 'grille': {'12': {'2400': 2495}, '36': {'2400': 995}}},
}


def test_charger_les_7_modeles_publies_dans_l_ordre():
    assert [p['slug'] for p in C.charger()] == ['agaru-smart', 'agaru-ultra', 'circular-210-super', 'e-scooter-360',
                                                'isinwheel-s9', 'isinwheel-s9max', 'isinwheel-gt2']


def test_charger_ignore_les_modeles_non_publies(tmp_path):
    (tmp_path / 'marques.json').write_text('{}', encoding='utf-8')
    (tmp_path / 'a.json').write_text('{"slug": "a", "ordre": 1, "publie": true}', encoding='utf-8')
    (tmp_path / 'b.json').write_text('{"slug": "b", "ordre": 2, "publie": false}', encoding='utf-8')
    d = str(tmp_path).replace('\\', '/') + '/'
    assert [p['slug'] for p in C.charger(d)] == ['a']
    assert [p['slug'] for p in C.charger(d, publies_seulement=False)] == ['a', 'b']


def test_badge_calcule_depuis_les_modes():
    assert C.badge({'modes': ['achat']}) == ('Achat', 'buy')
    assert C.badge({'modes': ['location']}) == ('Location', 'rent')
    assert C.badge({'modes': ['location', 'achat']}) == ('Location ou achat', 'rent')


def test_offre_augment_depuis_le_releve():
    ultra = {'slug': 'agaru-ultra', 'url_marchand': 'u', 'source_prix': {'type': 'tracker-augment', 'cle': 'agaru-ultra'}}
    assert C.offre(ultra, RELEVE) == {'achat': 54900, 'mensuel_min': 1295, 'url': 'u', 'stock': 'in-stock', 'vu_le': None}
    circ = {'slug': 'circular-210-super', 'url_marchand': 'c', 'source_prix': {'type': 'tracker-augment', 'cle': 'circular-210-super'}}
    assert C.offre(circ, RELEVE)['achat'] is None and C.offre(circ, RELEVE)['mensuel_min'] == 995


def test_offre_awin_prend_la_variante_la_moins_chere():
    p = {'slug': 'isinwheel-s9', 'marque': 'isinwheel', 'source_prix': {'type': 'awin-flux'}}
    flux = {'offres': {'isinwheel-s9': [{'prix': 34899, 'url_affiliee': 'b', 'vu_le': '2026-12-15'},
                                        {'prix': 17899, 'url_affiliee': 'a', 'vu_le': '2026-12-15'}]}}
    assert C.offre(p, flux_marque=flux) == {'achat': 17899, 'mensuel_min': None, 'url': 'a', 'stock': 'in-stock', 'vu_le': '2026-12-15'}
    assert C.offre(p, flux_marque={'offres': {}}) is None


def test_lien_partenaire_augment_identique_a_l_existant_avec_marque_et_produit():
    ultra = {'slug': 'agaru-ultra', 'marque': 'augment', 'url_marchand': 'https://augment.eco/fr-fr/agaru-ultra/'}
    assert C.lien_partenaire(ultra, 'Voir l’Agaru Ultra sur augment.eco', mq={'augment': {'awinmid': 131358}}) == (
        '<a class="btn btn--ink" href="https://www.awin1.com/cread.php?awinmid=131358&amp;awinaffid=3099440&amp;'
        'ued=https%3A%2F%2Faugment.eco%2Ffr-fr%2Fagaru-ultra%2F&amp;platform=pl" target="_blank" rel="sponsored noopener" '
        'title="Lien partenaire" data-marque="augment" data-produit="agaru-ultra">Voir l’Agaru Ultra sur augment.eco '
        '<span class="arr" aria-hidden="true">→</span></a>')


def test_lien_partenaire_flux_echappe_les_esperluettes_et_garde_id_mesure():
    p = {'slug': 'e-scooter-360', 'id_mesure': 'escooter-360', 'marque': 'augment'}
    a = C.lien_partenaire(p, 'Voir', url='https://www.awin1.com/pclick.php?p=1&a=3099440&m=59757')
    assert 'href="https://www.awin1.com/pclick.php?p=1&amp;a=3099440&amp;m=59757"' in a and 'data-produit="escooter-360"' in a


def test_chemin_et_url_fiche():
    from catalogue import chemin_fiche, url_fiche, charger
    P = {p['slug']: p for p in charger()}
    assert chemin_fiche(P['isinwheel-s9']) == 'trottinettes/isinwheel-s9.html'
    assert url_fiche(P['isinwheel-s9']) == '/trottinettes/isinwheel-s9'
    assert chemin_fiche(P['e-scooter-360']) == 'scooters-electriques/e-scooter-360.html'
    assert url_fiche(P['e-scooter-360']) == '/scooters-electriques/e-scooter-360'


def test_url_avis():
    from catalogue import url_avis, charger
    P = {p['slug']: p for p in charger()}
    assert url_avis(P['agaru-ultra']) == '/agaru-ultra'
