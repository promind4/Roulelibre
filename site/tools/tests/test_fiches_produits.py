# -*- coding: utf-8 -*-
import re, tempfile
from catalogue import charger, chemin_fiche, url_avis
import fiches_produits

P = charger()


def _gen():
    d = tempfile.mkdtemp().replace(chr(92), '/') + '/'
    for p in P:
        fiches_produits.fiche(p, dossier=d)
    return d


def _main(d, p):
    """Contenu de <main> seulement : l'en-tête du site contient lui aussi des liens (menu, bouton partenaire jusqu'au lot D)."""
    h = open(d + chemin_fiche(p), encoding='utf-8').read()
    return h, h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def test_une_fiche_par_modele_publie():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        assert h.count('<h1') == 1 and p['nom'] in m
        assert 'class="badge-mode' in m
        assert m.count('rel="sponsored noopener"') == 1          # un seul bouton marchand dans la fiche
        assert 'href="%s"' % url_avis(p) in m                   # lien vers l'avis
        assert 'Prix relevé le' in m
        assert m.count('class="carte"') == 2
        assert 'AggregateRating' not in h
        assert not re.search(r'(href|src)="(?!/|https?:|#|mailto:)', h), 'lien relatif'


def test_alerte_debridage_seulement_si_debridable():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        assert ('class="notice-reg"' in m) == ('vitesse_debridee' in p['specs'])


def test_location_renvoie_au_simulateur():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        assert ('class="fiche__simu"' in m) == (p['marque'] == 'augment' and 'location' in p['modes'])


def test_titre_distinct_de_l_avis():
    d = _gen()
    for p in P:
        t = re.search(r'<title>(.*?)</title>', open(d + chemin_fiche(p), encoding='utf-8').read()).group(1)
        assert 'avis' not in t.lower() and p['nom'] in t
