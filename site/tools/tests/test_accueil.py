# -*- coding: utf-8 -*-
"""Nouvel accueil généraliste (index.html), généré par accueil.py depuis le catalogue et l'ancienne page d'accueil (page Augment)."""
import os, re, json, tempfile
import aide
from catalogue import charger, url_fiche, marques
from liens import absolutise
from textes_structure import ACCUEIL
import versions
import accueil

P = charger()
_CACHE = {}


def _page():
    if 'h' not in _CACHE:
        d = tempfile.mkdtemp().replace(chr(92), '/') + '/'
        accueil.generer(dossier=d)
        _CACHE['h'] = aide.lire(d + 'index.html')
    h = _CACHE['h']
    return h, h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def _source():
    return aide.lire(aide.SITE + 'location-trottinette-electrique.html')


def test_un_seul_h1_sans_louer_ni_acheter():
    h, m = _page()
    assert h.count('<h1') == 1
    h1 = re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1))
    assert 'trottinette électrique' in h1 and 'louer' not in h1 and 'acheter' not in h1


def test_plus_d_angle_louer_ou_acheter():
    h, m = _page()
    for interdit in ('a-louer', 'a-acheter', 'Louer une trottinette', 'Acheter une trottinette', 'class="porte', 'id="louer-acheter"'):
        assert interdit not in m, interdit
    assert 'louer ou acheter' not in re.search(r'<title>(.*?)</title>', h).group(1).lower()


def test_head_titre_description_et_feuilles():
    h, _ = _page()
    assert 'trottinette électrique' in re.search(r'<title>(.*?)</title>', h).group(1).lower()
    desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    assert 'trottinette' in desc and 'louer ou' not in desc
    assert 'chaque jour' not in desc
    for mq in {p['marque'] for p in P}:
        assert marques()[mq]['nom'] in desc
    assert '/css/home.css?v=%s' % versions.HOME_CSS in h
    assert '/css/article.css?v=%s' % versions.ARTICLE_CSS in h
    assert '<!-- SEO:START -->' not in h          # posé ensuite par set_domain.py


def test_meme_heros_que_l_ancien_accueil_sans_script_d_essai():
    h, m = _page()
    pic = re.search(r'<picture class="hero__pic">.*?</picture>', _source(), re.S).group(0)
    assert absolutise(pic, '/') in m
    assert '<div class="hero__scrim" aria-hidden="true"></div>' in m
    assert '?hero=' not in h and 'hero=([a-d])' not in h
    ctas = re.search(r'<div class="hero__ctas">(.*?)</div>', m, re.S).group(1)
    assert re.findall(r'href="([^"]+)"', ctas) == ['/catalogue']             # lot G : un seul bouton, vers tout le catalogue
    assert 'Voir le catalogue' in ctas


def test_bande_de_categories_sans_nombre_de_modeles():
    """Chaque catégorie a une image et un nom, sans nombre de modèles."""
    _, m = _page()
    bande = re.search(r'<section class="section cats".*?</section>', m, re.S).group(0)
    attendu = [('/trottinettes', lambda p: p['categorie'] == 'trottinette'),
               ('/velos-electriques', lambda p: p['categorie'] == 'velo'),
               ('/enfants', lambda p: p['categorie'] in ('trottinette-enfant', 'moto-enfant')),
               ('/scooters-electriques', lambda p: p['categorie'] == 'scooter')]
    assert re.findall(r'<a class="cats__carte" href="([^"]+)"', bande) == [u for u, _ in attendu]
    for u, f in attendu:
        carte = re.search(r'<a class="cats__carte" href="%s">.*?</a>' % u, bande, re.S).group(0)
        assert 'class="cats__n"' not in carte
        assert carte.count('<img ') == 1 and '<span class="cats__img' in carte and 'class="cats__nom"' in carte, u
    assert '→' not in bande and 'cats__voir' not in bande
    for src in re.findall(r'<img src="([^"]+)"', bande):
        assert src.startswith(('/img/', 'https://')), src
        if src.startswith('/img/'):
            assert os.path.exists(aide.SITE + src[1:]), src


