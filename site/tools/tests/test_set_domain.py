# -*- coding: utf-8 -*-
import glob, hashlib
import aide


def empreintes():
    fichiers = sorted(glob.glob(aide.SITE + '*.html') + glob.glob(aide.SITE + 'conseils/*.html') + [aide.SITE + 'sitemap.xml', aide.SITE + 'llms.txt'])
    return {f: hashlib.sha1(open(f, 'rb').read()).hexdigest() for f in fichiers}


def test_deux_passages_identiques():
    aide.run('set_domain.py')
    avant = empreintes()
    aide.run('set_domain.py')
    assert empreintes() == avant


def test_pas_de_ligne_vide_avant_head():
    aide.run('set_domain.py')
    for f in glob.glob(aide.SITE + '*.html'):
        assert '\n\n\n' not in aide.lire(f).split('</head>')[0], f
