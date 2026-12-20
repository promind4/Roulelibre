# -*- coding: utf-8 -*-
import re
import datetime
import aide  # noqa: F401
import catalogue as C
import composants as K

TOUS = {p['slug']: p for p in C.charger(publies_seulement=False)}


def test_badge_html_location_augment_seulement():
    """Plus de pastille « Achat » : la pastille de location ne concerne que les modèles Augment qui se louent."""
    assert K.badge_mode(TOUS['agaru-smart']) == ''
    assert K.badge_mode(TOUS['isinwheel-s9']) == ''
    assert K.badge_mode(TOUS['circular-210-super']) == '<span class="badge-mode badge-mode--rent">Location</span>'
    assert K.badge_mode(TOUS['agaru-ultra']) == '<span class="badge-mode badge-mode--rent">Location ou achat</span>'
    assert K.badge_mode(dict(TOUS['isinwheel-s9'], modes=['achat', 'location'])) == ''


def test_prix_absent_du_flux():
    """Lot G : un modèle absent du flux AWIN prend le prix du relevé de la fiche marchand (« dès » s'il a plusieurs versions) ;
    sans flux ni relevé, aucun texte à la place du prix."""
    p = TOUS['isinwheel-k6']
    assert C.offre(p, flux_marque={'offres': {}}) is None
    assert K.prix_html(p, None) == '<p class="decision__prix"></p>'
    o = C.offre(p)
    r = C.releve_marchand('isinwheel')
    assert o['achat'] == r['modeles']['isinwheel-k6']['prix'] and o['url'] is None and o['vu_le'] == r['vu_le']
    assert o['des'] and 'dès' in K.prix_html(p, o)
    h = K.carte_produit(p)
    assert 'Voir le prix' not in h and 'Prix relevé le' not in h and '€' in h


def test_ligne_voie_privee_au_dela_de_25():
    gt4 = K.specs_fiche(TOUS['isinwheel-gt4'])
    assert gt4.count('Usage sur voie privée en France') == 1
    assert gt4.index('Vitesse maximale') < gt4.index('Usage sur voie privée en France') < gt4.index('Autonomie')
    for slug in ('isinwheel-s9', 'agaru-ultra', 'isinwheel-mini', 'isinwheel-a14', 'e-scooter-360'):
        assert 'voie privée' not in K.specs_fiche(TOUS[slug]), slug        # bridée à 25, enfant ou scooter homologué
    velo = dict(TOUS['isinwheel-m60'], specs=dict(TOUS['isinwheel-m60']['specs'], vitesse_max={'valeur': 45, 'unite': 'km/h'}))
    assert 'Usage sur voie privée en France' in K.specs_fiche(velo)


def test_alerte_debridage_seulement_pour_les_bridees():
    assert 'notice-reg' in K.alerte_vitesse(TOUS['isinwheel-s9']) and '30&nbsp;km/h' in K.alerte_vitesse(TOUS['isinwheel-s9'])
    for slug in ('isinwheel-gt4', 'agaru-ultra', 'isinwheel-mini'):
        assert K.alerte_vitesse(TOUS[slug]) == '', slug


def test_age_minimal_des_enfants():
    h = K.specs_fiche(TOUS['isinwheel-mini'])
    assert '<dt>Âge minimal</dt><dd>3&nbsp;ans</dd>' in h
    assert 'Âge minimal' not in K.specs_fiche(TOUS['isinwheel-s9'])


def test_valeur_spec():
    assert K.valeur_spec({'valeur': 20.7, 'unite': 'kg'}) == '20,7&nbsp;kg'
    assert K.valeur_spec({'valeur': 25, 'unite': 'km/h'}) == '25&nbsp;km/h'


def test_encadre_achat_seul_isinwheel():
    h = K.encadre_decision(TOUS['isinwheel-s9'])
    o = C.offre(TOUS['isinwheel-s9'])
    assert C.eur(o['achat']) in h and 'badge-mode' not in h
    assert 'Prix relevé' not in h and 'decision__date' not in h            # date du relevé non affichée (lot F)
    assert 'notice-reg' in h and '30&nbsp;km/h' in h and 'voie publique' in h
    assert 'rel="sponsored noopener"' in h and 'data-marque="isinwheel"' in h
    for libelle in ('Vitesse maximale', 'Autonomie annoncée', 'Poids'):
        assert libelle in h


