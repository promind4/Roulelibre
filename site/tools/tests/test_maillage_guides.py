# -*- coding: utf-8 -*-
"""Maillage des guides Conseils vers les fiches : lien à la première mention d'un modèle publié (hors titres et tableaux),
bouton « Voir la fiche » à côté d'un bouton marchand propre à un modèle, bloc final « Modèles du catalogue » (2 à 3 cartes)."""
import re
import aide
from catalogue import charger, url_fiche
from articles_contenu import ARTICLES
import composants as K

PUBLIES = charger()
PAR_SLUG = {p['slug']: p for p in PUBLIES}


def _texte_liable(corps):
    """Texte des paragraphes et listes, sans titres, tableaux ni liens existants (calcul indépendant de composants)."""
    t = re.sub(r'<(h[1-6]|table|caption|a)\b.*?</\1>', ' ', corps, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t).replace('&nbsp;', ' '))


def _cites(corps):
    t = _texte_liable(corps)
    return [p for p in PUBLIES if re.search(r'(?<![\w-])%s(?![\w-])' % re.escape(p['nom']), t)]


def test_chaque_modele_cite_est_lie_a_sa_fiche_une_seule_fois():
    au_moins_un = False
    for a in ARTICLES:
        lie = K.lier_modeles(a['corps'], PUBLIES)
        for p in _cites(a['corps']):
            au_moins_un = True
            assert lie.count('href="%s"' % url_fiche(p)) == 1, (a['slug'], p['slug'])
    assert au_moins_un


def test_titres_inchanges_et_texte_visible_identique():
    for a in ARTICLES:
        lie = K.lier_modeles(a['corps'], PUBLIES)
        assert re.findall(r'<h[1-6]\b.*?</h[1-6]>', lie, re.S) == re.findall(r'<h[1-6]\b.*?</h[1-6]>', a['corps'], re.S), a['slug']
        assert re.sub(r'<[^>]+>', '', lie) == re.sub(r'<[^>]+>', '', a['corps']), a['slug']


def test_lien_insere_dans_un_paragraphe():
    corps = '<h2 id="x">Agaru Ultra</h2><table><tr><th>Agaru Ultra</th></tr></table><p>La <strong>Agaru Ultra</strong> et l’Agaru Ultra.</p>'
    lie = K.lier_modeles(corps, PUBLIES)
    assert lie == ('<h2 id="x">Agaru Ultra</h2><table><tr><th>Agaru Ultra</th></tr></table>'
                   '<p>La <strong><a href="/trottinettes/agaru-ultra">Agaru Ultra</a></strong> et l’Agaru Ultra.</p>')


def test_lien_existant_vers_la_page_avis_redirige_vers_la_fiche():
    corps = '<p>Voyez <a href="/agaru-smart">Agaru Smart</a>, puis l’Agaru Smart.</p>'
    assert K.lier_modeles(corps, PUBLIES) == '<p>Voyez <a href="/trottinettes/agaru-smart">Agaru Smart</a>, puis l’Agaru Smart.</p>'


def test_choix_des_cartes():
    for a in ARTICLES:
        choix = K.modeles_du_guide(a, PUBLIES)
        assert 2 <= len(choix) <= 3, a['slug']
        assert len({p['slug'] for p in choix}) == len(choix), a['slug']
        cites = [p['slug'] for p in K.modeles_cites(a['corps'], PUBLIES)]
        assert set(cites[:3]) <= {p['slug'] for p in choix}, a['slug']
    duel = next(a for a in ARTICLES if a['slug'] == 'agaru-smart-ou-agaru-ultra-difference')
    assert [p['slug'] for p in K.modeles_du_guide(duel, PUBLIES)][:2] == ['agaru-smart', 'agaru-ultra']
    scooter = next(a for a in ARTICLES if a['slug'] == 'scooter-electrique-pliable-45-km-h')
    assert K.modeles_du_guide(scooter, PUBLIES)[0]['slug'] == 'e-scooter-360'
    sans_citation = {'slug': 'x', 'corps': '<p>Rien.</p>'}
    choix = K.modeles_du_guide(sans_citation, PUBLIES)
    assert len(choix) == 3 and all(p['categorie'] == 'trottinette' and p.get('usage') == 'urbaine' for p in choix)
    assert len({p['marque'] for p in choix}) > 1          # plusieurs marques quand le guide n'en cite aucune


def test_bouton_fiche_a_cote_du_bouton_marchand():
    from articles_contenu import ULTRA, lien_partenaire
    boutons = K.boutons_avec_fiche(['<a class="btn btn--primary" href="../configurateur.html">Simuler</a>',
                                    lien_partenaire(ULTRA, 'Voir l’Agaru Ultra sur augment.eco')], PUBLIES)
    assert len(boutons) == 3 and 'href="/trottinettes/agaru-ultra"' in boutons[1] and 'Voir la fiche' in boutons[1]
    assert K.boutons_avec_fiche(['<a class="btn" href="../comparateur.html">x</a>'], PUBLIES) == ['<a class="btn" href="../comparateur.html">x</a>']


def test_pages_generees():
    aide.run('build_articles.py')
    for a in ARTICLES:
        h = aide.lire(aide.SITE + 'conseils/%s.html' % a['slug'])
        bloc = re.search(r'<section class="art__alts"[^>]*><h2 id="cat-art">Modèles du catalogue</h2>.*?</section>', h, re.S)
        assert bloc, a['slug']
        assert 2 <= bloc.group(0).count('<article class="carte">') <= 3, a['slug']
        assert not re.search(r'partenaire|affiliation', bloc.group(0), re.I), a['slug']
        corps = h.split('<div class="art__body">', 1)[1].split('<section class="art__cta"', 1)[0]
        for p in _cites(a['corps']):
            assert 'href="%s"' % url_fiche(p) in corps, (a['slug'], p['slug'])
