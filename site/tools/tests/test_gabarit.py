# -*- coding: utf-8 -*-
"""Gabarit page() : rendu Augment inchangé, paramètres marchand / date / image distante."""
import datetime, re, tempfile
import pytest
import aide
import catalogue
import entete
import pages_produits

REF_FICHES = aide.REF + 'fiches/'
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']


def _norm(t):
    """Versions ?v= neutralisées. L'en-tête (bandeau, logo, menu) aussi : depuis le lot C il vient de tools/entete.py
    et il est protégé par tests/test_entete.py (contenu du menu, rubrique active, même en-tête sur toutes les pages)."""
    t = entete.BLOC.sub('<!--EN-TETE-->', t.replace(chr(13) + chr(10), chr(10)))
    # Pied de page : depuis le lot C il vient de entete.pied() (liens catalogue et location Augment), protégé par
    # tests/test_entete.py (même pied de page sur toutes les pages)
    t = entete.PIED.sub('<!--PIED-->', t)
    t = t.replace('<link rel="preconnect" href="https://www.awin1.com">\n', '')
    t = t.replace(' title="Lien partenaire"', '')  # infobulle retirée au lot D (consigne de l'éditeur)
    # lot F : plus de flèche sur les boutons et liens, plus de date de relevé affichée (« Prix vérifiés le », sources)
    t = re.sub(r'[ ]*(?:<span class="arr" aria-hidden="true">|<span aria-hidden="true">)→</span>', '', t)
    t = re.sub(r'<span>Prix vérifiés le [^<]*</span>', '', t)
    t = re.sub(r' \(prix relevés le [0-9/]+\)', '', t)
    return re.sub(r'(main\.js|style\.css|article\.css)\?v=[0-9a-z]+', r'\1?v=X', t)


DECISION = re.compile(r'[ ]*<div class="wrap art__decision-wrap">.*?</aside></div>\n')
ALTS = re.compile(r'[ ]*<section class="art__alts".*?</section>\n')


FIL = re.compile(r'<nav class="art__crumbs" aria-label="Fil d’Ariane">.*?</nav>')
# Note « Le bouton vers … est un lien partenaire » sous les boutons : retirée au lot D (une seule mention, dans le pied de page)
NOTE = re.compile(r'[ ]*<p class="art__cta-note">.*?</p>\n')


BANNIERE = re.compile(r'\s*<div class="banniere banniere--[^"]+">.*?</div>', re.S)   # lot J : bannières AWIN, ajoutées volontairement


def _sans_ajouts(t):
    """Retire l'encadré de décision et les cartes alternatives (ajoutés au lot 3) et neutralise le fil d'Ariane
    (Accueil / Trottinettes ou Scooters électriques / modèle depuis le lot C, protégé par test_fil_ariane_des_avis).
    La note « lien partenaire » sous les boutons, retirée au lot D, est ignorée dans la référence."""
    return NOTE.sub('', FIL.sub('<!--FIL-->', ALTS.sub('', DECISION.sub('', t))))


def test_fiches_augment_inchangees():
    """Référence figée (tests/reference/fiches/) : hors encadré de décision et cartes alternatives, ajoutés
    volontairement au lot 3, le gabarit régénère les 4 fiches Augment à l'identique. Le reste de la fiche reste protégé.
    La date « Prix vérifiés le » de la référence n'est plus affichée depuis le lot F (neutralisée par _norm) ;
    la lecture de date_releve() reste couverte par test_date_prix."""
    with tempfile.TemporaryDirectory() as d:
        d = d.replace(chr(92), '/') + '/'
        for p in (pages_produits.ULTRA, pages_produits.S360, pages_produits.SMART, pages_produits.CIRCULAR):
            ref = aide.lire(REF_FICHES + p['fichier'])
            pages_produits.page(p, dossier=d)
            neuf = aide.lire(d + p['fichier'])
            assert DECISION.search(neuf) and ALTS.search(neuf), p['fichier']
            assert _norm(BANNIERE.sub('', _sans_ajouts(neuf))) == _norm(_sans_ajouts(ref)), p['fichier']


def _fiches():
    from fiches_isinwheel import publiees
    return [pages_produits.ULTRA, pages_produits.S360, pages_produits.SMART, pages_produits.CIRCULAR] + publiees()


