# -*- coding: utf-8 -*-
"""Pages de catégories par type de véhicule (/trottinettes et ses filtres, /velos-electriques, /enfants, /scooters-electriques)
et page de marque /marques/isinwheel."""
import re, tempfile
import aide
from catalogue import charger, url_fiche, marques
from composants import url_page
from textes_structure import CATEGORIES, ISINWHEEL
import categories

P = charger()
TROT = [p for p in P if p['categorie'] == 'trottinette']
ATTENDU = {
    'catalogue.html': P,
    'trottinettes/index.html': TROT,
    'trottinettes/urbaines.html': [p for p in TROT if p['usage'] == 'urbaine'],
    'trottinettes/tout-terrain.html': [p for p in TROT if p['usage'] == 'tout-terrain'],
    'velos-electriques/index.html': [p for p in P if p['categorie'] == 'velo'],
    'enfants/index.html': [p for p in P if p['categorie'] in ('trottinette-enfant', 'moto-enfant')],
    'scooters-electriques/index.html': [p for p in P if p['categorie'] == 'scooter'],
    'marques/isinwheel.html': [p for p in P if p['marque'] == 'isinwheel'],
    'marques/elekwheels.html': [p for p in P if p['marque'] == 'elekwheels'],
    'marques/fiido.html': [p for p in P if p['marque'] == 'fiido'],
    'marques/engwe.html': [p for p in P if p['marque'] == 'engwe'],
    'marques/iscooter.html': [p for p in P if p['marque'] == 'iscooter'],
}
FILTRES = [c for c in ATTENDU if c not in ('marques/isinwheel.html', 'marques/elekwheels.html', 'marques/fiido.html', 'marques/engwe.html', 'marques/iscooter.html', 'catalogue.html')]
_CACHE = {}


def _gen():
    if 'd' not in _CACHE:
        d = tempfile.mkdtemp().replace(chr(92), '/') + '/'
        categories.generer(dossier=d)
        _CACHE['d'] = d
    return _CACHE['d']


def _main(d, chemin):
    """Contenu de <main> seulement : l'en-tête du site contient lui aussi des liens (menu)."""
    h = open(d + chemin, encoding='utf-8').read()
    return h, h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def test_url_page():
    assert url_page('trottinettes/index.html') == '/trottinettes'
    assert url_page('trottinettes/urbaines.html') == '/trottinettes/urbaines'
    assert url_page('velos-electriques/index.html') == '/velos-electriques'
    assert url_page('marques/isinwheel.html') == '/marques/isinwheel'
    assert url_page('index.html') == '/'


def test_aucune_categorie_vide_aujourd_hui():
    assert all(ATTENDU.values()), [c for c, v in ATTENDU.items() if not v]


def test_plus_de_pages_louer_acheter():
    import os
    assert [c for c, _, _ in categories.PAGES if c not in categories.COMPARATIF and c not in categories.PARENT_CRITERE] == list(ATTENDU)      # lot J : les comparatifs ont leurs tests
    assert 'a-louer' not in CATEGORIES and 'a-acheter' not in CATEGORIES
    d = _gen()
    for f in ('trottinettes/a-louer.html', 'trottinettes/a-acheter.html'):
        assert not os.path.exists(d + f) and not os.path.exists(aide.SITE + f), f


def test_sept_pages_et_cartes_exactes():
    d = _gen()
    for chemin, attendus in ATTENDU.items():
        h, m = _main(d, chemin)
        assert h.count('<h1') == 1, chemin
        cartes = re.findall(r'<article class="carte"[^>]*><a class="carte__lien" href="([^"]+)"', m)
        assert cartes, chemin
        assert sorted(cartes) == sorted(url_fiche(p) for p in attendus), chemin
        assert not re.search(r'(href|src)="(?!/|https?:|#|mailto:)', h), 'lien relatif dans ' + chemin
        assert 'AggregateRating' not in h


