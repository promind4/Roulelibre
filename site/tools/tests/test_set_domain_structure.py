# -*- coding: utf-8 -*-
"""set_domain.py au lot C : pages de catégories et page isinwheel (ItemList, FAQPage, fil d'Ariane), sitemap, llms.txt,
fil d'Ariane des avis, dates de modification calculées sur le contenu seulement."""
import io, json, re
import aide
from catalogue import charger, url_fiche
import categories

SITE_URL = 'https://www.roulelibre.fr'
P = charger()
NOUVELLES = {
    'catalogue.html': '/catalogue',
    'comparatif-trottinettes.html': '/comparatif-trottinettes',
    'comparatif-velos.html': '/comparatif-velos',
    'trottinettes/index.html': '/trottinettes',
    'trottinettes/urbaines.html': '/trottinettes/urbaines',
    'trottinettes/tout-terrain.html': '/trottinettes/tout-terrain',
    'velos-electriques/index.html': '/velos-electriques',
    'enfants/index.html': '/enfants',
    'scooters-electriques/index.html': '/scooters-electriques',
    'marques/isinwheel.html': '/marques/isinwheel',
    'marques/elekwheels.html': '/marques/elekwheels',
    'marques/fiido.html': '/marques/fiido',
    'marques/engwe.html': '/marques/engwe',
    'marques/iscooter.html': '/marques/iscooter',
    'location-trottinette-electrique.html': '/location-trottinette-electrique',
}
FILS = {
    'catalogue.html': ['Accueil', 'Catalogue'],
    'comparatif-trottinettes.html': ['Accueil', 'Comparatif des trottinettes'],
    'comparatif-velos.html': ['Accueil', 'Comparatif des vélos'],
    'trottinettes/index.html': ['Accueil', 'Trottinettes'],
    'trottinettes/urbaines.html': ['Accueil', 'Trottinettes', 'Urbaines'],
    'trottinettes/tout-terrain.html': ['Accueil', 'Trottinettes', 'Tout-terrain'],
    'velos-electriques/index.html': ['Accueil', 'Vélos électriques'],
    'enfants/index.html': ['Accueil', 'Enfants'],
    'scooters-electriques/index.html': ['Accueil', 'Scooters électriques'],
    'marques/isinwheel.html': ['Accueil', 'isinwheel'],
    'marques/elekwheels.html': ['Accueil', 'Elekwheels'],
    'marques/fiido.html': ['Accueil', 'Fiido'],
    'marques/engwe.html': ['Accueil', 'Engwe'],
    'marques/iscooter.html': ['Accueil', 'iScooter'],
}
# Pages par critère (lot N) : Accueil › famille › pastille.
NOUVELLES.update({c: '/' + c[:-len('.html')] for c, _, _, _ in categories.CRITERES})
FILS.update({c: ['Accueil', {'trottinettes/index.html': 'Trottinettes', 'velos-electriques/index.html': 'Vélos électriques', 'enfants/index.html': 'Enfants'}[parent], lib]
             for c, lib, _, parent in categories.CRITERES})
_FAIT = []


def _run():
    if not _FAIT:
        aide.run('set_domain.py')
        _FAIT.append(1)


def _ld(chemin):
    h = io.open(aide.SITE + chemin, encoding='utf-8').read()
    return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))['@graph']


def _noeud(graph, t):
    n = [g for g in graph if g['@type'] == t]
    assert len(n) == 1, t
    return n[0]


