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

AUGMENT = {'@type': 'Brand', 'name': 'Augment'}
SELLER = {'@type': 'Organization', 'name': 'Augment Mobility', 'url': 'https://augment.eco/fr-fr/'}

def product(name, desc, img, price, url):
    return {'@type': 'Product', 'name': name, 'description': desc, 'brand': AUGMENT,
            'image': SITE + '/img/' + img,
            'offers': {'@type': 'Offer', 'priceCurrency': 'EUR', 'price': price, 'url': url,
                       'availability': 'https://schema.org/InStock', 'seller': SELLER}}

PRODUCTS = [
    product('Agaru Smart', 'Trottinette électrique pliable, 25 km/h, 50 km d’autonomie, batterie 499 Wh, 20 kg.', 'agaru-profil-deplie.webp', '399', 'https://augment.eco/fr-fr/agaru-smart/'),
    product('Agaru Ultra', 'Trottinette électrique pliable, 25 km/h, 70 km d’autonomie, batterie 768 Wh, 20,7 kg. Location dès 12,95 €/mois.', 'agaru-profil-deplie.webp', '549', 'https://augment.eco/fr-fr/agaru-ultra/'),
    {'@type': 'Product', 'name': 'Circular 210 Super', 'brand': AUGMENT,
     'description': 'Trottinette électrique reconditionnée, 25 km/h, 20 à 25 km d’autonomie, 14,5 kg, batterie amovible. Uniquement en abonnement, dès 9,95 €/mois.',
     'image': SITE + '/img/circular-210-super.webp',
     'offers': {'@type': 'Offer', 'priceCurrency': 'EUR', 'price': '9.95', 'url': 'https://augment.eco/fr-fr/circular-210-super/',
                'availability': 'https://schema.org/InStock', 'seller': SELLER, 'itemCondition': 'https://schema.org/RefurbishedCondition',
                'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': '9.95', 'priceCurrency': 'EUR', 'unitText': 'MONTH',
                                       'referenceQuantity': {'@type': 'QuantitativeValue', 'value': 1, 'unitCode': 'MON'}}}},
    product('E-scooter 360', 'Scooter électrique pliable à assise, 45 km/h, 53 km d’autonomie (106 km avec une seconde batterie), 36 kg. Location dès 25,90 €/mois.', '360-vue-3-4.webp', '1990', 'https://augment.eco/fr-fr/augment-360/'),
]

PAGES_PRODUITS = {'agaru-ultra.html': 'Agaru Ultra', 'e-scooter-360.html': 'E-scooter 360', 'agaru-smart.html': 'Agaru Smart', 'circular-210-super.html': 'Circular 210 Super'}

ORG = {'@type': 'Organization', '@id': SITE + '/#editeur', 'name': NAME, 'legalName': 'Azura', 'email': 'contact@roulelibre.fr', 'url': SITE + '/', 'logo': SITE + '/img/logo-512.png',
       'address': {'@type': 'PostalAddress', 'streetAddress': 'Cours d’Albret', 'addressLocality': 'Bordeaux', 'postalCode': '33000', 'addressCountry': 'FR'},
       'publishingPrinciples': SITE + '/a-propos'}
WEBSITE = {'@type': 'WebSite', '@id': SITE + '/#site', 'name': NAME, 'url': SITE + '/', 'inLanguage': 'fr-FR', 'publisher': {'@id': SITE + '/#editeur'}}

def crumbs(label, path):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Accueil', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': label, 'item': SITE + path}]}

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

PAGES = {
    'index.html': ('/', 'website'),
    'comparateur.html': ('/comparateur', 'article'),
    'configurateur.html': ('/configurateur', 'website'),
    'videos.html': ('/videos', 'website'),
    'a-propos.html': ('/a-propos', 'website'),
    'mentions-legales.html': ('/mentions-legales', 'website'),
    'confidentialite.html': ('/confidentialite', 'website'),
    'agaru-ultra.html': ('/agaru-ultra', 'website'),
    'e-scooter-360.html': ('/e-scooter-360', 'website'),
    'agaru-smart.html': ('/agaru-smart', 'website'),
    'circular-210-super.html': ('/circular-210-super', 'website'),
}
LABELS = {'agaru-ultra.html': 'Agaru Ultra', 'e-scooter-360.html': 'E-scooter 360', 'agaru-smart.html': 'Agaru Smart', 'circular-210-super.html': 'Circular 210 Super', 'a-propos.html': 'Qui sommes-nous', 'comparateur.html': 'Comparatif', 'configurateur.html': 'Simuler sa location', 'videos.html': 'Vidéos',
          'mentions-legales.html': 'Mentions légales', 'confidentialite.html': 'Confidentialité'}

