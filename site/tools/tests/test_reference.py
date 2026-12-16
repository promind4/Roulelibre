# -*- coding: utf-8 -*-
"""Le balisage Product (sur les fiches depuis le lot B)/ItemList, les prix de llms.txt et les 23 URL de la version Augment seul ne doivent pas changer au lot 1."""
import io, json, re
import aide


def test_jsonld_produits_identique():
    aide.run('set_domain.py')
    ref = json.load(io.open(aide.REF + 'produits_jsonld.json', encoding='utf-8'))
    # Lot C : la référence ne porte plus que les fiches. La page Augment (ex-accueil) et le comparatif Augment portaient
    # une ItemList de Product complets, identiques à ceux des fiches : ils pointent désormais vers les fiches (test suivant).
    for page, attendu in ref.items():
        assert aide.noeuds_produits(page) == attendu, page


def test_un_seul_product_par_modele_les_listes_pointent_vers_les_fiches():
    import glob
    from catalogue import charger, url_fiche
    aide.run('set_domain.py')
    vus = []
    for f in glob.glob(aide.SITE + '**/*.html', recursive=True):
        page = f[len(aide.SITE):].replace(chr(92), '/')
        if page.startswith('tools/') or 'application/ld+json' not in aide.lire(f):
            continue
        for n in aide.noeuds_produits(page):
            if n['@type'] == 'Product':
                assert 'offers' in n, f
                vus.append(n['name'])
            else:
                assert all('item' not in it and it['url'].startswith('https://www.roulelibre.fr/') for it in n['itemListElement']), f
    from catalogue import offre, releve_augment
    releve = releve_augment()
    avec_offre = []
    for p in charger():
        o = offre(p, releve)
        if o and (o['achat'] or o['mensuel_min']):
            avec_offre.append(p['nom'])
    assert sorted(vus) == sorted(avec_offre)      # exactement un Product par modèle ayant une offre, aucun pour les autres
    augment = ['https://www.roulelibre.fr' + url_fiche(p) for p in charger() if p['marque'] == 'augment']
    for page in ('location-trottinette-electrique.html', 'comparateur.html'):
        (liste,) = aide.noeuds_produits(page)
        assert liste['@type'] == 'ItemList' and [it['url'] for it in liste['itemListElement']] == augment, page


def test_prix_llms_identiques():
    aide.run('set_domain.py')
    assert aide.lignes_prix_llms() == aide.lire(aide.REF + 'llms_prix.txt').splitlines()


def fichier_de(url):
    chemin = re.sub(r'^https://www\.roulelibre\.fr', '', url).strip('/')
    if chemin in ('', 'conseils'):
        return (chemin + '/index.html').lstrip('/')
    return chemin + '.html'


def test_les_23_url_existent_et_restent_au_sitemap():
    urls = aide.lire(aide.REF + 'urls_v1.txt').split()
    sitemap = aide.lire(aide.SITE + 'sitemap.xml')
    assert len(urls) == 23
    for u in urls:
        assert io.open(aide.SITE + fichier_de(u), encoding='utf-8').read(), u
        assert '<loc>%s</loc>' % u in sitemap, u


def test_aucune_note_dans_le_balisage_et_liens_partenaires_sponsorises():
    import glob
    for f in glob.glob(aide.SITE + '*.html') + glob.glob(aide.SITE + 'conseils/*.html'):
        h = aide.lire(f)
        assert 'AggregateRating' not in h and '"Review"' not in h, f
        for a in re.findall(r'<a\b[^>]*awin1\.com[^>]*>', h):
            assert 'rel="sponsored noopener"' in a, (f, a)
