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
        return '<p class="decision__prix"><span class="price">%s%s</span></p>' % (des, eur(o['achat']))
    return '<p class="decision__prix"><span class="price"><span class="price__from">dès&nbsp;</span>%s<small>/mois</small></span></p>' % eur(o['mensuel_min'])


def encadre_decision(p, texte_bouton=None):
    o = offre(p)
    specs = p.get('specs', {})
    dl = ''.join(_spec(p, k) for k, _ in SPECS_CLES if k in specs)
    bouton = lien_partenaire(p, texte_bouton or 'Voir l’offre sur %s' % domaine(p))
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
    return ('<article class="carte"><a class="carte__lien" href="%s">'
            '<span class="carte__img%s"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy"%s></span>'
            '<span class="carte__corps"><span class="carte__nom">%s</span>%s'
            '<span class="carte__voir">Voir la fiche</span></span></a></article>') % (
        url, ' carte__img--photo' if est_photo(p) else '', html.escape(src, quote=True), w, h, nom, ref, nom,
        prix_html(p, o).replace('<p class="decision__prix">', '<span class="carte__prix">').replace('</p>', '</span>'))


def cartes_alternatives(slugs, tous):
    """Cartes « À comparer aussi » : seulement les modèles publiés (une fiche existe) ; '' s'il n'y en a aucun."""
    publies = [tous[s] for s in slugs if s in tous and tous[s].get('publie', True)]
    if not publies:
        return ''
    return ('<section class="art__alts" aria-labelledby="alts-t"><h2 id="alts-t">À comparer aussi</h2>'
            '<div class="cartes">%s</div></section>') % ''.join(carte_produit(p) for p in publies)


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
