# -*- coding: utf-8 -*-
"""Pages de catégories et page de marque, générées depuis le catalogue :
    /trottinettes (catalogue + tableau comparatif toutes marques), /trottinettes/a-louer, /a-acheter, /urbaines, /tout-terrain,
    /scooters-electriques, /marques/isinwheel.
    python tools/categories.py      (après pages_produits.py, avant fiches_produits.py : les fils d'Ariane des fiches lient les catégories)
Textes : textes_structure.py (bruts, typographie par composants.typo). Produits, prix et caractéristiques : catalogue et relevés.
Une catégorie sans produit n'est pas générée."""
import io, os, re, sys, html

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
sys.path.insert(0, S + 'tools')
from catalogue import charger, offre, date_prix, lien_partenaire, marques, url_fiche, url_avis
from composants import badge_mode, prix_html, carte_produit, typo, valeur_spec, date_fr, url_page, ALERTE
from gabarit import gabarit, ecrire
from textes_structure import CATEGORIES, ISINWHEEL

ISIN = 'marques/isinwheel.html'
# (chemin, libellé court : pastille et fil d'Ariane, filtre)
PAGES = [
    ('trottinettes/index.html', 'Toutes', lambda p: p['categorie'] == 'trottinette'),
    ('trottinettes/a-louer.html', 'À louer', lambda p: p['categorie'] == 'trottinette' and 'location' in p['modes']),
    ('trottinettes/a-acheter.html', 'À acheter', lambda p: p['categorie'] == 'trottinette' and 'achat' in p['modes']),
    ('trottinettes/urbaines.html', 'Urbaines', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'urbaine'),
    ('trottinettes/tout-terrain.html', 'Tout-terrain', lambda p: p['categorie'] == 'trottinette' and p['usage'] == 'tout-terrain'),
    ('scooters-electriques/index.html', 'Scooters électriques', lambda p: p['categorie'] == 'scooter'),
    (ISIN, 'isinwheel', lambda p: p['marque'] == 'isinwheel'),
]
GROUPES = (('urbaine', 'Urbaines'), ('tout-terrain', 'Tout-terrain'))      # cartes de /trottinettes
REG = 'conseils/trottinette-electrique-assurance-reglementation.html'
GUIDES = {
    'trottinettes/index.html': [REG],
    'trottinettes/a-louer.html': ['conseils/louer-ou-acheter-trottinette-electrique.html', REG],
    'trottinettes/a-acheter.html': ['conseils/louer-ou-acheter-trottinette-electrique.html', REG],
    'trottinettes/urbaines.html': [REG],
    'trottinettes/tout-terrain.html': [REG],
    'scooters-electriques/index.html': ['conseils/scooter-electrique-pliable-45-km-h.html',
                                        'conseils/trottinette-ou-scooter-electrique-choisir.html', REG],
    ISIN: [REG],
}
# Liens posés dans le texte d'aide au choix là où il renvoie à une autre page :
# (passage exact du texte, ancre du lien dans ce passage, page visée)
LIENS_TEXTE = {
    'trottinettes/index.html': [('notre page sur les trottinettes urbaines', 'notre page sur les trottinettes urbaines', 'trottinettes/urbaines.html'),
                                ('une trottinette tout-terrain a', 'une trottinette tout-terrain', 'trottinettes/tout-terrain.html')],
    'trottinettes/tout-terrain.html': [('une trottinette urbaine sera', 'une trottinette urbaine', 'trottinettes/urbaines.html')],
    'trottinettes/a-louer.html': [('le forfait mobilités durables', 'le forfait mobilités durables', 'conseils/forfait-mobilites-durables-trottinette-electrique.html')],
    'trottinettes/a-acheter.html': [('le paiement en plusieurs fois', 'le paiement en plusieurs fois', 'conseils/trottinette-electrique-loa-leasing-paiement-plusieurs-fois.html')],
}
COLONNES = (('vitesse_max', 'Vitesse'), ('autonomie', 'Autonomie'), ('poids', 'Poids'), ('garantie', 'Garantie'))
SEP = '<span aria-hidden="true">/</span>'


def esc(s):
    return html.escape(s, quote=True)


def cle(chemin):
    """Clé de textes_structure.CATEGORIES : 'trottinettes/index.html' -> 'trottinettes', 'trottinettes/a-louer.html' -> 'a-louer'."""
    return url_page(chemin).rsplit('/', 1)[1]