def test_nouvelles_pages_dans_PAGES(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    for f, path in NOUVELLES.items():
        assert sd.PAGES[f][0] == path, f


def test_categories_itemlist_faq_et_fil():
    _run()
    for chemin, _, filtre in categories.PAGES:
        g = _ld(chemin)
        il = _noeud(g, 'ItemList')
        assert [e['url'] for e in il['itemListElement']] == [SITE_URL + url_fiche(p) for p in P if filtre(p)], chemin
        assert [e['position'] for e in il['itemListElement']] == list(range(1, len(il['itemListElement']) + 1))
        assert all('item' not in e for e in il['itemListElement']), chemin       # le Product est porté par la fiche
        if categories.textes(chemin)['faq']:
            assert _noeud(g, 'FAQPage')['mainEntity'], chemin
        else:
            assert 'FAQPage' not in [x['@type'] for x in g], chemin
        bc = _noeud(g, 'BreadcrumbList')['itemListElement']
        assert [i['name'] for i in bc] == FILS[chemin], chemin
        assert [i['position'] for i in bc] == list(range(1, len(bc) + 1))
        assert bc[-1]['item'] == SITE_URL + NOUVELLES[chemin], chemin
        assert 'Product' not in [x['@type'] for x in g] and 'AggregateRating' not in json.dumps(g)


def test_fil_ariane_des_avis():
    _run()
    for p in [x for x in P if x['page']]:
        bc = _noeud(_ld(p['page']), 'BreadcrumbList')['itemListElement']
        premier = 'Scooters électriques' if p['categorie'] == 'scooter' else 'Trottinettes'
        assert [i['name'] for i in bc] == ['Accueil', premier, p['nom']], p['slug']
        assert [i['position'] for i in bc] == [1, 2, 3]
        assert bc[1]['item'] == SITE_URL + ('/scooters-electriques' if p['categorie'] == 'scooter' else '/trottinettes')


def test_sitemap_nouvelles_pages_et_priorites():
    _run()
    sm = aide.lire(aide.SITE + 'sitemap.xml')
    urls = re.findall(r'<loc>([^<]+)</loc>', sm)
    assert len(urls) == len(set(urls))
    prio = dict(re.findall(r'<loc>([^<]+)</loc><lastmod>[^<]+</lastmod><priority>([^<]+)</priority>', sm))
    for path in NOUVELLES.values():
        assert SITE_URL + path in prio, path
    assert prio[SITE_URL + '/'] == '1.0' and prio[SITE_URL + '/trottinettes'] == '0.9'
    assert prio[SITE_URL + '/marques/isinwheel'] == '0.7' and prio[SITE_URL + '/location-trottinette-electrique'] == '0.8'
    assert SITE_URL + '/trottinettes/a-louer' not in prio and SITE_URL + '/trottinettes/a-acheter' not in prio
    for path in ('/trottinettes/urbaines', '/trottinettes/tout-terrain', '/velos-electriques', '/enfants', '/scooters-electriques'):
        assert prio[SITE_URL + path] == '0.8', path


def test_sitemap_compte_les_pages_indexables_reelles():
    """Le sitemap liste exactement les pages HTML indexables du site (hors tools/ et pages en noindex), par leur canonical."""
    import glob
    _run()
    sm = aide.lire(aide.SITE + 'sitemap.xml')
    urls = re.findall(r'<loc>([^<]+)</loc>', sm)
    attendues = []
    for f in glob.glob(aide.SITE + '**/*.html', recursive=True):
        rel = f.replace(chr(92), '/')[len(aide.SITE):]
        if rel.startswith('tools/'):
            continue
        h = aide.lire(f)
        if 'noindex' in h:
            continue
        attendues.append(re.search(r'<link rel="canonical" href="([^"]+)">', h).group(1))
    assert len(urls) == len(attendues) and sorted(urls) == sorted(attendues)


def test_llms_structure_du_site():
    _run()
    llms = aide.lire(aide.SITE + 'llms.txt')
    assert '## Structure du site' in llms
    bloc = llms.split('## Structure du site', 1)[1].split('\n## ', 1)[0]
    for path in list(NOUVELLES.values()) + ['/', '/comparateur', '/conseils']:
        assert '(%s%s)' % (SITE_URL, path) in bloc, path


def test_empreinte_ignore_entete_pied_versions_et_seo(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    page = ('<head><link rel="stylesheet" href="/css/style.css?v=1">\n<!-- SEO:START -->a<!-- SEO:END -->\n</head><body>'
            '<a class="skip" href="#contenu">x</a><div class="notice">bandeau</div><header class="header">menu</header>'
            '<main id="contenu"><h1>Contenu</h1></main><footer class="footer">pied</footer><script src="/js/main.js?v=1"></script></body>')
    autre = (page.replace('?v=1', '?v=2b').replace('menu', 'nouveau menu').replace('pied', 'nouveau pied')
             .replace('bandeau', 'autre bandeau').replace('>a<', '>b<'))
    assert sd.empreinte(page) == sd.empreinte(autre)
    assert sd.empreinte(page) != sd.empreinte(page.replace('<h1>Contenu</h1>', '<h1>Contenu modifié</h1>'))
    # un <footer> de citation dans le contenu compte
    assert sd.empreinte(page) != sd.empreinte(page.replace('</h1>', '</h1><footer class="label">Source</footer>'))


def test_date_page_suit_le_contenu_et_garde_les_dates_enregistrees(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    page = '<a class="skip" href="#contenu">x</a><header>menu</header><main>A</main><footer class="footer">p</footer>'
    # ancienne empreinte (HTML entier) : la date enregistrée est conservée, l'empreinte passe au contenu
    monkeypatch.setattr(sd, 'DP', {'x.html': {'maj': '2026-01-02', 'empreinte': 'ancienne'}})
    assert sd.date_page('x.html', page) == '2026-01-02'
    assert sd.DP['x.html'] == {'maj': '2026-01-02', 'contenu': sd.empreinte(page)}
    # en-tête ou pied de page modifiés : date inchangée
    assert sd.date_page('x.html', page.replace('menu', 'menu 2').replace('>p<', '>p2<')) == '2026-01-02'
    # contenu modifié : date du jour
    assert sd.date_page('x.html', page.replace('<main>A', '<main>B')) == sd.TODAY
    # page nouvelle : date du jour
    assert sd.date_page('y.html', page) == sd.TODAY


def test_date_publication_seulement_si_connue(monkeypatch):
    sd = aide.charger_set_domain(monkeypatch)
    monkeypatch.setattr(sd, 'DP', {'a.html': {'maj': '2026-12-16', 'contenu': 'h', 'publie': '2026-11-08'}, 'b.html': {'maj': '2026-12-16', 'contenu': 'h'}})
    assert sd.date_publication('a.html') == '2026-11-08'
    assert sd.date_publication('b.html') is None and sd.date_publication('c.html') is None
