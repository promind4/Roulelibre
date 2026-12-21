# -*- coding: utf-8 -*-
"""Fiches produits courtes, une par modèle publié du catalogue : /trottinettes/<slug>, /velos-electriques/<slug>,
/enfants/<slug>, /scooters-electriques/<slug> (catalogue.DOSSIERS).
    python tools/fiches_produits.py      (après pages_produits.py, avant build_articles.py et set_domain.py)
L'essentiel d'abord (prix, 5 caractéristiques, bouton marchand) ; le détail se lit dans l'avis ou chez le marchand.
Toutes les données viennent du catalogue et des relevés : rien n'est écrit ici."""
import io, os, re, sys, html, json

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import url_fiche, charger, chemin_fiche, url_avis, offre, date_prix, lien_partenaire, marques, releve_marchand, url_affiliee
from composants import (badge_mode, prix_html, domaine, cartes_alternatives, similaires, image_carte, est_photo, typo, fil_ariane,
                        alerte_vitesse, pictos, valeur_spec, voie_privee)
from gabarit import gabarit, ecrire
from versions import VIDEOS_JS
from fichiers import ecrire_texte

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
    """Le résumé décrit le modèle ; le prix vient en dernier s'il tient sans évincer les caractéristiques."""
    titre = '%s %s : prix et caractéristiques' % (type_de(p), p['nom'])
    desc = '%s : %s' % (p['nom'], p['description'])
    if o and date_prix(p):
        prix = re.sub(r'<[^>]+>', '', prix_html(p, o)).replace('&nbsp;', ' ').strip()
        avec_prix = '%s %s.' % (desc, prix[:1].upper() + prix[1:])
        if len(avec_prix) <= 165:
            desc = avec_prix
    return titre, desc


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
    cibles = (p.get('variantes') or {}).get('images', {})        # image -> {option: valeur} : visible seulement pour cette variante
    def alt(i, v):
        """Texte alternatif de chaque photo (lot M, Google Images) : nom du modèle, variante si la photo en montre une, rang."""
        detail = ' '.join(cibles.get(v, {}).values())
        return '%s%s, photo %d sur %d' % (p['nom'], ' ' + detail.lower() if detail else '', i + 1, len(vues))

    def srcset(v):
        petite = vignette(v)
        return ' srcset="%s 400w, /img/%s 1000w" sizes="96px"' % (esc(petite), esc(v)) if petite != '/img/' + v else ''
    vign = ''.join('<li><a href="/img/%s" data-vignette data-cadrage="%s" aria-label="Image %d sur %d"%s%s>'
                   '<img src="%s"%s width="96" height="96" alt="%s" loading="lazy"></a></li>'
                   % (esc(v), cadrage(v), i + 1, len(vues), ' aria-current="true"' if i == 0 else '',
                      ' data-cible="%s"' % esc(json.dumps(cibles[v], ensure_ascii=False)) if v in cibles else '', esc(vignette(v)),
                      srcset(v), esc(alt(i, v)))
                   for i, v in enumerate(vues))
    fleche = ('<button class="fiche__fleche fiche__fleche--%s" type="button" data-%s aria-label="Image %s">'
              '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
              'stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg></button>')
    grande = grande.replace('</figure>', '<span class="fiche__compteur" role="status" data-compteur>1 / %d</span></figure>' % len(vues))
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
    avis écrits sur ce modèle (aucun avis partagé avec un autre modèle), auteur en prénom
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

    # Lot L : tous les avis avec photos d'abord (photos clients : aucune oubliée), puis les autres ; nombre pair pour les deux colonnes
    tous_avis = sorted(m.get('avis', []), key=lambda a: not a.get('photos'))
    photos = [(ph, a) for a in tous_avis for ph in a.get('photos', [])]
    galerie = ('<div class="avis-c__photos"><h3>Photos des clients</h3><ul class="avis-c__bande">%s</ul></div>'
               % ''.join('<li>%s</li>' % vignette_photo(ph, a, 96) for ph, a in photos)) if photos else ''
    cartes = []
    liste = tous_avis
    if len(liste) % 2 and not liste[-1].get('photos'):        # nombre pair si possible, mais jamais un avis avec photos en moins
        liste = liste[:-1]
    for a in liste:
        ph = ''.join(vignette_photo(x, a, 72) for x in a.get('photos', []))
        cartes.append('<li class="avis-c__item"><p class="avis-c__tete">%s<span class="sr-only">%d sur 5</span> <strong>%s</strong> · %s%s</p>'
                      '%s%s%s</li>'
                      % (etoiles(a['note']), a['note'], esc(a['auteur']), date_avis(a.get('date', '')), ' · Achat vérifié' if a.get('verifie') else '',
                         '<p class="avis-c__titre">%s</p>' % esc(a['titre']) if a.get('titre') else '',
                         '<blockquote><p>%s</p></blockquote>' % esc(a['texte']) if a['texte'] else '',
                         '<div class="avis-c__pics">%s</div>' % ph if ph else ''))
    if len(cartes) > 8:                  # longues listes : 8 avis visibles, les autres dans un volet (toutes les photos restent dans la bande)
        suite = ('<details class="avis-c__suite"><summary>Voir les %d autres avis</summary><ul class="avis-c__liste">%s</ul></details>'
                 % (len(cartes) - 8, ''.join(cartes[8:])))
        cartes = cartes[:8]
    else:
        suite = ''
    bloc = ('<section class="fiche__bloc avis-c" id="avis" aria-labelledby="avis-t" data-lien-avis="%s" data-marque="%s"><h2 id="avis-t">Avis clients</h2>'
            '<div class="avis-c__resume"><div class="avis-c__note">%s<p><strong>%s sur 5</strong><br>%d avis sur %s</p></div>'
            '%s%s</div>%s%s<p class="avis-c__plus">%s</p>'
            '<p class="avis-c__source">Avis publiés sur %s via Judge.me, reproduits sans modification ; %s. La mention « Achat vérifié » est celle du marchand.</p></section>'
            % (esc(lien_avis), p['marque'], etoiles(m['note']), note, nb, domaine(p), '<ul class="avis-c__repartition" aria-label="Répartition des notes">%s</ul>' % barres if barres else '',
               boutique, galerie, ('<ul class="avis-c__liste">%s</ul>' % ''.join(cartes) if cartes else '') + suite,
               lien_partenaire(p, 'Lire tous les avis sur %s' % domaine(p), classe='btn btn--ghost', url=lien_avis), domaine(p),
               r.get('mention_avis', 'seuls les avis écrits sur ce modèle sont repris')))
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
    n = nb_videos(cle)            # lot L : toutes les vidéos de la fiche
    if not n:
        return ''
    c = n if n <= 4 else 3 if n <= 6 else 4
    return ('<section class="fiche__bloc fiche__videos" aria-labelledby="videos-t"><h2 id="videos-t">Vidéos</h2>'
            '<ul class="videos__grid videos__grid--%d" role="list" data-videos="%s" data-max="%d" style="--c: %d"></ul>'
            '<p class="fiche__videos-plus"><a href="/videos">Toutes les vidéos</a></p></section>'
            '<script src="/js/videos.js?v=%s" defer></script>' % (n, cle, n, c, VIDEOS_JS))