def test_titres_et_faq(monkeypatch):
    # set_domain.py génère tout le site à l'import : ses fonctions sont chargées sans l'exécuter
    faq_from_page = aide.charger_set_domain(monkeypatch).faq_from_page
    d = _gen()
    for chemin in ATTENDU:
        t = categories.textes(chemin)
        h, m = _main(d, chemin)
        assert re.search(r'<title>(.*?)</title>', h).group(1) == t['titre'], chemin
        assert m.count('class="hfaq__item"') == len(t['faq']), chemin
        assert len(faq_from_page(h)) == len(t['faq']), chemin
        assert ('id="faq-t"' in m) == bool(t['faq']), chemin


def test_filtres_liens_et_page_courante():
    d = _gen()
    for chemin in FILTRES:
        h, m = _main(d, chemin)
        nav = re.search(r'<nav class="cat__filtres".*?</nav>', m, re.S).group(0)
        liens = re.findall(r'<a href="([^"]+)"', nav)
        assert sorted(liens) == sorted(url_page(c) for c in FILTRES), chemin
        assert re.findall(r'<a href="([^"]+)" aria-current="page"', nav) == [url_page(chemin)], chemin


def test_fil_ariane():
    d = _gen()
    h, m = _main(d, 'trottinettes/urbaines.html')
    fil = re.search(r'<nav class="art__crumbs".*?</nav>', m, re.S).group(0)
    assert '<a href="/">Accueil</a>' in fil and '<a href="/trottinettes">Trottinettes</a>' in fil and 'aria-current="page">Urbaines' in fil
    for chemin, lib in (('velos-electriques/index.html', 'Vélos électriques'), ('enfants/index.html', 'Enfants')):
        fil = re.search(r'<nav class="art__crumbs".*?</nav>', _main(d, chemin)[1], re.S).group(0)
        assert fil.count('<a ') == 1 and 'aria-current="page">%s' % lib in fil, chemin


def test_enfants_sous_deux_intertitres():
    d = _gen()
    m = _main(d, 'enfants/index.html')[1]
    titres = re.findall(r'<h2 id="g-[^"]+" class="cat__groupe">(.*?) <span class="cat__groupe-n">\d+ modèles?</span></h2>', m)
    assert titres == ['Trottinettes électriques pour enfant', 'Motos électriques pour enfant']
    trot, moto = m.split('id="g-trottinette-enfant"')[1].split('id="g-moto-enfant"')
    assert all(url_fiche(p) in trot for p in P if p['categorie'] == 'trottinette-enfant')
    assert all(url_fiche(p) in moto for p in P if p['categorie'] == 'moto-enfant')


def test_tableau_comparatif_toutes_marques():
    """Tableau masqué au lot F (categories.AFFICHER_TABLEAU) : la fonction reste testée sur son rendu."""
    d = _gen()
    h, m = _main(d, 'trottinettes/index.html')
    table = categories.tableau(TROT)
    assert 'Prix relevés le' not in table and 'Prix relevés entre' not in table       # aucune date dans la légende (lot F)
    table = re.search(r'<table class="art-table cat__table">.*?</table>', table, re.S).group(0)
    lignes = re.findall(r'<tr>\s*<th scope="row">', table)
    assert len(lignes) == len(TROT)                       # trottinettes adultes seulement
    for p in TROT:
        assert 'href="%s"' % url_fiche(p) in table
    assert 'Formule' not in table and 'badge-mode' not in table
    assert 'class="price"' in table and 'Voir le prix' not in table          # plus de « Voir le prix » (lot G)
    rapides = [p for p in TROT if p['specs']['vitesse_max']['valeur'] > 25]
    assert rapides and table.count('voie privée') == len(rapides)
    # le texte renvoie aux pages urbaines et tout-terrain
    assert 'href="/trottinettes/urbaines"' in m.split('class="cat__filtres"')[1].split('</nav>', 1)[1]
    assert 'href="/trottinettes/tout-terrain"' in m.split('class="cat__filtres"')[1].split('</nav>', 1)[1]
    assert 'href="/scooters-electriques"' in m.split('</nav>', 2)[2]      # encart scooters, hors filtres


