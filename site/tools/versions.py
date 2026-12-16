# -*- coding: utf-8 -*-
"""Version d'article.css, source unique pour les générateurs de pages (pages_produits.py, build_articles.py).
La version de style.css reste tenue dans partials/head.html. À incrémenter ici quand article.css change."""
import re

ARTICLE_CSS = '20261216c'


def remplacer_versions(html):
    """Impose la version d'article.css dans le HTML d'un en-tête."""
    return re.sub(r'css/article\.css\?v=[0-9a-z]+', 'css/article.css?v=' + ARTICLE_CSS, html)
