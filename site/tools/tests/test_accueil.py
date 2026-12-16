# -*- coding: utf-8 -*-
"""Nouvel accueil généraliste (index.html), généré par accueil.py depuis le catalogue et l'ancienne page d'accueil (page Augment)."""
import re, json, tempfile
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
    assert re.findall(r'href="([^"]+)"', ctas) == ['/trottinettes', '/velos-electriques']
    assert 'Voir les trottinettes' in ctas and 'Vélos électriques' in ctas


def test_bande_de_categories_avec_nombre_de_modeles_calcule():
    _, m = _page()
    bande = re.search(r'<section class="section cats".*?</section>', m, re.S).group(0)
    attendu = [('/trottinettes', lambda p: p['categorie'] == 'trottinette'),
               ('/velos-electriques', lambda p: p['categorie'] == 'velo'),
               ('/enfants', lambda p: p['categorie'] in ('trottinette-enfant', 'moto-enfant')),
               ('/scooters-electriques', lambda p: p['categorie'] == 'scooter')]
    assert re.findall(r'<a class="cats__carte" href="([^"]+)"', bande) == [u for u, _ in attendu]
    for u, f in attendu:
        n = len([p for p in P if f(p)])
        carte = re.search(r'<a class="cats__carte" href="%s">.*?</a>' % u, bande, re.S).group(0)
        assert '%d modèle%s' % (n, 's' if n > 1 else '') in carte, u


def test_selection_courte_une_categorie_au_moins_dans_l_ordre_du_catalogue():
    _, m = _page()
    sel = re.search(r'<section class="section selection".*?</section>', m, re.S).group(0)
    cartes = re.findall(r'<article class="carte"><a class="carte__lien" href="([^"]+)"', sel)
    par_url = {url_fiche(p): p for p in P}
    assert 0 < len(cartes) <= 8
    assert cartes == [url_fiche(p) for p in P if url_fiche(p) in cartes]            # ordre du catalogue
    assert {par_url[u]['categorie'] for u in cartes} == {p['categorie'] for p in P}  # au moins un par catégorie
    assert 'href="/trottinettes"' in sel and 'Voir tout le catalogue' in sel
    assert accueil.selection(P) == [par_url[u] for u in cartes]


def test_selection_regle():
    faux = [{'slug': 'a%d' % i, 'categorie': c} for i, c in enumerate(['t'] * 10 + ['v', 'e', 'm', 's'])]
    sel = accueil.selection(faux)
    assert len(sel) == 8 and {p['categorie'] for p in sel} == {'t', 'v', 'e', 'm', 's'}
    assert sel == [p for p in faux if p in sel]
    assert [p['slug'] for p in sel][:3] == ['a0', 'a1', 'a2']


def test_liens_vers_les_rubriques():
    _, m = _page()
    for u in ('/trottinettes', '/velos-electriques', '/enfants', '/scooters-electriques', '/location-trottinette-electrique',
              '/marques/isinwheel'):
        assert 'href="%s"' % u in m, u


def test_nombre_de_modeles_par_marque_calcule():
    _, m = _page()
    for mq, chemin in (('augment', '/location-trottinette-electrique'), ('isinwheel', '/marques/isinwheel')):
        n = len([p for p in P if p['marque'] == mq])
        carte = re.search(r'<a class="marque" href="%s">.*?</a>' % chemin, m, re.S).group(0)
        assert '%d modèle%s' % (n, 's' if n > 1 else '') in carte, mq


def test_bloc_conseils_repris_sans_louer_ou_acheter():
    """Bloc des guides repris de la page Augment, sauf la carte « louer ou acheter » (remplacée par le guide batterie)
    et l'intro « Location ou achat » : l'angle louer/acheter reste sur la page Augment."""
    _, m = _page()
    bloc = absolutise(re.search(r'<section class="section section--white hconseils".*?</section>', _source(), re.S).group(0), '/')
    assert accueil.GUIDE_RETIRE in bloc                       # la page Augment garde la carte
    attendu = re.sub(r'<li class="hcard"><a href="/conseils/%s">.*?</li>' % accueil.GUIDE_RETIRE,
                     lambda x: accueil.carte_guide(accueil.GUIDE_ACCUEIL), bloc, count=1, flags=re.S).replace(*accueil.INTRO_GUIDES)
    assert attendu in m
    assert accueil.GUIDE_RETIRE not in m and accueil.INTRO_GUIDES[0] not in m
    assert m.count('class="hcard"') == bloc.count('class="hcard"')
    assert 'href="/conseils/%s"' % accueil.GUIDE_ACCUEIL in m


def test_faq_generale_lisible_par_set_domain(monkeypatch):
    h, _ = _page()
    sd = aide.charger_set_domain(monkeypatch)
    paires = sd.faq_from_page(h)
    assert [q for q, _ in paires] == [q for q, _ in ACCUEIL['faq']]
    assert 'class="section hfaq"' in h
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
