# -*- coding: utf-8 -*-
import datetime
import aide  # noqa: F401
import catalogue as C
import composants as K

TOUS = {p['slug']: p for p in C.charger(publies_seulement=False)}


def test_badge_html():
    assert K.badge_mode(TOUS['agaru-smart']) == '<span class="badge-mode badge-mode--buy">Achat</span>'
    assert K.badge_mode(TOUS['circular-210-super']) == '<span class="badge-mode badge-mode--rent">Location</span>'
    assert K.badge_mode(TOUS['agaru-ultra']) == '<span class="badge-mode badge-mode--rent">Location ou achat</span>'


def test_valeur_spec():
    assert K.valeur_spec({'valeur': 20.7, 'unite': 'kg'}) == '20,7&nbsp;kg'
    assert K.valeur_spec({'valeur': 25, 'unite': 'km/h'}) == '25&nbsp;km/h'


def test_encadre_achat_seul_isinwheel():
    h = K.encadre_decision(TOUS['isinwheel-s9'])
    o = C.offre(TOUS['isinwheel-s9'])
    assert C.eur(o['achat']) in h and 'badge-mode--buy' in h
    assert 'Prix relevé le' in h and 'sur isinwheel.fr' in h
    assert 'notice-reg' in h and '30&nbsp;km/h' in h and 'voie publique' in h
    assert 'rel="sponsored noopener"' in h and 'data-marque="isinwheel"' in h
    for libelle in ('Vitesse maximale', 'Autonomie annoncée', 'Poids'):
        assert libelle in h


def test_encadre_location_seule_et_mixte():
    h = K.encadre_decision(TOUS['circular-210-super'])
    assert 'dès' in h and '/mois' in h and 'notice-reg' not in h and 'sur augment.eco' in h
    u = K.encadre_decision(TOUS['agaru-ultra'])
    o = C.offre(TOUS['agaru-ultra'])
    assert C.eur(o['achat']) in u and ('ou dès %s/mois en location' % C.eur(o['mensuel_min'])) in u


def test_encadre_sans_prix_barre():
    h = K.encadre_decision(TOUS['isinwheel-gt2'])
    for o in C.flux('isinwheel')['offres']['isinwheel-gt2']:
        if o.get('rrp'):
            assert C.eur(o['rrp']) not in h
    assert '<s>' not in h and '<del>' not in h


def test_carte_produit_augment():
    h = K.carte_produit(TOUS['agaru-ultra'])
    o = C.offre(TOUS['agaru-ultra'])
    assert h.startswith('<article class="carte">') and h.endswith('</article>')
    assert 'href="/trottinettes/agaru-ultra"' in h and 'awin1' not in h and 'sponsored' not in h
    assert 'badge-mode--rent' in h and 'carte__nom">' + TOUS['agaru-ultra']['nom'] in h
    assert C.eur(o['achat']) in h and ('ou dès %s/mois en location' % C.eur(o['mensuel_min'])) in h
    assert 'Prix relevé le' in h and '<p' not in h
    assert 'src="/img/agaru-profil-deplie-800.webp"' in h and 'loading="lazy"' in h
    assert 'alt="%s"' % TOUS['agaru-ultra']['nom'] in h and 'width="' in h and 'height="' in h
    assert 'referrerpolicy' not in h
    assert '<span class="carte__voir">Voir la fiche</span>' in h


def test_carte_produit_vers_la_fiche():
    for slug, p in TOUS.items():
        if not p.get('publie', True):
            continue
        h = K.carte_produit(p)
        assert 'class="carte__lien" href="%s"' % C.url_fiche(p) in h, slug
        assert '<span class="carte__voir">Voir la fiche</span>' in h, slug


def test_carte_produit_isinwheel():
    p = TOUS['isinwheel-gt2']
    h = K.carte_produit(p)
    assert 'href="/trottinettes/isinwheel-gt2"' in h and 'awin1' not in h
    assert 'src="%s"' % p['image'].replace('&', '&amp;') in h
    assert 'referrerpolicy="no-referrer"' in h and 'badge-mode--buy' in h
    assert 'width="%d" height="%d"' % (p['image_l'], p['image_h']) in h


