# -*- coding: utf-8 -*-
"""Composants HTML réutilisables des fiches et des listes (badge de mode, encadré de décision, carte produit).
Toutes les données viennent du catalogue et des relevés : aucun prix ni caractéristique écrit ici."""
import html, os, urllib.parse
from catalogue import S, badge, offre, date_prix, eur, lien_partenaire, marques

MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
ALERTE = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
          '<path d="M12 3 2 21h20L12 3z"/><path d="M12 10v5M12 18v.5"/></svg>')
SPECS_CLES = (('vitesse_max', 'Vitesse maximale'), ('autonomie', 'Autonomie annoncée'), ('poids', 'Poids'))


def valeur_spec(s):
    v = s['valeur']
    txt = ('%g' % v).replace('.', ',')
    return '%s&nbsp;%s' % (txt, html.escape(s['unite']))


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
    url = '/' + p['page'][:-5]
    nom = html.escape(p['nom'])
    return ('<article class="carte"><a class="carte__lien" href="%s">'
            '<span class="carte__img"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy"%s></span>'
            '<span class="carte__corps">%s<span class="carte__nom">%s</span>%s'
            '<span class="carte__date">Prix relevé le %s</span></span></a></article>') % (
        url, html.escape(src, quote=True), w, h, nom, ref, badge_mode(p), nom,
        prix_html(p, o).replace('<p class="decision__prix">', '<span class="carte__prix">').replace('</p>', '</span>'),
        date_fr(date_prix(p)))


def cartes_alternatives(slugs, tous):
    return ('<section class="art__alts" aria-labelledby="alts-t"><h2 id="alts-t">À comparer aussi</h2>'
            '<div class="cartes">%s</div></section>') % ''.join(carte_produit(tous[s]) for s in slugs)
