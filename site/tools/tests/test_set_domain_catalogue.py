# -*- coding: utf-8 -*-
import datetime
import pytest
import aide
import catalogue as C

MARQUES_FACTICES = {
    'augment': {'nom': 'Augment', 'vendeur': {'nom': 'Augment', 'url': 'https://www.augment.eco'}},
    'isinwheel': {'nom': 'isinwheel', 'vendeur': {'nom': 'isinwheel.fr', 'url': 'https://www.isinwheel.fr'}},
}
GT2 = {'slug': 'isinwheel-gt2', 'nom': 'isinwheel GT2', 'marque': 'isinwheel', 'categorie': 'trottinette', 'modes': ['achat'], 'page': 'isinwheel-gt2.html',
       'description': 'D.', 'url_marchand': 'https://www.isinwheel.fr/products/gt2', 'source_prix': {'type': 'awin-flux'}, 'image': 'https://cdn.example/gt2.jpg'}

OFFRE = {'achat': 52899, 'mensuel_min': None, 'url': 'u', 'stock': 'in-stock', 'vu_le': '2026-12-16T09:00:00'}


def _factice(sd, monkeypatch, catalogue, offre):
    monkeypatch.setattr(sd, 'CATALOGUE', catalogue)
    monkeypatch.setattr(sd, 'MARQUES', MARQUES_FACTICES)
    monkeypatch.setattr(sd, 'offre', offre)
    monkeypatch.setattr(sd, 'date_prix', lambda p, r=None, f=None: datetime.date.fromisoformat(offre(p, r)['vu_le'][:10]))


def test_bloc_autres_marques_et_prix_augment_inchanges(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    avant = sd.prix_llms(sd.RELEVE)
    _factice(sd, monkeypatch, [GT2], lambda p, r=None, f=None: OFFRE)
    assert sd.prix_llms(sd.RELEVE) == avant and len(avant.splitlines()) == 4 and 'isinwheel' not in avant
    assert sd.prix_llms_autres(sd.RELEVE) == (
        '\n## Autres marques (France, achat seul)\n\n'
        '- [isinwheel GT2](%s/trottinettes/isinwheel-gt2) : 528,99 € à l\'achat (prix relevé le 16/12/2026 sur isinwheel.fr, lien partenaire AWIN).\n' % sd.SITE)


def test_bloc_autres_marques_vide_sans_modele_publie_avec_offre(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    augment = dict(GT2, marque='augment', source_prix={'type': 'releve'})
    _factice(sd, monkeypatch, [GT2, augment], lambda p, r=None, f=None: None)
    assert sd.prix_llms_autres(sd.RELEVE) == ''
    _factice(sd, monkeypatch, [augment], lambda p, r=None, f=None: OFFRE)
    assert sd.prix_llms_autres(sd.RELEVE) == ''
    _factice(sd, monkeypatch, [], lambda p, r=None, f=None: OFFRE)
    assert sd.prix_llms_autres(sd.RELEVE) == ''


def test_date_obligatoire_pour_un_modele_du_flux(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    monkeypatch.setattr(sd, 'CATALOGUE', [GT2])
    monkeypatch.setattr(sd, 'MARQUES', MARQUES_FACTICES)
    monkeypatch.setattr(sd, 'offre', lambda p, r=None, f=None: dict(OFFRE, vu_le=None))
    monkeypatch.setattr(C, 'offre', lambda p, r=None, f=None: dict(OFFRE, vu_le=None))
    with pytest.raises(ValueError):
        sd.prix_llms_autres(sd.RELEVE)


def test_pages_et_libelles_issus_du_catalogue(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    for p in sd.CATALOGUE:
        assert p['page'] in sd.PAGES and p['page'] in sd.LABELS
    assert [x['name'] for x in sd.PRODUITS_ACCUEIL] == [p['nom'] for p in sd.CATALOGUE if p['marque'] == 'augment']


def test_modele_publie_a_sa_page_au_sitemap_et_un_product(monkeypatch, tmp_path):
    """Teste le balisage Product d'un modèle du flux et la règle d'enregistrement des pages (reproduite), pas la génération complète : le test de bout en bout (sitemap, JSON-LD de la page) se fait à la tâche 9."""
    sd = aide.charger_set_domain(monkeypatch)
    assert all(sd.PAGES[p['page']][0] == '/' + p['page'][:-5] for p in sd.CATALOGUE)
    monkeypatch.setattr(sd, 'CATALOGUE', sd.CATALOGUE + [GT2])
    monkeypatch.setattr(sd, 'MARQUES', dict(sd.MARQUES, **{'isinwheel': MARQUES_FACTICES['isinwheel']}))
    monkeypatch.setattr(sd, 'offre', lambda p, r=None, f=None: {'achat': 52899, 'mensuel_min': None, 'url': 'u', 'stock': 'in-stock', 'vu_le': '2026-12-16'} if p is GT2 else None)
    ld = sd.product(GT2)
    assert ld['@type'] == 'Product' and ld['name'] == 'isinwheel GT2' and ld['offers']['price'] == '528.99'
    # la boucle d'enregistrement des pages (reproduite) donne le chemin attendu
    pages, labels = {}, {}
    for p in sd.CATALOGUE:
        pages.setdefault(p['page'], ('/' + p['page'][:-5], 'website'))
        labels.setdefault(p['page'], p['nom'])
    assert pages['isinwheel-gt2.html'] == ('/isinwheel-gt2', 'website') and labels['isinwheel-gt2.html'] == 'isinwheel GT2'
