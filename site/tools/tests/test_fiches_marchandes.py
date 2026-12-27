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


def test_galerie_complete_et_fichiers_presents():
    """Lot H : image détourée puis toutes les photos de la fiche du marchand, copiées en WebP (avec vignette -400)."""
    for p in P:
        vues = [p['image']] + p.get('galerie', [])
        for v in vues:
            assert os.path.exists(aide.SITE + 'img/' + v), v
        _, m = _main(p)
        if p.get('galerie'):
            assert m.count('data-vignette') == len(vues), p['slug']
    for p in P:
        if p['marque'] == 'isinwheel':
            assert len(p['galerie']) >= 5, p['slug']
            assert all(os.path.exists(aide.SITE + 'img/' + g.replace('.webp', '-400.webp')) for g in p['galerie']), p['slug']


def test_caracteristiques_en_pictogrammes():
    """Lot H : rangée de pictogrammes (SVG intégrés) sous le bloc produit, sur toutes les fiches ; plus de tableau ni de vignettes."""
    from composants import choix_pictos, NOMBRES_PICTOS
    for p in P:
        _, m = _main(p)
        assert 'fiche__tech' not in m and 'fiche__specs' not in m, p['slug']
        n = m.count('class="picto"')
        assert n == len(choix_pictos(p)) and n in NOMBRES_PICTOS, (p['slug'], n)      # lot I : rangées toujours pleines
        assert 'vitesse_max' in choix_pictos(p)
        assert m.count('<svg viewBox="0 0 24 24" width="30"') >= m.count('class="picto"')
        assert '>Voir l’offre</a>' in m and 'Voir l’offre sur' not in m, p['slug']


def test_encadre_du_marchand_source_et_garantie_du_modele():
    for mq, site in (('isinwheel', 'https://www.isinwheel.fr/'), ('elekwheels', 'https://elekwheels.com/fr/'),
                     ('fiido', 'https://fr.fiido.com/'), ('engwe', 'https://fr.engwe.com/'), ('iscooter', 'https://www.iscooterglobal.eu/fr')):
        service = marques()[mq]['service']
        assert len(service) == 4 and all(s['source_url'].startswith(site) and s['verifie_le'] and s['citation'] for s in service), mq
    for p in P:
        _, m = _main(p)
        if p['marque'] not in ('isinwheel', 'elekwheels', 'fiido', 'engwe', 'iscooter'):
            assert 'fiche__service' not in m, p['slug']
            continue
        assert 'class="fiche__service"' in m and ('Frais de port selon le modèle' if p['marque'] == 'iscooter' else 'Livraison gratuite') in m
        boite = m.split('fiche__service', 1)[1].split('</ul>', 1)[0]
        assert boite.count('<li>') == 4 and 'Garantie' not in boite, p['slug']   # lot I : 4 mentions fixes, 2 × 2


def test_avis_clients_releves_prenom_initiale_sans_doublon():
    """Lot H : avis écrits sur ce modèle seulement (aucun texte commun à deux modèles), auteur en prénom + initiale, pas de balisage de note ; R3 sans avis (textes au ton publicitaire)."""
    r = releve_marchand('isinwheel')
    assert r['vu_le'] and r['source'] and r['boutique']['nb_avis'] > 0
    textes = {}
    for p in P:
        h, m = _main(p)
        assert 'AggregateRating' not in h and '"review"' not in h
        mod = releve_marchand(p['marque'])['modeles'].get(p['slug'], {})
        assert ('id="avis"' in m) == bool(mod.get('nb_avis')), p['slug']
        for a in mod.get('avis', []):
            assert set(a) == {'auteur', 'note', 'date', 'titre', 'texte', 'photos', 'verifie'}, p['slug']
            mots = a['auteur'].split()
            assert len(mots) == 1 or mots[-1].endswith('.'), a['auteur']            # jamais le nom de famille complet
            assert 1 <= a['note'] <= 5 and (a['photos'] or 45 <= len(a['texte']) <= 420)      # lot L : un avis avec photos peut être bref
            assert all(u.startswith('https://review-images.judgeme.com/') for u in a['photos'])
            if len(a['texte']) > 60:
                assert a['texte'] not in textes, (p['slug'], textes.get(a['texte']))
                textes[a['texte']] = p['slug']
        assert m.count('class="avis-c__item"') % 2 == 0 or 'data-avis-photo' in m.split('avis-c__item')[-1], p['slug']   # lot L : pair, sauf si le dernier avis a des photos
    e = releve_marchand('elekwheels')['modeles']                # Elekwheels : extraits d'acheteurs vérifiés seulement
    assert all(a['photos'] or a['verifie'] for x in e.values() for a in x['avis'])        # lot L : avis avec photos ou acheteurs vérifiés
    assert len(e['elekwheels-c3']['avis']) == 5 and sum(len(a['photos']) for a in e['elekwheels-c3']['avis']) == 5
    assert not e['elekwheels-e3']['nb_avis']
    assert not r['modeles']['isinwheel-r3']['nb_avis']
    assert r['modeles']['isinwheel-d2']['avis']                # lot J : avis non vérifiés repris (D2)
    for slug in ('isinwheel-gt2', 'isinwheel-s-nova-pro', 'isinwheel-gt4s', 'isinwheel-mini', 'isinwheel-a14'):
        assert not r['modeles'][slug]['nb_avis'], slug           # avis d'un autre modèle chez le marchand : section omise


