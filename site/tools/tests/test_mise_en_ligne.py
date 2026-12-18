# -*- coding: utf-8 -*-
"""Contrôles de mise en ligne sur les pages générées : titres et descriptions uniques, canonical = adresse publique de
la page (cleanUrls de Vercel), noindex limité aux pages légales, sitemap = pages indexables, robots.txt, liens absolus
dans les sous-dossiers, aucun fichier de tools/ publié ni référencé, commande de build Vercel."""
import glob, html, io, json, os, re
from urllib.parse import unquote, urljoin, urlsplit
import aide

SITE_URL = 'https://www.roulelibre.fr'
NOINDEX_PERMIS = {'mentions-legales.html', 'confidentialite.html', '404.html'}


def pages():
    """{chemin relatif : HTML} de toutes les pages publiées (hors tools/)."""
    res = {}
    for f in glob.glob(aide.SITE + '**/*.html', recursive=True):
        rel = f.replace(chr(92), '/')[len(aide.SITE):]
        if not rel.startswith('tools/'):
            res[rel] = aide.lire(f)
    return res


def url_attendue(rel):
    """Adresse servie par Vercel (cleanUrls, trailingSlash false) : x.html -> /x, d/index.html -> /d, index.html -> /."""
    chemin = rel[:-len('.html')]
    if chemin == 'index':
        return SITE_URL + '/'
    if chemin.endswith('/index'):
        chemin = chemin[:-len('/index')]
    return SITE_URL + '/' + chemin


def noindex(h):
    return bool(re.search(r'<meta name="robots" content="[^"]*noindex', h))


def test_un_titre_unique_par_page():
    vus = {}
    for rel, h in pages().items():
        titres = re.findall(r'<title>(.*?)</title>', h, re.S)
        assert len(titres) == 1 and titres[0].strip(), rel
        assert titres[0] not in vus, (rel, vus.get(titres[0]))
        vus[titres[0]] = rel


def test_une_meta_description_unique_par_page():
    vus = {}
    for rel, h in pages().items():
        d = re.findall(r'<meta name="description" content="([^"]*)"', h)
        assert len(d) == 1 and d[0].strip(), rel
        assert d[0] not in vus, (rel, vus.get(d[0]))
        vus[d[0]] = rel


def test_canonical_est_l_adresse_de_la_page():
    for rel, h in pages().items():
        c = re.findall(r'<link rel="canonical" href="([^"]+)"', h)
        assert c == [url_attendue(rel)], (rel, c)


def test_noindex_seulement_sur_les_pages_legales():
    marquees = {rel for rel, h in pages().items() if noindex(h)}
    assert marquees <= NOINDEX_PERMIS, marquees - NOINDEX_PERMIS
    assert {'mentions-legales.html', 'confidentialite.html'} <= marquees


def test_sitemap_egal_aux_pages_indexables():
    urls = re.findall(r'<loc>([^<]+)</loc>', aide.lire(aide.SITE + 'sitemap.xml'))
    attendues = sorted(url_attendue(rel) for rel, h in pages().items() if not noindex(h))
    assert sorted(urls) == attendues


