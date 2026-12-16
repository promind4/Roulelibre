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


def test_un_seul_h1_qui_parle_de_louer_et_d_acheter():
    h, m = _page()
    assert h.count('<h1') == 1
    h1 = re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1))
    assert 'louer' in h1 and 'acheter' in h1 and 'trottinette électrique' in h1


def test_head_titre_description_et_feuilles():
    h, _ = _page()
    assert re.search(r'<title>(.*?)</title>', h).group(1) == 'Trottinette électrique : louer ou acheter le bon modèle | Roulelibre'
    desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    assert 'trottinette' in desc and ('louer' in desc or 'location' in desc)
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
    assert 'href="/trottinettes/a-louer"' in m and 'href="/trottinettes/a-acheter"' in m


def test_reassurance_depuis_les_textes():
    _, m = _page()
    bande = re.search(r'<section class="facts.*?</section>', m, re.S).group(0)
    assert bande.count('class="facts__item') == len(ACCUEIL['reassurance']) == 4
    assert 'Prix relevés et datés' in bande


def test_une_carte_par_modele_publie_dans_l_ordre_du_catalogue():
    _, m = _page()
    cartes = re.findall(r'<article class="carte"><a class="carte__lien" href="([^"]+)"', m)
    assert cartes == [url_fiche(p) for p in P]


def test_liens_vers_les_rubriques():
    _, m = _page()
    for u in ('/trottinettes/a-louer', '/trottinettes/a-acheter', '/trottinettes', '/location-trottinette-electrique',
              '/marques/isinwheel', '/configurateur'):
        assert 'href="%s"' % u in m, u


def test_nombre_de_modeles_par_marque_calcule():
    _, m = _page()
    for mq, chemin in (('augment', '/location-trottinette-electrique'), ('isinwheel', '/marques/isinwheel')):
        n = len([p for p in P if p['marque'] == mq])
        carte = re.search(r'<a class="marque" href="%s">.*?</a>' % chemin, m, re.S).group(0)
        assert '%d modèle%s' % (n, 's' if n > 1 else '') in carte, mq


def test_bloc_conseils_repris_tel_quel():
    _, m = _page()
    bloc = re.search(r'<section class="section section--white hconseils".*?</section>', _source(), re.S).group(0)
    assert absolutise(bloc, '/') in m


def test_faq_generale_lisible_par_set_domain(monkeypatch):
    h, _ = _page()
    sd = aide.charger_set_domain(monkeypatch)
    paires = sd.faq_from_page(h)
    assert [q for q, _ in paires] == [q for q, _ in ACCUEIL['faq']]
    assert 'class="section hfaq"' in h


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
    assert len(listes) == 1 and listes[0]['name'] == 'Trottinettes et scooters électriques comparés'
    assert [e['url'] for e in listes[0]['itemListElement']] == ['https://www.roulelibre.fr' + url_fiche(p) for p in P]
    assert [e['position'] for e in listes[0]['itemListElement']] == list(range(1, len(P) + 1))
    faq = [n for n in g if n['@type'] == 'FAQPage']
    assert len(faq) == 1 and [q['name'] for q in faq[0]['mainEntity']] == [q for q, _ in ACCUEIL['faq']]
    assert 'Augment' not in json.dumps(faq, ensure_ascii=False)