def test_tableau_masque_et_aucune_date_affichee():
    """Lot F : tableau comparatif non généré (option désactivée), aucune date de relevé, aucun surtitre ni flèche."""
    assert categories.AFFICHER_TABLEAU is False
    d = _gen()
    for chemin in ATTENDU:
        m = _main(d, chemin)[1]
        assert 'cat__table' not in m and 'Prix relevé' not in m, chemin
        assert 'class="eyebrow"' not in m and '→' not in m, chemin


def test_pas_de_lien_partenaire_sur_les_categories():
    d = _gen()
    for chemin in FILTRES:
        assert 'sponsored' not in _main(d, chemin)[1], chemin


def test_pas_de_pastille_dans_les_listes():
    d = _gen()
    for chemin in ATTENDU:
        assert 'badge-mode' not in _main(d, chemin)[1], chemin


def test_page_isinwheel():
    d = _gen()
    h, m = _main(d, 'marques/isinwheel.html')
    assert 'bridés à 25' not in m                          # des modèles isinwheel dépassent 25 km/h
    modeles = m.split('id="modeles"', 1)[1]
    titres = re.findall(r'<h2 id="g-[^"]+" class="cat__groupe">(.*?) <span class="cat__groupe-n">\d+ modèles?</span></h2>', modeles)
    assert titres[:2] == ['Trottinettes urbaines', 'Trottinettes tout-terrain'] and 'Vélos électriques' in titres
    assert m.count('rel="sponsored noopener"') == 3                  # lot M : bouton vers la boutique + 2 créatives AWIN
    assert m.count('href="https://www.awin1.com/cread.php?s=') == 2
    assert 'isinwheel.fr' in re.search(r'<a [^>]*rel="sponsored noopener"[^>]*>', m).group(0) or \
        'isinwheel.fr' in re.search(r'<a [^>]*rel="sponsored noopener"[^>]*>.*?</a>', m, re.S).group(0)
    assert marques()['isinwheel']['awinmid']
    assert 'cat__essentiel' not in m                      # plus de puces (lot F)
    avant = m.split('id="modeles"', 1)[0]                 # lot M : bandeau, univers (5 tuiles vers les groupes), créatives
    assert 'class="mq-hero"' in avant and avant.count('class="mq-univers__tuile" href="#g-') == 5 and 'class="mq-campagne"' in avant
    apres = m.split('id="modeles"', 1)[1]
    assert 'class="mq-clients"' in apres and apres.count('#avis"><img') % 6 == 0 and 'Livraison gratuite' in apres
    assert 'id="faq-t"' in m


def test_filtres_de_la_page_isinwheel():
    """Filtres dans la page (lot F) : barre masquée sans JS, boutons aria-pressed, chaque groupe et chaque carte portent
    leur clé de filtre ; sans JS tous les modèles restent visibles, groupés par catégorie."""
    d = _gen()
    h, m = _main(d, 'marques/isinwheel.html')
    barre = re.search(r'<div class="cat__tri"[^>]*>.*?</div>', m, re.S).group(0)
    ouverture = barre.split('>', 1)[0]
    assert 'data-filtres' in ouverture and 'aria-controls="modeles"' in ouverture and ' hidden' in ouverture
    assert 'role="group"' in ouverture and 'aria-label=' in ouverture
    boutons = re.findall(r'<button class="cat__tri-btn" type="button" data-filtre="([^"]+)" aria-pressed="(true|false)">([^<]+)</button>', barre)
    assert [(k, lib) for k, _, lib in boutons] == [('tous', 'Tous'), ('urbaine', 'Trottinettes urbaines'),
                                                   ('tout-terrain', 'Trottinettes tout-terrain'), ('scooter', 'Scooters électriques'),
                                                   ('velo', 'Vélos électriques'),
                                                   ('enfants', 'Enfants')]
    assert [p for _, p, _ in boutons] == ['true'] + ['false'] * (len(boutons) - 1)
    modeles = m.split('id="modeles"', 1)[1]
    cle = {'velo': 'velo', 'trottinette-enfant': 'enfants', 'moto-enfant': 'enfants', 'scooter': 'scooter'}
    isin = [p for p in P if p['marque'] == 'isinwheel']
    for p in isin:
        k = p['usage'] if p['categorie'] == 'trottinette' else cle[p['categorie']]
        assert re.search(r'<article class="carte" data-filtre="%s"><a class="carte__lien" href="%s"' % (k, re.escape(url_fiche(p))), modeles), p['slug']
    assert modeles.count('<article class="carte" data-filtre=') == len(isin)
    groupes = re.findall(r'<section class="cat__bloc" aria-labelledby="g-[^"]+" data-filtre="([^"]+)">', modeles)
    assert set(groupes) == {k for k, _, _ in boutons if k != 'tous'}
    assert ' hidden' not in modeles.split('<section class="art__faq', 1)[0]            # tout est visible sans JS
    js = aide.lire(aide.SITE + 'js/main.js')
    assert '[data-filtres]' in js and 'aria-pressed' in js