def test_les_pages_indexables_sont_accessibles_depuis_accueil():
    indexables = {url_attendue(rel): h for rel, h in pages().items() if not noindex(h)}
    for url in indexables:
        assert re.fullmatch(r'/(?:[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)*)?',
                            urlsplit(url).path), url
    frontiere = {SITE_URL + '/'}
    vues = set(frontiere)
    for _ in range(3):
        liens = {urljoin(url, lien).split('#', 1)[0] for url in frontiere
                 for lien in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', indexables[url])}
        frontiere = (liens & indexables.keys()) - vues
        vues.update(frontiere)
    assert vues == indexables.keys(), sorted(indexables.keys() - vues)


def test_ancres_des_liens_internes():
    contenus = {url_attendue(rel): h for rel, h in pages().items()}
    ids = {url: set(re.findall(r'\sid="([^"]+)"', h)) for url, h in contenus.items()}
    for origine, h in contenus.items():
        for lien in re.findall(r'<a\b[^>]*\bhref="([^"]+#[^"]+|#[^"]+)"', h):
            u = urlsplit(urljoin(origine, html.unescape(lien)))
            if u.netloc != urlsplit(SITE_URL).netloc:
                continue
            chemin = u.path.removesuffix('.html').removesuffix('/index').rstrip('/') or '/'
            dest = SITE_URL + chemin
            if dest in ids:
                assert unquote(u.fragment) in ids[dest], (origine, lien)


def test_robots_pointe_vers_le_sitemap_et_n_interdit_pas_le_site():
    robots = aide.lire(aide.SITE + 'robots.txt')
    assert 'Sitemap: %s/sitemap.xml' % SITE_URL in robots.splitlines()
    bloc_general = robots.split('User-agent: *', 1)[1].split('User-agent:', 1)[0]
    assert 'Disallow: /\n' not in bloc_general + '\n'


def _adresses(h):
    """Adresses des attributs href, src, poster, action et de chaque candidat srcset."""
    for attr, val in re.findall(r'\s(href|src|poster|action|srcset)="([^"]*)"', h):
        if attr == 'srcset':
            for cand in val.split(','):
                if cand.strip():
                    yield cand.strip().split()[0]
        else:
            yield val.strip()


EXTERNE = ('/', 'http://', 'https://', '#', 'mailto:', 'tel:', 'data:', 'javascript:')


def test_aucun_lien_relatif_dans_les_sous_dossiers():
    """/trottinettes sert trottinettes/index.html sans barre finale : un lien relatif y partirait de la racine."""
    fautes = [(rel, u) for rel, h in pages().items() if '/' in rel
              for u in _adresses(h) if u and not u.startswith(EXTERNE)]
    assert not fautes, fautes[:10]


def test_aucun_fichier_de_tools_reference():
    motif = re.compile(r'(?:^|/)tools/')
    fautes = [(rel, u) for rel, h in pages().items() for u in _adresses(h)
              if motif.search(u.split('//', 1)[-1] if u.startswith(('http://', 'https://')) else u)]
    assert not fautes, fautes[:10]


def test_aucune_requete_awin_au_chargement():
    for rel, h in pages().items():
        assert not re.search(r'<(?:img|script|link)\b[^>]+(?:src|href)="https://[^"/]*awin1\.com/', h), rel
        assert 'rel="preconnect" href="https://www.awin1.com"' not in h, rel


def test_commande_de_build_vercel_publie_les_dossiers_et_retire_tools():
    racine = os.path.dirname(aide.SITE.rstrip('/'))
    conf = json.load(io.open(os.path.join(racine, 'vercel.json'), encoding='utf-8'))
    conf_site = json.load(io.open(aide.SITE + 'vercel.json', encoding='utf-8'))
    for cle in ('cleanUrls', 'trailingSlash', 'redirects', 'headers'):
        assert conf[cle] == conf_site[cle], cle
    cmd = conf['buildCommand']
    assert 'cp -R site/. dist/' in cmd and conf['outputDirectory'] == 'dist'
    retires = re.search(r'rm -rf (dist/\S+(?: dist/\S+)*)$', cmd).group(1).split()
    assert sorted(retires) == sorted(['dist/tools', 'dist/README.md', 'dist/.vercelignore', 'dist/vercel.json'])
    assert conf['cleanUrls'] is True and conf['trailingSlash'] is False
    dossiers = {rel.split('/')[0] for rel in pages() if '/' in rel}
    assert {'trottinettes', 'scooters-electriques', 'velos-electriques', 'enfants', 'marques', 'conseils'} <= dossiers
    for chemin in (os.path.join(racine, '.vercelignore'), aide.SITE + '.vercelignore'):
        if os.path.exists(chemin):
            regles = [l.strip().strip('/') for l in io.open(chemin, encoding='utf-8') if l.strip() and not l.startswith('#')]
            assert not set(regles) & (dossiers | {'css', 'js', 'img', '*.html'}), regles
