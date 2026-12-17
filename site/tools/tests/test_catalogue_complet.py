# -*- coding: utf-8 -*-
"""Catalogue isinwheel complet (lot D) : chaque véhicule a ses champs, une image et une page marchand, des specs sourcées.
Les modèles non publiés sont vérifiés aussi : ils doivent être prêts le jour où ils le seront."""
import re
import pytest
import aide  # noqa: F401  (ajoute tools/ au chemin d'import)
from catalogue import charger

TOUS = charger(publies_seulement=False)
ISW = [p for p in TOUS if p['marque'] == 'isinwheel']
CATEGORIES = {'trottinette', 'trottinette-enfant', 'velo', 'moto-enfant', 'scooter'}   # lot I : H7 Pro en scooter
USAGES = {'urbaine', 'tout-terrain'}
# Modèles sans vitesse maximale retenue : la fiche du marchand donne deux valeurs contradictoires. Jamais publiés en l'état.
SANS_VITESSE = {'isinwheel-s4'}  # 15 km/h dans la description, 19 km/h dans le tableau de la fiche


def test_catalogue_isinwheel_complet():
    assert len(ISW) >= 30
    assert {p['categorie'] for p in ISW} == CATEGORIES


@pytest.mark.parametrize('p', ISW, ids=[p['slug'] for p in ISW])
def test_champs_obligatoires(p):
    assert re.match(r'isinwheel-[a-z0-9]+(-[a-z0-9]+)*$', p['slug'])
    assert p['nom'].startswith('isinwheel ') and p['marque'] == 'isinwheel'
    assert isinstance(p['ordre'], int) and isinstance(p['publie'], bool)
    assert p['modes'] == ['achat'] and p['etat'] == 'neuf' and p['source_prix'] == {'type': 'awin-flux'}
    assert p['categorie'] in CATEGORIES
    if p['categorie'] == 'trottinette':
        assert p['usage'] in USAGES and isinstance(p.get('siege', False), bool)
    assert p['image'].startswith('produits/') and p['image_marchand'].startswith('https://cdn.shopify.com/') and p['image_marchand_l'] > 0 and p['image_marchand_h'] > 0
    assert p['url_marchand'].startswith('https://www.isinwheel.fr/products/')
    assert p['description'] and len(p['points_forts']) == 3


@pytest.mark.parametrize('p', ISW, ids=[p['slug'] for p in ISW])
def test_specs_sourcees_et_vitesse(p):
    for k, s in p['specs'].items():
        assert s['source_url'].startswith('https://') and re.match(r'\d{4}-\d{2}-\d{2}$', s['verifie_le']), k
    if p['slug'] in SANS_VITESSE:
        assert not p['publie'] and 'vitesse_max' not in p['specs']
    else:
        v = p['specs']['vitesse_max']
        assert v['unite'] == 'km/h' and v['valeur'] > 0 and v['source_url'].startswith('https://www.isinwheel.fr/products/')


@pytest.mark.parametrize('p', ISW, ids=[p['slug'] for p in ISW])
def test_textes_sobres(p):
    for t in [p['description']] + p['points_forts']:
        assert "'" not in t, t                                # apostrophe typographique
        assert not re.search(r'[<>]|&nbsp;', t), t
        assert 'débrid' not in t.lower(), t
        assert not re.search(r'jusqu’à(?! \d)', t), t          # pas de « jusqu’à » sans valeur


def test_aucun_doublon():
    for champ in ('url_marchand', 'nom', 'slug'):
        valeurs = [p[champ] for p in ISW]
        assert len(valeurs) == len(set(valeurs)), champ


@pytest.mark.parametrize('p', ISW, ids=[p['slug'] for p in ISW])
def test_alternatives_de_la_meme_categorie(p):
    """Deux alternatives existantes ; de la même catégorie, sauf quand elle compte moins de trois modèles (motos enfant) :
    la première est alors de la même catégorie."""
    par_slug = {x['slug']: x for x in TOUS}
    alt = p['alternatives']
    assert len(alt) == 2 and p['slug'] not in alt and set(alt) <= set(par_slug)
    if p['publie']:
        assert all(par_slug[a]['publie'] for a in alt), alt
    meme = [x for x in ISW if x['categorie'] == p['categorie']]
    if len(meme) >= 3:
        assert all(par_slug[a]['categorie'] == p['categorie'] for a in alt), alt
    else:
        assert par_slug[alt[0]]['categorie'] == p['categorie'], alt
