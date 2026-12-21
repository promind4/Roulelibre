# -*- coding: utf-8 -*-
import re, tempfile
from catalogue import charger, chemin_fiche, url_avis, url_fiche, offre
import fiches_produits
from composants import similaires

P = charger()
PAR_SLUG = {p['slug']: p for p in P}
_CACHE = {}


def _gen():
    if 'd' not in _CACHE:
        d = tempfile.mkdtemp().replace(chr(92), '/') + '/'
        for p in P:
            fiches_produits.fiche(p, dossier=d)
        _CACHE['d'] = d
    return _CACHE['d']


def _main(d, p):
    """Contenu de <main> seulement : l'en-tête du site contient lui aussi des liens (menu)."""
    h = open(d + chemin_fiche(p), encoding='utf-8').read()
    return h, h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def test_une_fiche_par_modele_publie():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        assert h.count('<h1') == 1 and p['nom'] in m
        # un bouton marchand, plus « Lire tous les avis » quand la fiche a des avis clients (lot G)
        assert m.count('rel="sponsored noopener"') == 1 + ('id="avis"' in m), p['slug']
        assert 'Prix relevé' not in m and 'fiche__date' not in m          # date du relevé non affichée (lot F)
        desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
        assert 'relevé le' not in desc.lower() and not re.search(r'\d{1,2} \w+ 20\d\d', desc), p['slug']   # ni date dans la meta (lot F)
        assert ('au moment de la commande fait foi' in m.split('art__alts')[0]) == (offre(p) is not None), p['slug']
        assert '→' not in m and 'class="arr"' not in m
        alts = similaires(p, PAR_SLUG)                       # lot J : 4 modèles proches
        assert len(alts) == 4 and m.count('class="carte"') == 4, p['slug']
        for a in alts:
            assert 'href="%s"' % url_fiche(PAR_SLUG[a]) in m
        assert 'AggregateRating' not in h
        assert not re.search(r'(href|src)="(?!/|https?:|#|mailto:)', h), 'lien relatif'


def test_sections_seulement_si_les_donnees_existent():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        assert ('id="pourqui-t"' in m) == bool(p.get('pour_qui')), p['slug']
        assert ('id="faq-t"' in m), p['slug']                    # lot L : une FAQ sur chaque fiche (écrite à la main ou construite depuis le catalogue)
        assert ('>Notre avis détaillé</a>' in m) == bool(p.get('page')), p['slug']          # lot J : bouton à côté de « Voir l'offre"
        if p.get('page'):
            assert 'href="%s"' % url_avis(p) in m
        assert 'class="pictos"' in m and 'id="tech-t"' not in m          # lot H : pictogrammes au lieu du tableau


def test_badge_location_seulement_sur_les_fiches_augment():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        assert ('class="badge-mode' in m.split('art__alts')[0]) == (p['marque'] == 'augment' and 'location' in p['modes']), p['slug']
        assert '>Achat</span>' not in m


def test_prix_absent():
    """Lot G : plus de « Voir le prix sur … » ; chaque fiche publiée a un prix (flux AWIN, relevé augment.eco ou relevé du marchand)."""
    d = _gen()
    for p in P:
        assert offre(p) is not None, p['slug']
        h, m = _main(d, p)
        assert 'Voir le prix' not in m and 'Prix relevé le' not in m


def test_alerte_debridage_seulement_si_bridee_et_debridable():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        v = p['specs'].get('vitesse_max', {}).get('valeur', 0)
        assert ('class="notice-reg"' in m) == ('vitesse_debridee' in p['specs'] and v <= 25), p['slug']


def test_voie_privee_au_dela_de_25():
    d = _gen()
    for p in P:
        h, m = _main(d, p)
        v = p['specs'].get('vitesse_max', {}).get('valeur', 0)
        attendu = v > 25 and p['categorie'] in ('trottinette', 'velo')
        haut = m.split('id="tech-t"')[0]
        assert haut.count('Usage sur voie privée en France') == (1 if attendu else 0), p['slug']


def test_age_minimal_des_enfants():
    d = _gen()
    for p in P:
        if 'age_min' in p['specs']:
            assert 'Âge minimal' in _main(d, p)[1].split('id="tech-t"')[0], p['slug']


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


def test_adresses_par_categorie():
    d = _gen()
    for slug, dossier in (('isinwheel-m60', 'velos-electriques'), ('isinwheel-mini', 'enfants'), ('isinwheel-a12', 'enfants'),
                          ('isinwheel-gt4', 'trottinettes'), ('e-scooter-360', 'scooters-electriques')):
        assert chemin_fiche(PAR_SLUG[slug]) == '%s/%s.html' % (dossier, slug)
        assert open(d + chemin_fiche(PAR_SLUG[slug]), encoding='utf-8').read()
