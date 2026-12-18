# -*- coding: utf-8 -*-
import aide  # noqa: F401  (ajoute tools/ au chemin d'import)
import catalogue as C

RELEVE = {
    'agaru-ultra': {'achat': 54900, 'stock': 'in-stock', 'grille': {'12': {'5900': 4495, '39900': 1295}, '36': {'5900': 2995, '39900': 1695}}},
    'circular-210-super': {'achat': None, 'stock': 'in-stock', 'grille': {'12': {'2400': 2495}, '36': {'2400': 995}}},
}


NON_PUBLIES = {'isinwheel-s4', 'isinwheel-k4pro', 'isinwheel-u2', 'isinwheel-u3'}   # vitesse contradictoire, ruptures chez le marchand


def test_charger_les_modeles_publies_dans_l_ordre():
    slugs = [p['slug'] for p in C.charger()]
    assert slugs[:7] == ['agaru-smart', 'agaru-ultra', 'circular-210-super', 'e-scooter-360',
                         'isinwheel-s9', 'isinwheel-s9max', 'isinwheel-gt2']
    tous = [p['slug'] for p in C.charger(publies_seulement=False)]
    assert slugs == [s for s in tous if s not in NON_PUBLIES]
    assert [p['ordre'] for p in C.charger()] == sorted(p['ordre'] for p in C.charger())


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
    assert C.offre(p, flux_marque=flux) == {'achat': 17899, 'mensuel_min': None, 'url': 'a', 'stock': None, 'vu_le': '2026-12-15'}
    assert C.offre(p, flux_marque={'offres': {}}) is None


def test_offre_marchand_utilise_la_date_du_modele_si_present(monkeypatch):
    p = {'slug': 'isinwheel-s7', 'marque': 'isinwheel', 'source_prix': {'type': 'awin-flux'}}
    monkeypatch.setattr(C, 'flux', lambda marque: {'offres': {}})
    monkeypatch.setattr(C, 'releve_marchand', lambda marque: {
        'vu_le': '2026-12-17',
        'modeles': {'isinwheel-s7': {'prix': 15899, 'vu_le': '2026-12-18'}},
    })
    assert C.offre(p)['stock'] is None
    assert C.date_prix(p).isoformat() == '2026-12-18'


def test_lien_partenaire_augment_identique_a_l_existant_avec_marque_et_produit():
    ultra = {'slug': 'agaru-ultra', 'marque': 'augment', 'url_marchand': 'https://augment.eco/fr-fr/agaru-ultra/'}
    assert C.lien_partenaire(ultra, 'Voir l’Agaru Ultra sur augment.eco', mq={'augment': {'awinmid': 131358}}) == (
        '<a class="btn btn--ink" href="https://www.awin1.com/cread.php?awinmid=131358&amp;awinaffid=3099440&amp;'
        'ued=https%3A%2F%2Faugment.eco%2Ffr-fr%2Fagaru-ultra%2F&amp;platform=pl" target="_blank" rel="sponsored noopener" '
        'data-marque="augment" data-produit="agaru-ultra">Voir l’Agaru Ultra sur augment.eco</a>')     # plus de flèche (lot F)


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


def test_chemin_fiche_par_categorie():
    from catalogue import url_fiche
    assert url_fiche({'categorie': 'velo', 'slug': 'isinwheel-m60'}) == '/velos-electriques/isinwheel-m60'
    assert url_fiche({'categorie': 'trottinette-enfant', 'slug': 'isinwheel-mini'}) == '/enfants/isinwheel-mini'
    assert url_fiche({'categorie': 'moto-enfant', 'slug': 'isinwheel-a12'}) == '/enfants/isinwheel-a12'
    assert url_fiche({'categorie': 'trottinette', 'slug': 'isinwheel-gt4'}) == '/trottinettes/isinwheel-gt4'


def test_url_avis():
    from catalogue import url_avis, charger
    P = {p['slug']: p for p in charger()}
    assert url_avis(P['agaru-ultra']) == '/agaru-ultra'
    assert url_avis(P['isinwheel-mini']) is None            # pas d'avis détaillé pour ce modèle


def test_lien_profond_sans_double_encodage():
    """Les adresses marchandes déjà encodées (%C2%AE pour ®) sont encodées une seule fois dans le paramètre ued :
    AWIN le décode une fois et retrouve exactement la page du marchand."""
    import urllib.parse
    vus = 0
    for p in C.charger(publies_seulement=False):
        assert '%25' not in p['url_marchand'] and p['url_marchand'].isascii(), p['slug']
        lien = C.url_affiliee(p['marque'], p['url_marchand']).replace('&amp;', '&')
        ued = urllib.parse.parse_qs(urllib.parse.urlparse(lien).query)['ued']
        assert ued == [p['url_marchand']], p['slug']
        if '%C2%AE' in p['url_marchand']:
            vus += 1
            assert '%25C2%25AE' in lien and '%2525' not in lien
            assert 'href="%s"' % C.url_affiliee(p['marque'], p['url_marchand']) in C.lien_partenaire(p, 'Voir')
    assert vus >= 1
