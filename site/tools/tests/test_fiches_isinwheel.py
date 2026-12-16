# -*- coding: utf-8 -*-
"""Fiches isinwheel (S9, S9MAX, GT2) : prix du flux, lien partenaire, règles de rédaction (vitesse, tirets, essai)."""
import html as H
import re
import tempfile
import pytest
import aide
import catalogue
import pages_produits
import fiches_isinwheel

TOUS = {p['slug']: p for p in catalogue.charger(publies_seulement=False)}
SLUGS = {'isinwheel-s9.html': 'isinwheel-s9', 'isinwheel-s9max.html': 'isinwheel-s9max', 'isinwheel-gt2.html': 'isinwheel-gt2'}
AUGMENT = {'isinwheel-s9': '/agaru-smart', 'isinwheel-s9max': '/agaru-smart', 'isinwheel-gt2': '/agaru-ultra'}
DEBRIDE = {'isinwheel-s9': 30, 'isinwheel-s9max': 35}


@pytest.fixture(scope='module')
def pages():
    with tempfile.TemporaryDirectory() as d:
        d = d.replace(chr(92), '/') + '/'
        for f in fiches_isinwheel.FICHES:
            pages_produits.page(f, dossier=d)
        yield {SLUGS[f['fichier']]: (f, aide.lire(d + f['fichier'])) for f in fiches_isinwheel.FICHES}


def _main(h):
    return h.split('<main id="contenu">', 1)[1].split('</main>', 1)[0]


def test_trois_fiches_dans_l_ordre():
    assert [f['fichier'] for f in fiches_isinwheel.FICHES] == ['isinwheel-s9.html', 'isinwheel-s9max.html', 'isinwheel-gt2.html']
    for f in fiches_isinwheel.FICHES:
        assert f['marchand'] == 'isinwheel.fr'
        assert f['date_prix'] == catalogue.date_prix(TOUS[f['slug']])
        assert f['hero_distant'][:3] == (TOUS[f['slug']]['image_marchand'], TOUS[f['slug']]['image_marchand_l'], TOUS[f['slug']]['image_marchand_h'])


def test_prix_du_flux_et_lien_partenaire(pages):
    for slug, (f, h) in pages.items():
        prix = catalogue.eur(catalogue.offre(TOUS[slug])['achat'])
        assert prix in _main(h), slug
        assert prix.replace('&nbsp;', ' ') in f['titre'], slug
        assert 'rel="sponsored noopener"' in h and 'data-marque="isinwheel"' in h, slug
        assert 'href="/trottinettes"' in f['cta_b'][0], slug
        assert 'Prix vérifiés le' not in h and 'Prix relevé' not in _main(h)     # date du relevé non affichée (lot F)


def test_aucun_prix_barre(pages):
    for slug, (f, h) in pages.items():
        for rrp in ('399,99', '449,99', '668,99', '749,99'):
            assert rrp not in h, (slug, rrp)
        for o in catalogue.flux('isinwheel')['offres'][slug]:
            if o.get('rrp'):
                assert catalogue.eur(o['rrp']) not in h, slug


def test_regles_de_redaction(pages):
    for slug, (f, h) in pages.items():
        m = _main(h)
        assert '—' not in h and '–' not in h, slug
        assert 'voie publique' in m, slug
        assert 'Nous ne l’avons pas encore essayée' in m, slug
        assert len(f['titre']) <= 61, (slug, len(f['titre']))
        assert 140 <= len(f['description']) <= 160, (slug, len(f['description']))
        assert len(f['bref']) == 4 and 5 <= len(f['faq']) <= 6, slug
        for mot in ('Que vous soyez', 'En somme', 'idéale pour', 'véritable', 'parfait compromis'):
            assert mot not in m, (slug, mot)


def test_liens_internes(pages):
    for slug, (f, h) in pages.items():
        m = _main(h)
        for lien in ('/trottinettes', AUGMENT[slug], '/conseils/trottinette-electrique-assurance-reglementation'):
            assert 'href="%s"' % lien in m, (slug, lien)
        autres = [s for s in SLUGS.values() if s != slug]
        assert any('href="/%s"' % s in m for s in autres), slug


