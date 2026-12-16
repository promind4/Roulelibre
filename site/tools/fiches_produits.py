# -*- coding: utf-8 -*-
"""Fiches produits courtes, une par modèle publié du catalogue : /trottinettes/<slug>, /scooters-electriques/<slug>.
    python tools/fiches_produits.py      (après pages_produits.py, avant build_articles.py et set_domain.py)
L'essentiel d'abord (prix daté, 5 caractéristiques, bouton marchand) ; le détail se lit dans l'avis ou chez le marchand.
Toutes les données viennent du catalogue et des relevés : rien n'est écrit ici."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, chemin_fiche, url_avis, offre, date_prix, lien_partenaire, marques
from composants import (badge_mode, prix_html, date_fr, domaine, cartes_alternatives, image_carte, typo, fil_ariane,
                        specs_fiche, fiche_technique, valeur_spec, ALERTE)
from liens import absolutise
from versions import remplacer_versions

TYPES = {'trottinette': 'Trottinette électrique', 'scooter': 'Scooter électrique pliable'}
ACCORDS = {'trottinette': ('Idéale', 'adaptée'), 'scooter': ('Idéal', 'adapté')}  # « Pour qui ? » : la trottinette, le scooter
TOUS = {p['slug']: p for p in charger(publies_seulement=False)}


def esc(s):
    return html.escape(s, quote=True)


def gabarit():
    src = io.open(S + 'mentions-legales.html', encoding='utf-8').read()
    head, rest = src.split('<main id="contenu">', 1)
    foot = rest.split('</main>', 1)[1]
    head = head.replace('css/legal.css', 'css/article.css').replace(' aria-current="page"', '')
    head = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', remplacer_versions(head), flags=re.S)
    head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', head, count=1)
    return absolutise(head, '/'), absolutise(foot, '/')


def titre_et_description(p, o):
    prix = re.sub(r'<[^>]+>', '', prix_html(p, o)).replace('&nbsp;', ' ').strip()
    titre = '%s %s : prix et caractéristiques' % (TYPES[p['categorie']], p['nom'])
    desc = '%s : %s. %s Prix relevé le %s.' % (p['nom'], prix, p['description'], date_fr(date_prix(p)))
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


def fiche(p, dossier=S):
    head, foot = gabarit()
    o = offre(p)
    titre, desc = titre_et_description(p, o)
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(titre), head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % esc(desc), head, count=1)
    mq = marques()[p['marque']]
    simulateur = ('<p class="fiche__simu"><a href="/configurateur">Simuler sa location selon la durée et l’acompte</a></p>'
                  if p['marque'] == 'augment' and 'location' in p['modes'] else '')
    alerte = ''
    if 'vitesse_debridee' in p['specs']:
        alerte = ('<p class="notice-reg">%sDébridable jusqu’à %s&nbsp;: au-delà de 25&nbsp;km/h, interdit sur la voie publique.</p>'
                  % (ALERTE, valeur_spec(p['specs']['vitesse_debridee'])))
    faq = ''.join('<details class="hfaq__item"><summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary><p class="hfaq__a">%s</p></details>'
                  % (typo(q), typo(r)) for q, r in p['faq'])
    main = '''<main id="contenu">
  <article class="fiche">
    <div class="wrap">
      %(fil)s
      <div class="fiche__top">
        <figure class="fiche__img">%(img)s</figure>
        <div class="fiche__infos">
          <p class="eyebrow">%(type)s · %(marque)s</p>
          <h1>%(nom)s</h1>
          <div class="fiche__mode">%(badge)s<span class="fiche__date">Prix relevé le %(date)s sur %(domaine)s</span></div>
          %(prix)s
          %(simu)s
          <ul class="fiche__forts">%(forts)s</ul>
          %(specs)s
          %(alerte)s
          <div class="fiche__cta">%(bouton)s<p class="fiche__note">Lien partenaire&nbsp;: <a href="/a-propos#financement">comment le site est financé</a>. Le prix affiché par %(domaine)s au moment de la commande fait foi.</p></div>
        </div>
      </div>
      <section class="fiche__bloc" aria-labelledby="pourqui-t">
        <h2 id="pourqui-t">Pour qui&nbsp;?</h2>
        <div class="fiche__pourqui">
          <div><h3>%(ideal)s si</h3><ul class="fiche__oui">%(oui)s</ul></div>
          <div><h3>Moins %(adapte)s si</h3><ul class="fiche__non">%(non)s</ul></div>
        </div>
      </section>
      <section class="fiche__bloc" aria-labelledby="tech-t">
        <h2 id="tech-t">Fiche technique complète</h2>
        <details class="fiche__tech"><summary>Afficher toutes les caractéristiques</summary>%(tech)s</details>
      </section>
      <p class="fiche__avis"><a class="btn btn--ghost" href="%(avis)s">Lire notre avis détaillé <span class="arr" aria-hidden="true">→</span></a></p>
      %(alts)s
      <section class="art__faq fiche__bloc" aria-labelledby="faq-t"><h2 id="faq-t">Questions fréquentes</h2>%(faq)s</section>
    </div>
  </article>
</main>''' % dict(
        fil=fil_ariane(p, dossier), ideal=ACCORDS[p['categorie']][0], adapte=ACCORDS[p['categorie']][1], img=image_principale(p), type=TYPES[p['categorie']], marque=esc(mq['nom']), nom=esc(p['nom']),
        badge=badge_mode(p), date=date_fr(date_prix(p)), domaine=domaine(p), prix=prix_html(p, o).replace('decision__prix', 'fiche__prix'),
        simu=simulateur, forts=''.join('<li>%s</li>' % typo(t) for t in p['points_forts']), specs=specs_fiche(p), alerte=alerte,
        bouton=lien_partenaire(p, 'Voir l’offre sur %s' % domaine(p)),
        oui=''.join('<li>%s</li>' % typo(t) for t in p['pour_qui']),
        non=''.join('<li>%s</li>' % typo(t) for t in p['moins_adapte']), tech=fiche_technique(p), avis=url_avis(p),
        alts=cartes_alternatives(p['alternatives'], TOUS), faq=faq)
    chemin = dossier + chemin_fiche(p)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    io.open(chemin, 'w', encoding='utf-8', newline='').write(head + absolutise(main, '/') + foot)
    print(chemin_fiche(p), 'ok')


if __name__ == '__main__':
    for p in charger():
        fiche(p)
