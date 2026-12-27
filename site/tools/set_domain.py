"""Balises SEO qui dépendent du domaine. À relancer à chaque changement de domaine ou de nom :
    python tools/set_domain.py https://www.mon-domaine.fr "Nom du site"
Génère dans chaque page un bloc <!-- SEO:START --> ... <!-- SEO:END --> (canonical, Open Graph, Twitter,
JSON-LD), ainsi que sitemap.xml, robots.txt et llms.txt à la racine du site."""
import io, re, sys, json, datetime, os, hashlib, urllib.parse

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'
SITE = (sys.argv[1] if len(sys.argv) > 1 else 'https://www.roulelibre.fr').rstrip('/')
NAME = sys.argv[2] if len(sys.argv) > 2 else 'Roulelibre'
TODAY = datetime.date.today().isoformat()
OG = SITE + '/img/og.jpg'

sys.path.insert(0, S + 'tools')
from faq_accueil import FAQ

from catalogue import charger, chemin_fiche, date_prix, image_produit, marques, offre, releve_augment, url_fiche
from composants import url_page, niveaux_ariane, voie_privee
from accueil import selection as selection_accueil
from entete import BLOC as BLOC_ENTETE, PIED
import categories as CAT
from fichiers import ecrire_texte

CATALOGUE = charger()
MARQUES = marques()
RELEVE = releve_augment()
DISPO = {'in-stock': 'https://schema.org/InStock', 'out-of-stock': 'https://schema.org/OutOfStock'}


def eur_fr(c):
    """Centimes -> '12,95' ou '1 990' (espace simple), pour les textes."""
    v = c / 100.0
    e, _, d = (('%d' % v) if v == int(v) else ('%.2f' % v)).partition('.')
    return '{:,}'.format(int(e)).replace(',', ' ') + (',' + d if d else '')


def prix_ld(c):
    v = c / 100.0
    return ('%d' % v) if v == int(v) else ('%.2f' % v)


def images_produit(p):
    """Toutes les photos du modèle (image principale puis galerie, 20 au plus) pour Google Images (lot M) ; une seule : chaîne."""
    imgs = [image_produit(p, SITE)] + [SITE + '/img/' + g for g in p.get('galerie', [])[:20]]
    return imgs if len(imgs) > 1 else imgs[0]


def product(p):
    """Balisage Product d'un modèle du catalogue : prix et disponibilité viennent du relevé ou du flux, jamais du code.
    Sans prix connu (modèle absent du flux), le produit est décrit sans Offer."""
    o, mq = offre(p, RELEVE), MARQUES[p['marque']]
    ld = {'@type': 'Product', 'name': p['nom'], 'description': p['description'], 'brand': {'@type': 'Brand', 'name': mq['nom']},
          'image': images_produit(p)}
    if not o or not (o['achat'] or o['mensuel_min']):
        return ld
    if o['mensuel_min'] and 'location' in p['modes']:
        ld['description'] += (' Uniquement en abonnement, dès %s €/mois.' if p['modes'] == ['location'] else ' Location dès %s €/mois.') % eur_fr(o['mensuel_min'])
    offer = {'@type': 'Offer', 'priceCurrency': 'EUR', 'url': p['url_marchand'],
             'seller': {'@type': 'Organization', 'name': mq['vendeur']['nom'], 'url': mq['vendeur']['url']}}
    if o['stock'] in DISPO:
        offer['availability'] = DISPO[o['stock']]
    if p.get('etat') == 'reconditionne':
        offer['itemCondition'] = 'https://schema.org/RefurbishedCondition'
    if o['achat']:
        offer['price'] = prix_ld(o['achat'])
    else:
        offer['priceSpecification'] = {'@type': 'UnitPriceSpecification', 'price': prix_ld(o['mensuel_min']), 'priceCurrency': 'EUR', 'unitText': 'MONTH',
                                       'referenceQuantity': {'@type': 'QuantitativeValue', 'value': 1, 'unitCode': 'MON'}}
    ld['offers'] = offer
    return ld


