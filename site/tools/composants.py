# -*- coding: utf-8 -*-
"""Composants HTML réutilisables des fiches et des listes (badge de mode, encadré de décision, carte produit).
Toutes les données viennent du catalogue et des relevés : aucun prix ni caractéristique écrit ici."""
import html, os, re, urllib.parse
from catalogue import S, badge, offre, eur, lien_partenaire, marques, url_fiche

MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
ALERTE = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
          '<path d="M12 3 2 21h20L12 3z"/><path d="M12 10v5M12 18v.5"/></svg>')
SPECS_CLES = (('vitesse_max', 'Vitesse maximale'), ('autonomie', 'Autonomie annoncée'), ('poids', 'Poids'))


LIBELLES = {'vitesse_max': 'Vitesse maximale', 'autonomie': 'Autonomie annoncée', 'poids': 'Poids', 'charge_max': 'Charge maximale',
            'garantie': 'Garantie', 'batterie': 'Batterie', 'moteur': 'Moteur', 'roues': 'Roues', 'pneus': 'Pneus', 'freins': 'Freins',
            'suspensions': 'Suspensions', 'etancheite': 'Étanchéité', 'vitesse_debridee': 'Vitesse une fois débridée (interdit sur la voie publique)',
            'age_min': 'Âge minimal'}
SPECS_FICHE = ('vitesse_max', 'autonomie', 'poids', 'charge_max', 'age_min', 'garantie')
ORDRE_TECH = ('vitesse_max', 'autonomie', 'batterie', 'moteur', 'poids', 'charge_max', 'age_min', 'roues', 'pneus', 'freins', 'suspensions', 'etancheite', 'garantie', 'vitesse_debridee')
VOIE_PRIVEE = 'Usage sur voie privée en France'
CATEGORIES_VOIE_PRIVEE = ('trottinette', 'velo')     # pas le scooter 45 km/h homologué, pas les véhicules pour enfant (âge minimal affiché)
NIVEAUX = {'scooter': [('Scooters électriques', 'scooters-electriques/index.html')],
           'velo': [('Vélos électriques', 'velos-electriques/index.html')],
           'trottinette-enfant': [('Enfants', 'enfants/index.html')],
           'moto-enfant': [('Enfants', 'enfants/index.html')]}
USAGES = {'urbaine': ('Urbaines', 'trottinettes/urbaines.html'), 'tout-terrain': ('Tout-terrain', 'trottinettes/tout-terrain.html')}


def valeur_spec(s):
    v = s['valeur']
    if isinstance(v, str):
        return html.escape(v)
    txt = ('%g' % v).replace('.', ',')
    return '%s&nbsp;%s' % (txt, html.escape(s['unite']))


def typo(t):
    """Texte brut du catalogue -> HTML : échappé, espaces insécables français."""
    t = html.escape(t, quote=False)
    t = re.sub(r' ([?!:;»])', r'&nbsp;\1', t)
    t = t.replace('« ', '«&nbsp;')
    t = re.sub(r'(\d) (?=\d{3}(?!\d))', r'\1&nbsp;', t)                          # 1 080 : chiffres groupés
    t = re.sub(r'(\d) (km/h|km|kg|Wh|W|V|Ah|Nm|mm|g|h|mois|ans|pouces|%|€)(?!\w)', r'\1&nbsp;\2', t)
    return t


def url_page(chemin):
    """Adresse publique d'une page (chemin relatif à site/) : 'trottinettes/index.html' -> '/trottinettes', 'index.html' -> '/'."""
    c = '/' + chemin[:-5] if chemin.endswith('.html') else '/' + chemin
    return '/' if c == '/index' else (c[:-6] if c.endswith('/index') else c)


def niveaux_ariane(p):
    """[(libellé, chemin de la page de catégorie)] entre l'accueil et la fiche : Trottinettes › Urbaines (ou Tout-terrain),
    Vélos électriques, Enfants, Scooters électriques."""
    if p['categorie'] in NIVEAUX:
        return list(NIVEAUX[p['categorie']])
    return [('Trottinettes', 'trottinettes/index.html'), USAGES[p['usage']]]


