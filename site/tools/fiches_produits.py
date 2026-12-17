# -*- coding: utf-8 -*-
"""Fiches produits courtes, une par modèle publié du catalogue : /trottinettes/<slug>, /velos-electriques/<slug>,
/enfants/<slug>, /scooters-electriques/<slug> (catalogue.DOSSIERS).
    python tools/fiches_produits.py      (après pages_produits.py, avant build_articles.py et set_domain.py)
L'essentiel d'abord (prix, 5 caractéristiques, bouton marchand) ; le détail se lit dans l'avis ou chez le marchand.
Toutes les données viennent du catalogue et des relevés : rien n'est écrit ici."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import url_fiche, charger, chemin_fiche, url_avis, offre, date_prix, lien_partenaire, marques, releve_marchand, url_affiliee
from composants import (badge_mode, prix_html, domaine, cartes_alternatives, similaires, image_carte, est_photo, typo, fil_ariane,
                        alerte_vitesse, pictos)
from gabarit import gabarit, ecrire
from versions import VIDEOS_JS

TYPES = {'trottinette': 'Trottinette électrique', 'scooter': 'Scooter électrique pliable', 'velo': 'Vélo électrique',
         'trottinette-enfant': 'Trottinette électrique pour enfant', 'moto-enfant': 'Moto électrique pour enfant'}
# « Pour qui ? » : la trottinette, la moto ; le scooter, le vélo
ACCORDS = {'trottinette': ('Idéale', 'adaptée'), 'trottinette-enfant': ('Idéale', 'adaptée'), 'moto-enfant': ('Idéale', 'adaptée'),
           'scooter': ('Idéal', 'adapté'), 'velo': ('Idéal', 'adapté')}
TOUS = {p['slug']: p for p in charger(publies_seulement=False)}


def type_de(p):
    """Type affiché : libellé propre au modèle (champ « type » du catalogue, ex. H7 Pro « Scooter électrique à selle ») ou celui de sa catégorie."""
    return p.get('type') or TYPES[p['categorie']]


def esc(s):
    return html.escape(s, quote=True)


def titre_et_description(p, o):
    """Titre et meta description : prix relevé sans sa date (lot F : aucune date côté visiteur, Google pouvant afficher
    la description ; la date reste dans le JSON-LD et llms.txt)."""
    titre = '%s %s : prix et caractéristiques' % (type_de(p), p['nom'])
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
    """Zone image de la fiche : grande image dans un cadre carré, puis vignettes défilantes (image principale + p['galerie'] :
    toutes les photos de la fiche du marchand, lot H).
    Une vignette remplace la grande image (main.js) ; sans JS, elle ouvre l'image. Une seule image : pas de vignettes."""
    vues = [p['image']] + [g for g in p.get('galerie', []) if g != p['image']]
    mode = cadrage(p['image'])
    grande = '<figure class="fiche__img fiche__img--%s">%s</figure>' % (mode, image_principale(p))
    if len(vues) == 1:
        return '<div class="fiche__media">%s</div>' % grande
    vign = ''.join('<li><a href="/img/%s" data-vignette data-cadrage="%s" aria-label="Image %d sur %d"%s>'
                   '<img src="%s" width="96" height="96" alt="" loading="lazy"></a></li>'
                   % (esc(v), cadrage(v), i + 1, len(vues), ' aria-current="true"' if i == 0 else '', esc(vignette(v)))
                   for i, v in enumerate(vues))
    fleche = ('<button class="fiche__fleche fiche__fleche--%s" type="button" data-%s aria-label="Image %s">'
              '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
              'stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg></button>')
    grande = grande.replace('</figure>', '<span class="fiche__compteur" aria-hidden="true" data-compteur>1 / %d</span></figure>' % len(vues))
    return ('<div class="fiche__media" data-galerie>%s<div class="fiche__defil">%s<ul class="fiche__vignettes" aria-label="Images du produit">%s</ul>%s</div></div>'
            % (grande, fleche % ('prec', 'prec', 'précédente', 'm15 18-6-6 6-6'), vign, fleche % ('suiv', 'suiv', 'suivante', 'm9 18 6-6-6-6')))


