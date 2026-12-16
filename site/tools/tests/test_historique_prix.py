# -*- coding: utf-8 -*-
import datetime
import aide  # noqa: F401
import historique_prix as H

J0 = datetime.date(2026, 11, 1)


def histo(jours, prix):
    return [{'jour': (J0 + datetime.timedelta(days=i)).isoformat(), 'prix': {'s9': {'achat': prix, 'mensuel_min': None}}} for i in range(jours)]


def test_vraie_baisse_apres_30_jours():
    h, jour = histo(31, 30000), (J0 + datetime.timedelta(days=31)).isoformat()
    assert H.vraie_baisse(h, 's9', 28000, jour) is True
    assert H.vraie_baisse(h, 's9', 29000, jour) is False


def test_pas_de_baisse_sans_30_jours_d_historique():
    assert H.vraie_baisse(histo(10, 30000), 's9', 10000, (J0 + datetime.timedelta(days=10)).isoformat()) is False


def test_pas_de_baisse_sans_prix():
    assert H.vraie_baisse(histo(31, 30000), 's9', None, (J0 + datetime.timedelta(days=31)).isoformat()) is False


def test_ajouter_une_seule_ligne_par_jour(tmp_path):
    f = str(tmp_path / 'h.jsonl')
    assert H.ajouter({'jour': '2026-12-15', 'prix': {}}, f) is True
    assert H.ajouter({'jour': '2026-12-15', 'prix': {}}, f) is False
    assert H.ajouter({'jour': '2026-12-16', 'prix': {}}, f) is True
    assert [l['jour'] for l in H.lire(f)] == ['2026-12-15', '2026-12-16']


def test_ligne_porte_la_date_du_releve_augment(monkeypatch, tmp_path):
    import datetime
    f = str(tmp_path / 'h.jsonl')
    monkeypatch.setattr(H, 'FICHIER', f)
    import catalogue
    monkeypatch.setattr(catalogue, 'date_releve', lambda dossier=None: datetime.date(2026, 12, 7))
    H.main()
    assert H.lire(f)[-1]['releve_augment'] == '2026-12-07'