def test_selection_meilleures_ventes_et_augment():
    """Lot N : meilleures ventes relevées chez chaque marchand, une marque après l'autre, Augment retenus intercalés tous les 4 ;
    pas d'Agaru Ultra ; 12 modèles au plus, carrousel à flèches."""
    _, m = _page()
    sel = re.search(r'<section class="section selection".*?</section>', m, re.S).group(0)
    cartes = re.findall(r'<article class="carte"><a class="carte__lien" href="([^"]+)"', sel)
    par_url = {url_fiche(p): p for p in P}
    choisis = [par_url[u] for u in cartes]
    assert 0 < len(cartes) <= accueil.MAX_SELECTION == 12
    assert accueil.selection(P) == choisis
    assert 'agaru-ultra' not in [p['slug'] for p in choisis]
    assert {p['marque'] for p in choisis} >= {'augment', 'isinwheel', 'elekwheels'}
    mv = accueil.meilleures_ventes()
    assert [p['slug'] for p in choisis][:2] == [mv['isinwheel'][0], mv['elekwheels'][0]]       # les n°1 des ventes en tête
    assert [p['slug'] for p in choisis if p['marque'] == 'augment'] == [s for s in accueil.AUGMENT_ACCUEIL if s in {p['slug'] for p in P}]
    assert 'href="/catalogue"' in sel and 'Voir le catalogue' in sel and 'data-defile' in sel


def test_selection_regle(monkeypatch):
    faux = [{'slug': s, 'categorie': 't', 'marque': s.split('-')[0]} for s in
            ['augment-x', 'iw-1', 'iw-2', 'iw-3', 'ew-1', 'ew-2', 'augment-y', 'autre-1']]
    monkeypatch.setattr(accueil, 'meilleures_ventes', lambda: {'iw': ['iw-1', 'iw-2', 'iw-3', 'absent'], 'ew': ['ew-1', 'ew-2']})
    monkeypatch.setattr(accueil, 'AUGMENT_ACCUEIL', ['augment-x', 'augment-y'])
    sel = [p['slug'] for p in accueil.selection(faux, n=8)]
    assert sel == ['iw-1', 'ew-1', 'iw-2', 'augment-x', 'ew-2', 'iw-3', 'augment-y', 'autre-1']


def test_liens_vers_les_rubriques():
    h, m = _page()
    for u in ('/trottinettes', '/velos-electriques', '/enfants', '/scooters-electriques'):
        assert 'href="%s"' % u in m, u
    # pages des marques : section « Les marques » retirée au lot F, elles restent atteignables par le menu et le pied de page
    for u in ('/location-trottinette-electrique', '/marques/isinwheel'):
        assert 'href="%s"' % u in h.split('<main', 1)[0] and 'href="%s"' % u in h.split('</main>', 1)[1], u


def test_plus_de_section_marques():
    _, m = _page()
    assert 'id="marques"' not in m and 'class="marque"' not in m and 'Les marques du comparatif' not in m


def test_section_videos_reprise_de_la_page_augment():
    """Carrousel de la page Augment (toutes les vidéos : data-videos vide), titre sobre, videos.js chargé avec sa version."""
    h, m = _page()
    bloc = re.search(r'<section class="section section--ink videos" id="videos".*?</section>', m, re.S).group(0)
    assert re.search(r'<ul class="videos__track"[^>]* data-videos data-carousel-track', bloc)
    assert 'data-carousel-prev' in bloc and 'data-carousel-next' in bloc
    assert '<h2 id="videos-title">%s</h2>' % accueil.TITRE_VIDEOS in bloc and 'eyebrow' not in bloc
    v = re.search(r'js/videos\.js\?v=([0-9a-z]+)', _source()).group(1)
    assert h.count('<script src="/js/videos.js?v=%s" defer></script>' % v) == 1