def service(p):
    """Conditions du marchand (marques.json, chaque mention sourcée) et garantie du modèle (spec 'garantie'), à côté de l'image."""
    lignes = [(s['titre'], s['texte']) for s in marques()[p['marque']].get('service', [])]
    if not lignes:
        return ''
    return '<ul class="fiche__service" aria-label="Conditions de %s">%s</ul>' % (
        domaine(p), ''.join('<li><strong>%s</strong> %s</li>' % (typo(t), typo(x)) for t, x in lignes))


def note_txt(n):
    return ('%.1f' % float(n)).replace('.', ',')


MOIS_COURT = ('janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.')


def etoiles(n):
    """Cinq étoiles, pleines jusqu'à la note arrondie (décor : la note est écrite en clair à côté)."""
    k = int(round(float(n)))
    return '<span class="etoiles" aria-hidden="true">%s<span class="etoiles__off">%s</span></span>' % ('★' * k, '★' * (5 - k))


def date_avis(d):
    """'2026-08-23 09:35:00 UTC' -> 'août 2026'."""
    try:
        return '%s %s' % (MOIS_COURT[int(d[5:7]) - 1], d[:4])
    except (ValueError, IndexError):
        return ''


def avis_clients(p):
    """(lien court sous le nom, section « Avis clients ») depuis le relevé de la fiche du marchand (Judge.me) : note, répartition,
    photos clients, avis d'acheteurs vérifiés écrits sur ce modèle (aucun avis partagé avec un autre modèle), auteur en prénom
    et initiale. Pas de note dans le JSON-LD (avis publiés sur un autre site)."""
    r = releve_marchand(p['marque'])
    m = r['modeles'].get(p['slug'], {})
    if not m.get('nb_avis'):
        return '', ''
    note, nb = note_txt(m['note']), int(m['nb_avis'])
    court = ('<a class="fiche__etoiles" href="#avis"><span aria-hidden="true">★</span> %s/5 <span>· %d avis</span></a>' % (note, nb))
    rep = dict((int(k), int(v)) for k, v in m.get('repartition', []))
    barres = ''.join('<li><span>%d&nbsp;★</span><span class="avis-c__barre"><i style="width:%d%%"></i></span><span>%d</span></li>'
                     % (k, round(100 * rep.get(k, 0) / max(1, sum(rep.values()))), rep.get(k, 0)) for k in range(5, 0, -1)) if rep else ''
    bq = r.get('boutique', {})
    boutique = ('<p class="avis-c__boutique"><strong>%s</strong> avis vérifiés sur la boutique %s%s, selon Judge.me</p>'
                % (format(int(bq['nb_avis']), ',').replace(',', '&nbsp;'), domaine(p),
                   ', classée dans le top&nbsp;5&nbsp;% de ses boutiques' if bq.get('top_5') else '')) if bq.get('nb_avis') else ''
    lien_avis = html.unescape(url_affiliee(p['marque'], p['url_marchand'] + '#judgeme_product_reviews', marques()))      # esc() à l'insertion

    def vignette_photo(ph, a, taille):
        """Photo cliquable : s'ouvre dans la fenêtre d'aperçu (main.js) avec l'avis et un lien vers l'avis chez le marchand."""
        return ('<button class="avis-c__photo" type="button" data-avis-photo data-src="%s" data-auteur="%s" data-note="%d" data-date="%s" data-texte="%s">'
                '<img src="%s" width="%d" height="%d" alt="Photo de %s" loading="lazy" referrerpolicy="no-referrer"></button>'
                % (esc(ph), esc(a['auteur']), a['note'], esc(date_avis(a.get('date', ''))), esc(a['texte']),
                   esc(ph.replace('width=1024', 'width=240')), taille, taille, esc(a['auteur'])))

    tous_avis = m.get('avis', [])
    photos = [(ph, a) for a in tous_avis for ph in a.get('photos', [])]
    photos = photos[:8] if len(photos) >= 8 else photos[:4] if len(photos) >= 4 else photos     # rangées pleines (lot I)
    galerie = ('<div class="avis-c__photos"><h3>Photos des clients</h3><ul class="avis-c__photos--%d">%s</ul></div>'
               % (len(photos), ''.join('<li>%s</li>' % vignette_photo(ph, a, 96) for ph, a in photos))) if photos else ''
    cartes = []
    liste = tous_avis[:len(tous_avis) - len(tous_avis) % 2]          # nombre pair : deux colonnes toujours pleines (lot I)
    for a in liste:
        ph = ''.join(vignette_photo(x, a, 72) for x in a.get('photos', [])[:3])
        cartes.append('<li class="avis-c__item"><p class="avis-c__tete">%s<span class="sr-only">%d sur 5</span> <strong>%s</strong> · %s%s</p>'
                      '%s<blockquote><p>%s</p></blockquote>%s</li>'
                      % (etoiles(a['note']), a['note'], esc(a['auteur']), date_avis(a.get('date', '')), ' · Achat vérifié' if a.get('verifie') else '',
                         '<p class="avis-c__titre">%s</p>' % esc(a['titre']) if a.get('titre') else '', esc(a['texte']),
                         '<div class="avis-c__pics">%s</div>' % ph if ph else ''))
    bloc = ('<section class="fiche__bloc avis-c" id="avis" aria-labelledby="avis-t" data-lien-avis="%s"><h2 id="avis-t">Avis clients</h2>'
            '<div class="avis-c__resume"><div class="avis-c__note">%s<p><strong>%s sur 5</strong><br>%d avis sur %s</p></div>'
            '%s%s</div>%s%s<p class="avis-c__plus">%s</p>'
            '<p class="avis-c__source">Avis publiés sur %s, reproduits sans modification ; seuls les avis écrits sur ce modèle sont repris. La mention « Achat vérifié » est celle du marchand.</p></section>'
            % (esc(lien_avis), etoiles(m['note']), note, nb, domaine(p), '<ul class="avis-c__repartition" aria-label="Répartition des notes">%s</ul>' % barres if barres else '',
               boutique, galerie, '<ul class="avis-c__liste">%s</ul>' % ''.join(cartes) if cartes else '',
               lien_partenaire(p, 'Lire tous les avis sur %s' % domaine(p), classe='btn btn--ghost'), domaine(p)))
    return court, bloc