PRODUCTS = [product(p) for p in CATALOGUE]
AVEC_OFFRE = {x['name'] for x in PRODUCTS if 'offers' in x}   # Google exige offers, review ou aggregateRating : sans prix connu, pas de Product
PAGES_PRODUITS = {chemin_fiche(p): p['nom'] for p in CATALOGUE}  # le Product est porté par la fiche, pas par l'avis
AUGMENT_PUBLIES = [p for p in CATALOGUE if p['marque'] == 'augment']   # page Augment et comparatif Augment (ItemList vers les fiches)


def itemlist_fiches(nom, produits):
    """ItemList de modèles publiés : chaque élément pointe vers la fiche (le Product est porté par la fiche)."""
    return {'@type': 'ItemList', 'name': nom, 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': p['nom'], 'url': SITE + url_fiche(p)} for i, p in enumerate(produits)]}


def durees(g):
    d = sorted(g, key=int)
    return d[0] if len(d) == 1 else ', '.join(d[:-1]) + ' ou ' + d[-1]


def bornes(g):
    acomptes = sorted(int(a) for a in next(iter(g.values())))
    mens = [v for x in g.values() for v in x.values()]
    return acomptes[0], acomptes[-1], min(mens), max(mens)


def prix_llms(R):
    """Section « Prix » de llms.txt, calculée depuis le relevé augment.eco (réécrite pour toutes les marques au lot 4)."""
    s, u, c, x = R['agaru-smart'], R['agaru-ultra'], R['circular-210-super'], R['augment-360']
    f = s['financement']
    lignes = ['- Agaru Smart : %s € à l\'achat, ou %s €/mois sur %d mois (PayPal, TAEG %s %%). Location non proposée en France.'
              % (eur_fr(s['achat']), eur_fr(f['mensualite']), f['mois'], ('%.2f' % (f['taeg'] * 100)).replace('.', ','))]
    a0, a1, m0, m1 = bornes(u['grille'])
    lignes.append('- Agaru Ultra : %s € à l\'achat. Location : %s mois, acompte de %s à %s €, de %s à %s €/mois. Réparations comprises dans l\'abonnement.'
                  % (eur_fr(u['achat']), durees(u['grille']), eur_fr(a0), eur_fr(a1), eur_fr(m0), eur_fr(m1)))
    a0, a1, m0, m1 = bornes(c['grille'])
    lignes.append('- Circular 210 Super (reconditionnée) : abonnement seul, %s mois, acompte de %s à %s €, de %s à %s €/mois. Réparations comprises.'
                  % (durees(c['grille']), eur_fr(a0), eur_fr(a1), eur_fr(m0), eur_fr(m1)))
    a0, a1, m0, m1 = bornes(x['grille'])
    lignes.append('- E-scooter 360 : %s € à l\'achat. Location : %s mois, acompte de %s à %s €, de %s à %s €/mois.'
                  % (eur_fr(x['achat']), durees(x['grille']), eur_fr(a0), eur_fr(a1), eur_fr(m0), eur_fr(m1)))
    return '\n'.join(lignes)

def domaine_marchand(p):
    return re.sub(r'^www\.', '', urllib.parse.urlparse(MARQUES[p['marque']]['vendeur']['url']).netloc)


def prix_modele_llms(p, R):
    """Prix d'un modèle pour llms.txt : achat et/ou location dès …, avec la date et le marchand ; sans offre connue,
    renvoi vers le site du marchand. Montants lus dans le relevé ou le flux (catalogue.offre), jamais écrits ici."""
    o = offre(p, R)
    if not o or not (o['achat'] or o['mensuel_min']):
        return 'prix sur %s' % domaine_marchand(p)
    morceaux = []
    if o['achat']:
        morceaux.append('%s € à l\'achat' % eur_fr(o['achat']))
    if o['mensuel_min'] and 'location' in p['modes']:
        morceaux.append('location dès %s €/mois' % eur_fr(o['mensuel_min']))
    return '%s (prix relevé le %s sur %s)' % (' ou '.join(morceaux), date_prix(p, R).strftime('%d/%m/%Y'), domaine_marchand(p))


def vitesse_llms(p):
    v = p.get('specs', {}).get('vitesse_max')
    if not v:
        return ''
    txt = ('%g %s' % (v['valeur'], v['unite'])).replace('.', ',') if not isinstance(v['valeur'], str) else v['valeur']
    return ' ; %s au maximum%s' % (txt, ', usage sur voie privée en France' if voie_privee(p) else '')


# Sections « modèles » de llms.txt : (titre, catégories du catalogue)
SECTIONS_LLMS = [('Trottinettes électriques', ('trottinette',)), ('Vélos électriques', ('velo',)),
                 ('Enfants : trottinettes et motos électriques', ('trottinette-enfant', 'moto-enfant')),
                 ('Scooters électriques', ('scooter',))]


def modeles_llms(R):
    """Une section par type de véhicule (sections vides omises) : chaque modèle publié, son prix daté et sa vitesse."""
    blocs = []
    for titre, cats in SECTIONS_LLMS:
        lignes = ['- [%s](%s%s) : %s%s.' % (p['nom'], SITE, url_fiche(p), prix_modele_llms(p, R), vitesse_llms(p))
                  for p in CATALOGUE if p['categorie'] in cats]
        if lignes:
            blocs.append('## %s\n\n%s\n' % (titre, '\n'.join(lignes)))
    return '\n'.join(blocs)


def noms_marques_llms():
    noms = []
    for p in CATALOGUE:
        if MARQUES[p['marque']]['nom'] not in noms:
            noms.append(MARQUES[p['marque']]['nom'])
    return ', '.join(noms)

ORG = {'@type': 'Organization', '@id': SITE + '/#editeur', 'name': NAME, 'legalName': 'Azura', 'email': 'contact@roulelibre.fr', 'url': SITE + '/', 'logo': SITE + '/img/logo-512.png',
       'address': {'@type': 'PostalAddress', 'streetAddress': 'Cours d’Albret', 'addressLocality': 'Bordeaux', 'postalCode': '33000', 'addressCountry': 'FR'},
       'publishingPrinciples': SITE + '/a-propos'}
WEBSITE = {'@type': 'WebSite', '@id': SITE + '/#site', 'name': NAME, 'alternateName': ['Roule libre', 'roulelibre.fr'], 'url': SITE + '/',
           'inLanguage': 'fr-FR', 'publisher': {'@id': SITE + '/#editeur'}}       # alternateName : recherche « roule libre » (lot M)

def crumbs(label, path):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Accueil', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': label, 'item': SITE + path}]}

