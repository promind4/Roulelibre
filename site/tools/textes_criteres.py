# -*- coding: utf-8 -*-
"""Textes des pages par critère (lot N, chantier 2) et des repères éditoriaux en bas de /trottinettes et /velos-electriques (chantier 3).
Les pages et leurs filtres sont dans categories.CRITERES ; une page n'est générée que si au moins 2 modèles du catalogue y répondent.
Repères : questions-réponses en texte courant ; [[ancre|chemin]] devient un lien vers une page par critère (texte simple si la page
n'est pas générée). {cle} : chiffre calculé depuis le catalogue (categories.chiffres_reperes). Jamais d'essai inventé : valeurs des fabricants."""

TEXTES_CRITERES = {
    'trottinettes/puissantes.html': {
        'titre': 'Trottinette électrique puissante (1000 W et plus) : les modèles comparés',
        'h1': 'Trottinettes électriques puissantes : 1000 W et plus',
        'chapo': 'Les trottinettes du catalogue dont le moteur atteint au moins 1000 W, en puissance nominale ou en crête selon la fiche du fabricant.',
        'texte': ['Une puissance élevée aide surtout dans les côtes, au démarrage et avec une charge lourde. Elle s’accompagne d’un poids et d’un prix plus élevés : pour des trajets en ville sur terrain plat, 350 à 500 W suffisent.'],
    },
    'trottinettes/double-moteur.html': {
        'titre': 'Trottinette électrique double moteur : les modèles comparés',
        'h1': 'Trottinettes électriques à double moteur',
        'chapo': 'Les trottinettes du catalogue équipées de deux moteurs, un dans chaque roue : plus de motricité dans les côtes et sur les chemins.',
        'texte': ['Avec un moteur dans chaque roue, la trottinette garde de l’adhérence sur sol meuble et monte mieux les pentes. En contrepartie, elle pèse plus lourd et consomme davantage : beaucoup de modèles permettent de rouler sur un seul moteur pour économiser la batterie.'],
    },
    'trottinettes/charge-150-kg.html': {
        'titre': 'Trottinette électrique 150 kg : les modèles qui supportent 150 kg et plus',
        'h1': 'Trottinettes électriques pour 150 kg et plus',
        'chapo': 'Les trottinettes du catalogue dont la charge maximale annoncée par le fabricant atteint au moins 150 kg.',
        'texte': ['La charge maximale comprend le conducteur et ce qu’il transporte (sac, courses). Près de la limite, l’autonomie et les performances en côte baissent : gardez une marge de 10 à 20 kg.'],
    },
    'trottinettes/legeres.html': {
        'titre': 'Trottinette électrique légère : les modèles de moins de 17 kg',
        'h1': 'Trottinettes électriques légères : moins de 17 kg',
        'chapo': 'Les trottinettes du catalogue qui pèsent 17 kg ou moins d’après le fabricant : faciles à porter dans un escalier, un train ou un bureau.',
        'texte': ['Un modèle léger se porte et se range facilement, mais il a en général une batterie plus petite et des pneus plus étroits. C’est le bon choix pour combiner la trottinette avec les transports en commun.'],
    },
    'trottinettes/grande-autonomie.html': {
        'titre': 'Trottinette électrique grande autonomie (60 km et plus) : les modèles comparés',
        'h1': 'Trottinettes électriques à grande autonomie : 60 km et plus',
        'chapo': 'Les trottinettes du catalogue dont l’autonomie annoncée par le fabricant atteint au moins 60 km.',
        'texte': ['L’autonomie annoncée est mesurée dans de bonnes conditions. Au quotidien, comptez plutôt 70 à 85 % de ce chiffre, moins en hiver, dans les côtes ou à pleine vitesse.'],
    },
    'trottinettes/45-kmh.html': {
        'titre': 'Trottinette électrique 45 km/h et plus : modèles et règles',
        'h1': 'Trottinettes électriques 45 km/h et plus',
        'chapo': 'Les trottinettes du catalogue dont la vitesse maximale annoncée par le fabricant atteint 45 km/h ou plus. En France, elles sont réservées aux voies privées.',
        'texte': ['Sur la voie publique, une trottinette électrique est limitée à 25 km/h. Ces modèles se destinent donc aux terrains privés ; pour rouler vite sur la route, un scooter électrique homologué est la solution légale.'],
    },
    'trottinettes/grosses-roues.html': {
        'titre': 'Trottinette électrique grosse roue (11 pouces et plus) : les modèles comparés',
        'h1': 'Trottinettes électriques à grosses roues : 11 pouces et plus',
        'chapo': 'Les trottinettes du catalogue équipées de pneus de 11 pouces ou plus d’après le fabricant : plus de stabilité sur les pavés et les chemins.',
        'texte': ['Une grande roue passe mieux les trous, les bordures et les pavés, et rend la conduite plus stable. Elle alourdit la trottinette et prend plus de place une fois pliée.'],
    },
    'velos-electriques/gros-pneus.html': {
        'titre': 'Vélo électrique gros pneus (fat bike) : les modèles comparés',
        'h1': 'Vélos électriques à gros pneus',
        'chapo': 'Les vélos électriques du catalogue équipés de pneus de 4 pouces de large, pour le sable, la neige, les chemins et le confort en ville.',
        'texte': ['Des pneus de 4 pouces amortissent beaucoup et accrochent sur les sols meubles. Ils alourdissent le vélo et demandent plus d’effort sans assistance.'],
    },
    'velos-electriques/charge-150-kg.html': {
        'titre': 'Vélo électrique 150 kg : les modèles qui supportent 150 kg et plus',
        'h1': 'Vélos électriques pour 150 kg et plus',
        'chapo': 'Les vélos électriques du catalogue dont la charge maximale annoncée par le fabricant atteint au moins 150 kg.',
        'texte': ['La charge maximale comprend le cycliste, les bagages et un éventuel passager autorisé par le fabricant. Gardez une marge : près de la limite, l’autonomie baisse.'],
    },
    'velos-electriques/grande-autonomie.html': {
        'titre': 'Vélo électrique grande autonomie (80 km et plus) : les modèles comparés',
        'h1': 'Vélos électriques à grande autonomie : 80 km et plus',
        'chapo': 'Les vélos électriques du catalogue dont l’autonomie annoncée par le fabricant atteint au moins 80 km.',
        'texte': ['L’autonomie annoncée suppose un niveau d’assistance bas et un terrain plat. Avec une assistance forte, dans les côtes ou par temps froid, elle peut baisser de moitié.'],
    },
}

