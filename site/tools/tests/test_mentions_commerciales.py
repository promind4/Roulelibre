# -*- coding: utf-8 -*-
"""Lot D, consigne de l'éditeur : pas de mention répétée du flux, de l'affiliation ni du financement du site. Seules la page
« Qui sommes-nous » (section financement), les mentions légales et la phrase du pied de page en parlent ; rel="sponsored"
reste sur les liens (technique). Pas d'angle « louer ou acheter » sur l'accueil ni sur les catégories."""
import glob, re
import aide
import entete

EXEMPTEES = ('a-propos.html', 'mentions-legales.html', 'confidentialite.html')   # lot G : la confidentialité explique aussi les liens commerciaux
INTERDITS = (r'\bflux\b(?! de circulation)', r'affiliation', r'partenaire d.affiliation', r'lien partenaire', r'comment le site est financ',
             r'liens partenaires')


def _pages():
    for f in glob.glob(aide.SITE + '**/*.html', recursive=True):
        rel = f.replace(chr(92), '/')[len(aide.SITE):]
        if not rel.startswith('tools/'):
            yield rel, aide.lire(f)


def _texte(h):
    """Texte lisible de la page (balises et attributs retirés, JSON-LD compris), sans le pied de page commun ni le bandeau
    des cookies (catégorie technique « affiliation » du consentement)."""
    h = entete.PIED.sub('', h)
    h = re.sub(r'<div class="cookie.*', '', h, flags=re.S) if 'class="cookie' in h else h
    return re.sub(r'<[^>]+>', ' ', h).replace('&nbsp;', ' ')


def test_aucune_mention_du_flux_ni_de_l_affiliation_hors_pages_dediees():
    vues = 0
    for rel, h in _pages():
        if rel in EXEMPTEES:
            continue
        t = _texte(h).lower()
        for motif in INTERDITS:
            assert not re.search(motif, t), (rel, motif)
        vues += 1
    assert vues > 50


def test_pages_dediees_et_pied_expliquent_le_financement():
    a = aide.lire(aide.SITE + 'a-propos.html')
    assert 'id="financement"' in a and 'affiliation' in a
    assert '>Liens commerciaux</a>' in entete.pied() and '/a-propos#financement' in entete.pied()     # lot G
    c = aide.lire(aide.SITE + 'confidentialite.html')
    assert 'commission' in c and 'affiliation' in c


def test_liens_commerciaux_toujours_sponsorises():
    for rel, h in _pages():
        for a in re.findall(r'<a [^>]*href="https://www\.awin1\.com[^"]*"[^>]*>', h):
            assert 'rel="sponsored noopener"' in a, rel


def test_ni_louer_ou_acheter_sur_l_accueil_et_les_categories():
    for rel in ('index.html', 'trottinettes/index.html', 'trottinettes/urbaines.html', 'trottinettes/tout-terrain.html',
                'velos-electriques/index.html', 'enfants/index.html', 'scooters-electriques/index.html', 'marques/isinwheel.html'):
        m = aide.lire(aide.SITE + rel).split('<main id="contenu">', 1)[1].split('</main>', 1)[0]
        t = re.sub(r'<[^>]+>', ' ', m).replace('&nbsp;', ' ').lower()
        for motif in ('louer ou acheter', 'location et achat', 'à louer', 'à acheter', 'location ou achat ?'):
            assert motif not in t, (rel, motif)
