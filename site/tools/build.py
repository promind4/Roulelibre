# -*- coding: utf-8 -*-
"""Construit le site dans le bon ordre et s'arrête à la première erreur.
    python site/tools/build.py               générateurs puis tests
    python site/tools/build.py --prix        relève d'abord les prix (augment.eco, flux AWIN) et met à jour l'historique
    python site/tools/build.py --verifier    lance aussi le serveur local et verifier_liens.py
Ordre imposé : prix -> pages_produits -> build_articles -> set_domain -> tests (-> liens)."""
import os, sys, time, subprocess

T = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, PYTHONIOENCODING='utf-8')


def etape(*cmd):
    print('==>', ' '.join(os.path.basename(c) for c in cmd), flush=True)
    r = subprocess.run([sys.executable, *cmd], env=ENV)
    if r.returncode:
        sys.exit('Arrêt : %s a échoué (code %d)' % (os.path.basename(cmd[0]), r.returncode))


if '--prix' in sys.argv:
    for s in ('tracker_prix.py', 'flux_awin.py', 'historique_prix.py'):
        etape(os.path.join(T, s))
for s in ('pages_produits.py', 'build_articles.py', 'set_domain.py'):
    etape(os.path.join(T, s))
etape('-m', 'pytest', '-q', os.path.join(T, 'tests'))
if '--verifier' in sys.argv:
    serveur = subprocess.Popen([sys.executable, os.path.join(T, 'serve.py'), '8091'], env=ENV,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.5)
        etape(os.path.join(T, 'verifier_liens.py'), 'http://127.0.0.1:8091')
    finally:
        serveur.terminate()
print('Construction terminée.')