def crumbs_multi(niveaux):
    """Fil d'Ariane à plusieurs niveaux : [(libellé, chemin)] ; le premier est l'accueil."""
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': lib, 'item': SITE + path} for i, (lib, path) in enumerate(niveaux)]}


def crumbs_fiche(p):
    """Fil de la fiche ; les niveaux dont la page n'existe pas encore (catégories, lot C) sont omis et les positions renumérotées."""
    niv = [('Accueil', '/')]
    for lib, chemin in niveaux_ariane(p):
        if os.path.exists(S + chemin):
            niv.append((lib, url_page(chemin)))
    niv.append((p['nom'], url_fiche(p)))
    return crumbs_multi(niv)


def crumbs_avis(p):
    """Fil de l'avis : Accueil › Trottinettes (ou Scooters électriques) › modèle, comme le fil visible."""
    lib, chemin = niveaux_ariane(p)[0]
    return crumbs_multi([('Accueil', '/'), (lib, url_page(chemin)), (p['nom'], url_page(p['page']))])


def crumbs_categorie(chemin, libelle):
    """Fil des pages de categories.py, comme le fil visible (categories.fil)."""
    dossier = chemin.split('/')[0]
    if '/' in chemin and not chemin.endswith('/index.html') and dossier in CAT.PARENTS_FIL:
        nom, href = CAT.PARENTS_FIL[dossier]
        return crumbs_multi([('Accueil', '/'), (nom, href), (libelle, url_page(chemin))])
    return crumbs_multi([('Accueil', '/'), ({'trottinettes/index.html': 'Trottinettes'}.get(chemin, libelle), url_page(chemin))])