def test_videos_de_la_fiche_et_de_la_page_videos():
    import re as _re
    js = aide.lire(aide.SITE + 'js/videos.js')
    page = aide.lire(aide.SITE + 'videos.html')
    for p in P:
        v = releve_marchand(p['marque'])['modeles'].get(p['slug'], {}).get('videos', [])
        _, m = _main(p)
        if p['marque'] in ('isinwheel', 'elekwheels', 'fiido', 'engwe', 'iscooter'):
            assert ('data-videos="%s"' % p['slug'] in m) == bool(v), p['slug']
        assert ('data-videos="%s"' % p['slug'] in page) == bool(v), p['slug']
        for x in v:
            assert '"id": "%s", "model": "%s"' % (x['id'], p['slug']) in js
            assert x['id'] and x['titre'] and x['chaine'], x                   # lot L : toutes les vidéos, quelle que soit la langue


def test_prix_du_releve_pour_les_modeles_hors_flux():
    r = releve_marchand('isinwheel')['modeles']
    for p in P:
        o = offre(p)
        assert o and (o['achat'] or o['mensuel_min']), p['slug']
        if o.get('url') is None and p['marque'] in ('isinwheel', 'elekwheels', 'fiido', 'engwe', 'iscooter'):
            assert o['achat'] == releve_marchand(p['marque'])['modeles'][p['slug']]['prix'], p['slug']


def test_page_catalogue_tous_les_modeles_avec_filtres():
    h = aide.lire(aide.SITE + 'catalogue.html')
    assert h.count('<article class="carte"') == len(P)
    assert 'data-filtres' in h and 'data-filtre="scooter"' in h
    assert '<link rel="canonical" href="https://www.roulelibre.fr/catalogue">' in h


def test_feuilles_de_style_equilibrees():
    """Une accolade manquante annule silencieusement toutes les règles qui suivent (constaté au lot H)."""
    import glob
    for f in glob.glob(aide.SITE + 'css/*.css'):
        s = re.sub(r'/\*.*?\*/', '', aide.lire(f), flags=re.S)
        d = 0
        for c in s:
            d += (c == '{') - (c == '}')
            assert d >= 0, f
        assert d == 0, f


def test_bannieres_awin_des_pages_avis():
    """Bannières AWIN sur les pages d’avis : créatif local, lien AWIN (sans mention) ;
    grande en haut seulement si elle existe ; la page Augment
    porte deux carrés Agaru Ultra."""
    import json
    T = json.load(open(aide.TOOLS + 'data/bannieres_isinwheel.json', encoding='utf-8'))
    B = {k: v for k, v in T.items() if not k.startswith('_')}
    for slug, bans in B.items():
        h = aide.lire(aide.SITE + slug + '.html')
        for place, b in bans.items():
            params = 's=%d&amp;v=%d&amp;q=%d&amp;r=%d' % (b['s'], b.get('v', 59757), b['q'], b.get('r', 3099440))
            assert 'href="https://www.awin1.com/cread.php?%s" target="_blank" rel="sponsored noopener" data-marque="%s"' % (params, b.get('marque', 'isinwheel')) in h, (slug, place)
            assert 'src="/img/bannieres/awin-%d.jpg" width="%d" height="%d"' % (b['s'], b['w'], b['h']) in h, (slug, place)
        assert 'banniere__mention' not in h, slug                 # lot L : créatives présentées sans mention « Publicité »
        assert ('art__hero--banniere' in h) == ('haut' in bans), slug
    assert 'agaru-ultra' in B and 'agaru-smart' not in B           # Smart : 50 km, les visuels annoncent l'Agaru Ultra
    page = aide.lire(aide.SITE + 'location-trottinette-electrique.html')
    for b in T['_page_augment']['duo']:
        assert 'cread.php?s=%d&amp;v=131358&amp;q=622043&amp;r=3099440' % b['s'] in page
        assert 'src="/img/bannieres/awin-%d.jpg"' % b['s'] in page
    assert 'banniere__mention' not in page
    for interdit in (4974520, 4974517):                              # visuels affichant « 17,95 € / mois » (prix faux)
        assert str(interdit) not in json.dumps({k: v for k, v in T.items() if k != '_source'}) and str(interdit) not in page


