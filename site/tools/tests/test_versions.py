# -*- coding: utf-8 -*-
"""Une seule version de style.css (partials/head.html) et d'article.css (versions.py) dans toutes les pages."""
import glob, re
import aide
import versions


def _pages():
    return [f for f in glob.glob(aide.SITE + '**/*.html', recursive=True)
            if '/tools/' not in f.replace(chr(92), '/')]


def _versions(nom):
    trouvees = {}
    for f in _pages():
        for v in re.findall(r'css/%s\.css\?v=([0-9a-z]+)' % nom, aide.lire(f)):
            trouvees.setdefault(v, []).append(f)
    return trouvees


def test_version_article_css_unique():
    t = _versions('article')
    assert t and set(t) == {versions.ARTICLE_CSS}, {v: len(f) for v, f in t.items()}


def test_version_style_css_unique():
    ref = re.search(r'css/style\.css\?v=([0-9a-z]+)', aide.lire(aide.TOOLS + 'partials/head.html')).group(1)
    t = _versions('style')
    assert t and set(t) == {ref}, {v: len(f) for v, f in t.items()}