def faq_from_page(html):
    out = []
    for m in re.finditer(r'<summary>.*?class="(?:qa__q|hfaq__q)">(.*?)</span>.*?</summary>\s*<(?:div|p) class="(?:qa__a|hfaq__a)">(.*?)</(?:div|p)>\s*</details>', html, re.S):
        q = re.sub(r'<[^>]+>', '', m.group(1)).replace('&nbsp;', ' ').strip()
        a = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(2)).replace('&nbsp;', ' ')).strip()
        if q and a:
            out.append((q, a))
    return out

def faqpage(pairs):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]}


def ajouter_faq(graph, html):
    """Ajoute au graphe la FAQPage des questions lues dans la page, s'il y en a."""
    pairs = faq_from_page(html)
    if pairs:
        graph.append(faqpage(pairs))

PAGES = {
    'index.html': ('/', 'website'),
    'location-trottinette-electrique.html': ('/location-trottinette-electrique', 'website'),
    'comparateur.html': ('/comparateur', 'article'),
    'configurateur.html': ('/configurateur', 'website'),
    'videos.html': ('/videos', 'website'),
    'a-propos.html': ('/a-propos', 'website'),
    'mentions-legales.html': ('/mentions-legales', 'website'),
    'confidentialite.html': ('/confidentialite', 'website'),
    '404.html': ('/404', 'website'),
    'agaru-ultra.html': ('/agaru-ultra', 'article'),
    'e-scooter-360.html': ('/e-scooter-360', 'article'),
    'agaru-smart.html': ('/agaru-smart', 'article'),
    'circular-210-super.html': ('/circular-210-super', 'article'),
}
# Catalogue, catégories et page de marque (categories.py) : seulement celles qui sont générées (une catégorie vide ne l'est pas)
CATEGORIES_PAGES = {c: (lib, filtre) for c, lib, filtre in CAT.PAGES if os.path.exists(S + c)}
for _c in CATEGORIES_PAGES:
    PAGES[_c] = (url_page(_c), 'website')
PRIORITES = {'/': '1.0', '/trottinettes': '0.9', '/marques/isinwheel': '0.7', '/marques/elekwheels': '0.7', '/marques/fiido': '0.7', '/marques/engwe': '0.7', '/marques/iscooter': '0.7'}   # les autres pages : 0.8
LABELS = {'agaru-ultra.html': 'Agaru Ultra', 'e-scooter-360.html': 'E-scooter 360', 'agaru-smart.html': 'Agaru Smart', 'circular-210-super.html': 'Circular 210 Super', 'a-propos.html': 'Qui sommes-nous', 'location-trottinette-electrique.html': 'Augment : location et achat', 'comparateur.html': 'Comparatif Augment', 'configurateur.html': 'Simuler sa location', 'videos.html': 'Vidéos',
          'mentions-legales.html': 'Mentions légales', 'confidentialite.html': 'Confidentialité'}
for p in CATALOGUE:
    if p['page']:                      # avis détaillé : seulement pour certains modèles
        PAGES.setdefault(p['page'], (url_page(p['page']), 'article'))
        LABELS.setdefault(p['page'], p['nom'])
    PAGES[chemin_fiche(p)] = (url_fiche(p), 'product')
FICHES = {chemin_fiche(p): p for p in CATALOGUE}
AVIS = {p['page']: p for p in CATALOGUE if p['page']}