# Fiches Augment : vidéos déjà listées dans js/videos.js sous la clé du modèle (Agaru Smart et Ultra partagent la même trottinette)
VIDEOS_AUGMENT = {'agaru-smart': 'agaru', 'agaru-ultra': 'agaru', 'e-scooter-360': '360'}


def nb_videos(cle):
    """Nombre de vidéos listées dans js/videos.js pour une clé de modèle."""
    return len(re.findall(r"""model['"]?:\s*['"]%s['"]""" % re.escape(cle), io.open(S + 'js/videos.js', encoding='utf-8').read()))


def videos(p):
    """Rangée de vidéos du modèle (js/videos.js, lecteur chargé au clic) : 4 au plus, autant de colonnes que de vidéos
    (2 par ligne sur tablette, 1 sur mobile), jamais une vidéo seule sur une ligne incomplète (lot I)."""
    cle = VIDEOS_AUGMENT.get(p['slug'])
    if not cle:
        if not releve_marchand(p['marque'])['modeles'].get(p['slug'], {}).get('videos'):
            return ''
        cle = p['slug']
    n = min(4, nb_videos(cle))
    if not n:
        return ''
    return ('<section class="fiche__bloc fiche__videos" aria-labelledby="videos-t"><h2 id="videos-t">Vidéos</h2>'
            '<ul class="videos__grid videos__grid--%d" role="list" data-videos="%s" data-max="%d" style="--n: %d"></ul>'
            '<p class="fiche__videos-plus"><a href="/videos">Toutes les vidéos</a></p></section>'
            '<script src="/js/videos.js?v=%s" defer></script>' % (n, cle, n, n, VIDEOS_JS))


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
    avis = ('<a class="btn btn--ghost" href="%s">Notre avis détaillé</a>' % url_avis(p) if p.get('page') else '')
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
          %(alerte)s
          <div class="fiche__cta"><div class="fiche__btns">%(bouton)s%(avis_btn)s</div>%(note)s</div>
          %(service)s
        </div>
      </div>
      %(pictos)s
      %(videos)s
      %(avis_bloc)s
      %(pourqui)s
      %(alts)s
      %(faq)s
    </div>
  </article>
