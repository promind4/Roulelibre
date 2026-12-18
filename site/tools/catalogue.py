# -*- coding: utf-8 -*-
"""Catalogue multi-marques : la seule source de vérité des produits du site.
Un fichier JSON par modèle dans tools/data/catalogue/, plus marques.json.
Les prix ne sont jamais dans le catalogue : ils viennent du relevé augment.eco (tools/data/releve_dernier.json,
tools/tracker_prix.py) ou du flux AWIN (tools/data/flux/<marque>_dernier.json, tools/flux_awin.py).
Un modèle n'apparaît sur le site que si "publie" vaut true (specs vérifiées et texte original écrit)."""
import io, os, re, glob, json, html, datetime, urllib.parse

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
DOSSIER = S + 'tools/data/catalogue/'
AFFID = '3099440'
BADGES = {('achat',): ('Achat', 'buy'), ('location',): ('Location', 'rent'), ('achat', 'location'): ('Location ou achat', 'rent')}


def _lire(chemin):
    return json.load(io.open(chemin, encoding='utf-8'))


def marques(dossier=DOSSIER):
    return _lire(dossier + 'marques.json')


def charger(dossier=DOSSIER, publies_seulement=True):
    produits = [_lire(p) for p in glob.glob(dossier + '*.json') if not p.replace(chr(92), '/').endswith('/marques.json')]
    if publies_seulement:
        produits = [p for p in produits if p.get('publie')]
    return sorted(produits, key=lambda p: (p['ordre'], p['slug']))


def badge(produit):
    """(libellé, code couleur) du mode d'acquisition, calculé depuis produit['modes'] : jamais écrit à la main."""
    return BADGES[tuple(sorted(produit['modes']))]


def releve_augment():
    return _lire(S + 'tools/data/releve_dernier.json')


def flux(marque):
    chemin = S + 'tools/data/flux/%s_dernier.json' % marque
    return _lire(chemin) if os.path.exists(chemin) else {'offres': {}}


def releve_marchand(marque):
    """Relevé des fiches du site marchand (tools/data/releve_<marque>.json, fait dans un navigateur) : prix des modèles absents
    du flux AWIN, photos, note et extraits d'avis clients. {'vu_le', 'source', 'modeles': {slug: {...}}} ; vide s'il manque."""
    chemin = S + 'tools/data/releve_%s.json' % marque
    return _lire(chemin) if os.path.exists(chemin) else {'modeles': {}}


def offre(produit, releve=None, flux_marque=None):
    """Offre du moment, montants en centimes : {achat, mensuel_min, url, stock, vu_le}. None si la source n'a rien."""
    src = produit['source_prix']
    if src['type'] == 'tracker-augment':
        r = (releve if releve is not None else releve_augment())[src['cle']]
        g = r.get('grille')
        return {'achat': r.get('achat'), 'mensuel_min': min(v for d in g.values() for v in d.values()) if g else None,
                'url': produit['url_marchand'], 'stock': r.get('stock'), 'vu_le': None}
    if src['type'] == 'awin-flux':
        offres = (flux_marque if flux_marque is not None else flux(produit['marque']))['offres'].get(produit['slug'], [])
        if not offres:
            if flux_marque is not None:          # flux fourni par l'appelant (tests) : pas de repli sur le relevé
                return None
            r = releve_marchand(produit['marque'])
            m = r['modeles'].get(produit['slug'], {})
            if not m.get('prix'):
                return None
            stock = {True: 'in-stock', False: 'out-of-stock'}.get(m.get('disponible'))
            return {'achat': m['prix'], 'mensuel_min': None, 'url': None,
                    'stock': stock, 'vu_le': m.get('vu_le', r['vu_le']),
                    'des': m.get('prix_max', m['prix']) > m['prix']}   # plusieurs versions : « dès » devant le prix
        o = min(offres, key=lambda x: x['prix'])
        # Le flux AWIN d'isinwheel donne des prix mais pas de disponibilité par variante.
        return {'achat': o['prix'], 'mensuel_min': None, 'url': o['url_affiliee'], 'stock': None, 'vu_le': o['vu_le']}
    raise ValueError('source_prix inconnue : %s' % src['type'])


