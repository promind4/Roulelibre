# -*- coding: utf-8 -*-
import datetime
import pytest
import aide
import catalogue as C


def test_date_du_dernier_releve_date(tmp_path):
    for nom in ('releve_2026-11-08.json', 'releve_2026-12-07.json', 'releve_dernier.json', 'etat_site.json'):
        (tmp_path / nom).write_text('{}', encoding='utf-8')
    d = str(tmp_path).replace('\\', '/') + '/'
    assert C.date_releve(d) == datetime.date(2026, 12, 7)


def test_sans_releve_date_erreur(tmp_path):
    with pytest.raises(FileNotFoundError):
        C.date_releve(str(tmp_path).replace('\\', '/') + '/')


def test_fiches_n_utilisent_plus_la_date_du_jour():
    assert 'date.today()' not in aide.lire(aide.TOOLS + 'pages_produits.py')