def test_style_sobre_sans_fleche_ni_surtitre_ni_point_final():
    h, m = _page()
    assert '→' not in m and 'class="arr"' not in m and 'class="eyebrow"' not in m
    for t in re.findall(r'<h[12][^>]*>(.*?)</h[12]>', m, re.S):
        assert not re.sub(r'<[^>]+>', '', t).strip().endswith('.'), t
    desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    assert 'daté' not in desc and 'daté' not in m.split('id="selection"', 1)[1].split('</section>', 1)[0]


def test_bloc_conseils_repris_sans_louer_ou_acheter():
    """Bloc des guides repris de la page Augment, sans la carte « louer ou acheter » (remplacée par le guide batterie) ni l'intro
    « Location ou achat » ; lot N : deux guides seulement (GUIDES_RETIRES_ACCUEIL sortent), sur deux colonnes."""
    _, m = _page()
    bloc = absolutise(re.search(r'<section class="section section--white hconseils".*?</section>', _source(), re.S).group(0), '/')
    assert accueil.GUIDE_RETIRE in bloc                       # la page Augment garde la carte
    assert accueil.GUIDE_RETIRE not in m and accueil.INTRO_GUIDES[0] not in m and accueil.INTRO_GUIDES[1] in m
    assert m.count('class="hcard"') == 2 and 'class="hcards hcards--2"' in m
    assert 'href="/conseils/%s"' % accueil.GUIDE_ACCUEIL in m
    for slug in accueil.GUIDES_RETIRES_ACCUEIL:
        assert 'href="/conseils/%s"' % slug not in m


def test_faq_generale_lisible_par_set_domain(monkeypatch):
    h, _ = _page()
    sd = aide.charger_set_domain(monkeypatch)
    paires = sd.faq_from_page(h)
    assert [q for q, _ in paires] == [q for q, _ in ACCUEIL['faq']]
    assert 'class="section hfaq hfaq--centre"' in h          # lot K : FAQ centrée
    assert len(ACCUEIL['faq']) <= 4
    tout = ' '.join(q + ' ' + r for q, r in ACCUEIL['faq']).lower()
    assert 'louer ou acheter' not in tout and 'financ' not in tout


def test_ni_lien_partenaire_ni_trustpilot_ni_lien_relatif():
    h, m = _page()
    assert 'awin1' not in m
    assert 'Trustpilot' not in h
    assert not re.search(r'(href|src)="(?!/|https?:|#|mailto:)', h)
    hors_cartes = re.sub(r'<article class="carte">.*?</article>', '', m, flags=re.S)
    assert '€' not in hors_cartes          # aucun prix écrit hors des cartes (qui le lisent dans le catalogue)


def test_json_ld_de_l_accueil():
    aide.run('accueil.py')
    aide.run('set_domain.py')
    h = aide.lire(aide.SITE + 'index.html')
    assert '<link rel="canonical" href="https://www.roulelibre.fr/">' in h
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))['@graph']
    listes = [n for n in g if n['@type'] == 'ItemList']
    # l'ItemList ne liste que la sélection affichée (les cartes de « Nos sélections »), pas tout le catalogue
    sel = accueil.selection(P)
    cartes = re.findall(r'<article class="carte"><a class="carte__lien" href="([^"]+)"', h.split('id="selection"', 1)[1].split('</section>', 1)[0])
    assert len(listes) == 1 and listes[0]['name'] == 'Nos sélections'
    assert [e['url'] for e in listes[0]['itemListElement']] == ['https://www.roulelibre.fr' + u for u in cartes] ==         ['https://www.roulelibre.fr' + url_fiche(p) for p in sel]
    assert len(sel) < len(P) and [e['position'] for e in listes[0]['itemListElement']] == list(range(1, len(sel) + 1))
    faq = [n for n in g if n['@type'] == 'FAQPage']
    assert len(faq) == 1 and [q['name'] for q in faq[0]['mainEntity']] == [q for q, _ in ACCUEIL['faq']]
    assert 'Augment' not in json.dumps(faq, ensure_ascii=False)