</main>''' % dict(
        fil=fil_ariane(p, dossier), img=galerie(p), type=type_de(p), marque=esc(mq['nom']), nom=esc(p['nom']),
        mode='<div class="fiche__mode">%s</div>' % mode if mode else '', domaine=domaine(p), note='<p class="fiche__note">Le prix affiché par le marchand au moment de la commande fait foi.</p>' if o else '',
        prix=prix_html(p, o).replace('decision__prix', 'fiche__prix'),
        simu=simulateur, forts=''.join('<li>%s</li>' % typo(t) for t in p['points_forts']), pictos=pictos(p), videos=videos(p), alerte=alerte_vitesse(p),
        bouton=lien_partenaire(p, 'Voir l’offre'), pourqui=pourqui, avis_btn=avis, etoiles=etoiles, avis_bloc=avis_bloc, service=service(p), avis=avis,
        alts=cartes_alternatives(similaires(p, TOUS), TOUS), faq=faq)
    ecrire(dossier, chemin_fiche(p), head, main, foot)


def maj_videos_js(dossier=S):
    """Vidéos des modèles du relevé marchand dans js/videos.js (bloc ISINWHEEL), une ligne par vidéo : model = slug de la fiche."""
    import json
    lignes = []
    for p in charger():
        for v in sorted(releve_marchand(p['marque'])['modeles'].get(p['slug'], {}).get('videos', []), key=lambda v: not v.get('mp4')):   # vidéo de la boutique d'abord
            d = {'id': v['id'], 'model': p['slug'], 'channel': v['chaine'], 'title': v['titre']}
            if v['langue']:                     # langue connue seulement (vidéos officielles non visionnées : rien d'affirmé)
                d['lang'] = v['langue']
            if v.get('officielle'):
                d['official'] = True
            if v.get('short'):
                d['short'] = True
            if v.get('mp4'):
                d['mp4'] = v['mp4']
                d['poster'] = '/img/' + p['galerie'][0]
            lignes.append('    ' + json.dumps(d, ensure_ascii=False) + ',')
    groupes = [(p, releve_marchand(p['marque'])['modeles'].get(p['slug'], {}).get('videos')) for p in charger()]
    blocs = ''.join(('      <div class="videos__groupe" data-video-group>\n        <h2 class="videos__modele" id="v-%s">%s</h2>\n'
                     '        <p class="videos__fiches">Voir la fiche <a href="%s">%s</a></p>\n'
                     '        <ul class="videos__grid" role="list" data-videos="%s" aria-labelledby="v-%s"></ul>\n      </div>\n')
                    % (p['slug'], esc(p['nom']), url_fiche(p), esc(p['nom']), p['slug'], p['slug']) for p, v in groupes if v)
    page = dossier + 'videos.html'
    h = io.open(page, encoding='utf-8').read()
    a, b = h.index('<!-- ISINWHEEL-GROUPES:START'), h.index('      <!-- ISINWHEEL-GROUPES:END')
    debut = h.index(chr(10), a) + 1
    io.open(page, 'w', encoding='utf-8', newline='').write(h[:debut] + blocs + h[b:])
    chemin = dossier + 'js/videos.js'
    s = io.open(chemin, encoding='utf-8').read()
    a, b = s.index('// ISINWHEEL:START'), s.index('    // ISINWHEEL:END')
    debut = s.index(chr(10), a) + 1
    io.open(chemin, 'w', encoding='utf-8', newline='').write(s[:debut] + ''.join(l + chr(10) for l in lignes) + s[b:])


if __name__ == '__main__':
    maj_videos_js()
    for p in charger():
        fiche(p)
