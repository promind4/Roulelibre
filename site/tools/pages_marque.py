# -*- coding: utf-8 -*-
"""Pages de marque (lot M, conseil créatif du 22/12/2026) : bandeau sombre texte + photo d'ambiance, univers en tuiles portrait,
créatives AWIN à leur format réel, catalogue groupé, photos de clients liées aux fiches, vidéos de la marque, conditions du marchand.
Textes et images : textes_structure (clés hero, univers, campagne) ; chiffres : catalogue et relevés marchands (jamais de note recalculée)."""
import io, json, html, os
from catalogue import S, lien_partenaire, marques, releve_marchand, url_fiche
from composants import typo
from versions import VIDEOS_JS


def esc(s):
    return html.escape(s, quote=True)


def nombre(n):
    return format(int(n), ',').replace(',', '&nbsp;')


def chiffres(marque, produits):
    """Trois repères : nombre de modèles, nombre d'avis (boutique Judge.me si connu, sinon somme des avis des fiches), livraison."""
    r = releve_marchand(marque)
    avis = r.get('boutique', {}).get('nb_avis') or sum(int(m.get('nb_avis') or 0) for s, m in r['modeles'].items()
                                                         if s in {p['slug'] for p in produits})
    livraison = next((s for s in marques()[marque].get('service', []) if 'ivraison' in s['titre']), None)
    items = ['<li><b>%d</b><span>modèles</span></li>' % len(produits)]
    if avis:
        items.append('<li><b>%s</b><span>avis de clients</span></li>' % nombre(avis))
    if livraison:
        items.append('<li><b>%s</b><span>%s</span></li>' % (typo(livraison['titre'].split()[0]), typo(' '.join(livraison['titre'].split()[1:]))))
    return '<ul class="mq-hero__chiffres">%s</ul>' % ''.join(items)


def hero(marque, t, produits):
    img, alt = t['hero']
    mq = marques()[marque]
    site = mq['vendeur']['url'].split('//', 1)[1].split('/', 1)[0].replace('www.', '')
    racine = {'marque': marque, 'slug': marque, 'url_marchand': mq['vendeur']['url']}
    return ('<header class="mq-hero">'
            '<div class="mq-hero__texte"><p class="mq-hero__sur">Marque partenaire</p><h1>%s</h1><p class="mq-hero__chapo">%s</p>%s'
            '<div class="mq-hero__btns"><a class="btn btn--primary" href="#modeles">Voir les %d modèles</a>%s</div></div>'
            '<figure class="mq-hero__img"><img src="/img/%s" width="1000" height="1000" alt="%s" fetchpriority="high"></figure>'
            '</header>') % (typo(t['h1']), typo(t['chapo']), chiffres(marque, produits), len(produits),
                            lien_partenaire(racine, 'Voir %s' % site, classe='btn btn--light'), img, esc(alt))


def univers(t, groupes):
    """Tuiles portrait vers les groupes du catalogue (#g-<groupe>), avec le nombre de modèles."""
    tuiles = []
    for g, lib, img in t.get('univers', []):
        n = groupes.get(g, 0)
        if not n:
            continue
        tuiles.append('<li><a class="mq-univers__tuile" href="#g-%s"><img src="/img/%s" width="1000" height="1000" alt="" loading="lazy">'
                      '<span class="mq-univers__nom">%s</span><span class="mq-univers__n">%d modèle%s</span></a></li>'
                      % (g, img.replace('.webp', '-400.webp') if len(tuiles) and False else img, typo(lib), n, 's' if n > 1 else ''))
    if len(tuiles) < 2:
        return ''
    # Sur mobile, la rangée défile : flèches du carrousel de l'accueil (main.js, data-defile), masquées quand tout est visible.
    fl = ('<button class="defile__fleche defile__fleche--%s" type="button" data-defile-%s aria-label="%s">'
          '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg></button>')
    return ('<nav class="mq-univers mq-univers--%d defile" aria-label="Univers de la marque" data-defile>%s<ul data-defile-piste>%s</ul>%s</nav>'
            % (len(tuiles), fl % ('prec', 'prec', 'Univers précédents', 'm15 18-6-6 6-6'), ''.join(tuiles),
               fl % ('suiv', 'suiv', 'Univers suivants', 'm9 18 6-6-6-6')))


