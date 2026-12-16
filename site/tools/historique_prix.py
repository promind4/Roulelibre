# -*- coding: utf-8 -*-
"""Historique des prix (une ligne par jour, ajout seulement) et détection des vraies baisses.
    python tools/historique_prix.py      -> ajoute la ligne du jour à tools/data/historique_prix.jsonl
Règle d'affichage d'une promotion : seulement si vraie_baisse() est vraie. Le prix barré du marchand n'entre jamais en compte."""
import io, os, sys, json, datetime

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
FICHIER = S + 'tools/data/historique_prix.jsonl'


def lire(fichier=FICHIER):
    if not os.path.exists(fichier):
        return []
    return [json.loads(l) for l in io.open(fichier, encoding='utf-8') if l.strip()]


def ajouter(ligne, fichier=FICHIER):
    """Ajoute la ligne du jour ; False si ce jour est déjà enregistré (on ne réécrit jamais le passé)."""
    if any(l['jour'] == ligne['jour'] for l in lire(fichier)):
        return False
    with io.open(fichier, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(ligne, ensure_ascii=False, sort_keys=True) + '\n')
    return True


def vraie_baisse(historique, slug, prix_du_jour, jour, fenetre=30, seuil=0.05):
    """Vrai si le prix du jour est inférieur d'au moins `seuil` au plus bas des `fenetre` jours précédents,
    et si l'historique couvre toute la fenêtre."""
    if not prix_du_jour:
        return False
    j = datetime.date.fromisoformat(jour)
    debut = j - datetime.timedelta(days=fenetre)
    points = [(datetime.date.fromisoformat(l['jour']), (l['prix'].get(slug) or {}).get('achat')) for l in historique]
    if not points or min(d for d, _ in points) > debut:
        return False
    avant = [p for d, p in points if debut <= d < j and p]
    return bool(avant) and prix_du_jour <= min(avant) * (1 - seuil)


def main():
    sys.path.insert(0, S + 'tools')
    from catalogue import charger, offre, releve_augment, date_releve
    jour, rel = datetime.date.today().isoformat(), releve_augment()
    prix = {}
    for p in charger(publies_seulement=False):
        o = offre(p, rel)
        prix[p['slug']] = {'achat': o['achat'] if o else None, 'mensuel_min': o['mensuel_min'] if o else None}
    print('Historique des prix :', 'ligne ajoutée' if ajouter({'jour': jour, 'releve_augment': date_releve().isoformat(), 'prix': prix}, FICHIER) else 'déjà à jour', 'pour', jour)


if __name__ == '__main__':
    main()
