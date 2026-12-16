# -*- coding: utf-8 -*-
"""Construit le site dans le bon ordre et s'arrête à la première erreur.
    python site/tools/build.py               générateurs puis tests
    python site/tools/build.py --prix        relève d'abord les prix (augment.eco, flux AWIN) et met à jour l'historique
    python site/tools/build.py --verifier    lance aussi le serveur local et verifier_liens.py
Ordre imposé : prix -> entete -> pages_produits -> categories -> fiches_produits -> accueil -> build_articles -> page_404 -> set_domain -> tests (-> liens).
Les catégories passent avant les fiches : le fil d'Ariane d'une fiche ne lie une catégorie que si sa page existe."""
import os, sys, time, socket, subprocess

T = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, PYTHONIOENCODING='utf-8')


def libelle(cmd):
    """Nom lisible d'une étape : « pytest » pour python -m pytest, sinon le nom du script."""
    if cmd[0] == '-m' and len(cmd) > 1:
        return cmd[1]
    return os.path.basename(cmd[0])


def code_acceptable(script, code):
    """tracker_prix.py renvoie 3 quand des prix diffèrent de ceux du site : c'est un avertissement, pas une panne."""
    return code == 0 or (os.path.basename(script) == 'tracker_prix.py' and code == 3)


def etape(*cmd):
    print('==>', libelle(cmd), flush=True)
    r = subprocess.run([sys.executable, *cmd], env=ENV)
    if r.returncode and not code_acceptable(cmd[0], r.returncode):
        sys.exit('Arrêt : %s a échoué (code %d)' % (libelle(cmd), r.returncode))
    if r.returncode:
        print('Avertissement : Prix modifiés sur augment.eco : voir site/tools/data/rapport.md', flush=True)


def port_libre():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


def attendre(serveur, port, delai=5.0):
    """Attend que le serveur accepte les connexions ; False s'il s'est arrêté ou ne répond pas."""
    fin = time.time() + delai
    while time.time() < fin:
        if serveur.poll() is not None:
            return False
        try:
            socket.create_connection(('127.0.0.1', port), timeout=0.5).close()
            return True
        except OSError:
            time.sleep(0.2)
    return False


def main():
    if '--prix' in sys.argv:
        for s in ('tracker_prix.py', 'flux_awin.py', 'historique_prix.py'):
            etape(os.path.join(T, s))
    for s in ('entete.py', 'pages_produits.py', 'categories.py', 'fiches_produits.py', 'accueil.py', 'build_articles.py', 'page_404.py', 'set_domain.py'):
        etape(os.path.join(T, s))
    etape('-m', 'pytest', '-q', os.path.join(T, 'tests'))
    if '--verifier' in sys.argv:
        port = port_libre()
        serveur = subprocess.Popen([sys.executable, os.path.join(T, 'serve.py'), str(port)], env=ENV,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if not attendre(serveur, port):
                sys.exit("Arrêt : le serveur local n'a pas démarré sur le port %d." % port)
            etape(os.path.join(T, 'verifier_liens.py'), 'http://127.0.0.1:%d' % port)
        finally:
            serveur.terminate()
            serveur.wait()
    print('Construction terminée.')


if __name__ == '__main__':
    main()