def date_prix(produit, releve=None, flux_marque=None):
    """Date des prix affichés : relevé augment.eco (tracker) ou date vu_le de l'offre la moins chère (flux AWIN).
    None pour un modèle absent du flux (aucun prix affiché : la ligne « Prix relevé le » est omise)."""
    if produit['source_prix']['type'] == 'tracker-augment':
        return date_releve()
    o = offre(produit, releve, flux_marque)
    if o is None:
        return None
    if not o.get('vu_le'):
        raise ValueError('aucune offre dans le flux pour %s : date des prix indéterminée' % produit['slug'])
    return datetime.date.fromisoformat(o['vu_le'][:10])


def eur(cents, dec=True):
    """Montant en centimes -> texte HTML français : 52899 -> '528,99&nbsp;€', 199000 -> '1&nbsp;990&nbsp;€'."""
    v = cents / 100.0
    s = ('%.2f' % v).replace('.', ',') if dec and v != int(v) else '%d' % v
    if len(s.split(',')[0]) > 3:
        a, *b = s.split(',')
        s = a[:-3] + '&nbsp;' + a[-3:] + (',' + b[0] if b else '')
    return s + '&nbsp;€'


def url_affiliee(marque, url_cible, mq=None):
    """Lien profond AWIN (déjà échappé pour un attribut HTML)."""
    mid = (mq or marques())[marque]['awinmid']
    return 'https://www.awin1.com/cread.php?awinmid=%s&amp;awinaffid=%s&amp;ued=%s&amp;platform=pl' % (
        mid, AFFID, urllib.parse.quote(url_cible, safe=''))


def lien_partenaire(produit, texte, classe='btn btn--ink', url=None, mq=None):
    """Bouton partenaire : rel="sponsored noopener" et data-marque / data-produit pour la mesure Umami.
    url : lien affilié déjà construit (flux AWIN) ; sinon lien profond vers produit['url_marchand']."""
    href = html.escape(url, quote=True) if url else url_affiliee(produit['marque'], produit['url_marchand'], mq)
    return ('<a class="%s" href="%s" target="_blank" rel="sponsored noopener" data-marque="%s" data-produit="%s">'
            '%s</a>') % (
        classe, href, produit['marque'], produit.get('id_mesure', produit['slug']), texte)


def date_releve(dossier=None):
    """Date du dernier relevé augment.eco, lue dans le nom du fichier releve_AAAA-MM-JJ.json le plus récent."""
    d = dossier or S + 'tools/data/'
    jours = sorted(m.group(1) for f in glob.glob(d + 'releve_*.json')
                   for m in [re.search(r'releve_(\d{4}-\d{2}-\d{2})\.json$', f.replace(chr(92), '/'))] if m)
    if not jours:
        raise FileNotFoundError('aucun relevé daté dans %s' % d)
    return datetime.date.fromisoformat(jours[-1])


def image_produit(produit, site):
    """URL absolue de l'image principale : fichier local de site/img/ ou image distante fournie par le flux."""
    img = produit['image']
    return img if img.startswith(('http://', 'https://')) else site.rstrip('/') + '/img/' + img


DOSSIERS = {'trottinette': 'trottinettes', 'scooter': 'scooters-electriques', 'velo': 'velos-electriques',
            'trottinette-enfant': 'enfants', 'moto-enfant': 'enfants'}


def chemin_fiche(produit):
    """Fichier de la fiche produit, relatif à site/ : <dossier de la catégorie>/<slug>.html (catalogue.DOSSIERS)."""
    return '%s/%s.html' % (DOSSIERS[produit['categorie']], produit['slug'])


def url_fiche(produit):
    return '/' + chemin_fiche(produit)[:-5]


def url_avis(produit):
    """Adresse de la page « avis » (page modèle historique, à la racine) ; None si le modèle n'a pas d'avis détaillé."""
    return '/' + produit['page'][:-5] if produit.get('page') else None