def campagne(marque, t):
    """Créatives AWIN de la marque à leur format réel (970 × 600), deux par rangée, sans mention (décision de l'éditeur, lot L)."""
    ids = t.get('campagne', [])
    if not ids:
        return ''
    data = json.load(io.open(S + 'tools/data/bannieres_isinwheel.json', encoding='utf-8'))
    par_id = {b['s']: b for k, v in data.items() if not k.startswith('_') for b in v.values()}
    items = []
    for s in ids:
        b = par_id.get(s)
        if not b or not os.path.exists(S + 'img/bannieres/awin-%d.jpg' % s):
            continue
        items.append('<li><a href="https://www.awin1.com/cread.php?s=%d&amp;v=%d&amp;q=%d&amp;r=%d" target="_blank" rel="sponsored noopener" '
                     'data-marque="%s"><img src="/img/bannieres/awin-%d.jpg" width="%d" height="%d" alt="%s" loading="lazy"></a></li>'
                     % (s, b.get('v', marques()[marque]['awinmid']), b['q'], b.get('r', 3099440), marque, s, b['w'], b['h'], esc(b['alt'])))
    if len(items) % 2:
        items = items[:-1]
    if not items:
        return ''
    return ('<section class="mq-campagne" aria-labelledby="campagne-t"><h2 id="campagne-t">En ce moment chez %s</h2><ul>%s</ul></section>'
            % (esc(marques()[marque]['nom']), ''.join(items)))


def clients(marque, produits):
    """Photos de clients (relevé Judge.me), une par avis, alternées entre modèles ; chaque photo mène à la fiche du modèle.
    Par multiples de 6 (rangées pleines : 6 colonnes sur grand écran, 3 sur mobile)."""
    r = releve_marchand(marque)['modeles']
    files = []
    for p in produits:
        photos = [(a['photos'][0], a) for a in r.get(p['slug'], {}).get('avis', []) if a.get('photos')]
        if photos and r[p['slug']].get('nb_avis'):
            files.append((p, photos))
    choix, i = [], 0
    while len(choix) < 12 and any(files):
        for p, photos in files:
            if i < len(photos) and len(choix) < 12:
                choix.append((p, photos[i]))
        i += 1
        if i > 20:
            break
    choix = choix[:len(choix) - len(choix) % 6]
    if not choix:
        return ''
    tuiles = ''.join('<li><a href="%s#avis"><img src="%s" width="240" height="240" alt="Photo d’un client du modèle %s" loading="lazy" '
                     'referrerpolicy="no-referrer"><span>%s</span></a></li>'
                     % (url_fiche(p), esc(ph.replace('width=1024', 'width=240')), esc(p['nom']), esc(p['nom'].split(' ', 1)[-1]))
                     for p, (ph, a) in choix)
    return ('<section class="mq-clients" aria-labelledby="clients-t"><h2 id="clients-t">Ils roulent en %s</h2>'
            '<ul>%s</ul><p class="mq-note">Photos publiées par des clients sur %s, via Judge.me.</p></section>'
            % (esc(marques()[marque]['nom']), tuiles, esc(marques()[marque]['vendeur']['url'].split('//', 1)[1].split('/', 1)[0].replace('www.', ''))))


def videos(marque):
    """Quatre vidéos des modèles de la marque (js/videos.js, préfixe « marque-* »), celles en français d'abord."""
    return ('<section class="mq-videos fiche__videos" aria-labelledby="videos-t"><h2 id="videos-t">En vidéo</h2>'
            '<ul class="videos__grid videos__grid--4" role="list" data-videos="%s-*" data-max="4" style="--c: 4"></ul>'
            '<p class="fiche__videos-plus"><a href="/videos">Toutes les vidéos</a></p></section>'
            '<script src="/js/videos.js?v=%s" defer></script>' % (marque, VIDEOS_JS))


def conditions(marque):
    s = marques()[marque].get('service', [])
    if not s:
        return ''
    return ('<section class="mq-conditions" aria-labelledby="cond-t"><h2 id="cond-t" class="sr-only">Conditions du marchand</h2>'
            '<ul class="mq-conditions__liste">%s</ul></section>'
            % ''.join('<li><strong>%s</strong><span>%s</span></li>' % (typo(x['titre']), typo(x['texte'])) for x in s))
