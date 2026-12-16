# -*- coding: utf-8 -*-
import re
import aide
from textes_structure import ACCUEIL, CATEGORIES, ISINWHEEL

CLES = ['trottinettes', 'a-louer', 'a-acheter', 'urbaines', 'tout-terrain', 'scooters-electriques']


def _brut(t):
    assert not re.search(r'[<>]|&nbsp;', t), t
    assert not re.search(r'\d+[,.]?\d*\s?€', t), 'prix écrit à la main : ' + t


def test_categories_completes_et_distinctes():
    assert list(CATEGORIES) == CLES
    vus = set()
    for c in CLES:
        d = CATEGORIES[c]
        mots = len(' '.join(d['texte']).split())
        assert 200 <= mots <= 400, (c, mots)
        assert 2 <= len(d['faq']) <= 4
        for t in [d['titre'], d['h1'], d['chapo']] + d['texte'] + [x for qa in d['faq'] for x in qa]:
            _brut(t)
        for para in d['texte']:
            assert para not in vus, 'paragraphe dupliqué'
            vus.add(para)


def test_accueil_et_isinwheel():
    assert len(ACCUEIL['reassurance']) == 4 and 5 <= len(ACCUEIL['faq']) <= 6
    for t in [ACCUEIL['chapo'], ACCUEIL['louer'], ACCUEIL['acheter']] + [x for qa in ACCUEIL['reassurance'] + ACCUEIL['faq'] for x in qa]:
        _brut(t)
    assert 'débrid' in ' '.join(ISINWHEEL['texte']).lower()
    assert 'interdit' in ' '.join(ISINWHEEL['texte']).lower()


def test_jamais_de_mode_operatoire_de_debridage():
    tout = repr((ACCUEIL, CATEGORIES, ISINWHEEL)).lower()
    for interdit in ('comment débrider', 'pour débrider', 'code', 'menu caché', 'paramètre p'):
        assert interdit not in tout, interdit