def umami_tag():
    """Balise Umami (auto-hébergé sur le VPS) : écrite seulement si tools/data/umami.json contient un website_id."""
    try:
        c = json.load(io.open(S + 'tools/data/umami.json', encoding='utf-8'))
    except Exception:
        return ''
    if not c.get('website_id'):
        return ''
    return ('<meta name="roulelibre-umami" content="%s/script.js" data-website-id="%s" data-domains="%s">' % (
        c['src'].rstrip('/'), c['website_id'], c.get('domains', 'www.roulelibre.fr'))) + chr(10)


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')

# Dates de modification réelles : une page ne change de date que si son contenu change (mémoire : tools/data/dates_pages.json)
DATES_P = S + 'tools/data/dates_pages.json'
try:
    DP = json.load(io.open(DATES_P, encoding='utf-8'))
except (OSError, ValueError):
    DP = {}
try:
    DA = json.load(io.open(S + 'tools/data/dates_articles.json', encoding='utf-8'))
except (OSError, ValueError):
    DA = {}


def empreinte(html):
    """Empreinte du contenu propre de la page : sans l'en-tête commun (lien d'évitement, bandeau, menu), le pied de page
    commun, le bloc SEO ni les versions ?v= des CSS/JS. Un changement de menu ou de pied de page ne change donc pas les dates."""
    html = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', html, flags=re.S)
    html = PIED.sub('', BLOC_ENTETE.sub('', html, count=1), count=1)
    return hashlib.sha1(re.sub(r'\?v=\w+', '', html).encode('utf-8')).hexdigest()


def date_page(key, html):
    """Date de modification : celle du jour si le contenu a changé depuis le dernier passage. Une entrée enregistrée avec
    l'ancienne empreinte (HTML entier, clé 'empreinte') garde sa date : seule l'empreinte passe au contenu (clé 'contenu')."""
    h = empreinte(html)
    e = DP.get(key)
    if e is not None and 'contenu' not in e:          # ancienne empreinte : date conservée
        e.pop('empreinte', None)
        e['contenu'] = h
    if e is None or e['contenu'] != h:
        e = DP[key] = dict({k: v for k, v in (e or {}).items() if k == 'publie'}, maj=TODAY, contenu=h)
    return e['maj']


def date_publication(key):
    """Date de première publication, seulement si elle est enregistrée (clé 'publie' de dates_pages.json) : jamais inventée."""
    return DP.get(key, {}).get('publie')

def images_de(html):
    """Images de contenu de la page (dans <main>, avec un texte alternatif), dans leur plus grande taille, en URL absolue.
    Les cartes « À comparer aussi » (section art__alts) montrent d'autres produits : leurs images sont exclues."""
    m = re.search(r'<main.*?</main>', html, re.S)
    zone, out = (m.group(0) if m else html), []
    zone = re.sub(r'<section class="art__alts".*?</section>', '', zone, flags=re.S)
    for tag in re.findall(r'<img\b[^>]*>', zone):
        alt = re.search(r'alt="([^"]*)"', tag)
        if not alt or not alt.group(1).strip():
            continue
        best = (re.search(r'\ssrc="([^"]+)"', tag) or [0, None])[1]
        ss = re.search(r'srcset="([^"]+)"', tag)
        if ss:
            cands = []
            for p in ss.group(1).split(','):
                b = p.strip().split()
                w = int(b[1][:-1]) if len(b) > 1 and b[1].endswith('w') and b[1][:-1].isdigit() else 0
                cands.append((w, b[0]))
            best = max(cands)[1]
        if not best or best.startswith('data:'):
            continue
        u = urllib.parse.urljoin(SITE + '/', best).split('?')[0]
        adresse = urllib.parse.urlsplit(u)
        if adresse.hostname != urllib.parse.urlsplit(SITE).hostname or adresse.path.startswith('/img/bannieres/'):
            continue  # image hébergée ailleurs (photos de clients chez Judge.me) ou bannière partenaire : pas une image du site
        if u not in out:
            out.append(u)
    return out

