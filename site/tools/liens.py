# -*- coding: utf-8 -*-
"""Liens absolus depuis la racine du site, pour les pages servies dans un sous-dossier (/conseils/x, /trottinettes/x).
Une page servie sans barre finale résout les liens relatifs depuis le dossier parent : les liens absolus évitent ce piège."""
import posixpath, re


def _propre(path):
    """Chemin absolu sans .html (Vercel sert les URL propres, cleanUrls) : /x/index -> /x, /index -> /."""
    if path.endswith('.html'):
        path = path[:-5]
    if path == '/index':
        return '/'
    if path.endswith('/index'):
        return path[:-6] or '/'
    return path


def _resoudre(val, base):
    if re.match(r'(https?:|#|mailto:|data:|//|tel:|javascript:)', val) or val == '':
        return val
    m = re.match(r'([^?#]*)(.*)', val, re.S)
    path, tail = m.group(1), m.group(2)
    if path == '':
        return val
    if not path.startswith('/'):
        path = posixpath.normpath(posixpath.join(base, path))
    return _propre(path) + tail


def absolutise(html, base):
    def fix(m):
        attr, val = m.group(1), m.group(2)
        if attr == 'srcset':
            parts = []
            for p in val.split(','):
                bits = p.strip().split(' ', 1)
                bits[0] = _resoudre(bits[0], base)
                parts.append(' '.join(bits))
            return '%s="%s"' % (attr, ', '.join(parts))
        return '%s="%s"' % (attr, _resoudre(val, base))
    return re.sub(r'\b(href|src|srcset)="([^"]*)"', fix, html)
