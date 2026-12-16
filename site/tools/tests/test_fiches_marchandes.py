# -*- coding: utf-8 -*-
"""Lot G : fiches façon site marchand (galerie, encadré du marchand, avis clients, lien affilié, page /catalogue)."""
import os, re
import aide
from catalogue import charger, chemin_fiche, marques, releve_marchand, offre

P = charger()


def _main(p):
    h = aide.lire(aide.SITE + chemin_fiche(p))
    return h, h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def test_bouton_marchand_toujours_affilie():
    """Chaque bouton « Voir l'offre » et « Lire tous les avis » passe par AWIN : le clic est compté."""
    for p in P:
        _, m = _main(p)
        liens = re.findall(r'<a class="[^"]*" href="([^"]+)" target="_blank" rel="sponsored noopener"', m)
        assert liens, p['slug']
        for href in liens:
            assert href.startswith('https://www.awin1.com/cread.php?awinmid=%s&amp;awinaffid=' % marques()[p['marque']]['awinmid']), (p['slug'], href)


def test_galerie_cinq_images_au_plus_et_fichiers_presents():
    for p in P:
        vues = [p['image']] + p.get('galerie', [])
        assert len(vues) <= 5, p['slug']
        for v in vues:
            assert os.path.exists(aide.SITE + 'img/' + v), v
        _, m = _main(p)
        if p.get('galerie'):
            assert m.count('data-vignette') == len(vues), p['slug']
    isin = [p for p in P if p['marque'] == 'isinwheel']
    assert all(len(p['galerie']) == 4 for p in isin)          # image détourée + 4 photos de la fiche marchand


def test_fiche_technique_ouverte_par_defaut():
    for p in P:
        _, m = _main(p)
        assert '<details class="fiche__tech" open>' in m, p['slug']


def test_encadre_du_marchand_source_et_garantie_du_modele():
    service = marques()['isinwheel']['service']
    assert service and all(s['source_url'].startswith('https://www.isinwheel.fr/') and s['verifie_le'] and s['citation'] for s in service)
    for p in P:
        _, m = _main(p)
        if p['marque'] != 'isinwheel':
            assert 'fiche__service' not in m, p['slug']
            continue
        assert 'class="fiche__service"' in m and 'Livraison gratuite' in m
        g = p['specs'].get('garantie')
        if not g:                       # garantie absente de la fiche du fabricant : aucune ligne inventée
            assert 'Garantie' not in m.split('fiche__service', 1)[1].split('</ul>', 1)[0], p['slug']
            continue
        assert re.search(r'Garantie %d(&nbsp;| )%s' % (g['valeur'], g['unite']), m), p['slug']     # garantie du modèle, pas de « 2 ans pour tous »


def test_avis_clients_releves_sans_nom_ni_note_structuree():
    r = releve_marchand('isinwheel')
    assert r['vu_le'] and r['source']
    for p in P:
        h, m = _main(p)
        assert 'AggregateRating' not in h and '"review"' not in h          # avis publiés sur un autre site : pas de balisage
        mod = r['modeles'].get(p['slug'], {})
        assert ('id="avis"' in m) == bool(mod.get('nb_avis')), p['slug']
        for a in mod.get('avis', []):
            assert 20 <= len(a['texte']) <= 280 and set(a) == {'texte'}, p['slug']
            assert 'Votre client' not in a['texte']


def test_prix_du_releve_pour_les_modeles_hors_flux():
    r = releve_marchand('isinwheel')['modeles']
    for p in P:
        o = offre(p)
        assert o and (o['achat'] or o['mensuel_min']), p['slug']
        if o.get('url') is None and p['marque'] == 'isinwheel':
            assert o['achat'] == r[p['slug']]['prix'], p['slug']


def test_page_catalogue_tous_les_modeles_avec_filtres():
    h = aide.lire(aide.SITE + 'catalogue.html')
    assert h.count('<article class="carte"') == len(P)
    assert 'data-filtres' in h and 'data-filtre="scooter"' in h
    assert '<link rel="canonical" href="https://www.roulelibre.fr/catalogue">' in h