sitemap = []
for f, (path, kind) in PAGES.items():
    p = S + f
    html = io.open(p, encoding='utf-8').read()
    if umami_tag() and ('<!--MESURE-->' in html or '<p>Mesure d’audience' in html):
        html = re.sub(r'<!--MESURE-->|<p>Mesure d’audience.*?</p>', lambda m: '<p>Mesure d’audience&nbsp;: avec votre accord, le site utilise Umami, un outil de statistiques que nous hébergeons nous-mêmes. Il ne dépose aucun cookie et mesure les pages vues et l’utilisation du site (clics, défilement, temps de lecture, choix dans le simulateur). Vous pouvez retirer votre accord à tout moment en désactivant « Statistiques » dans les réglages ci-dessus.</p>', html, count=1)
    html = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->\n?', '', html, flags=re.S)
    html = html.replace('<link rel="preconnect" href="https://www.awin1.com">\n', '')
    html = re.sub(r'\n\s*\n+</head>', '\n</head>', html)  # résorbe les lignes vides laissées par les versions précédentes
    maj = date_page(f, html)
    title = re.sub(r'<[^>]+>', '', re.search(r'<title>(.*?)</title>', html, re.S).group(1)).replace('&nbsp;', ' ').replace('&amp;', '&')
    desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1).replace('&nbsp;', ' ').replace('&amp;', '&')
    url = SITE + path
    graph = [ORG, WEBSITE, {'@type': 'AboutPage' if f == 'a-propos.html' else 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc,
                            'inLanguage': 'fr-FR', 'isPartOf': {'@id': SITE + '/#site'}, 'dateModified': maj}]
    if f == 'index.html':
        graph.append(itemlist_fiches('Nos sélections', selection_accueil(CATALOGUE)))    # seulement les cartes affichées
        ajouter_faq(graph, html)
    if f == 'location-trottinette-electrique.html':
        graph.append(itemlist_fiches('Véhicules électriques Augment vendus en France', AUGMENT_PUBLIES))
        graph.append(faqpage(FAQ))
    if f == 'comparateur.html':
        graph.append(itemlist_fiches('Comparatif Augment', AUGMENT_PUBLIES))
        ajouter_faq(graph, html)
    if f in CATEGORIES_PAGES:
        graph.append(itemlist_fiches(CAT.textes(f)['h1'], [x for x in CATALOGUE if CATEGORIES_PAGES[f][1](x)]))
        ajouter_faq(graph, html)
    if f in AVIS:
        p_avis = AVIS[f]
        article = {'@type': 'Article', '@id': url + '#article', 'headline': title, 'description': desc, 'dateModified': maj, 'inLanguage': 'fr-FR',
                   'author': {'@id': SITE + '/#editeur'}, 'publisher': {'@id': SITE + '/#editeur'},
                   'about': {'@id': SITE + url_fiche(p_avis) + ('#produit' if p_avis['nom'] in AVEC_OFFRE else '#page')}, 'image': image_produit(p_avis, SITE)}
        if date_publication(f):
            article['datePublished'] = date_publication(f)
        graph.append(article)
        ajouter_faq(graph, html)
    if f in PAGES_PRODUITS:
        if PAGES_PRODUITS[f] in AVEC_OFFRE:
            pr = dict(next(x for x in PRODUCTS if x['name'] == PAGES_PRODUITS[f]))
            pr['@id'] = url + '#produit'
            pr['url'] = url
            graph.append(pr)
        ajouter_faq(graph, html)
    if f in FICHES:
        graph.append(crumbs_fiche(FICHES[f]))
    elif f in AVIS:
        graph.append(crumbs_avis(AVIS[f]))
    elif f in CATEGORIES_PAGES:
        graph.append(crumbs_categorie(f, CATEGORIES_PAGES[f][0]))
    elif f == 'configurateur.html':      # comme le fil visible : Accueil / Location Augment / Simuler sa location
        graph.append(crumbs_multi([('Accueil', '/'), ('Location Augment', '/location-trottinette-electrique'), (LABELS[f], path)]))
    elif f in LABELS:
        graph.append(crumbs(LABELS[f], path))
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    og = (OG, 1200, 630)
    if f in FICHES and not FICHES[f]['image'].startswith('http'):       # fiche : une photo du produit pour le partage (lot M)
        try:
            from PIL import Image as _Image
            _src = (FICHES[f].get('galerie') or [FICHES[f]['image']])[0]
            with _Image.open(S + 'img/' + _src) as _im:
                og = (SITE + '/img/' + _src, _im.width, _im.height)
        except (OSError, ImportError):
            pass
    block = ('\n<!-- SEO:START -->\n'
             '<link rel="canonical" href="%s">\n'
             '<meta property="og:type" content="%s">\n'
             '<meta property="og:site_name" content="%s">\n'
             '<meta property="og:locale" content="fr_FR">\n'
             '<meta property="og:title" content="%s">\n'
             '<meta property="og:description" content="%s">\n'
             '<meta property="og:url" content="%s">\n'
             '<meta property="og:image" content="%s">\n'
             '<meta property="og:image:width" content="%d">\n'
             '<meta property="og:image:height" content="%d">\n'
             '<meta name="twitter:card" content="summary_large_image">\n'
             '<script type="application/ld+json">%s</script>\n'
             '%s<!-- SEO:END -->') % (url, kind, esc(NAME), esc(title), esc(desc), url, og[0], og[1], og[2], ld, umami_tag())
    html = html.replace('</head>', block + '\n</head>', 1)
    ecrire_texte(p, newline='', texte=html)
    if 'noindex' not in html:
        sitemap.append((url, PRIORITES.get(path, '0.8'), maj, images_de(html)))