def umami_tag():
    """Balise Umami (auto-hébergé sur le VPS) : écrite seulement si tools/data/umami.json contient un website_id."""
    try:
        c = json.load(io.open(S + 'tools/data/umami.json', encoding='utf-8'))
    except Exception:
        return ''
    if not c.get('website_id'):
        return ''
    return ('<script defer src="%s/script.js" data-website-id="%s" data-domains="%s" data-do-not-track="true"></script>' % (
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

def date_page(key, html):
    h = hashlib.sha1(re.sub(r'\?v=\w+', '', html).encode('utf-8')).hexdigest()
    e = DP.get(key)
    if e is None or e['empreinte'] != h:
        DP[key] = e = {'maj': TODAY, 'empreinte': h}
    return e['maj']

def images_de(html):
    """Images de contenu de la page (dans <main>, avec un texte alternatif), dans leur plus grande taille, en URL absolue."""
    m = re.search(r'<main.*?</main>', html, re.S)
    zone, out = (m.group(0) if m else html), []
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
        if u not in out:
            out.append(u)
    return out

sitemap = []
for f, (path, kind) in PAGES.items():
    p = S + f
    html = io.open(p, encoding='utf-8').read()
    if umami_tag() and ('<!--MESURE-->' in html or '<p>Mesure d’audience' in html):
        html = re.sub(r'<!--MESURE-->|<p>Mesure d’audience.*?</p>', lambda m: '<p>Mesure d’audience&nbsp;: le site utilise Umami, un outil de statistiques que nous hébergeons nous-mêmes. Il ne dépose aucun cookie, n’identifie pas les visiteurs et ne transmet aucune donnée à des tiers&nbsp;; il mesure de façon anonyme les pages vues et l’utilisation du site (clics, défilement, temps de lecture, choix dans le simulateur).</p>', html, count=1)
    html = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->\n?', '', html, flags=re.S)
    html = re.sub(r'\n\s*\n+</head>', '\n</head>', html)  # résorbe les lignes vides laissées par les versions précédentes
    maj = date_page(f, html)
    title = re.sub(r'<[^>]+>', '', re.search(r'<title>(.*?)</title>', html, re.S).group(1)).replace('&nbsp;', ' ').replace('&amp;', '&')
    desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1).replace('&nbsp;', ' ').replace('&amp;', '&')
    url = SITE + path
    graph = [ORG, WEBSITE, {'@type': 'AboutPage' if f == 'a-propos.html' else 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc,
                            'inLanguage': 'fr-FR', 'isPartOf': {'@id': SITE + '/#site'}, 'dateModified': maj}]
    if f == 'index.html':
        graph.append({'@type': 'ItemList', 'name': 'Véhicules électriques Augment vendus en France',
                      'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': pr} for i, pr in enumerate(PRODUCTS)]})
        graph.append(faqpage(FAQ))
    if f == 'comparateur.html':
        graph.append({'@type': 'ItemList', 'name': 'Comparatif Agaru Smart, Agaru Ultra, E-scooter 360, Circular 210 Super',
                      'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': pr} for i, pr in enumerate(PRODUCTS)]})
        pairs = faq_from_page(html)
        if pairs:
            graph.append(faqpage(pairs))
    if f in PAGES_PRODUITS:
        pr = dict(next(x for x in PRODUCTS if x['name'] == PAGES_PRODUITS[f]))
        pr['@id'] = url + '#produit'
        pr['url'] = url
        graph.append(pr)
        pairs = faq_from_page(html)
        if pairs:
            graph.append(faqpage(pairs))
    if f in LABELS:
        graph.append(crumbs(LABELS[f], path))
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    block = ('\n<!-- SEO:START -->\n'
             '<link rel="canonical" href="%s">\n'
             '<meta property="og:type" content="%s">\n'
             '<meta property="og:site_name" content="%s">\n'
             '<meta property="og:locale" content="fr_FR">\n'
             '<meta property="og:title" content="%s">\n'
             '<meta property="og:description" content="%s">\n'
             '<meta property="og:url" content="%s">\n'
             '<meta property="og:image" content="%s">\n'
             '<meta property="og:image:width" content="1200">\n'
             '<meta property="og:image:height" content="630">\n'
             '<meta name="twitter:card" content="summary_large_image">\n'
             '<script type="application/ld+json">%s</script>\n'
             '%s<!-- SEO:END -->') % (url, kind, esc(NAME), esc(title), esc(desc), url, OG, ld, umami_tag())
    html = html.replace('</head>', block + '\n</head>', 1)
    io.open(p, 'w', encoding='utf-8', newline='').write(html)
    if 'noindex' not in html:
        sitemap.append((url, '1.0' if path == '/' else '0.8', maj, images_de(html)))