def test_structure_du_corps(pages):
    for slug, (f, h) in pages.items():
        ids = re.findall(r'<h2 id="([^"]+)"', f['corps'])
        assert ids == ['avis', 'fiche-technique', 'prix', 'reglementation', 'alternatives'], slug
        assert '<ul class="check">' in f['corps'] and '<ul class="dash">' in f['corps']
        assert 'art-table art-table--fiche' in f['corps'] and '(fiche officielle isinwheel.fr)</caption>' in f['corps']
        assert '<th scope="row">Catégorie</th>' in f['corps']
        assert 'https://www.service-public.gouv.fr/particuliers/vosdroits/F308' in [u for u, _ in f['sources']]
        assert TOUS[slug]['url_marchand'] in [u for u, _ in f['sources']]


def test_vitesse_s9_et_s9max(pages):
    for slug, v in DEBRIDE.items():
        f, h = pages[slug]
        m = _main(h)
        phrase = ('Bridée à 25&nbsp;km/h à la livraison. isinwheel annonce un mode débridé (jusqu’à %d&nbsp;km/h)&nbsp;: '
                  'au-delà de 25&nbsp;km/h, la trottinette n’est plus autorisée sur la voie publique.') % v
        assert any(phrase in b for b in f['bref']), slug
        assert '<th scope="row">Débridage</th>' in f['corps'], slug
        assert any(q.startswith('Peut-on débrider la S9') for q, _ in f['faq']), slug
        assert phrase in m


def test_gt2_debridage_essai_et_siege(pages):
    """GT2 : mode débridé absent de la fiche officielle, signalé d'après l'essai NeozOne (décision de l'éditeur)."""
    f, h = pages['isinwheel-gt2']
    m = _main(h)
    phrase = ('Bridée à 25&nbsp;km/h à la livraison. La fiche officielle n’en parle pas, mais l’essai de NeozOne décrit un mode débridé '
              'jusqu’à 45&nbsp;km/h&nbsp;: au-delà de 25&nbsp;km/h, la trottinette n’est plus autorisée sur la voie publique.')
    assert any(phrase in b for b in f['bref'])
    assert '<th scope="row">Débridage</th><td>%s</td>' % phrase in f['corps']
    assert '45&nbsp;km/h' in m and 'voie publique' in m
    assert any(q == 'Peut-on débrider la GT2 ?' for q, _ in f['faq'])
    assert 'siège' in m.lower() and any('siège' in q for q, _ in f['faq'])
    assert 'cyclomobile léger' in m and any('cyclomobile léger' in r for _, r in f['faq'])
    assert 'Note de NeozOne&nbsp;: 3,8/5' in m
    assert any('neozone.org' in u and '08/12/2025' in t for u, t in f['sources'])
    assert 'sans mode débridé' not in m


def test_aucune_manipulation_de_debridage(pages):
    """Jamais la manière de débrider : ni bouton, ni nombre d'appuis, ni menu."""
    for slug, (f, h) in pages.items():
        m = H.unescape(_main(h)).lower()
        for mot in ('bouton m', 'appuy'):  # « appui » seul est exclu : « s’appuie sur la fiche officielle »
            assert mot not in m, (slug, mot)
        assert 'ne relève plus' not in m, slug
        # le mode débridé n'est jamais situé dans l'application (la page officielle ne dit pas comment l'activer)
        ligne = re.search(r'<th scope="row">Débridage</th><td>(.*?)</td>', f['corps']).group(1)
        rep = next(r for q, r in f['faq'] if q.startswith('Peut-on débrider'))
        assert 'application' not in ligne and 'application' not in rep, slug


def test_fiches_ecrites_seulement_si_publiees():
    """pages_produits.py n'écrit dans site/ que les fiches isinwheel dont le modèle est publié."""
    attendues = [f['fichier'] for f in fiches_isinwheel.FICHES if TOUS[f['slug']].get('publie')]
    assert [f['fichier'] for f in fiches_isinwheel.publiees()] == attendues
