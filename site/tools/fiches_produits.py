# -*- coding: utf-8 -*-
"""Fiches produits courtes, une par modèle publié du catalogue : /trottinettes/<slug>, /velos-electriques/<slug>,
/enfants/<slug>, /scooters-electriques/<slug> (catalogue.DOSSIERS).
    python tools/fiches_produits.py      (après pages_produits.py, avant build_articles.py et set_domain.py)
L'essentiel d'abord (prix, 5 caractéristiques, bouton marchand) ; le détail se lit dans l'avis ou chez le marchand.
Toutes les données viennent du catalogue et des relevés : rien n'est écrit ici."""
import os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, chemin_fiche, url_avis, offre, date_prix, lien_partenaire, marques, releve_marchand
from composants import (badge_mode, prix_html, domaine, cartes_alternatives, image_carte, est_photo, typo, fil_ariane,
                        specs_fiche, fiche_technique, alerte_vitesse)
from gabarit import gabarit, ecrire

TYPES = {'trottinette': 'Trottinette électrique', 'scooter': 'Scooter électrique pliable', 'velo': 'Vélo électrique',
         'trottinette-enfant': 'Trottinette électrique pour enfant', 'moto-enfant': 'Moto électrique pour enfant'}
# « Pour qui ? » : la trottinette, la moto ; le scooter, le vélo
ACCORDS = {'trottinette': ('Idéale', 'adaptée'), 'trottinette-enfant': ('Idéale', 'adaptée'), 'moto-enfant': ('Idéale', 'adaptée'),
           'scooter': ('Idéal', 'adapté'), 'velo': ('Idéal', 'adapté')}
TOUS = {p['slug']: p for p in charger(publies_seulement=False)}


def esc(s):
    return html.escape(s, quote=True)


def titre_et_description(p, o):
    """Titre et meta description : prix relevé sans sa date (lot F : aucune date côté visiteur, Google pouvant afficher
    la description ; la date reste dans le JSON-LD et llms.txt)."""
    titre = '%s %s : prix et caractéristiques' % (TYPES[p['categorie']], p['nom'])
    if not o or not date_prix(p):                       # aucun prix connu : la description s'en tient au modèle
        return titre, '%s : %s' % (p['nom'], p['description'])
    prix = re.sub(r'<[^>]+>', '', prix_html(p, o)).replace('&nbsp;', ' ').strip()
    return titre, '%s : %s. %s' % (p['nom'], prix, p['description'])


def image_principale(p):
    """Image distante du flux telle quelle ; image locale : variante -800 + original dans srcset (largeur réelle lue avec Pillow)."""
    src, w, h = image_carte(p)
    if src.startswith('http'):
        return '<img src="%s" width="%d" height="%d" alt="%s" fetchpriority="high" referrerpolicy="no-referrer">' % (esc(src), w, h, esc(p['nom']))
    grand, srcset = '/img/' + p['image'], ''
    if grand != src:
        try:
            from PIL import Image
            with Image.open(S + 'img/' + p['image']) as im:
                srcset = ' srcset="%s %dw, %s %dw" sizes="(max-width: 760px) 100vw, 560px"' % (esc(src), w, esc(grand), im.size[0])
        except Exception:
            pass
    return '<img src="%s"%s width="%d" height="%d" alt="%s" fetchpriority="high">' % (esc(src), srcset, w, h, esc(p['nom']))


def cadrage(img):
    """Mode d'affichage d'une image locale dans le cadre carré de la fiche : 'detoure' (fond transparent : posée avec une
    petite marge), 'photo' (photo d'ambiance : plein cadre, recadrée) ou 'catalogue' (photo sur fond blanc : plein cadre, entière)."""
    try:
        from PIL import Image
        with Image.open(S + 'img/' + img) as im:
            if 'A' in im.getbands():
                return 'detoure'
    except Exception:
        return 'catalogue'
    return 'photo' if est_photo(dict(image=img)) else 'catalogue'