def _val(p, k):
    s = p.get('specs', {}).get(k)
    return valeur_spec(s).replace('&nbsp;', ' ') if s else None


def variantes(p):
    """Choix de variante de la fiche (lot L) : un groupe de boutons par option (couleur, version), avec la photo de la variante ;
    le choix filtre la galerie, met à jour le prix quand il diffère et garde la variante dans le lien vers la boutique (main.js).
    Données : p['variantes'] = {options: [{nom, valeurs: [{nom, image}]}], combos: [{id, opts, prix, dispo}], images: {...}}."""
    v = p.get('variantes')
    if not v or not v.get('options'):
        return ''
    prix = {c['prix'] for c in v['combos']}
    donnees = {'combos': [dict(c, prix=c['prix'] if len(prix) > 1 else None) for c in v['combos']]}
    groupes = []
    for k, o in enumerate(v['options']):
        boutons = ''.join(
            '<button class="fiche__choix" type="button" data-option="%s" data-valeur="%s" aria-pressed="%s">%s<span>%s</span></button>'
            % (esc(o['nom']), esc(x['nom']), 'true' if i == 0 else 'false',
               '<img src="%s" width="40" height="40" alt="" loading="lazy">' % esc(vignette(x['image'])) if x.get('image') else '', esc(x['nom']))
            for i, x in enumerate(o['valeurs']))
        groupes.append('<fieldset class="fiche__variante"><legend>%s</legend><div class="fiche__choix-liste">%s</div></fieldset>' % (esc(o['nom']), boutons))
    return ('<div class="fiche__variantes" data-variantes="%s">%s<p class="fiche__variante-msg" data-variante-msg role="status" hidden>'
            'Cette variante n’est pas disponible chez le marchand pour le moment.</p></div>'
            % (esc(json.dumps(donnees, ensure_ascii=False)), ''.join(groupes)))