def textes(chemin):
    return ISINWHEEL if chemin == ISIN else CATEGORIES[cle(chemin)]


def fil(chemin, libelle):
    morceaux = ['<a href="/">Accueil</a>']
    if chemin.startswith('trottinettes/') and chemin != 'trottinettes/index.html':
        morceaux += ['<a href="/trottinettes">Trottinettes</a>', '<span aria-current="page">%s</span>' % esc(libelle)]
    else:
        morceaux.append('<span aria-current="page">%s</span>' % esc({'trottinettes/index.html': 'Trottinettes'}.get(chemin, libelle)))
    return '<nav class="art__crumbs" aria-label="Fil d’Ariane">%s</nav>' % SEP.join(morceaux)


def eyebrow(chemin, libelle):
    if chemin == ISIN:
        return 'Marque'
    if chemin in ('trottinettes/index.html', 'scooters-electriques/index.html'):
        return 'Catalogue'
    return 'Trottinettes · %s' % esc(libelle)


def filtres(chemin, generees):
    liens = ''.join('<li><a href="%s"%s>%s</a></li>' % (url_page(c), ' aria-current="page"' if c == chemin else '', esc(lib))
                    for c, lib, _ in PAGES if c != ISIN and c in generees)
    return '<nav class="cat__filtres" aria-label="Filtrer le catalogue"><ul>%s</ul></nav>' % liens


def periode_prix(produits):
    jours = sorted({date_prix(p) for p in produits})
    if len(jours) == 1:
        return 'Prix relevés le %s' % date_fr(jours[0])
    return 'Prix relevés entre le %s et le %s' % (date_fr(jours[0]), date_fr(jours[-1]))


def tableau(produits):
    """Comparatif toutes marques : une ligne par modèle publié ; « — » quand le catalogue n'a pas la donnée."""
    tete = ''.join('<th scope="col">%s</th>' % t for t in ('Modèle', 'Formule', 'Prix') + tuple(l for _, l in COLONNES))
    lignes = []
    for p in produits:
        prix = prix_html(p, offre(p)).replace('<p class="decision__prix">', '<span class="cat__prix">').replace('</p>', '</span>')
        cases = ''.join('<td>%s</td>' % (valeur_spec(p['specs'][k]) if k in p.get('specs', {}) else '—') for k, _ in COLONNES)
        lignes.append('<tr>\n            <th scope="row"><a href="%s">%s</a></th><td>%s</td><td>%s</td>%s</tr>'
                      % (url_fiche(p), esc(p['nom']), badge_mode(p), prix, cases))
    return ('''<section class="cat__bloc" aria-labelledby="comparatif-t">
        <h2 id="comparatif-t">Le comparatif</h2>
        <div class="art-table-wrap"><table class="art-table cat__table">
          <caption>%s sur les sites des marchands ; caractéristiques annoncées par les fabricants. « —&nbsp;» : donnée absente de notre catalogue.</caption>
          <thead><tr>%s</tr></thead>
          <tbody>
          %s
          </tbody>
        </table></div>
      </section>''' % (periode_prix(produits), tete, '\n          '.join(lignes)))


def grille(produits):
    return '<div class="cat__grille">%s</div>' % ''.join(carte_produit(p) for p in produits)


def cartes(chemin, produits):
    if chemin == 'trottinettes/index.html':
        blocs = ['<section class="cat__bloc" aria-labelledby="g-%s"><h2 id="g-%s">%s</h2>%s</section>' % (u, u, lib, grille(g))
                 for u, lib in GROUPES for g in [[p for p in produits if p['usage'] == u]] if g]
        return '\n      '.join(blocs)
    return '<section class="cat__bloc" aria-label="Modèles">%s</section>' % grille(produits)


def encart_scooters(generees):
    if 'scooters-electriques/index.html' not in generees:
        return ''
    t = CATEGORIES['scooters-electriques']
    return ('<aside class="cat__encart" aria-labelledby="scoot-t"><div><h2 id="scoot-t">%s</h2><p>%s</p></div>'
            '<a class="btn btn--ghost" href="/scooters-electriques">Voir les scooters électriques <span class="arr" aria-hidden="true">→</span></a></aside>'
            % (typo(t['h1']), typo(t['chapo'])))