def test_encadre_location_seule_et_mixte():
    h = K.encadre_decision(TOUS['circular-210-super'])
    assert 'dès' in h and '/mois' in h and 'notice-reg' not in h and '>Voir l’offre</a>' in h          # lot H : « Voir l’offre » tout court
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
    assert 'badge-mode' not in h and 'carte__nom">' + TOUS['agaru-ultra']['nom'] in h
    assert 'carte__marque">isinwheel</span><span class="carte__nom">GT2<' in K.carte_produit(TOUS['isinwheel-gt2'])   # marque non répétée
    assert C.eur(o['achat']) in h and ('ou dès %s/mois en location' % C.eur(o['mensuel_min'])) in h
    assert 'Prix relevé' not in h and 'carte__date' not in h and '<p' not in h      # date non affichée (lot F)
    assert '→' not in h and 'class="arr"' not in h
    assert 'src="/img/agaru-profil-deplie-800.webp"' in h and 'loading="lazy"' in h
    assert 'alt="%s"' % TOUS['agaru-ultra']['nom'] in h and 'width="' in h and 'height="' in h
    assert 'referrerpolicy' not in h
    assert '<span class="carte__marque">Augment</span>' in h and 'carte__voir' not in h      # lot L : marque, nom, prix


def test_carte_photo_d_ambiance_en_plein_cadre():
    """Photo d'ambiance locale : cadre « photo » ; détourages : cadre produit. Lot G : la Circular 210 Super a une image détourée,
    sa photo d'ambiance passe dans la galerie de la fiche."""
    amb = dict(TOUS['circular-210-super'], image='circular-210-super.webp')
    assert K.est_photo(amb) and 'carte__img carte__img--photo' in K.carte_produit(amb)
    for slug in ('agaru-ultra', 'e-scooter-360', 'isinwheel-gt2', 'circular-210-super'):
        assert not K.est_photo(TOUS[slug]) and 'carte__img--photo' not in K.carte_produit(TOUS[slug]), slug


def test_carte_produit_vers_la_fiche():
    for slug, p in TOUS.items():
        if not p.get('publie', True):
            continue
        h = K.carte_produit(p)
        assert 'class="carte__lien" href="%s"' % C.url_fiche(p) in h, slug
        assert '<span class="carte__marque">%s</span>' % C.marques()[p['marque']]['nom'] in h, slug


def test_carte_produit_isinwheel():
    p = TOUS['isinwheel-gt2']
    h = K.carte_produit(p)
    assert 'href="/trottinettes/isinwheel-gt2"' in h and 'awin1' not in h
    assert 'src="/img/produits/isinwheel-gt2-800.webp"' in h
    assert 'referrerpolicy' not in h and 'badge-mode' not in h
    assert re.search(r'width="\d+" height="\d+"', h)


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
    assert '<span>Trottinettes</span>' in h and '<span>Urbaines</span>' in h   # pages absentes : texte simple
    (tmp_path / 'trottinettes').mkdir()
    (tmp_path / 'trottinettes' / 'index.html').write_text('x')
    h = fil_ariane(p, str(tmp_path).replace(chr(92), '/') + '/')
    assert '<a href="/trottinettes">Trottinettes</a>' in h
    assert h.endswith('<span aria-current="page">isinwheel S9</span></nav>')


def test_fil_ariane_niveaux():
    from composants import niveaux_ariane
    from catalogue import charger
    P = {x['slug']: x for x in charger()}
    assert niveaux_ariane(P['circular-210-super']) == [('Trottinettes', 'trottinettes/index.html'), ('Urbaines', 'trottinettes/urbaines.html')]
    assert [n for n, _ in niveaux_ariane(P['isinwheel-gt2'])] == ['Trottinettes', 'Tout-terrain']
    assert niveaux_ariane(P['e-scooter-360']) == [('Scooters électriques', 'scooters-electriques/index.html')]
    assert niveaux_ariane(P['isinwheel-m60']) == [('Vélos électriques', 'velos-electriques/index.html')]
    assert niveaux_ariane(P['isinwheel-mini']) == [('Enfants', 'enfants/index.html')]
    assert niveaux_ariane(P['isinwheel-a12']) == [('Enfants', 'enfants/index.html')]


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