def test_image_carte_echappe_et_dimensions_reelles():
    src, w, h = K.image_carte(TOUS['agaru-ultra'])
    assert src == '/img/agaru-profil-deplie-800.webp' and w == 800 and h > 0
    faux = dict(TOUS['isinwheel-s9'], image='https://x.test/a.png?v=1&w=2', nom='A & "B"')
    h = K.carte_produit(faux)
    assert 'src="https://x.test/a.png?v=1&amp;w=2"' in h and 'alt="A &amp; &quot;B&quot;"' in h


def test_cartes_alternatives():
    h = K.cartes_alternatives(['isinwheel-s9max', 'agaru-ultra'], TOUS)
    assert h.count('<article class="carte">') == 2 and 'À comparer aussi' in h
    assert h.index('/isinwheel-s9max') < h.index('/agaru-ultra')


def test_valeur_spec_texte():
    from composants import valeur_spec
    assert valeur_spec({'valeur': 'IPX5', 'unite': ''}) == 'IPX5'
    assert valeur_spec({'valeur': 11.3, 'unite': 'kg'}) == '11,3&nbsp;kg'


def test_typo():
    from composants import typo
    assert typo('Pour qui ? Les trajets : 10 km ; « ok » <b>') == 'Pour qui&nbsp;? Les trajets&nbsp;: 10&nbsp;km&nbsp;; «&nbsp;ok&nbsp;» &lt;b&gt;'
    assert typo('1 080 Wh, 700 g, 7 h 30, 35 %, 10 €, 25 km/h') == '1&nbsp;080&nbsp;Wh, 700&nbsp;g, 7&nbsp;h 30, 35&nbsp;%, 10&nbsp;€, 25&nbsp;km/h'


def test_fil_ariane_liens_selon_pages_existantes(tmp_path):
    from composants import fil_ariane
    from catalogue import charger
    p = {x['slug']: x for x in charger()}['isinwheel-s9']
    h = fil_ariane(p, str(tmp_path).replace(chr(92), '/') + '/')
    assert h.startswith('<nav class="art__crumbs" aria-label="Fil d’Ariane"><a href="/">Accueil</a>')
    assert '<span>Trottinettes</span>' in h and '<span>À acheter</span>' in h   # pages absentes : texte simple
    (tmp_path / 'trottinettes').mkdir()
    (tmp_path / 'trottinettes' / 'index.html').write_text('x')
    h = fil_ariane(p, str(tmp_path).replace(chr(92), '/') + '/')
    assert '<a href="/trottinettes">Trottinettes</a>' in h
    assert h.endswith('<span aria-current="page">isinwheel S9</span></nav>')


def test_fil_ariane_niveaux():
    from composants import niveaux_ariane
    from catalogue import charger
    P = {x['slug']: x for x in charger()}
    assert [n for n, _ in niveaux_ariane(P['circular-210-super'])] == ['Trottinettes', 'À louer']
    assert [n for n, _ in niveaux_ariane(P['agaru-ultra'])] == ['Trottinettes', 'À louer']   # location possible : à louer d'abord
    assert [n for n, _ in niveaux_ariane(P['isinwheel-gt2'])] == ['Trottinettes', 'À acheter']
    assert [n for n, _ in niveaux_ariane(P['e-scooter-360'])] == ['Scooters électriques']


def test_specs_fiche_seulement_sourcees():
    from composants import specs_fiche
    p = {'specs': {'vitesse_max': {'valeur': 25, 'unite': 'km/h'}, 'poids': {'valeur': 20, 'unite': 'kg'}}}
    h = specs_fiche(p)
    assert h.count('<div>') == 2 and 'Charge maximale' not in h


def test_fiche_technique_tableau():
    from composants import fiche_technique
    p = {'nom': 'X', 'specs': {'moteur': {'valeur': '350 W', 'unite': ''}, 'poids': {'valeur': 11.3, 'unite': 'kg'}}}
    h = fiche_technique(p)
    assert '<th scope="row">Moteur</th><td>350 W</td>' in h and '<th scope="row">Poids</th><td>11,3&nbsp;kg</td>' in h