def fil_ariane(p, dossier=S):
    """Fil d'Ariane de la fiche : un niveau n'est un lien que si sa page existe déjà (catégories créées au lot C)."""
    morceaux = ['<a href="/">Accueil</a>']
    for lib, chemin in niveaux_ariane(p):
        morceaux.append('<a href="%s">%s</a>' % (url_page(chemin), lib) if os.path.exists(dossier + chemin) else '<span>%s</span>' % lib)
    morceaux.append('<span aria-current="page">%s</span>' % html.escape(p['nom']))
    return '<nav class="art__crumbs" aria-label="Fil d’Ariane">%s</nav>' % '<span aria-hidden="true">/</span>'.join(morceaux)


def voie_privee(p):
    """Vrai pour une trottinette ou un vélo annoncé au-delà de 25 km/h : une ligne factuelle sous la vitesse, rien de plus."""
    v = p.get('specs', {}).get('vitesse_max', {}).get('valeur')
    return p.get('categorie') in CATEGORIES_VOIE_PRIVEE and isinstance(v, (int, float)) and v > 25


def _spec(p, k):
    note = '<dd class="spec__voie">%s</dd>' % VOIE_PRIVEE if k == 'vitesse_max' and voie_privee(p) else ''
    return '<div><dt>%s</dt><dd>%s</dd>%s</div>' % (LIBELLES[k], valeur_spec(p['specs'][k]), note)


def specs_fiche(p):
    specs = p.get('specs', {})
    return '<dl class="fiche__specs">%s</dl>' % ''.join(_spec(p, k) for k in SPECS_FICHE if k in specs)


def alerte_vitesse(p):
    """Alerte de débridage, seulement pour un modèle bridé à 25 km/h qui annonce une vitesse débridée."""
    specs = p.get('specs', {})
    if 'vitesse_debridee' not in specs or voie_privee(p):
        return ''
    return ('<p class="notice-reg">%sDébridable jusqu’à %s&nbsp;: au-delà de 25&nbsp;km/h, interdit sur la voie publique.</p>'
            % (ALERTE, valeur_spec(specs['vitesse_debridee'])))


def fiche_technique(p):
    specs = p.get('specs', {})
    lignes = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (LIBELLES[k], valeur_spec(specs[k])) for k in ORDRE_TECH if k in specs)
    return ('<div class="art-table-wrap"><table class="art-table art-table--fiche"><caption>Caractéristiques de %s (fiche constructeur)</caption>'
            '<tbody>%s</tbody></table></div>') % (html.escape(p['nom']), lignes)


def date_fr(d):
    return '%d %s %d' % (d.day, MOIS[d.month - 1], d.year)


def domaine(p, mq=None):
    return urllib.parse.urlparse((mq or marques())[p['marque']]['vendeur']['url']).netloc.replace('www.', '')


def badge_mode(p):
    """Pastille « Location » / « Location ou achat » : modèles Augment qui se louent seulement (plus de pastille « Achat »)."""
    if p['marque'] != 'augment' or 'location' not in p['modes']:
        return ''
    libelle, code = badge(p)
    return '<span class="badge-mode badge-mode--%s">%s</span>' % (code, libelle)


def prix_html(p, o):
    """Prix du moment : achat, location seule, ou achat + location. Jamais de prix barré.
    Sans offre (absent du flux et du relevé du marchand) : paragraphe vide, la carte reste alignée (lot G)."""
    if not o:
        return '<p class="decision__prix"></p>'
    if o['achat'] and o['mensuel_min'] and 'location' in p['modes']:
        return ('<p class="decision__prix"><span class="price">%s</span> <span class="decision__ou">ou dès %s/mois en location</span></p>'
                % (eur(o['achat']), eur(o['mensuel_min'])))
    if o['achat']:
        des = '<span class="price__from">dès&nbsp;</span>' if o.get('des') else ''
        rupture = ' <span class="decision__ou">en rupture chez le marchand</span>' if o.get('stock') == 'out-of-stock' else ''
        return '<p class="decision__prix"><span class="price">%s%s</span>%s</p>' % (des, eur(o['achat']), rupture)
    return '<p class="decision__prix"><span class="price"><span class="price__from">dès&nbsp;</span>%s<small>/mois</small></span></p>' % eur(o['mensuel_min'])