def test_encadre_et_cartes_dans_chaque_fiche():
    with tempfile.TemporaryDirectory() as d:
        d = d.replace(chr(92), '/') + '/'
        for p in _fiches():
            pages_produits.page(p, dossier=d)
            h = aide.lire(d + p['fichier'])
            assert len(p['alternatives']) == 2 and p['slug'] not in p['alternatives'], p['fichier']
            assert h.count('class="decision"') == 1 and h.count('class="carte"') == 2, p['fichier']
            assert h.index('art__decision-wrap') < h.index('art__hero'), p['fichier']
            assert h.index('class="art__alts"') < h.index('art__cta'), p['fichier']
            assert h.index('class="decision"') < h.index('class="art__alts"'), p['fichier']
            # aucune carte ne pointe vers sa propre fiche
            alts = ALTS.search(h).group(0)
            assert 'href="/%s"' % p['fichier'][:-5] not in alts, p['fichier']
            assert len(re.findall(r'class="carte__lien" href="/', alts)) == 2, p['fichier']
            # le bouton de l'encadré ajoute exactement un lien partenaire
            dec = DECISION.search(h).group(0)
            assert dec.count('rel="sponsored noopener"') == 1 and 'data-produit="' in dec, p['fichier']
            assert 'AggregateRating' not in h, p['fichier']


def test_un_lien_partenaire_de_plus():
    """Chaque fiche compte un lien partenaire de plus que sans encadré : celui du bouton de l'encadré."""
    with tempfile.TemporaryDirectory() as d:
        d = d.replace(chr(92), '/') + '/'
        for p in _fiches():
            pages_produits.page(p, dossier=d)
            h = aide.lire(d + p['fichier'])
            assert h.count('awin1') - _sans_ajouts(h).count('awin1') == 1, p['fichier']


def test_date_prix():
    cat = catalogue.charger()
    aug = next(p for p in cat if p['source_prix']['type'] == 'tracker-augment')
    assert catalogue.date_prix(aug) == catalogue.date_releve()
    fake = {'source_prix': {'type': 'awin-flux'}, 'marque': 'x', 'slug': 'm'}
    flux = {'offres': {'m': [{'prix': 60000, 'url_affiliee': 'u1', 'vu_le': '2026-12-10'},
                             {'prix': 50000, 'url_affiliee': 'u2', 'vu_le': '2026-12-16'}]}}
    assert catalogue.date_prix(fake, flux_marque=flux) == datetime.date(2026, 12, 16)


def test_date_prix_sans_offre():
    """Modèle absent du flux : pas de date (la ligne « Prix relevé le » est omise). Offre présente mais non datée : erreur."""
    fake = {'source_prix': {'type': 'awin-flux'}, 'marque': 'x', 'slug': 'm'}
    assert catalogue.date_prix(fake, flux_marque={'offres': {}}) is None
    with pytest.raises(ValueError):
        catalogue.date_prix(fake, flux_marque={'offres': {'m': [{'prix': 1, 'url_affiliee': 'u', 'vu_le': None}]}})


def test_page_parametree():
    p = dict(pages_produits.ULTRA, fichier='fiche-test.html', marchand='isinwheel.fr', date_prix=datetime.date(2026, 12, 16),
             hero_distant=('https://cdn.example/x.jpg?v=1&w=800', 1000, 1000, 'Alt'))
    with tempfile.TemporaryDirectory() as d:
        pages_produits.page(p, dossier=d.replace(chr(92), '/') + '/')
        h = open(d + '/fiche-test.html', encoding='utf-8').read()
    assert 'Prix vérifiés le' not in h and '16 décembre 2026' not in h.split('<main', 1)[1]     # date non affichée (lot F)
    assert 'lien partenaire' not in h.lower().replace('title="lien partenaire"', '') and 'financé' not in h
    assert 'le prix affiché sur isinwheel.fr au moment de la commande fait foi' in h
    assert '<img src="https://cdn.example/x.jpg?v=1&amp;w=800" width="1000" height="1000"' in h
    assert 'srcset' not in h.split('art__hero', 1)[1].split('</figure>', 1)[0]


def test_avis_renvoie_vers_la_fiche():
    """Chaque avis commence son bloc de décision par un lien vers la fiche, et aucun titre ne dit « fiche technique »."""
    with tempfile.TemporaryDirectory() as d:
        d = d.replace(chr(92), '/') + '/'
        for p in _fiches():
            pages_produits.page(p, dossier=d)
            h = aide.lire(d + p['fichier'])
            fiche = catalogue.url_fiche(pages_produits.TOUS[p['slug']])
            attendu = '<div class="wrap art__decision-wrap"><a class="art__vers-fiche" href="%s">' % fiche
            assert attendu in h, p['fichier']
            titre = re.search(r'<title>(.*?)</title>', h).group(1)
            assert 'fiche technique' not in titre.lower(), (p['fichier'], titre)