def vignette(img):
    """Petite variante d'une image locale pour les vignettes : -400, sinon -800, sinon l'original (chemin depuis la racine)."""
    base, ext = os.path.splitext(img)
    return '/img/' + next((base + t + ext for t in ('-400', '-800') if os.path.exists(S + 'img/' + base + t + ext)), img)


def galerie(p):
    """Zone image de la fiche : grande image dans un cadre carré, puis vignettes (image principale + p['galerie'], 5 au plus).
    Une vignette remplace la grande image (main.js) ; sans JS, elle ouvre l'image. Une seule image : pas de vignettes."""
    vues = [p['image']] + [g for g in p.get('galerie', []) if g != p['image']][:4]
    mode = cadrage(p['image'])
    grande = '<figure class="fiche__img fiche__img--%s">%s</figure>' % (mode, image_principale(p))
    if len(vues) == 1:
        return '<div class="fiche__media">%s</div>' % grande
    vign = ''.join('<li><a href="/img/%s" data-vignette data-cadrage="%s" aria-label="Image %d sur %d"%s>'
                   '<img src="%s" width="96" height="96" alt="" loading="lazy"></a></li>'
                   % (esc(v), cadrage(v), i + 1, len(vues), ' aria-current="true"' if i == 0 else '', esc(vignette(v)))
                   for i, v in enumerate(vues))
    return ('<div class="fiche__media" data-galerie>%s<ul class="fiche__vignettes" aria-label="Images du produit">%s</ul></div>'
            % (grande, vign))


def service(p):
    """Conditions du marchand (marques.json, chaque mention sourcée) et garantie du modèle (spec 'garantie'), à côté de l'image."""
    lignes = [(s['titre'], s['texte']) for s in marques()[p['marque']].get('service', [])]
    if not lignes:
        return ''
    g = p.get('specs', {}).get('garantie')
    if g and isinstance(g['valeur'], (int, float)):
        lignes.insert(2, ('Garantie %d %s' % (g['valeur'], g['unite']), 'sur le véhicule'))
    return '<ul class="fiche__service" aria-label="Conditions de %s">%s</ul>' % (
        domaine(p), ''.join('<li><strong>%s</strong> %s</li>' % (typo(t), typo(x)) for t, x in lignes))


def note_txt(n):
    return ('%.1f' % float(n)).replace('.', ',')


def avis_clients(p):
    """(lien court sous le nom, section « Avis clients ») depuis le relevé du marchand : note, nombre d'avis, 3 extraits
    d'acheteurs vérifiés sans nom. Pas de note dans le JSON-LD (avis publiés sur un autre site)."""
    m = releve_marchand(p['marque'])['modeles'].get(p['slug'], {})
    if not m.get('nb_avis'):
        return '', ''
    note, nb = note_txt(m['note']), int(m['nb_avis'])
    court = ('<a class="fiche__etoiles" href="#avis"><span aria-hidden="true">★</span> %s/5 <span>· %d avis</span></a>' % (note, nb))
    extraits = ''.join('<li><blockquote><p>%s</p></blockquote><p class="fiche__avis-meta">Achat vérifié</p></li>'
                       % esc(a['texte']) for a in m.get('avis', []))
    bloc = ('<section class="fiche__bloc" id="avis" aria-labelledby="avis-t"><h2 id="avis-t">Avis clients</h2>'
            '<p class="fiche__avis-synth"><strong>%s/5</strong> · %d avis publiés sur %s</p>%s<p>%s</p></section>'
            % (note, nb, domaine(p), '<ul class="fiche__avis-liste">%s</ul>' % extraits if extraits else '',
               lien_partenaire(p, 'Lire tous les avis sur %s' % domaine(p), classe='btn btn--ghost')))
    return court, bloc