# Articles de la rubrique Conseils (générés par build_articles.py)
import glob
for _f in sorted(glob.glob(S + 'conseils/*.html')):
    _h = io.open(_f, encoding='utf-8').read()
    _m = re.search(r'<link rel="canonical" href="([^"]+)"', _h)
    if _m and 'noindex' not in _h:
        _slug = os.path.basename(_f)[:-5]
        _maj = max((v['maj'] for v in DA.values()), default=TODAY) if _slug == 'index' else DA.get(_slug, {}).get('maj', TODAY)
        sitemap.append((_m.group(1), '0.9' if _f.endswith('index.html') else '0.7', _maj, images_de(_h)))

io.open(S + 'sitemap.xml', 'w', encoding='utf-8', newline='\n').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' +
    ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>%s</url>\n' % (
        u, lm, pr, ''.join('<image:image><image:loc>%s</image:loc></image:image>' % i.replace('&', '&amp;') for i in imgs))
        for u, pr, lm, imgs in sitemap) +
    '</urlset>\n')

io.open(S + 'robots.txt', 'w', encoding='utf-8', newline='\n').write(
    '# Moteurs de recherche et moteurs de réponse IA autorisés (citation possible du site).\n'
    'User-agent: *\nAllow: /\nDisallow: /tools/\n\n'
    '# Robot d’entraînement seul (Common Crawl) : non nécessaire.\nUser-agent: CCBot\nDisallow: /\n\n'
    'Sitemap: %s/sitemap.xml\n' % SITE)

io.open(S + 'llms.txt', 'w', encoding='utf-8', newline='\n').write('''# %s

> Site éditorial français consacré aux véhicules électriques Augment vendus en France : trottinettes Agaru Smart et Agaru Ultra, trottinette reconditionnée Circular 210 Super, scooter pliable E-scooter 360. Location (abonnement) et achat, prix relevés sur augment.eco. Liens partenaires vers augment.eco (programme d'affiliation AWIN).

## Pages

- [Accueil](%s/) : la gamme, la location expliquée, avis clients, FAQ
- [Comparatif](%s/comparateur) : les modèles critère par critère, guides pratiques, FAQ technique
- Fiches produits : %s/agaru-ultra, %s/agaru-smart, %s/e-scooter-360, %s/circular-210-super
- [Simulateur de location](%s/configurateur) : prix mensuel selon la durée, l'acompte et les options
- [Vidéos](%s/videos) : tests et avis vidéo

## Prix (France, relevés sur augment.eco)

- Agaru Smart : 399 € à l'achat, ou 19,33 €/mois sur 24 mois (PayPal, TAEG 15,99 %%). Location non proposée en France.
- Agaru Ultra : 549 € à l'achat. Location : 12, 24 ou 36 mois, acompte de 59 à 399 €, de 12,95 à 44,95 €/mois. Réparations comprises dans l'abonnement.
- Circular 210 Super (reconditionnée) : abonnement seul, 12, 24 ou 36 mois, acompte de 24 à 96 €, de 9,95 à 24,95 €/mois. Réparations comprises.
- E-scooter 360 : 1 990 € à l'achat. Location : 12, 24 ou 36 mois, acompte de 290 à 1 490 €, de 25,90 à 159,90 €/mois.
- Retour possible dans les 14 premiers jours de l'abonnement ; option d'achat à tout moment.

Source officielle et prix faisant foi : https://augment.eco/fr-fr/
''' % (NAME, SITE, SITE, SITE, SITE, SITE, SITE, SITE, SITE))
io.open(DATES_P, 'w', encoding='utf-8', newline='\n').write(json.dumps(DP, indent=1, ensure_ascii=False, sort_keys=True))
print('SEO généré pour', SITE, '—', len(sitemap), 'URL dans le sitemap')