def faq_modele(p, maxi=7):
    """Questions d'un client sur la fiche (lot L) : questions écrites à la main (champ « faq » du catalogue) puis questions
    construites depuis les caractéristiques sourcées du catalogue et les conditions du marchand (marques.json) ; rien d'autre.
    Pas pour Augment (location : conditions propres, questions déjà écrites)."""
    q = [tuple(x) for x in p.get('faq', [])]
    if p['marque'] == 'augment':
        return q
    nom, cat = p['nom'], p['categorie']
    specs = p.get('specs', {})
    vit = specs.get('vitesse_max', {}).get('valeur')
    auto = []
    if vit is not None:
        r = 'Le fabricant annonce %s.' % _val(p, 'vitesse_max')
        if cat in ('trottinette', 'scooter') and isinstance(vit, (int, float)) and vit <= 25:
            r += ' Cette vitesse reste dans la limite de 25 km/h applicable aux trottinettes électriques sur la voie publique en France.'
        elif cat == 'velo' and isinstance(vit, (int, float)) and vit <= 25:
            r += ' L’assistance électrique s’arrête à 25 km/h, comme sur un vélo à assistance électrique classique.'
        elif voie_privee(p):
            r += ' Au-delà de 25 km/h, il est réservé aux voies privées en France.'
        auto.append(('Quelle est la vitesse maximale du modèle %s ?' % nom, r))
    if 'autonomie' in specs:
        a = specs['autonomie']
        fourchette = re.match(r'(\d+ à \d+ km) selon la fiche$', a.get('note', ''))
        annonce = 'de %s' % fourchette.group(1) if fourchette else _val(p, 'autonomie') + (' (%s)' % a['note'] if a.get('note') else '')
        auto.append(('Quelle est l’autonomie du modèle %s ?' % nom, 'Le fabricant annonce %s. L’autonomie réelle dépend du poids du conducteur, du relief, de la vitesse et du niveau d’assistance.' % annonce))
    if 'poids' in specs or 'charge_max' in specs:
        morceaux = []
        if 'poids' in specs:
            morceaux.append('Le modèle %s pèse %s' % (nom, _val(p, 'poids')))
        if 'charge_max' in specs:
            morceaux.append('supporte jusqu’à %s' % _val(p, 'charge_max') if morceaux else 'La charge maximale annoncée est de %s' % _val(p, 'charge_max'))
        auto.append(('Combien pèse le modèle %s et quelle charge supporte-t-il ?' % nom, ' et '.join(morceaux) + ', selon le fabricant.'))
    if 'moteur' in specs or 'batterie' in specs:
        morceaux = []
        if 'moteur' in specs:
            morceaux.append('d’un moteur de %s' % _val(p, 'moteur'))
        if 'batterie' in specs:
            morceaux.append('d’une batterie de %s' % _val(p, 'batterie'))
        auto.append(('Quelle motorisation et quelle batterie pour le modèle %s ?' % nom, 'Il est équipé %s.' % ' et '.join(morceaux)))
    if 'age_min' in specs:
        auto.append(('À partir de quel âge peut-on utiliser le modèle %s ?' % nom, 'Le fabricant indique un âge minimal de %s.' % _val(p, 'age_min')))
    elif cat in ('trottinette', 'scooter'):
        auto.append(('Peut-on rouler avec le modèle %s sur la voie publique ?' % nom,
                     ('Oui pour une trottinette limitée à 25 km/h : à partir de 14 ans, avec une assurance responsabilité civile. '
                      if not voie_privee(p) else 'Il dépasse 25 km/h : il est réservé aux voies privées en France. ')
                     + 'Les règles détaillées sont dans notre guide assurance et réglementation.'))
    service = marques()[p['marque']].get('service', [])
    liv = [s for s in service if 'ivraison' in s['titre'] or 'etour' in s['titre']]
    if liv:
        auto.append(('Comment se passent la livraison et les retours ?', ' '.join('%s : %s.' % (s['titre'], s['texte']) for s in liv)))
    if 'garantie' in specs:
        g = specs['garantie']
        auto.append(('Quelle est la garantie du modèle %s ?' % nom, 'Le fabricant annonce %s%s.' % (_val(p, 'garantie'), ' (%s)' % g['note'] if g.get('note') else '')))
    sujets = (('vitesse', 'vitesse'), ('autonomie', 'autonomie'), ('pèse', 'charge'), ('motorisation', 'batterie'), ('âge', 'âge'),
              ('voie publique', 'voie publique'), ('livraison', 'livraison'), ('garantie', 'garantie'))
    deja = ' '.join(x[0].lower() for x in q)
    auto = [(a, b) for a, b in auto if not any(m in a.lower() and k in deja for m, k in sujets)]
    return (q + auto)[:maxi]


