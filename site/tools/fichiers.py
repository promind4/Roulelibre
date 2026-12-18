# -*- coding: utf-8 -*-
"""Écriture de fichiers texte tolérante aux verrous passagers de Windows.

Pendant la construction, Windows refuse parfois d'ouvrir en écriture un fichier que le serveur local ou l'antivirus lit au même
moment (OSError, errno 13 ou 22). On réessaie alors quelques fois, un court instant plus tard, avant d'abandonner."""
import io
import time

ESSAIS = 8
ATTENTE = 0.25          # secondes entre deux essais


def ecrire_texte(chemin, texte, newline=''):
    """Écrit `texte` (UTF-8) dans `chemin` ; réessaie si le fichier est momentanément verrouillé, puis relève l'erreur."""
    for essai in range(ESSAIS):
        try:
            with io.open(chemin, 'w', encoding='utf-8', newline=newline) as f:
                f.write(texte)
            return
        except OSError as e:
            if e.errno not in (13, 22) or essai == ESSAIS - 1:
                raise
            time.sleep(ATTENTE * (essai + 1))
