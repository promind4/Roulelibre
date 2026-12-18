# -*- coding: utf-8 -*-
"""Tests de l'outillage de construction (sans réseau extérieur)."""
import http.client, os, socket, subprocess, sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)


def port_libre():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def test_verifier_liens_sans_serveur_echoue():
    r = subprocess.run([sys.executable, os.path.join(TOOLS, 'verifier_liens.py'),
                        'http://127.0.0.1:%d' % port_libre()],
                       capture_output=True, timeout=60)
    assert r.returncode != 0
    assert b'Tout est bon' not in r.stdout


def _serve_sur_port_occupe(adresse):
    occupant = socket.socket()
    occupant.bind((adresse, 0))
    occupant.listen(5)
    port = occupant.getsockname()[1]
    proc = subprocess.Popen([sys.executable, os.path.join(TOOLS, 'serve.py'), str(port)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        code = proc.wait(timeout=8)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        code = None
    finally:
        occupant.close()
    return code


def test_serve_refuse_port_occupe_loopback():
    code = _serve_sur_port_occupe('127.0.0.1')
    assert code is not None and code != 0


def test_serve_refuse_port_occupe_toutes_interfaces():
    code = _serve_sur_port_occupe('')
    assert code is not None and code != 0


def test_serve_redirige_ancienne_fiche_et_exclut_outils():
    import build
    port = port_libre()
    serveur = subprocess.Popen([sys.executable, os.path.join(TOOLS, 'serve.py'), str(port)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    connexion = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
    try:
        assert build.attendre(serveur, port)
        connexion.request('GET', '/')
        reponse = connexion.getresponse()
        assert reponse.status == 200
        reponse.read()
        connexion.request('GET', '/trottinettes/isinwheel-h7pro?source=audit')
        reponse = connexion.getresponse()
        assert reponse.status == 308
        assert reponse.getheader('Location') == '/scooters-electriques/isinwheel-h7pro?source=audit'
        reponse.read()
        for methode in ('GET', 'HEAD'):
            connexion.request(methode, '/tools/build.py')
            reponse = connexion.getresponse()
            assert reponse.status == 404
            reponse.read()
    finally:
        connexion.close()
        serveur.terminate()
        serveur.wait()


def test_code_acceptable():
    import build
    assert build.code_acceptable('tracker_prix.py', 3) is True
    assert build.code_acceptable('tracker_prix.py', 1) is False
    assert build.code_acceptable('flux_awin.py', 3) is False
    assert build.code_acceptable('tracker_prix.py', 2) is False
    assert build.code_acceptable('flux_awin.py', 1) is False
    assert build.code_acceptable('tracker_prix.py', 0) is True