# Articles de la rubrique Conseils (générés par build_articles.py)
import glob
for _f in sorted(glob.glob(S + 'conseils/*.html')):
    _h = io.open(_f, encoding='utf-8').read()
    _m = re.search(r'<link rel="canonical" href="([^"]+)"', _h)
    if _m and 'noindex' not in _h:
        _slug = os.path.basename(_f)[:-5]
        _maj = max((v['maj'] for v in DA.values()), default=TODAY) if _slug == 'index' else DA.get(_slug, {}).get('maj', TODAY)
        sitemap.append((_m.group(1), '0.9' if _f.endswith('index.html') else '0.7', _maj, images_de(_h)))

ecrire_texte(S + 'sitemap.xml', newline='\n', texte=
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' +
    ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>%s</url>\n' % (
        u, lm, pr, ''.join('<image:image><image:loc>%s</image:loc></image:image>' % i.replace('&', '&amp;') for i in imgs))
        for u, pr, lm, imgs in sitemap) +
    '</urlset>\n')

ecrire_texte(S + 'robots.txt', newline='\n', texte=
    '# Moteurs de recherche et moteurs de réponse IA autorisés (citation possible du site).\n'
    'User-agent: *\nAllow: /\nDisallow: /tools/\n\n'
    '# Robot d’entraînement seul (Common Crawl) : non nécessaire.\nUser-agent: CCBot\nDisallow: /\n\n'
    'Sitemap: %s/sitemap.xml\n' % SITE)

# Structure du site dans llms.txt : seulement les pages de categories.py qui sont générées
LLMS_CATEGORIES = [
    ('catalogue.html', '- [Catalogue](%s) : tous les modèles, toutes marques, filtrables par type de véhicule'),
    ('trottinettes/index.html', '- [Catalogue des trottinettes](%s) : toutes les trottinettes électriques comparées, tableau comparatif toutes marques'),
    ('trottinettes/urbaines.html', '- [Trottinettes urbaines](%s) : les modèles pour la ville'),
    ('trottinettes/tout-terrain.html', '- [Trottinettes tout-terrain](%s) : les modèles tout-terrain'),
    ('velos-electriques/index.html', '- [Vélos électriques](%s) : les vélos électriques du catalogue'),
    ('enfants/index.html', '- [Enfants](%s) : trottinettes et motos électriques pour enfant'),
    ('comparatif-trottinettes.html', '- [Comparatif des trottinettes](%s) : tableau des trottinettes et scooters du catalogue, prix et caractéristiques'),
    ('comparatif-velos.html', '- [Comparatif des vélos](%s) : tableau des vélos électriques du catalogue, prix et caractéristiques'),
    ('scooters-electriques/index.html', '- [Scooters électriques](%s) : scooters pliables 45 km/h (cyclomoteurs)'),
]


