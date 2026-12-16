# -*- coding: utf-8 -*-
import re
import aide
from textes_structure import ACCUEIL, CATEGORIES, ISINWHEEL

CLES = ['trottinettes', 'urbaines', 'tout-terrain', 'velos-electriques', 'enfants', 'scooters-electriques']
INTERDITS = ('flux', 'affiliation', 'partenaire', 'financ', 'louer ou acheter', 'location et achat', 'à louer', 'à acheter')


def _brut(t):
    assert not re.search(r'[<>]|&nbsp;', t), t
    assert not re.search(r'\d+[,.]?\d*\s?€', t), 'prix écrit à la main : ' + t


def test_categories_completes_et_distinctes():
    assert list(CATEGORIES) == CLES
    vus = set()
    for c in CLES:
        d = CATEGORIES[c]
        mots = len(' '.join(d['texte'] + d['puces']).split())
        assert 80 <= mots <= 150, (c, mots)                 # lot D : le strict minimum de texte
        assert 3 <= len(d['puces']) <= 5 and len(d['faq']) == 2, c
        for t in [d['titre'], d['h1'], d['chapo']] + d['texte'] + d['puces'] + [x for qa in d['faq'] for x in qa]:
            _brut(t)
        for para in d['texte'] + d['puces']:
            assert para not in vus, 'paragraphe dupliqué'
            vus.add(para)


def test_accueil_et_isinwheel():
    assert 1 <= len(ACCUEIL['faq']) <= 4
    assert 'louer' not in ACCUEIL and 'acheter' not in ACCUEIL and 'reassurance' not in ACCUEIL
    for t in [ACCUEIL['chapo']] + [x for qa in ACCUEIL['faq'] for x in qa]:
        _brut(t)
    # page isinwheel : chapo d'une phrase, plus de puces (lot F), 2 questions au plus, plus d'affirmation « bridées à 25 km/h »
    assert ISINWHEEL['chapo'].count('. ') == 0 and 'puces' not in ISINWHEEL and len(ISINWHEEL['faq']) <= 2
    assert not ISINWHEEL['texte']
    for t in [ISINWHEEL['chapo']] + [x for qa in ISINWHEEL['faq'] for x in qa]:
        _brut(t)
    assert 'voies privées' in ' '.join(r for _, r in ISINWHEEL['faq'])          # info voie privée gardée dans la FAQ
    assert 'bridé' not in repr(ISINWHEEL).lower()


def test_ni_flux_ni_affiliation_ni_louer_ou_acheter():
    """Consigne de l'éditeur (lot D) : aucune mention du flux, du partenaire, de l'affiliation ni du financement du site,
    pas d'angle « louer ou acheter » dans les textes de structure."""
    tout = repr((ACCUEIL, CATEGORIES, ISINWHEEL)).lower()
    for mot in INTERDITS:
        assert mot not in tout, mot


def test_faq_vitesse_juste():
    """Des modèles plus rapides que 25 km/h sont publiés : la FAQ du catalogue ne dit plus « Oui » à « limitées à 25 km/h ? »."""
    q, r = next(qa for qa in CATEGORIES['trottinettes']['faq'] if '25 km/h' in qa[0])
    assert r.startswith('Non.') and 'voies privées' in r


def test_jamais_de_mode_operatoire_de_debridage():
    tout = repr((ACCUEIL, CATEGORIES, ISINWHEEL)).lower()
    for interdit in ('comment débrider', 'pour débrider', 'code', 'menu caché', 'paramètre p'):
        assert interdit not in tout, interdit