REPERES = {
    'trottinettes/index.html': {
        'titre': 'Bien choisir sa trottinette électrique : nos repères',
        'items': [
            ('Poids et portabilité', 'Dans le catalogue, les trottinettes pèsent de {poids_min} à {poids_max} kg. Si vous devez la porter dans un escalier ou la prendre en train, visez les [[trottinettes légères|trottinettes/legeres.html]] ou les [[trottinettes urbaines|trottinettes/urbaines.html]] ; au-delà de 25 kg, elle reste surtout au garage.'),
            ('Système de freinage', 'Un frein à disque à l’avant et à l’arrière arrête mieux qu’un frein arrière seul. Le frein électronique récupère un peu d’énergie mais ne remplace pas un frein mécanique. Plus la trottinette est rapide et lourde, plus le freinage doit être solide.'),
            ('Capacité de montée', 'La pente que peut monter une trottinette dépend de la puissance du moteur et du poids du conducteur. Pour une ville en relief, regardez les [[modèles de 1000 W et plus|trottinettes/puissantes.html]] ou ceux à [[double moteur|trottinettes/double-moteur.html]].'),
            ('Suspension et pneus', 'Les pneus à air amortissent mieux, les pneus pleins ne crèvent pas mais roulent plus ferme. Sur les pavés et les chemins, des suspensions et des [[roues de 11 pouces et plus|trottinettes/grosses-roues.html]] changent le confort : c’est le terrain des [[trottinettes tout-terrain|trottinettes/tout-terrain.html]].'),
            ('Puissance du moteur', 'La fiche peut annoncer une puissance nominale (continue) ou en crête (un pic de courte durée) : comparez des chiffres de même nature. En ville sur terrain plat, 350 à 500 W suffisent.'),
            ('Autonomie', 'L’autonomie annoncée est mesurée dans de bonnes conditions ; comptez plutôt 70 à 85 % de ce chiffre au quotidien. Pour de longs trajets, voyez les [[modèles à grande autonomie|trottinettes/grande-autonomie.html]].'),
            ('Charge maximale', 'La charge maximale comprend le conducteur et ses affaires. Pour un gabarit lourd, choisissez parmi les [[trottinettes qui supportent 150 kg|trottinettes/charge-150-kg.html]], avec une marge de 10 à 20 kg.'),
            ('Vitesse et règles', 'Sur la voie publique, une trottinette électrique est limitée à 25 km/h et se conduit dès 14 ans. Les [[modèles de 45 km/h et plus|trottinettes/45-kmh.html]] sont réservés aux voies privées. Le détail dans notre guide [[assurance et réglementation|conseils/trottinette-electrique-assurance-reglementation.html]].'),
        ],
    },
    'velos-electriques/index.html': {
        'titre': 'Bien choisir son vélo électrique : nos repères',
        'items': [
            ('Puissance et règles', 'Un vélo à assistance électrique aide au pédalage jusqu’à 25 km/h, avec une puissance nominale continue de 250 W au plus. La puissance en crête affichée sur certaines fiches est un pic de courte durée. Au-delà de 25 km/h, c’est un speedbike : permis, immatriculation et assurance deviennent obligatoires.'),
            ('Pneus', 'Des pneus fins roulent vite sur route. Des [[pneus de 4 pouces|velos-electriques/gros-pneus.html]] amortissent et accrochent sur le sable, la neige ou les chemins, au prix d’un vélo plus lourd.'),
            ('Autonomie', 'Dans le catalogue, l’autonomie annoncée va jusqu’à {autonomie_velo_max} km. Elle dépend du niveau d’assistance, du relief et de la température ; pour de longues sorties, voyez les [[vélos à grande autonomie|velos-electriques/grande-autonomie.html]].'),
            ('Charge maximale', 'La charge maximale comprend le cycliste et ses bagages. Les [[vélos qui supportent 150 kg et plus|velos-electriques/charge-150-kg.html]] conviennent aux gabarits lourds et au transport de charges.'),
            ('Poids', 'Les vélos électriques du catalogue pèsent de {poids_velo_min} à {poids_velo_max} kg. Si vous devez le monter dans un escalier ou le mettre sur un porte-vélo, le poids compte autant que l’autonomie.'),
        ],
    },
}
