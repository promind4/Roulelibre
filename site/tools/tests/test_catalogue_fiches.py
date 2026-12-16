# -*- coding: utf-8 -*-
"""Données des fiches produits : complètes, sourcées, sans HTML."""
import re
import pytest
import aide  # noqa: F401  (ajoute tools/ au chemin d'import)
from catalogue import charger

P = charger()
USAGES = {'urbaine', 'tout-terrain'}
SPECS_TEXTE_OK = {'moteur', 'roues', 'freins', 'etancheite', 'suspensions', 'pneus',
                  'batterie'}    # lot D : « 48 V, 13 Ah » tel que l'écrit le fabricant, plutôt qu'un Wh calculé (rien de déduit)


@pytest.mark.parametrize('p', P, ids=[p['slug'] for p in P])
def test_champs_fiche(p):
    assert p.get('usage') in USAGES or p['categorie'] != 'trottinette'
    assert len(p['points_forts']) == 3
    if p['page'] is not None:  # pour_qui, moins_adapte et faq : obligatoires seulement pour les modèles qui ont une page d'avis
        assert len(p['pour_qui']) == 3
        assert len(p['moins_adapte']) == 2
        assert 1 <= len(p['faq']) <= 3 and all(len(qa) == 2 for qa in p['faq'])
    for t in p['points_forts'] + p.get('pour_qui', []) + p.get('moins_adapte', []) + [x for qa in p.get('faq', []) for x in qa]:
        assert not re.search(r'[<>]|&nbsp;', t), t          # texte brut : la typographie est faite au rendu
        assert len(t) <= 220, t


@pytest.mark.parametrize('p', P, ids=[p['slug'] for p in P])
def test_alternatives(p):
    slugs = {x['slug'] for x in P}
    assert len(p['alternatives']) == 2 and p['slug'] not in p['alternatives']
    assert set(p['alternatives']) <= slugs


@pytest.mark.parametrize('p', P, ids=[p['slug'] for p in P])
def test_specs_sourcees(p):
    for k, s in p['specs'].items():
        assert s['source_url'].startswith('https://') and re.match(r'\d{4}-\d{2}-\d{2}$', s['verifie_le']), k
        if isinstance(s['valeur'], str):
            assert k in SPECS_TEXTE_OK, k
        else:
            assert s['unite'], k
