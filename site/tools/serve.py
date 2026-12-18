# -*- coding: utf-8 -*-
"""Serveur local qui imite Vercel (cleanUrls : /conseils/mon-article sert conseils/mon-article.html, et .html est redirigé).
    python tools/serve.py [port]      (sert le dossier du site)
Sert exactement les mêmes adresses qu'en production, ce qui permet de détecter les liens relatifs cassés."""
import os, sys, socket, http.server, urllib.parse, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
with open(os.path.join(ROOT, '..', 'vercel.json'), encoding='utf-8') as config:
    REDIRECTIONS = {r['source']: (r['destination'], 308 if r.get('permanent') else 307)
                    for r in json.load(config).get('redirects', [])
                    if not r.get('has') and ':' not in r['source'] and not r['destination'].startswith('http')}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def do_GET(self):
        self.servir(super().do_GET)

    def do_HEAD(self):
        self.servir(super().do_HEAD)

    def servir(self, repondre):
        p = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(p.path)
        fichier = os.path.relpath(self.translate_path(self.path), ROOT).split(os.sep, 1)[0].casefold()
        if fichier in {'tools', 'readme.md', 'vercel.json'} or (fichier != '.' and fichier.startswith('.')):
            return self.send_error(404)
        if path in REDIRECTIONS:
            dest, code = REDIRECTIONS[path]
            self.send_response(code)
            self.send_header('Location', dest + ('?' + p.query if p.query else ''))
            self.end_headers()
            return
        # /x.html -> 308 /x ; /x/index.html -> 308 /x (comme cleanUrls)
        if path.endswith('.html') and not getattr(self, '_interne', False):
            clean = path[:-5]
            if clean.endswith('/index'):
                clean = clean[:-6] or '/'
            if clean == '/index':
                clean = '/'
            self.send_response(308)
            self.send_header('Location', clean + ('?' + p.query if p.query else ''))
            self.end_headers()
            return
        full = os.path.join(ROOT, path.lstrip('/'))
        # /dossier/ -> 308 /dossier (trailingSlash: false), et /dossier sert dossier/index.html
        if path != '/' and path.endswith('/'):
            self.send_response(308)
            self.send_header('Location', path.rstrip('/') + ('?' + p.query if p.query else ''))
            self.end_headers()
            return
        if path != '/' and os.path.isdir(full) and os.path.exists(os.path.join(full, 'index.html')):
            self.path = path + '/index.html' + ('?' + p.query if p.query else '')
            return repondre()
        # /x -> x.html si le fichier existe
        if path != '/' and not os.path.exists(full) and os.path.exists(full + '.html'):
            self.path = path + '.html' + ('?' + p.query if p.query else '')
        return repondre()

    def send_error(self, code, message=None, explain=None):
        """Comme Vercel : une adresse inconnue renvoie le code 404 avec le contenu de 404.html (s'il existe)."""
        page = os.path.join(ROOT, '404.html')
        if code != 404 or not os.path.exists(page):
            return super().send_error(code, message, explain)
        corps = open(page, 'rb').read()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(corps)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(corps)

    def end_headers(self):
        # Pas de cache en local : le navigateur affiche toujours la dernière version générée
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_request(self, code='-', size='-'):
        # Évite de remplir le pipe de logs lors de l'audit de toutes les galeries.
        if int(code) >= 400:
            super().log_request(code, size)

    def log_message(self, *a):
        pass


class Serveur(http.server.ThreadingHTTPServer):
    request_queue_size = 64
    # Sous Windows, SO_REUSEADDR permet de se lier à un port déjà occupé : on le désactive pour refuser un port pris.
    allow_reuse_address = os.name != 'nt'


def port_deja_pris(port):
    # Windows laisse parfois lier toutes les interfaces alors que 127.0.0.1:port est déjà occupé : on teste la connexion.
    try:
        socket.create_connection(('127.0.0.1', port), timeout=1).close()
        return True
    except OSError:
        return False


if __name__ == '__main__':
    if port_deja_pris(PORT):
        sys.exit('Port %d déjà utilisé par un autre serveur. Choisir un autre port.' % PORT)
    try:
        serveur = Serveur(('127.0.0.1', PORT), Handler)
    except OSError as e:
        sys.exit('Port %d indisponible (%s). Choisir un autre port.' % (PORT, e))
    serveur.serve_forever()
