# -*- coding: utf-8 -*-
"""Flux produits AWIN -> offres par modèle du catalogue.
    python tools/flux_awin.py
Pour chaque marque de marques.json qui a un "flux_awin", écrit tools/data/flux/<marque>_AAAA-MM-JJ.json et <marque>_dernier.json :
    {"vu_le": "AAAA-MM-JJ", "offres": {slug: [offre, ...]}, "a_classer": [{ean, nom, prix, variante_id}, ...]}
Les variantes sont reliées aux modèles par leur EAN (tools/data/flux/correspondance_<marque>.json) ; une ligne inconnue
part dans "a_classer" et n'est jamais publiée. Le prix barré du marchand (rrp) est conservé mais jamais affiché comme une remise.
La clé de flux est lue hors du site (variable ROULELIBRE_CLE_FLUX, sinon _prive/FEED.txt à la racine du projet).
Elle n'est jamais affichée, écrite dans un fichier ni reprise dans un message d'erreur."""
import io, os, re, sys, csv, gzip, json, datetime, urllib.request

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import marques

DATA = S + 'tools/data/flux/'
CLE = os.environ.get('ROULELIBRE_CLE_FLUX', os.path.join(os.path.dirname(S.rstrip('/')), '_prive', 'FEED.txt'))
LISTE = 'https://productdata.awin.com/datafeed/list/apikey/%s'


def lire_cle(chemin):
    try:
        txt = io.open(chemin, encoding='latin-1').read()
    except OSError:
        sys.exit('Clé de flux AWIN introuvable (voir CLE dans tools/flux_awin.py).')
    m = re.search(r'(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])', txt)
    if not m:
        sys.exit('Le fichier de clé ne contient pas de clé de flux AWIN (32 caractères hexadécimaux).')
    return m.group(0)


def centimes(s):
    try:
        v = float(str(s).replace(',', '.'))
    except (TypeError, ValueError):
        return None
    return int(round(v * 100)) if v > 0 else None


def telecharger(url):
    brut = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'roulelibre-flux'}), timeout=120).read()
    try:
        return gzip.decompress(brut)
    except OSError:
        return brut


def url_du_flux(cle, feed_id):
    for r in csv.DictReader(io.StringIO(telecharger(LISTE % cle).decode('utf-8', 'replace'))):
        if r['Feed ID'] == str(feed_id):
            if r['Membership Status'].lower() != 'active':
                raise RuntimeError('programme non actif')
            return r['URL']
    raise RuntimeError('flux introuvable')


def offres_depuis_lignes(lignes, correspondance, source, vu_le):
    """Regroupe les variantes par modèle grâce à l'EAN. Valeur "" dans la correspondance = ligne volontairement ignorée."""
    offres, a_classer = {}, []
    for l in lignes:
        ean, prix = (l.get('ean') or '').strip(), centimes(l.get('search_price'))
        if ean not in correspondance:
            a_classer.append({'ean': ean, 'nom': l.get('product_name', ''), 'prix': prix, 'variante_id': l.get('aw_product_id')})
            continue
        slug = correspondance[ean]
        if not slug or prix is None:
            continue
        offres.setdefault(slug, []).append({
            'source': source, 'variante_id': l.get('aw_product_id'), 'ean': ean, 'nom': l.get('product_name', ''),
            'prix': prix, 'rrp': centimes(l.get('rrp_price')), 'url_affiliee': l.get('aw_deep_link'),
            'image': l.get('merchant_image_url') or l.get('aw_image_url'), 'vu_le': vu_le})
    return offres, a_classer


def main():
    cle = lire_cle(CLE)
    jour = datetime.date.today().isoformat()
    for m, info in marques().items():
        if not info.get('flux_awin'):
            continue
        try:
            brut = telecharger(url_du_flux(cle, info['flux_awin']['feed_id']))
        except Exception as e:  # le message d'origine peut contenir l'URL avec la clé : on n'affiche que le type
            sys.exit('Flux %s : échec (%s). Le dernier relevé est conservé.' % (m, type(e).__name__))
        lignes = list(csv.DictReader(io.StringIO(brut.decode('utf-8', 'replace'))))
        chemin = DATA + 'correspondance_%s.json' % m
        corr = json.load(io.open(chemin, encoding='utf-8')) if os.path.exists(chemin) else {}
        offres, a_classer = offres_depuis_lignes(lignes, corr, 'awin:%s' % info['awinmid'], jour)
        sortie = json.dumps({'vu_le': jour, 'offres': offres, 'a_classer': a_classer}, indent=1, ensure_ascii=False)
        os.makedirs(DATA, exist_ok=True)
        for nom in ('%s_%s.json' % (m, jour), '%s_dernier.json' % m):
            io.open(DATA + nom, 'w', encoding='utf-8', newline='\n').write(sortie)
        print('Flux %s : %d lignes, %d modèles reliés, %d lignes à classer' % (m, len(lignes), len(offres), len(a_classer)))


def lister(awinmid):
    """Flux disponibles pour un annonceur : numéro, nom, langue, nombre de produits, statut (jamais la clé ni l'URL du flux)."""
    cle = lire_cle(CLE)
    try:
        lignes = list(csv.DictReader(io.StringIO(telecharger(LISTE % cle).decode('utf-8', 'replace'))))
    except Exception as e:
        sys.exit('Liste des flux : échec (%s).' % type(e).__name__)
    trouves = [r for r in lignes if r.get('Advertiser ID') == str(awinmid)]
    for r in trouves:
        print('feed_id=%s | %s | langue %s | %s produits | %s' % (r.get('Feed ID'), r.get('Feed Name'), r.get('Language'),
                                                              r.get('No of products'), r.get('Membership Status')))
    if not trouves:   # noms de colonnes seulement (la colonne URL contient la clé : jamais ses valeurs)
        print('Aucun flux pour %s parmi %d lignes. Colonnes : %s' % (awinmid, len(lignes), ', '.join(lignes[0].keys() if lignes else [])))


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--lister':
        lister(sys.argv[2])
    else:
        main()