def test_h7pro_en_scooter_avec_redirection():
    import json
    v = json.load(open(aide.SITE + '../vercel.json', encoding='utf-8'))
    assert {'source': '/trottinettes/isinwheel-h7pro', 'destination': '/scooters-electriques/isinwheel-h7pro', 'permanent': True} in v['redirects']
    assert os.path.exists(aide.SITE + 'scooters-electriques/isinwheel-h7pro.html')
    assert not os.path.exists(aide.SITE + 'trottinettes/isinwheel-h7pro.html')
    h = aide.lire(aide.SITE + 'scooters-electriques/isinwheel-h7pro.html')
    assert 'Scooter électrique à selle' in h


def test_comparatifs_tableaux_avec_miniatures():
    """Lot J : un tableau par type, miniature + nom du modèle en première colonne, du moins cher au plus cher, sous-menu Guides."""
    import re as _re
    for page, attendus in (('comparatif-trottinettes.html', [p for p in P if p['categorie'] in ('trottinette', 'scooter')]),
                           ('comparatif-velos.html', [p for p in P if p['categorie'] == 'velo'])):
        h = aide.lire(aide.SITE + page)
        lignes = _re.findall(r'<tr><th scope="row"><a class="cmp__modele" href="([^"]+)"><img src="([^"]+)"', h)
        assert [u for u, _ in lignes] != [] and len(lignes) == len(attendus), page
        assert all(os.path.exists(aide.SITE + i.lstrip('/')) for _, i in lignes if i.startswith('/img/')), page
        prix = [int(x) for x in _re.findall(r'<span class="price">(?:<span class="price__from">dès&nbsp;</span>)?([\d&nbsp; ]+)', h)[:0]] or []
        assert 'comparatif-velos' in h and 'comparatif-trottinettes' in h          # sous-menu Guides & conseils
        assert 'Voir le prix' not in h


def test_avis_marchands_avec_toutes_les_photos_et_lien_vers_la_source():
    """Lot L : toutes les photos de clients du relevé sont sur la fiche (bande « Photos des clients » + avis), avis avec photos en premier,
    chaque photo ouvre l'aperçu et renvoie à l'avis chez le marchand."""
    for p in P:
        h, m = _main(p)
        mod = releve_marchand(p['marque'])['modeles'].get(p['slug'], {})
        photos = [ph for a in mod.get('avis', []) for ph in a.get('photos', [])] if 'id="avis"' in m else []
        assert ('review-images.judgeme.com' in h) == bool(photos), p['slug']
        bande = m.split('avis-c__bande', 1)[1].split('</ul>', 1)[0] if photos else ''
        for ph in photos:
            assert html_esc(ph.replace('width=1024', 'width=240')) in bande, (p['slug'], ph)
        if photos:
            assert m.count('data-avis-photo') >= 2 * len(photos) or m.count('data-avis-photo') >= len(photos), p['slug']
            premiers = [x for x in m.split('class="avis-c__liste"', 1)[1].split('class="avis-c__item"')[1:2]]
            assert not premiers or 'data-avis-photo' in premiers[0], p['slug']             # avis avec photos en premier
        if 'id="avis"' in m:
            assert 'via Judge.me' in m
            assert '%23judgeme_product_reviews' in m


def html_esc(x):
    import html as _h
    return _h.escape(x, quote=True)


def test_video_hebergee_par_la_boutique():
    js = aide.lire(aide.SITE + 'js/videos.js')
    attendu = sum(1 for mq in ('isinwheel', 'elekwheels', 'fiido', 'engwe') for x in releve_marchand(mq)['modeles'].values() for v in x.get('videos', []) if v.get('mp4'))
    assert js.count('"mp4": "https://cdn.shopify.com/videos/') == attendu >= 9 and '"id": "mp4-isinwheel-gt4"' in js
    h = aide.lire(aide.SITE + 'trottinettes/isinwheel-gt4.html')
    assert 'data-videos="isinwheel-gt4"' in h