def structure_llms():
    lignes = ['- [Accueil](%s/) : comparer et choisir une trottinette, un vélo ou un scooter électrique, toutes marques' % SITE]
    lignes += [l % (SITE + url_page(c)) for c, l in LLMS_CATEGORIES if c in CATEGORIES_PAGES]
    # Pages par critère (lot N) : titre de la page (textes_criteres), seulement celles qui sont générées
    from textes_criteres import TEXTES_CRITERES
    lignes += ['- [%s](%s)' % (TEXTES_CRITERES[c]['h1'], SITE + url_page(c)) for c, _, _, _ in CAT.CRITERES if c in CATEGORIES_PAGES]
    lignes.append('- [Location Augment](%s/location-trottinette-electrique) : la gamme Augment, la location expliquée, avis clients, FAQ' % SITE)
    if 'marques/isinwheel.html' in CATEGORIES_PAGES:
        lignes.append('- [isinwheel](%s/marques/isinwheel) : la marque et tous ses modèles' % SITE)
    if 'marques/elekwheels.html' in CATEGORIES_PAGES:
        lignes.append('- [Elekwheels](%s/marques/elekwheels) : la marque et tous ses vélos électriques' % SITE)
    if 'marques/iscooter.html' in CATEGORIES_PAGES:
        lignes.append('- [iScooter](%s/marques/iscooter) : la marque et ses modèles' % SITE)
    if 'marques/engwe.html' in CATEGORIES_PAGES:
        lignes.append('- [Engwe](%s/marques/engwe) : la marque et ses modèles' % SITE)
    if 'marques/fiido.html' in CATEGORIES_PAGES:
        lignes.append('- [Fiido](%s/marques/fiido) : la marque et ses vélos électriques' % SITE)
    lignes.append('- [Comparatif Augment](%s/comparateur) : les modèles Augment critère par critère, guides pratiques, FAQ technique' % SITE)
    lignes.append('- Fiches produits : %s' % ', '.join(SITE + url_fiche(p) for p in CATALOGUE))
    lignes.append('- [Simulateur de location Augment](%s/configurateur) : prix mensuel selon la durée, l\'acompte et les options' % SITE)
    lignes.append('- [Guides et conseils](%s/conseils) : réglementation, assurance, batterie, train, pluie, scooter 45 km/h' % SITE)
    lignes.append('- [Vidéos](%s/videos) : tests et avis vidéo' % SITE)
    return '\n'.join(lignes)


ecrire_texte(S + 'llms.txt', newline='\n', texte='''# %s

> Site éditorial français qui compare des trottinettes, vélos et scooters électriques de plusieurs marques vendus en France (%s) : caractéristiques annoncées par les fabricants, prix datés relevés chez les marchands. Aucun véhicule n'est vendu sur le site : la commande se fait chez le marchand, dont le prix au moment de la commande fait foi. Certains liens sont commerciaux : %s/a-propos#financement

## Structure du site

%s

%s
## Location Augment (relevés sur augment.eco)

%s
- Retour possible dans les 14 premiers jours de l'abonnement ; option d'achat à tout moment.

Source officielle et prix faisant foi : https://augment.eco/fr-fr/
''' % (NAME, noms_marques_llms(), SITE, structure_llms(), modeles_llms(RELEVE), prix_llms(RELEVE)))
ecrire_texte(DATES_P, newline='\n', texte=json.dumps(DP, indent=1, ensure_ascii=False, sort_keys=True))
print('SEO généré pour', SITE, '—', len(sitemap), 'URL dans le sitemap')
