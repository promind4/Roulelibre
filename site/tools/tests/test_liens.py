# -*- coding: utf-8 -*-
import aide  # noqa: F401  (ajoute tools/ au chemin d'import)
from liens import absolutise


def test_relatifs_deviennent_absolus_sans_html():
    h = '<link href="css/style.css?v=1"><a href="index.html">A</a><a href="agaru-ultra.html#x">B</a><img src="img/a.webp" srcset="img/a-800.webp 800w, img/a.webp 1600w">'
    out = absolutise(h, '/')
    assert 'href="/css/style.css?v=1"' in out
    assert 'href="/"' in out
    assert 'href="/agaru-ultra#x"' in out
    assert 'srcset="/img/a-800.webp 800w, /img/a.webp 1600w"' in out


def test_externes_et_ancres_intacts():
    h = '<a href="https://x.fr/a.html">e</a><a href="#faq">f</a><a href="mailto:a@b.fr">m</a>'
    assert absolutise(h, '/') == h