def encadre_decision(p, texte_bouton=None):
    o = offre(p)
    specs = p.get('specs', {})
    dl = ''.join(_spec(p, k) for k, _ in SPECS_CLES if k in specs)
    bouton = lien_partenaire(p, texte_bouton or 'Voir l’offre')
    haut = badge_mode(p)          # date du relevé : données et JSON-LD seulement, jamais affichée (lot F)
    return ('<aside class="decision" aria-label="L’essentiel">%s'
            '%s<dl class="decision__specs">%s</dl>%s<div class="decision__cta">%s</div></aside>') % (
        '<div class="decision__haut">%s</div>' % haut if haut else '', prix_html(p, o), dl, alerte_vitesse(p), bouton)


def image_carte(p):
    """Source, largeur et hauteur de l'image d'une carte. Local : variante -800 si elle existe, dimensions lues
    avec Pillow (repli 800x640 si Pillow ou le fichier manque). Distant : dimensions du flux."""
    img = p['image']
    if img.startswith(('http://', 'https://')):
        return img, p.get('image_l', 800), p.get('image_h', 800)
    base, ext = os.path.splitext(img)
    if os.path.exists(S + 'img/' + base + '-800' + ext):
        img = base + '-800' + ext
    w, h = 800, 640
    try:
        from PIL import Image
        with Image.open(S + 'img/' + img) as im:
            w, h = im.size
    except Exception:
        pass
    return '/img/' + img, w, h


def est_photo(p):
    """Vrai pour une photo d'ambiance locale (image opaque dont les coins ne sont pas blancs) : elle remplit le cadre
    (object-fit: cover) au lieu d'y être posée comme un détourage ou une photo de catalogue sur fond blanc.
    Images distantes du flux : photos de catalogue sur fond blanc, jamais traitées comme photos d'ambiance."""
    img = p['image']
    if img.startswith(('http://', 'https://')):
        return False
    try:
        from PIL import Image
        with Image.open(S + 'img/' + img) as im:
            if 'A' in im.getbands():
                return False
            rgb = im.convert('RGB')
            coins = [rgb.getpixel((x, y)) for x in (0, im.width - 1) for y in (0, im.height - 1)]
    except Exception:
        return False
    return any(min(c) < 235 for c in coins)


def carte_produit(p):
    o = offre(p)
    src, w, h = image_carte(p)
    ref = ' referrerpolicy="no-referrer"' if src.startswith('http') else ''
    url = url_fiche(p)
    nom = html.escape(p['nom'])
    marque = marques()[p['marque']]['nom']
    court = p['nom'][len(marque):].strip() if p['nom'].lower().startswith(marque.lower() + ' ') else p['nom']   # marque écrite au-dessus
    # Carte façon boutique (lot L) : image carrée en grand, puis marque, nom et prix ; toute la carte mène à la fiche.
    return ('<article class="carte"><a class="carte__lien" href="%s">'
            '<span class="carte__img%s"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy"%s></span>'
            '<span class="carte__corps"><span class="carte__marque">%s</span><span class="carte__nom">%s</span>%s'
            '</span></a></article>') % (
        url, ' carte__img--photo' if est_photo(p) else '', html.escape(src, quote=True), w, h, nom, ref,
        html.escape(marque), html.escape(court),
        prix_html(p, o).replace('<p class="decision__prix">', '<span class="carte__prix">').replace('</p>', '</span>'))