def texte(chemin, generees):
    paras = [typo(t) for t in textes(chemin)['texte']]
    for passage, ancre, cible in LIENS_TEXTE.get(chemin, []):
        if cible not in generees and not os.path.exists(S + cible):
            continue
        passage, ancre = typo(passage), typo(ancre)
        i = next((i for i, t in enumerate(paras) if passage in t), None)
        if i is None:
            raise ValueError('passage « %s » introuvable dans le texte de %s' % (passage, chemin))
        paras[i] = paras[i].replace(passage, passage.replace(ancre, '<a href="%s">%s</a>' % (url_page(cible), ancre), 1), 1)
    titre = 'Ce que nous savons de la marque' if chemin == ISIN else 'Comment choisir'
    return ('<section class="cat__bloc cat__texte" aria-labelledby="choix-t"><h2 id="choix-t">%s</h2>%s</section>'
            % (titre, ''.join('<p>%s</p>' % t for t in paras)))


def faq(chemin):
    return ('<section class="art__faq cat__bloc" aria-labelledby="faq-t"><h2 id="faq-t">Questions fréquentes</h2>%s</section>'
            % ''.join('<details class="hfaq__item"><summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary>'
                      '<p class="hfaq__a">%s</p></details>' % (typo(q), typo(r)) for q, r in textes(chemin)['faq']))


def titre_guide(chemin):
    src = io.open(S + chemin, encoding='utf-8').read()
    return typo(html.unescape(re.search(r'<title>(.*?)</title>', src, re.S).group(1).strip()))


def voir_aussi(chemin, produits):
    liens = [(url_page(g), titre_guide(g)) for g in GUIDES[chemin]]
    if chemin == ISIN:
        liens = [(url_avis(p), 'Notre avis : %s' % esc(p['nom'])) for p in produits] + liens
    return ('<section class="cat__bloc cat__voir" aria-labelledby="voir-t"><h2 id="voir-t">Voir aussi</h2><ul>%s</ul></section>'
            % ''.join('<li><a href="%s">%s</a></li>' % l for l in liens))


def entete_marque():
    """Avertissement de bridage et bouton secondaire vers la racine du marchand (lien partenaire)."""
    mq = marques()['isinwheel']
    racine = {'marque': 'isinwheel', 'slug': 'isinwheel', 'url_marchand': mq['vendeur']['url']}
    return ('<p class="notice-reg">%sLes modèles isinwheel présentés ici sont bridés à 25&nbsp;km/h. '
            'Débridés, ils deviennent interdits sur la voie publique.</p>'
            '<div class="cat__marque">%s<p class="cat__note">Lien partenaire&nbsp;: <a href="/a-propos#financement">comment le site est financé</a>.</p></div>'
            % (ALERTE, lien_partenaire(racine, 'Voir isinwheel.fr', classe='btn btn--ghost')))


def page(chemin, libelle, produits, generees, tous, dossier=S):
    t = textes(chemin)
    head, foot = gabarit(chemin, t['titre'], t['chapo'])
    blocs = [filtres(chemin, generees) if chemin != ISIN else '']
    if chemin == 'trottinettes/index.html':
        blocs.append(tableau(tous))
    blocs.append(cartes(chemin, produits))
    if chemin == 'trottinettes/index.html':
        blocs.append(encart_scooters(generees))
    blocs += [texte(chemin, generees), faq(chemin), voir_aussi(chemin, produits)]
    main = '''<main id="contenu">
  <article class="cat">
    <div class="wrap">
      %(fil)s
      <header class="cat__head">
        <p class="eyebrow">%(eyebrow)s</p>
        <h1>%(h1)s</h1>
        <p class="art__chapo">%(chapo)s</p>
        %(marque)s
      </header>
      %(blocs)s
    </div>
  </article>
</main>''' % dict(fil=fil(chemin, libelle), eyebrow=eyebrow(chemin, libelle), h1=typo(t['h1']), chapo=typo(t['chapo']),
                  marque=entete_marque() if chemin == ISIN else '', blocs='\n      '.join(b for b in blocs if b))
    ecrire(dossier, chemin, head, main, foot)


def generer(dossier=S):
    tous = charger()
    contenu = [(c, lib, [p for p in tous if f(p)]) for c, lib, f in PAGES]
    generees = {c for c, _, prods in contenu if prods}
    for c, lib, prods in contenu:
        if prods:
            page(c, lib, prods, generees, tous, dossier)
        else:
            print(c, 'vide : non générée')
    return generees


if __name__ == '__main__':
    generer()
