# -*- coding: utf-8 -*-
"""Gabarit commun des pages générées depuis le catalogue (fiches produits, catégories, page de marque) :
en-tête et pied de page de mentions-legales.html, feuille article.css, en-tête commun (entete.py), liens absolus."""
import io, os, re, html

from catalogue import S
from liens import absolutise
from versions import remplacer_versions
from entete import remplacer as remplacer_entete, remplacer_pied
from fichiers import ecrire_texte


def gabarit(chemin=None, titre=None, description=None):
    """(head, foot) ; `chemin` (relatif à site/) allume la rubrique du menu ; `titre` et `description` en texte brut."""
    src = io.open(S + 'mentions-legales.html', encoding='utf-8').read()
    head, rest = src.split('<main id="contenu">', 1)
    foot = remplacer_pied(remplacer_versions(rest.split('</main>', 1)[1]))
    head = remplacer_entete(head.replace('css/legal.css', 'css/article.css'), chemin)
    head = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', remplacer_versions(head), flags=re.S)
    head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', head, count=1)
    if titre is not None:
        head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(titre, quote=True), head, count=1, flags=re.S)
    if description is not None:
        head = re.sub(r'<meta name="description" content="[^"]*">',
                      lambda m: '<meta name="description" content="%s">' % html.escape(description, quote=True), head, count=1)
    return absolutise(head, '/'), absolutise(foot, '/')


def ecrire(dossier, chemin, head, main, foot):
    """Écrit la page `chemin` (relatif à `dossier`) : <main> passé en liens absolus."""
    cible = dossier + chemin
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    ecrire_texte(cible, newline='', texte=head + absolutise(main, '/') + foot)
    print(chemin, 'ok')
