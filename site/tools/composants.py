# -*- coding: utf-8 -*-
"""Composants HTML réutilisables des fiches et des listes (badge de mode, encadré de décision, carte produit).
Toutes les données viennent du catalogue et des relevés : aucun prix ni caractéristique écrit ici."""
import html, os, re, urllib.parse
from catalogue import S, badge, offre, date_prix, eur, lien_partenaire, marques, url_fiche

MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
ALERTE = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
          '<path d="M12 3 2 21h20L12 3z"/><path d="M12 10v5M12 18v.5"/></svg>')
SPECS_CLES = (('vitesse_max', 'Vitesse maximale'), ('autonomie', 'Autonomie annoncée'), ('poids', 'Poids'))


LIBELLES = {'vitesse_max': 'Vitesse maximale', 'autonomie': 'Autonomie annoncée', 'poids': 'Poids', 'charge_max': 'Charge maximale',
            'garantie': 'Garantie', 'batterie': 'Batterie', 'moteur': 'Moteur', 'roues': 'Roues', 'pneus': 'Pneus', 'freins': 'Freins',
            'suspensions': 'Suspensions', 'etancheite': 'Étanchéité', 'vitesse_debridee': 'Vitesse une fois débridée (interdit sur la voie publique)'}
SPECS_FICHE = ('vitesse_max', 'autonomie', 'poids', 'charge_max', 'garantie')
ORDRE_TECH = ('vitesse_max', 'autonomie', 'batterie', 'moteur', 'poids', 'charge_max', 'roues', 'pneus', 'freins', 'suspensions', 'etancheite', 'garantie', 'vitesse_debridee')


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
    """[(libellé, chemin de la page de catégorie)] entre l'accueil et la fiche."""
    if p['categorie'] == 'scooter':
        return [('Scooters électriques', 'scooters-electriques/index.html')]
    mode = ('À louer', 'trottinettes/a-louer.html') if 'location' in p['modes'] else ('À acheter', 'trottinettes/a-acheter.html')
    return [('Trottinettes', 'trottinettes/index.html'), mode]


def fil_ariane(p, dossier=S):
    """Fil d'Ariane de la fiche : un niveau n'est un lien que si sa page existe déjà (catégories créées au lot C)."""
    morceaux = ['<a href="/">Accueil</a>']
    for lib, chemin in niveaux_ariane(p):
        morceaux.append('<a href="%s">%s</a>' % (url_page(chemin), lib) if os.path.exists(dossier + chemin) else '<span>%s</span>' % lib)
    morceaux.append('<span aria-current="page">%s</span>' % html.escape(p['nom']))
    return '<nav class="art__crumbs" aria-label="Fil d’Ariane">%s</nav>' % '<span aria-hidden="true">/</span>'.join(morceaux)


def specs_fiche(p):
    specs = p.get('specs', {})
    return '<dl class="fiche__specs">%s</dl>' % ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (LIBELLES[k], valeur_spec(specs[k])) for k in SPECS_FICHE if k in specs)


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
    libelle, code = badge(p)
    return '<span class="badge-mode badge-mode--%s">%s</span>' % (code, libelle)


def prix_html(p, o):
    """Prix du moment : achat, location seule, ou achat + location. Jamais de prix barré."""
    if not o:
        raise ValueError('pas d’offre pour %s (absent du relevé ou du flux)' % p['slug'])
    if o['achat'] and o['mensuel_min'] and 'location' in p['modes']:
        return ('<p class="decision__prix"><span class="price">%s</span> <span class="decision__ou">ou dès %s/mois en location</span></p>'
                % (eur(o['achat']), eur(o['mensuel_min'])))
    if o['achat']:
        return '<p class="decision__prix"><span class="price">%s</span></p>' % eur(o['achat'])
    return '<p class="decision__prix"><span class="price"><span class="price__from">dès&nbsp;</span>%s<small>/mois</small></span></p>' % eur(o['mensuel_min'])


def encadre_decision(p, texte_bouton=None):
    o = offre(p)
    specs = p.get('specs', {})
    dl = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (lib, valeur_spec(specs[k])) for k, lib in SPECS_CLES if k in specs)
    alerte = ''
    if 'vitesse_debridee' in specs:
        alerte = ('<p class="notice-reg">%sDébridable jusqu’à %s&nbsp;: au-delà de 25&nbsp;km/h, interdit sur la voie publique.</p>'
                  % (ALERTE, valeur_spec(specs['vitesse_debridee'])))
    bouton = lien_partenaire(p, texte_bouton or 'Voir l’offre sur %s' % domaine(p))
    return ('<aside class="decision" aria-label="L’essentiel">'
            '<div class="decision__haut">%s<p class="decision__date">Prix relevé le %s sur %s</p></div>'
            '%s<dl class="decision__specs">%s</dl>%s<div class="decision__cta">%s</div></aside>') % (
        badge_mode(p), date_fr(date_prix(p)), domaine(p), prix_html(p, o), dl, alerte, bouton)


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


def carte_produit(p):
    o = offre(p)
    src, w, h = image_carte(p)
    ref = ' referrerpolicy="no-referrer"' if src.startswith('http') else ''
    url = url_fiche(p)
    nom = html.escape(p['nom'])
    return ('<article class="carte"><a class="carte__lien" href="%s">'
            '<span class="carte__img"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy"%s></span>'
            '<span class="carte__corps">%s<span class="carte__nom">%s</span>%s'
            '<span class="carte__date">Prix relevé le %s</span>'
            '<span class="carte__voir">Voir la fiche</span></span></a></article>') % (
        url, html.escape(src, quote=True), w, h, nom, ref, badge_mode(p), nom,
        prix_html(p, o).replace('<p class="decision__prix">', '<span class="carte__prix">').replace('</p>', '</span>'),
        date_fr(date_prix(p)))


def cartes_alternatives(slugs, tous):
    return ('<section class="art__alts" aria-labelledby="alts-t"><h2 id="alts-t">À comparer aussi</h2>'
            '<div class="cartes">%s</div></section>') % ''.join(carte_produit(tous[s]) for s in slugs)
