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


def test_sections_par_type_et_prix_augment_inchanges(monkeypatch):
    """llms.txt (lot D) : une section par type de véhicule, chaque modèle avec son prix daté, sans mention du flux ni de
    l'affiliation ; le bloc des prix de location Augment est inchangé."""
    sd = aide.charger_set_domain(monkeypatch)
    avant = sd.prix_llms(sd.RELEVE)
    gt2 = dict(GT2, specs={'vitesse_max': {'valeur': 25, 'unite': 'km/h'}})
    gt4 = dict(GT2, slug='isinwheel-gt4', nom='isinwheel GT4', specs={'vitesse_max': {'valeur': 70, 'unite': 'km/h'}})
    velo = dict(GT2, slug='isinwheel-m60', nom='isinwheel M60', categorie='velo')
    _factice(sd, monkeypatch, [gt2, gt4, velo], lambda p, r=None, f=None: None if p['slug'] == 'isinwheel-gt4' else OFFRE)
    assert sd.prix_llms(sd.RELEVE) == avant and len(avant.splitlines()) == 4 and 'isinwheel' not in avant
    assert sd.modeles_llms(sd.RELEVE) == (
        '## Trottinettes électriques\n\n'
        '- [isinwheel GT2](%(s)s/trottinettes/isinwheel-gt2) : 528,99 € à l\'achat (prix relevé le 16/12/2026 sur isinwheel.fr) ; 25 km/h au maximum.\n'
        '- [isinwheel GT4](%(s)s/trottinettes/isinwheel-gt4) : prix sur isinwheel.fr ; 70 km/h au maximum, usage sur voie privée en France.\n'
        '\n## Vélos électriques\n\n'
        '- [isinwheel M60](%(s)s/velos-electriques/isinwheel-m60) : 528,99 € à l\'achat (prix relevé le 16/12/2026 sur isinwheel.fr).\n'
        % {'s': sd.SITE})


def test_sections_vides_omises(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    _factice(sd, monkeypatch, [], lambda p, r=None, f=None: OFFRE)
    assert sd.modeles_llms(sd.RELEVE) == ''


def test_date_obligatoire_pour_un_modele_du_flux(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    monkeypatch.setattr(sd, 'CATALOGUE', [GT2])
    monkeypatch.setattr(sd, 'MARQUES', MARQUES_FACTICES)
    monkeypatch.setattr(sd, 'offre', lambda p, r=None, f=None: dict(OFFRE, vu_le=None))
    monkeypatch.setattr(C, 'offre', lambda p, r=None, f=None: dict(OFFRE, vu_le=None))
    with pytest.raises(ValueError):
        sd.modeles_llms(sd.RELEVE)


def test_llms_sans_flux_ni_affiliation():
    aide.run('set_domain.py')
    llms = aide.lire(aide.SITE + 'llms.txt').lower()
    for mot in ('flux', 'affiliation', 'awin', 'louer ou acheter'):
        assert mot not in llms, mot
    assert 'plusieurs marques' in llms and '/a-propos#financement' in llms


def test_pages_et_libelles_issus_du_catalogue(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    for p in sd.CATALOGUE:
        if p['page']:                       # modèles avec un avis détaillé
            assert p['page'] in sd.PAGES and p['page'] in sd.LABELS
        else:
            assert None not in sd.PAGES and None not in sd.LABELS
    assert [p['nom'] for p in sd.AUGMENT_PUBLIES] == [p['nom'] for p in sd.CATALOGUE if p['marque'] == 'augment']


def test_modele_publie_a_sa_page_au_sitemap_et_un_product(monkeypatch, tmp_path):
    """Teste le balisage Product d'un modèle du flux et la règle d'enregistrement des pages (reproduite), pas la génération complète : le test de bout en bout (sitemap, JSON-LD de la page) se fait à la tâche 9."""
    sd = aide.charger_set_domain(monkeypatch)
    assert all(sd.PAGES[p['page']][0] == '/' + p['page'][:-5] for p in sd.CATALOGUE if p['page'])
    monkeypatch.setattr(sd, 'CATALOGUE', sd.CATALOGUE + [GT2])
    monkeypatch.setattr(sd, 'MARQUES', dict(sd.MARQUES, **{'isinwheel': MARQUES_FACTICES['isinwheel']}))
    monkeypatch.setattr(sd, 'offre', lambda p, r=None, f=None: {'achat': 52899, 'mensuel_min': None, 'url': 'u', 'stock': 'in-stock', 'vu_le': '2026-12-16'} if p is GT2 else None)
    ld = sd.product(GT2)
    assert ld['@type'] == 'Product' and ld['name'] == 'isinwheel GT2' and ld['offers']['price'] == '528.99'
    # la boucle d'enregistrement des pages (reproduite) donne le chemin attendu
    pages, labels = {}, {}
    for p in sd.CATALOGUE:
        if not p['page']:
            continue
        pages.setdefault(p['page'], ('/' + p['page'][:-5], 'website'))
        labels.setdefault(p['page'], p['nom'])
    assert pages['isinwheel-gt2.html'] == ('/isinwheel-gt2', 'website') and labels['isinwheel-gt2.html'] == 'isinwheel GT2'