def fiche(p, dossier=S):
    o = offre(p)
    titre, desc = titre_et_description(p, o)
    head, foot = gabarit(chemin_fiche(p), titre, desc)
    mq = marques()[p['marque']]
    simulateur = ('<p class="fiche__simu"><a href="/configurateur">Simuler sa location selon la durée et l’acompte</a></p>'
                  if p['marque'] == 'augment' and 'location' in p['modes'] else '')
    faq = ''.join('<details class="hfaq__item"><summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary><p class="hfaq__a">%s</p></details>'
                  % (typo(q), typo(r)) for q, r in p.get('faq', []))
    mode = badge_mode(p)          # date du relevé : description et JSON-LD seulement, jamais affichée sur la page (lot F)
    pourqui = ''
    if p.get('pour_qui'):
        pourqui = '''<section class="fiche__bloc" aria-labelledby="pourqui-t">
        <h2 id="pourqui-t">Pour qui&nbsp;?</h2>
        <div class="fiche__pourqui">
          <div><h3>%s si</h3><ul class="fiche__oui">%s</ul></div>
          <div><h3>Moins %s si</h3><ul class="fiche__non">%s</ul></div>
        </div>
      </section>''' % (ACCORDS[p['categorie']][0], ''.join('<li>%s</li>' % typo(t) for t in p['pour_qui']),
                         ACCORDS[p['categorie']][1], ''.join('<li>%s</li>' % typo(t) for t in p.get('moins_adapte', [])))
    avis = ('<p class="fiche__avis"><a class="btn btn--ghost" href="%s">Lire notre avis détaillé</a></p>'
            % url_avis(p) if p.get('page') else '')
    faq = ('<section class="art__faq fiche__bloc" aria-labelledby="faq-t"><h2 id="faq-t">Questions fréquentes</h2>%s</section>' % faq
           if faq else '')
    etoiles, avis_bloc = avis_clients(p)
    main = '''<main id="contenu">
  <article class="fiche">
    <div class="wrap">
      %(fil)s
      <div class="fiche__top">
        %(img)s
        <div class="fiche__infos">
          <p class="eyebrow">%(type)s · %(marque)s</p>
          <h1>%(nom)s</h1>
          %(etoiles)s
          %(mode)s
          %(prix)s
          %(simu)s
          <ul class="fiche__forts">%(forts)s</ul>
          %(specs)s
          %(alerte)s
          <div class="fiche__cta">%(bouton)s%(note)s</div>
          %(service)s
        </div>
      </div>
      %(pourqui)s
      %(avis_bloc)s
      <section class="fiche__bloc" aria-labelledby="tech-t">
        <h2 id="tech-t">Fiche technique complète</h2>
        <details class="fiche__tech" open><summary>Toutes les caractéristiques</summary>%(tech)s</details>
      </section>
      %(avis)s
      %(alts)s
      %(faq)s
    </div>
  </article>
</main>''' % dict(
        fil=fil_ariane(p, dossier), img=galerie(p), type=TYPES[p['categorie']], marque=esc(mq['nom']), nom=esc(p['nom']),
        mode='<div class="fiche__mode">%s</div>' % mode if mode else '', domaine=domaine(p), note='<p class="fiche__note">Le prix affiché par le marchand au moment de la commande fait foi.</p>' if o else '',
        prix=prix_html(p, o).replace('decision__prix', 'fiche__prix'),
        simu=simulateur, forts=''.join('<li>%s</li>' % typo(t) for t in p['points_forts']), specs=specs_fiche(p), alerte=alerte_vitesse(p),
        bouton=lien_partenaire(p, 'Voir l’offre sur %s' % domaine(p)), pourqui=pourqui, etoiles=etoiles, avis_bloc=avis_bloc, service=service(p), tech=fiche_technique(p), avis=avis,
        alts=cartes_alternatives(p['alternatives'], TOUS), faq=faq)
    ecrire(dossier, chemin_fiche(p), head, main, foot)


if __name__ == '__main__':
    for p in charger():
        fiche(p)