def fiche(p, dossier=S):
    o = offre(p)
    titre, desc = titre_et_description(p, o)
    head, foot = gabarit(chemin_fiche(p), titre, desc)
    mq = marques()[p['marque']]
    simulateur = ('<p class="fiche__simu"><a href="/configurateur">Simuler sa location selon la durée et l’acompte</a></p>'
                  if p['marque'] == 'augment' and 'location' in p['modes'] else '')
    faq = ''.join('<details class="hfaq__item"><summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary><p class="hfaq__a">%s</p></details>'
                  % (typo(q), typo(r)) for q, r in faq_modele(p))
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
    conseil = ''
    if p.get('conseil_choix'):
        conseil = ('      <section class="fiche__bloc" aria-labelledby="choix-t">'
                   '<h2 id="choix-t">À considérer avant de choisir</h2><p>%s</p></section>\n' % typo(p['conseil_choix']))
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
          %(variantes)s
          %(simu)s
          <ul class="fiche__forts">%(forts)s</ul>
          %(alerte)s
          <div class="fiche__cta"><div class="fiche__btns">%(bouton)s%(avis_btn)s</div>%(note)s</div>
          %(service)s
        </div>
      </div>
      %(pictos)s
%(conseil)s      %(videos)s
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
        simu=simulateur, variantes=variantes(p), forts=''.join('<li>%s</li>' % typo(t) for t in p['points_forts']), pictos=pictos(p), videos=videos(p), alerte=alerte_vitesse(p),
        bouton=lien_partenaire(p, 'Voir l’offre'), pourqui=pourqui, avis_btn=avis, etoiles=etoiles, avis_bloc=avis_bloc, service=service(p), avis=avis,
        alts=cartes_alternatives(similaires(p, TOUS), TOUS), faq=faq, conseil=conseil)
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
    ecrire_texte(page, newline='', texte=h[:debut] + blocs + h[b:])
    chemin = dossier + 'js/videos.js'
    s = io.open(chemin, encoding='utf-8').read()
    a, b = s.index('// ISINWHEEL:START'), s.index('    // ISINWHEEL:END')
    debut = s.index(chr(10), a) + 1
    ecrire_texte(chemin, newline='', texte=s[:debut] + ''.join(l + chr(10) for l in lignes) + s[b:])


if __name__ == '__main__':
    maj_videos_js()
    for p in charger():
        fiche(p)