def test_voir_aussi():
    d = _gen()
    for chemin in ATTENDU:
        if chemin not in ('velos-electriques/index.html', 'marques/elekwheels.html', 'marques/fiido.html', 'marques/engwe.html', 'marques/iscooter.html'):      # pas encore de guide vélo
            assert 'href="/conseils/trottinette-electrique-assurance-reglementation"' in _main(d, chemin)[1], chemin
    m = _main(d, 'scooters-electriques/index.html')[1]
    assert 'href="/conseils/scooter-electrique-pliable-45-km-h"' in m
    assert 'href="/conseils/trottinette-ou-scooter-electrique-choisir"' in m


# ---------------------------------------------------------------------------------------------- lot N : pages par critère, bandeau, barre

def _criteres_generes():
    d = _gen()
    return [(c, f) for c, _, f, _ in categories.CRITERES if len([p for p in P if f(p)]) >= categories.MIN_CRITERE], d


def test_pages_par_critere_toutes_generees_avec_au_moins_deux_modeles():
    ok, d = _criteres_generes()
    assert len(ok) >= 25                          # une trentaine de critères (suggestions de recherche réelles)
    for c, f in ok:
        h, m = _main(d, c)
        assert len(re.findall(r'<article class="carte"', m)) == len([p for p in P if f(p)]), c
        for p in P:
            assert ('href="%s"' % url_fiche(p) in m.split('id="chiffres-t"')[0]) == bool(f(p)), (c, p['slug'])


def test_pages_par_critere_uniques_et_completes():
    """Chaque page a son titre, sa description, son h1, son texte, sa FAQ et ses chiffres : aucune n'est un doublon d'une autre."""
    ok, d = _criteres_generes()
    vus = {'titre': set(), 'desc': set(), 'h1': set(), 'texte': set(), 'faq': set()}
    for c, f in ok:
        h, m = _main(d, c)
        titre = re.search(r'<title>(.*?)</title>', h, re.S).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
        h1 = re.search(r'<h1>(.*?)</h1>', m, re.S).group(1)
        texte = re.search(r'id="choix-t">.*?</section>', m, re.S).group(0)
        faq = re.search(r'id="faq-t">.*?</section>', m, re.S).group(0)
        for k, v in (('titre', titre), ('desc', desc), ('h1', h1), ('texte', texte), ('faq', faq)):
            assert v not in vus[k], (c, k)
            vus[k].add(v)
        assert 'id="chiffres-t"' in m and 'Ces %d modèles en chiffres' % len([p for p in P if f(p)]) in m, c
        assert len(re.findall(r'class="hfaq__item"', faq)) >= 2, c
        assert len(re.sub(r'<[^>]+>', ' ', m).split()) > 250, c