def vignette_produit(p):
    """Petite image d'un modèle (-400, sinon -800, sinon l'original) pour les tableaux et listes : chemin depuis la racine du site."""
    img = p['image']
    if img.startswith(('http://', 'https://')):
        return img
    base, ext = os.path.splitext(img)
    return '/img/' + next((base + t + ext for t in ('-400', '-800') if os.path.exists(S + 'img/' + base + t + ext)), img)


FAMILLES = ({'trottinette', 'scooter'}, {'velo'}, {'trottinette-enfant', 'moto-enfant'})


def similaires(p, tous, n=4):
    """n modèles publiés proches de p (lot J) : les alternatives écrites à la main d'abord, puis, dans la même famille
    de véhicules, les plus proches par prix, vitesse maximale et autonomie (distance calculée, jamais saisie)."""
    import math
    from catalogue import offre

    def prix(x):
        o = offre(x)
        return (o['achat'] or (o['mensuel_min'] or 0) * 24) if o else None

    def val(x, k):
        v = x.get('specs', {}).get(k, {}).get('valeur')
        return v if isinstance(v, (int, float)) else None

    base = prix(p)
    choisis = [s for s in p.get('alternatives', []) if s in tous and tous[s].get('publie', True) and s != p['slug']][:n]
    famille = next((f for f in FAMILLES if p['categorie'] in f), {p['categorie']})
    reste = []
    for s, x in tous.items():
        if s == p['slug'] or s in choisis or not x.get('publie', True) or x['categorie'] not in famille:
            continue
        d = 0.0
        px = prix(x)
        d += abs(math.log(px / base)) if px and base else 1.0
        for k, echelle in (('vitesse_max', 25), ('autonomie', 40)):
            a, b = val(p, k), val(x, k)
            d += abs(a - b) / echelle if a is not None and b is not None else 0.5
        d += 0.3 * (p.get('usage') != x.get('usage')) + 0.2 * (p['marque'] != x['marque'])
        reste.append((d, s))
    return choisis + [s for _, s in sorted(reste)][:max(0, n - len(choisis))]


def cartes_alternatives(slugs, tous):
    """Cartes « À comparer aussi » : seulement les modèles publiés (une fiche existe) ; '' s'il n'y en a aucun."""
    publies = [tous[s] for s in slugs if s in tous and tous[s].get('publie', True)]
    if not publies:
        return ''
    return ('<section class="art__alts" aria-labelledby="alts-t"><h2 id="alts-t">À comparer aussi</h2>'
            '<div class="cartes cartes--%d">%s</div></section>') % (len(publies), ''.join(carte_produit(p) for p in publies))


