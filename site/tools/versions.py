# -*- coding: utf-8 -*-
"""Versions des feuilles et scripts communs (?v=), source unique pour tout le site.
Appliquées par remplacer_versions : générateurs (pages_produits, fiches_produits, build_articles) et entete.py
(pages écrites à la main et partials/head.html). À incrémenter ici quand style.css, main.js, article.css ou home.css changent."""
import re

STYLE_CSS = '20261219a'
MAIN_JS = '20261219b'
ARTICLE_CSS = '20261220c'
VIDEOS_JS = '20261220a'        # js/videos.js : liste des vidéos (pages Vidéos, Augment, fiches)
HOME_CSS = '20261218b'          # home.css : accueil et page Augment


def remplacer_versions(html):
    """Impose les versions de style.css, article.css, home.css et main.js dans un morceau de HTML."""
    html = re.sub(r'css/style\.css\?v=[0-9a-z]+', 'css/style.css?v=' + STYLE_CSS, html)
    html = re.sub(r'css/article\.css\?v=[0-9a-z]+', 'css/article.css?v=' + ARTICLE_CSS, html)
    html = re.sub(r'css/home\.css\?v=[0-9a-z]+', 'css/home.css?v=' + HOME_CSS, html)
    html = re.sub(r'js/videos\.js\?v=[0-9a-z]+', 'js/videos.js?v=' + VIDEOS_JS, html)
    return re.sub(r'js/main\.js\?v=[0-9a-z]+', 'js/main.js?v=' + MAIN_JS, html)
