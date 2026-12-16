# -*- coding: utf-8 -*-
"""Gabarit page() : rendu Augment inchangé, paramètres marchand / date / image distante."""
import datetime, re, tempfile
import pytest
import aide
import catalogue
import pages_produits

REF_FICHES = aide.REF + 'fiches/'
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']


def _norm(t):
    return re.sub(r'main\.js\?v=[0-9a-z]+', 'main.js?v=X', t.replace(chr(13) + chr(10), chr(10)))


def test_fiches_augment_inchangees():
    """Référence figée (tests/reference/fiches/) : le gabarit régénère les 4 fiches Augment à l'identique.
    La date « Prix vérifiés le » est forcée par p['date_prix'] à celle de la référence, pour que le test
    ne dépende pas du dernier relevé ; la lecture de date_releve() reste couverte par test_date_prix."""
    with tempfile.TemporaryDirectory() as d:
        d = d.replace(chr(92), '/') + '/'
        for p in (pages_produits.ULTRA, pages_produits.S360, pages_produits.SMART, pages_produits.CIRCULAR):
            ref = aide.lire(REF_FICHES + p['fichier'])
            j, m, a = re.search(r'Prix vérifiés le (\d+) (\S+) (\d{4})', ref).groups()
            q = dict(p, date_prix=datetime.date(int(a), MOIS.index(m) + 1, int(j)))
            pages_produits.page(q, dossier=d)
            assert _norm(aide.lire(d + p['fichier'])) == _norm(ref), p['fichier']


def test_date_prix():
    cat = catalogue.charger()
    aug = next(p for p in cat if p['source_prix']['type'] == 'tracker-augment')
    assert catalogue.date_prix(aug) == catalogue.date_releve()
    fake = {'source_prix': {'type': 'awin-flux'}, 'marque': 'x', 'slug': 'm'}
    flux = {'offres': {'m': [{'prix': 60000, 'url_affiliee': 'u1', 'vu_le': '2026-12-10'},
                             {'prix': 50000, 'url_affiliee': 'u2', 'vu_le': '2026-12-16'}]}}
    assert catalogue.date_prix(fake, flux_marque=flux) == datetime.date(2026, 12, 16)


def test_date_prix_sans_offre():
    fake = {'source_prix': {'type': 'awin-flux'}, 'marque': 'x', 'slug': 'm'}
    with pytest.raises(ValueError, match='date des prix indéterminée'):
        catalogue.date_prix(fake, flux_marque={'offres': {}})
    with pytest.raises(ValueError):
        catalogue.date_prix(fake, flux_marque={'offres': {'m': [{'prix': 1, 'url_affiliee': 'u', 'vu_le': None}]}})


def test_page_parametree():
    p = dict(pages_produits.ULTRA, fichier='fiche-test.html', marchand='isinwheel.fr', date_prix=datetime.date(2026, 12, 16),
             hero_distant=('https://cdn.example/x.jpg?v=1&w=800', 1000, 1000, 'Alt'))
    with tempfile.TemporaryDirectory() as d:
        pages_produits.page(p, dossier=d.replace(chr(92), '/') + '/')
        h = open(d + '/fiche-test.html', encoding='utf-8').read()
    assert 'Prix vérifiés le 16 décembre 2026' in h
    assert 'Le bouton vers isinwheel.fr est un lien partenaire' in h
    assert 'le prix affiché sur isinwheel.fr au moment de la commande fait foi' in h
    assert '<img src="https://cdn.example/x.jpg?v=1&amp;w=800" width="1000" height="1000"' in h
    assert 'srcset' not in h.split('art__hero', 1)[1].split('</figure>', 1)[0]
