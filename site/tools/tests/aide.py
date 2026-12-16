# -*- coding: utf-8 -*-
"""Chemins et lancement des générateurs pour les tests (les générateurs écrivent dans le dossier du site)."""
import io, os, re, sys, json, subprocess, types

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep, '/') + '/'
SITE = os.path.dirname(TOOLS.rstrip('/')) + '/'
REF = TOOLS + 'tests/reference/'
sys.path.insert(0, TOOLS.rstrip('/'))
ENV = dict(os.environ, PYTHONIOENCODING='utf-8')


def run(script, *args):
    r = subprocess.run([sys.executable, TOOLS + script, *args], capture_output=True, text=True, encoding='utf-8', env=ENV)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def lire(chemin):
    return io.open(chemin, encoding='utf-8').read()


def noeuds_produits(page):
    """Nœuds Product et ItemList du JSON-LD d'une page (l'ordre des clés n'a pas d'importance)."""
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', lire(SITE + page), re.S)
    return [n for n in json.loads(m.group(1))['@graph'] if n['@type'] in ('Product', 'ItemList')]


def lignes_prix_llms():
    return [l for l in lire(SITE + 'llms.txt').splitlines()
            if l.startswith(('- Agaru Smart :', '- Agaru Ultra :', '- Circular 210 Super', '- E-scooter 360 :'))]


def charger_set_domain(monkeypatch):
    """Importe les fonctions de set_domain.py sans exécuter la génération (le module s'exécute à l'import)."""
    src = lire(TOOLS + 'set_domain.py').split('\nsitemap = []')[0]
    mod = types.ModuleType('sd_test')
    mod.__file__ = TOOLS + 'set_domain.py'
    monkeypatch.setattr(sys, 'argv', ['set_domain.py'])
    exec(compile(src, 'set_domain.py', 'exec'), mod.__dict__)
    return mod