def test_regles_des_criteres_sur_les_fiches():
    """Un critère « par mots » n'est vrai que si la fiche le dit : freins à disque avant ET arrière, siège, pliable, tubeless."""
    par = {c: {p['slug'] for p in P if f(p)} for c, _, f, _ in categories.CRITERES}
    assert 'agaru-smart' not in par['trottinettes/freins-disque.html']         # disque à l'arrière seulement
    assert par['trottinettes/avec-siege.html'] == {'isinwheel-h7pro', 'e-scooter-360'}
    assert {'isinwheel-gt2-pro', 'isinwheel-gt4', 'isinwheel-gt4s', 'iscooter-t4', 'iscooter-v5-pro'} == par['trottinettes/pneus-tubeless.html']
    assert 'isinwheel-gt2' not in par['trottinettes/pliables.html'] and 'isinwheel-s9' in par['trottinettes/pliables.html']
    assert par['trottinettes/45-kmh.html'] and all(
        next(p for p in P if p['slug'] == s)['specs']['vitesse_max']['valeur'] >= 45 for s in par['trottinettes/45-kmh.html'])
    assert all(next(p for p in P if p['slug'] == s)['categorie'] == 'velo' for s in par['velos-electriques/suspension-integrale.html'])
    for c in ('trottinettes/moins-de-300-euros.html', 'trottinettes/moins-de-500-euros.html', 'velos-electriques/moins-de-700-euros.html'):
        seuil = int(re.search(r'moins-de-(\d+)-euros', c).group(1)) * 100
        assert all(categories.prix_achat(next(p for p in P if p['slug'] == s)) <= seuil for s in par[c]), c


def test_banniere_titre_au_centre_et_plus_d_ancien_en_tete():
    d = _gen()
    for c in list(ATTENDU) + ['trottinettes/puissantes.html']:
        if c.startswith('marques/'):
            continue
        h, m = _main(d, c)
        assert 'class="cat__head"' not in m, c
        ban = re.search(r'<header class="cat__banniere[^"]*">.*?</header>', m, re.S).group(0)
        assert '<h1>' in ban and 'art__chapo' in ban, c
        assert m.count('<h1>') == 1, c


def test_rangee_des_criteres_en_bas_de_page():
    """Décision de l'éditeur : les pastilles « par critère » sont après les modèles, le texte et la FAQ, avant « Voir aussi »."""
    d = _gen()
    for c in ('trottinettes/index.html', 'trottinettes/urbaines.html', 'velos-electriques/index.html', 'enfants/index.html', 'trottinettes/legeres.html'):
        h, m = _main(d, c)
        assert m.count('class="cat__bloc cat__criteres"') == 1, c
        i = m.index('class="cat__bloc cat__criteres"')
        assert m.index('<article class="carte"') < i, c
        assert 'id="faq-t"' not in m[i:] and m.index('id="faq-t"') < i, c
        assert 'class="cat__filtres"' in m and m.index('class="cat__filtres"') < m.index('<article class="carte"'), c
        nav = re.search(r'<nav class="cat__filtres".*?</nav>', m, re.S).group(0)
        assert 'criteres' not in nav, c               # la barre du haut ne contient que les grandes catégories
    h, m = _main(d, 'trottinettes/legeres.html')
    assert re.search(r'<a href="/trottinettes/legeres" aria-current="page">', m)       # la page en cours est allumée dans la rangée
    assert 'trottinettes/index.html' not in categories.PARENT_CRITERE and 'cat__criteres' not in _main(d, 'catalogue.html')[1]


def test_fil_ariane_des_pages_par_critere():
    d = _gen()
    for c, lib in (('trottinettes/45-kmh.html', '45 km/h et plus'), ('velos-electriques/pliables.html', 'Pliables'), ('enfants/des-3-ans.html', 'Dès 3 ans')):
        h, m = _main(d, c)
        nav = re.search(r'<nav class="art__crumbs".*?</nav>', m, re.S).group(0)
        assert re.search(r'<span aria-current="page">(.*?)</span>', nav).group(1) == lib, c
        assert nav.count('<a ') == 2, c