# ---------- Maillage des guides Conseils vers les fiches (tools/build_articles.py) ----------
_BLOQUANTS = {'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'table', 'caption', 'th', 'td', 'button', 'summary', 'figcaption'}
_VIDES = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr'}


def _motif_nom(nom):
    return r'(?<![\w-])%s(?![\w-])' % r'(?:\s|&nbsp;)+'.join(re.escape(m) for m in nom.split())


def _textes_liables(corps):
    """(début, fin) des morceaux de texte d'un paragraphe ou d'une liste, hors titres, tableaux et liens."""
    pile, pos, morceaux = [], 0, []
    for m in re.finditer(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(/?)>', corps):
        if m.start() > pos and not _BLOQUANTS.intersection(pile) and {'p', 'li'}.intersection(pile):
            morceaux.append((pos, m.start()))
        tag = m.group(2).lower()
        if m.group(1):
            if tag in pile:
                del pile[len(pile) - 1 - pile[::-1].index(tag):]
        elif not m.group(3) and tag not in _VIDES:
            pile.append(tag)
        pos = m.end()
    return morceaux


def _premiere_mention(corps, p, morceaux):
    for debut, fin in morceaux:
        m = re.compile(_motif_nom(p['nom'])).search(corps, debut, fin)
        if m:
            return m
    return None


def modeles_cites(corps, produits):
    """Modèles publiés nommés dans le texte d'un guide (hors titres et tableaux), dans l'ordre de leur première mention."""
    morceaux = _textes_liables(corps)
    vus = [(m.start(), p) for p in produits for m in [_premiere_mention(corps, p, morceaux)] if m]
    return [p for _, p in sorted(vus, key=lambda x: x[0])]


def lier_modeles(corps, produits):
    """Lien vers la fiche à la première mention de chaque modèle publié. Un lien existant vers l'ancienne page « avis »
    dont le texte est le nom du modèle pointe désormais vers la fiche ; un modèle déjà lié à sa fiche n'est pas relié."""
    for p in produits:
        if p.get('page'):
            corps = re.sub(r'<a href="/%s">(%s)</a>' % (re.escape(p['page'][:-5]), _motif_nom(p['nom'])),
                           lambda m: '<a href="%s">%s</a>' % (url_fiche(p), m.group(1)), corps)
    morceaux = _textes_liables(corps)
    ajouts = []
    for p in produits:
        if 'href="%s"' % url_fiche(p) in corps:
            continue
        m = _premiere_mention(corps, p, morceaux)
        if m:
            ajouts.append((m.start(), m.end(), url_fiche(p)))
    for debut, fin, url in sorted(ajouts, reverse=True):
        corps = '%s<a href="%s">%s</a>%s' % (corps[:debut], url, corps[debut:fin], corps[fin:])
    return corps


def _de_la_categorie(p, categorie):
    if categorie == 'scooter':
        return p['categorie'] == 'scooter'
    if categorie == 'velo':
        return p['categorie'] == 'velo'
    return p['categorie'] == 'trottinette' and p.get('usage') == 'urbaine'


def modeles_du_guide(article, produits, n=3):
    """Cartes du bloc « Modèles du catalogue » : les modèles nommés dans le guide (corps, titres et tableaux compris,
    « en bref ») d'abord, puis ceux de la catégorie du guide
    (article['catalogue'] : 'scooter', sinon trottinettes urbaines), d'une autre marque d'abord, dans l'ordre du catalogue."""
    texte = re.sub(r'<[^>]+>', ' ', ' '.join([article['corps']] + list(article.get('en_bref', []))))
    nommes = [(m.start(), p) for p in produits for m in [re.search(_motif_nom(p['nom']), texte)] if m]
    choix = [p for _, p in sorted(nommes, key=lambda x: x[0])][:n]
    for categorie in (article.get('catalogue'), None):
        reste = [p for p in produits if _de_la_categorie(p, categorie) and p not in choix]
        while reste and len(choix) < n:
            marques_vues = {c['marque'] for c in choix}
            p = next((q for q in reste if q['marque'] not in marques_vues), reste[0])
            choix.append(p)
            reste.remove(p)
    return choix


def bloc_catalogue(produits):
    return ('<section class="art__alts" aria-labelledby="cat-art"><h2 id="cat-art">Modèles du catalogue</h2>'
            '<div class="cartes">%s</div></section>') % ''.join(carte_produit(p) for p in produits)


def boutons_avec_fiche(boutons, produits):
    """Ajoute « Voir la fiche » devant un bouton marchand qui mène à la page d'un modèle publié (lien profond AWIN)."""
    par_url = {p['url_marchand']: p for p in produits}
    sortie = []
    for b in boutons:
        m = re.search(r'[?&;]ued=([^&"]+)', b)
        p = par_url.get(urllib.parse.unquote(m.group(1))) if m else None
        if p and 'href="%s"' % url_fiche(p) not in ''.join(boutons):
            sortie.append('<a class="btn btn--light" href="%s">Voir la fiche</a>' % url_fiche(p))
        sortie.append(b)
    return sortie


# ---------- Caractéristiques en pictogrammes (lot H) ----------
# Icônes au tracé Lucide (licence ISC), intégrées en SVG : valeur en gras, libellé en gris, comme sur la fiche du marchand.
_SVG = ('<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>')
ICONES = {
    'moteur': '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    'batterie': '<rect width="16" height="10" x="2" y="7" rx="2"/><path d="M22 11v2"/><path d="M6 11v2"/><path d="M10 11v2"/><path d="M14 11v2"/>',
    'vitesse_max': '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    'autonomie': '<circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/>',
    'poids': '<circle cx="12" cy="5" r="3"/><path d="M6.5 8a2 2 0 0 0-1.9 1.46L2.1 18.5A2 2 0 0 0 4 21h16a2 2 0 0 0 1.93-2.54L19.4 9.5A2 2 0 0 0 17.48 8Z"/>',
    'charge_max': '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z"/><path d="M12 22V12"/><path d="m3.3 7 7.7 4.73a2 2 0 0 0 2 0L20.7 7"/>',
    'pneus': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><path d="M12 2v6"/><path d="M12 16v6"/><path d="M2 12h6"/><path d="M16 12h6"/>',
    'roues': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><path d="M12 2v6"/><path d="M12 16v6"/><path d="M2 12h6"/><path d="M16 12h6"/>',
    'freins': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="2"/><path d="M12 2a10 10 0 0 1 10 10"/>',
    'suspensions': '<path d="m21 16-4 4-4-4"/><path d="M17 20V4"/><path d="m3 8 4-4 4 4"/><path d="M7 4v16"/>',
    'etancheite': '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>',
    'age_min': '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    'garantie': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
}
ORDRE_PICTOS = ('moteur', 'batterie', 'vitesse_max', 'autonomie', 'poids', 'charge_max', 'age_min', 'roues', 'pneus', 'freins',
                'suspensions', 'etancheite', 'garantie')
LIBELLES_PICTOS = dict(LIBELLES, vitesse_max='Vitesse maximale', autonomie='Autonomie annoncée')


# Importance pour la rangée de pictogrammes : quand il faut en retirer pour avoir des rangées pleines, on retire par la fin.
IMPORTANCE_PICTOS = ('vitesse_max', 'autonomie', 'moteur', 'batterie', 'poids', 'garantie', 'age_min', 'charge_max', 'pneus',
                     'freins', 'suspensions', 'etancheite', 'roues')
NOMBRES_PICTOS = (12, 8, 6, 4)          # rangées toujours pleines : 2 colonnes sur mobile, 3, 4 ou 6 sur grand écran


def colonnes_pictos(n):
    """Colonnes sur grand écran pour n pictogrammes (n dans NOMBRES_PICTOS) : une seule rangée jusqu'à 6, sinon 4 ou 6 par rangée."""
    return n if n <= 6 else (4 if n % 4 == 0 else 6)


def choix_pictos(p):
    """Clés affichées, dans l'ordre ORDRE_PICTOS : le plus grand nombre de NOMBRES_PICTOS disponible, en retirant les moins
    importantes (IMPORTANCE_PICTOS). La vitesse n'est jamais retirée. Rien n'est ajouté pour remplir."""
    dispo = [k for k in IMPORTANCE_PICTOS if k in p.get('specs', {})]
    n = next((x for x in NOMBRES_PICTOS if x <= len(dispo)), len(dispo))
    garde = set(dispo[:n])
    return [k for k in ORDRE_PICTOS if k in garde]


def pictos(p):
    """Rangée de caractéristiques sous le bloc produit, posée sur le fond du site (lot I) : données du catalogue seulement,
    rangées pleines à toutes les largeurs (choix_pictos) ; ligne « voie privée » sous la vitesse au-delà de 25 km/h."""
    specs = p.get('specs', {})
    cles = choix_pictos(p)
    items = []
    for k in cles:
        note = '<span class="picto__note">%s</span>' % VOIE_PRIVEE if k == 'vitesse_max' and voie_privee(p) else ''
        items.append('<li class="picto">%s<strong>%s</strong><span>%s</span>%s</li>'
                     % (_SVG % ICONES[k], valeur_spec(specs[k]), LIBELLES_PICTOS[k], note))
    return ('<section class="pictos" aria-label="Caractéristiques"><ul class="pictos__liste pictos__liste--%d" style="--n: %d">%s</ul>'
            '</section>' % (len(items), colonnes_pictos(len(items)), ''.join(items)))
