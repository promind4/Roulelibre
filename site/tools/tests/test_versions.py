# -*- coding: utf-8 -*-
"""Une seule version de style.css, main.js et article.css (versions.py) dans toutes les pages et dans partials/head.html."""
import glob, re
import aide
import versions


def _pages():
    return [f for f in glob.glob(aide.SITE + '**/*.html', recursive=True)
            if '/tools/' not in f.replace(chr(92), '/')]


def _versions(nom, motif=r'css/%s\.css\?v=([0-9a-z]+)'):
    trouvees = {}
    for f in _pages():
        for v in re.findall(motif % nom, aide.lire(f)):
            trouvees.setdefault(v, []).append(f)
    return trouvees


def test_version_article_css_unique():
    t = _versions('article')
    assert t and set(t) == {versions.ARTICLE_CSS}, {v: len(f) for v, f in t.items()}


def test_version_style_css_unique():
    ref = re.search(r'css/style\.css\?v=([0-9a-z]+)', aide.lire(aide.TOOLS + 'partials/head.html')).group(1)
    assert ref == versions.STYLE_CSS
    t = _versions('style')
    assert t and set(t) == {versions.STYLE_CSS}, {v: len(f) for v, f in t.items()}


def test_version_main_js_unique():
    t = _versions('main', r'js/%s\.js\?v=([0-9a-z]+)')
    assert t and set(t) == {versions.MAIN_JS}, {v: len(f) for v, f in t.items()}
    assert sum(len(f) for f in t.values()) == len(_pages())          # chaque page charge main.js


def test_version_home_css_unique():
    t = _versions('home')
    assert t and set(t) == {versions.HOME_CSS}, {v: len(f) for v, f in t.items()}
    assert versions.remplacer_versions('<link href="/css/home.css?v=1">') == '<link href="/css/home.css?v=%s">' % versions.HOME_CSS


def test_remplacer_versions():
    h = '<link href="css/style.css?v=1"><link href="/css/article.css?v=2"><script src="/js/main.js?v=3"></script>'
    out = versions.remplacer_versions(h)
    assert 'style.css?v=%s"' % versions.STYLE_CSS in out and 'article.css?v=%s"' % versions.ARTICLE_CSS in out
    assert 'main.js?v=%s"' % versions.MAIN_JS in out
