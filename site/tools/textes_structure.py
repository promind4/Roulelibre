# -*- coding: utf-8 -*-
"""Textes éditoriaux des pages de structure (accueil, catégories, page isinwheel). Texte brut : la typographie est faite au rendu
(composants.typo). Sources : pages et guides du site (cités en commentaire à côté de chaque texte).

Abréviations des sources :
  LA  = conseils/louer-ou-acheter-trottinette-electrique (articles_contenu.py)
  REG = conseils/trottinette-electrique-assurance-reglementation (articles_contenu.py)
  S45 = conseils/scooter-electrique-pliable-45-km-h (articles_contenu.py)
  TOS = conseils/trottinette-ou-scooter-electrique-choisir (articles_contenu.py)
  BAT = conseils/batterie-trottinette-electrique-duree-de-vie (articles_contenu.py)
  PLU = conseils/rouler-sous-la-pluie-trottinette-electrique (articles_contenu.py)
  TRA = conseils/prendre-le-train-avec-sa-trottinette-electrique (articles_contenu.py)
  LOA = conseils/trottinette-electrique-loa-leasing-paiement-plusieurs-fois (articles_contenu.py)
  FMD = conseils/forfait-mobilites-durables-trottinette-electrique (articles_contenu.py)
  APR = a-propos.html (méthode, financement)
  AVI = avis isinwheel S9, S9MAX, GT2 (fiches_isinwheel.py)
  AVA = avis Augment ULTRA, S360, SMART, CIRCULAR (pages_produits.py)
  CAT = data/catalogue/*.json (specs, points_forts, pour_qui, moins_adapte, faq)
Aucun prix, aucun nombre de modèles : le rendu les calcule depuis le catalogue et les relevés.
Lot D (consigne de l'éditeur) : le strict minimum de texte. Catégories : 3 ou 4 puces d'aide au choix (80 à 150 mots), 2 questions
au plus ; page isinwheel : chapo d'une phrase, 4 puces, 2 questions. Jamais de mention du flux, du partenaire ou de l'affiliation
(une phrase dans le pied de page et la page « Qui sommes-nous » suffisent), pas d'angle « louer ou acheter » hors de la page Augment.
"""

ACCUEIL = {
    # APR « aucun véhicule n'est vendu ici » ; CAT categorie, source_url = fiches des fabricants ; prix relevés chez les marchands (date non affichée, lot F)
    'chapo': 'Trottinettes, vélos et scooters électriques de plusieurs marques, comparés à partir des fiches des fabricants, '
             'avec les prix relevés chez les marchands. La commande se fait sur le site du marchand.',
    'faq': [
        # REG « La vitesse maximale est de 25 km/h » ; « En ville : sur les pistes et bandes cyclables… Sinon, sur les routes limitées à 50 km/h » ;
        # « Sur le trottoir : non, sauf autorisation locale » ; composants VOIE_PRIVEE « Usage sur voie privée en France »
        ('À quelle vitesse et où peut rouler une trottinette électrique ?',
         '25 km/h au maximum sur la voie publique ; les modèles plus rapides sont réservés aux voies privées. En ville, elle '
         'roule sur les pistes et bandes cyclables, sinon sur les routes limitées à 50 km/h. Le trottoir est interdit, sauf '
         'autorisation locale.'),
        # REG « doit être couverte par une assurance responsabilité civile » ; « en cas d'accident, les frais seraient pour vous » ; encadré « contrat habitation »
        ('L’assurance est-elle obligatoire pour une trottinette électrique ?',
         'Oui, une assurance responsabilité civile. Sans elle, vous risquez une amende et, en cas d’accident, les frais sont '
         'pour vous. Vérifiez votre contrat habitation : certains couvrent déjà les engins de déplacement personnels.'),
        # REG « Depuis le décret du 31 août 2023, il faut avoir au moins 14 ans » ; S45 « permis AM… dès 14 ans… ou le permis B »
        ('À partir de quel âge peut-on rouler en trottinette électrique ?',
         'À partir de 14 ans, depuis le décret du 31 août 2023. Pour un cyclomoteur électrique à 45 km/h, le permis AM est '
         'accessible dès 14 ans. Un autre permis de conduire convient aussi. Les personnes nées avant 1988 sont dispensées.'),
        # relevés des prix (tools/data, flux AWIN) ; fiches « Le prix affiché par le marchand au moment de la commande fait foi »
        ('Les prix affichés sont-ils à jour ?',
         'Les prix sont relevés régulièrement chez les marchands. Le prix affiché par le marchand au moment de la commande fait foi.'),
    ],
}

# 'puces' : aide au choix (texte brut, une puce = une idée, « Thème : … ») ; 'texte' : paragraphes éventuels (aucun au lot D).
CATEGORIES = {
    # ------------------------------------------------------------------------------------------ catalogue complet
    'trottinettes': {
        'titre': 'Trottinettes électriques : comparatif des modèles et des prix',
        'h1': 'Toutes les trottinettes électriques comparées',
        # CAT specs (vitesse_max, autonomie, poids, garantie) ; tableau comparatif
        'chapo': 'Les trottinettes du catalogue côte à côte : prix, vitesse, autonomie, poids et garantie.',
        'texte': [],
        'puces': [
            # BAT « Au quotidien, comptez plutôt 70 à 85 % de ce chiffre… le poids du conducteur, les montées, le mode de vitesse et la température »
            'Distance : l’autonomie annoncée est mesurée dans de bonnes conditions. Au quotidien, comptez plutôt 70 à 85 % de '
            'ce chiffre, moins en hiver ou dans les côtes.',
            # CAT usage « urbaine » / « tout-terrain » ; textes urbaines et tout-terrain ci-dessous
            'Terrain : en ville, le poids, le pliage et les pneus comptent plus que la puissance (voir les trottinettes '
            'urbaines). Hors du bitume, une trottinette tout-terrain se juge sur ses pneus, ses suspensions et ses freins.',
            # REG « La vitesse maximale est de 25 km/h » ; « au moins 14 ans » ; composants VOIE_PRIVEE
            'Vitesse : sur la voie publique, une trottinette électrique est limitée à 25 km/h et se conduit dès 14 ans. Les '
            'modèles plus rapides sont réservés aux voies privées en France.',
            # AVI garanties S9 2 ans, S9MAX et GT2 1 an, batterie GT2 6 mois ; CAT S9MAX moins_adapte « les pneus pleins restent plus fermes que des pneus à air »
            'Garantie et pneus : la garantie varie selon les modèles, et la batterie peut être couverte moins longtemps. Les '
            'pneus à air amortissent mieux ; les pneus pleins ne crèvent pas, mais roulent plus ferme.',
        ],
        'faq': [
            # BAT « comptez plutôt 70 à 85 % de ce chiffre »
            ('Quelle autonomie attendre au quotidien ?',
             'Plutôt 70 à 85 % de l’autonomie annoncée. Le poids du conducteur, les montées, le mode de vitesse et le froid '
             'la font baisser.'),
            # CAT vitesse_max (certains modèles au-delà de 25 km/h) ; REG « La vitesse maximale est de 25 km/h » ; composants VOIE_PRIVEE
            ('Toutes ces trottinettes sont-elles limitées à 25 km/h ?',
             'Non. Sur la voie publique, une trottinette électrique est limitée à 25 km/h. Les modèles annoncés plus rapides, '
             'signalés sur leur fiche, sont réservés aux voies privées en France.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ ville
    'urbaines': {
        'titre': 'Trottinette électrique urbaine : bien la choisir pour la ville',
        'h1': 'Trottinettes électriques pour la ville',
        'chapo': 'En ville, le poids, les pneus et l’étanchéité comptent plus que la puissance.',
        'texte': [],
        'puces': [
            # REG « En ville : sur les pistes et bandes cyclables quand il y en a. Sinon, sur les routes limitées à 50 km/h » ; « Sur le trottoir : non, sauf autorisation locale »
            'Où rouler : sur les pistes et bandes cyclables quand il y en a, sinon sur les routes limitées à 50 km/h. Le '
            'trottoir est interdit, sauf autorisation locale.',
            # CAT S9 « 11,3 kg : elle se porte sans trop de peine dans un escalier ou un train » ; TRA « doit être pliée… Les règles varient selon le transporteur et la ligne »
            'Poids : si vous la portez dans un escalier, un tram ou un train, visez le plus léger. Dans le train, elle doit '
            'être pliée, et les règles varient selon le transporteur.',
            # CAT S9MAX « Pneus pleins… pas de crevaison » / « plus fermes que des pneus à air » ; PLU « les pneus pleins sans air sont de véritables patinoires sur bandes blanches »
            'Pneus : à air, ils amortissent mieux les pavés mais peuvent crever ; pleins, ils ne crèvent pas mais roulent plus '
            'ferme et glissent davantage sur les bandes blanches mouillées.',
            # CAT étanchéité IPX5 / IP54 ; PLU « IPX5… interdit formellement l'immersion dans les flaques profondes »
            'Pluie : regardez l’indice d’étanchéité (IPX5, IP54…). Aucun ne protège d’une immersion : évitez les flaques '
            'profondes.',
        ],
        'faq': [
            # REG FAQ « Non, sauf autorisation locale. Sur un trottoir, il faut descendre et marcher à côté de la trottinette »
            ('Peut-on rouler sur le trottoir en trottinette électrique ?',
             'Non, sauf autorisation locale. Sur un trottoir, il faut descendre et marcher à côté de la trottinette.'),
            # CAT S9MAX moins_adapte ; PLU en_bref pneus pleins
            ('Pneus pleins ou pneus à air ?',
             'Les pneus pleins ne crèvent pas, mais roulent plus ferme et glissent davantage sur sol mouillé. Les pneus à '
             'air sont plus confortables sur les pavés, avec un risque de crevaison.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ tout-terrain
    'tout-terrain': {
        'titre': 'Trottinette électrique tout-terrain : comment la choisir',
        'h1': 'Trottinettes électriques tout-terrain',
        'chapo': 'Chemins, graviers, routes de campagne : une trottinette tout-terrain se juge sur ses pneus, ses '
                 'suspensions et ses freins, puis sur son poids.',
        'texte': [],
        'puces': [
            # CAT GT2 pneus « Tout-terrain, 11 pouces », suspensions « Quatre ressorts, avant et arrière »
            'Pneus et suspensions : comparez la taille et le type des pneus, et vérifiez la présence de suspensions à l’avant '
            'et à l’arrière.',
            # CAT GT2 freins « Disques à l'avant et à l'arrière » ; CAT Agaru « Disque mécanique à l'arrière » ; CAT S9 « Disque à l'arrière »
            'Freins : si vos chemins descendent, préférez un frein à disque à l’avant et à l’arrière. Beaucoup de trottinettes '
            'urbaines n’en ont qu’un, à l’arrière.',
            # AVI GT2 « 1 200 W », « 35 % de pente maximale » ; BAT « les montées… la font varier »
            'Côtes : comparez la puissance du moteur et la pente maximale annoncée. Les montées font baisser l’autonomie.',
            # CAT GT2 moins_adapte « elle pèse 22 à 22,5 kg » ; composants VOIE_PRIVEE
            'Poids et vitesse : ces modèles sont lourds à porter et à ranger ; pour un usage surtout en ville, une trottinette '
            'urbaine sera plus simple à vivre. Ceux qui dépassent 25 km/h sont réservés aux voies privées en France.',
        ],
        'faq': [
            # REG « Hors agglomération… Les routes ne sont autorisées que si le maire ou le préfet l'a prévu, et alors casque, équipement réfléchissant et feux allumés sont obligatoires »
            ('Une trottinette tout-terrain peut-elle rouler partout ?',
             'Non. Sur la voie publique, elle reste limitée à 25 km/h. Hors agglomération, elle roule sur les voies vertes et '
             'les pistes cyclables, et sur route seulement si le maire ou le préfet l’a prévu, avec alors casque, équipement '
             'réfléchissant et feux allumés.'),
            # CAT GT2 moins_adapte « Les trajets urbains avec escaliers ou transports en commun : elle pèse 22 à 22,5 kg »
            ('Une trottinette tout-terrain convient-elle aussi à la ville ?',
             'Elle y roule, mais son poids et son gabarit gênent dans les escaliers et les transports en commun. Pour un '
             'usage surtout urbain, une trottinette de ville est plus pratique.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ vélos
    # Vélo à assistance électrique (règle donnée par l'éditeur, code de la route art. R311-1) : assistance au pédalage jusqu'à
    # 25 km/h, moteur de 250 W de puissance nominale continue au plus. Au-delà (assistance jusqu'à 45 km/h) : speedbike,
    # cyclomoteur L1e (S45 sources : Que Choisir « le speed bike, un cyclomoteur à pédales (règles L1e) » ; S45 permis AM ou B, immatriculation).
    'velos-electriques': {
        'titre': 'Vélos électriques : comparatif des modèles et des prix',
        'h1': 'Vélos électriques comparés',
        # CAT categorie « velo » ; CAT specs avec source_url = fiche du fabricant
        'chapo': 'Les vélos électriques du catalogue, avec les caractéristiques annoncées par les fabricants.',
        'texte': [],
        'puces': [
            # Règle VAE (ci-dessus)
            'Vélo à assistance électrique : le moteur aide au pédalage jusqu’à 25 km/h, avec une puissance nominale continue '
            'de 250 W au plus. Il se conduit sans permis ni immatriculation.',
            # CAT moteur « 250 W (500 W en crête) » ; règle VAE
            'Puissance : la puissance en crête annoncée sur certaines fiches est un pic de courte durée. La limite légale porte '
            'sur la puissance nominale continue.',
            # Règle VAE ; S45 « permis AM… ou le permis B » ; « doit être immatriculé… assurance de véhicule motorisé » ; « casque homologué »
            'Au-delà : un vélo assisté jusqu’à 45 km/h est un speedbike, donc un cyclomoteur. Il faut alors le permis AM ou B, '
            'une immatriculation, une assurance et un casque homologué.',
        ],
        'faq': [
            # Règle VAE ; S45 permis AM ou B
            ('Faut-il un permis pour un vélo électrique ?',
             'Non, pour un vélo à assistance électrique : assistance jusqu’à 25 km/h et 250 W de puissance nominale continue. '
             'Un speedbike, assisté jusqu’à 45 km/h, est un cyclomoteur : il faut le permis AM ou le permis B.'),
            # Règle VAE ; CAT moteur « (… W en crête) »
            ('Puissance nominale ou puissance en crête : quelle différence ?',
             'La puissance nominale est celle que le moteur fournit en continu : 250 W au plus pour un vélo à assistance '
             'électrique. La puissance en crête est un pic de courte durée, annoncé par certains fabricants.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ enfants
    'enfants': {
        'titre': 'Trottinettes et motos électriques pour enfant : comparatif',
        'h1': 'Trottinettes et motos électriques pour enfant',
        # CAT categories « trottinette-enfant », « moto-enfant » ; CAT specs age_min (fiche du fabricant)
        'chapo': 'Les trottinettes et motos électriques pour enfant du catalogue, avec l’âge minimal indiqué par le '
                 'fabricant.',
        'texte': [],
        'puces': [
            # CAT specs age_min, vitesse_max (fiche du fabricant)
            'Âge et vitesse : chaque fiche reprend l’âge minimal et la vitesse maximale annoncés par le fabricant. Ils varient '
            'beaucoup d’un modèle à l’autre.',
            # CAT points_forts S7, K6 « Guidon réglable sur trois hauteurs » ; Mini, MiniSpider, A12, A14 « Deux / Trois vitesses », « réglées par télécommande » ; CAT specs charge_max
            'Réglages : plusieurs modèles ont deux ou trois vitesses, parfois réglées par télécommande, et certains un guidon '
            'réglable en hauteur. Vérifiez aussi la charge maximale.',
            # REG « Depuis le décret du 31 août 2023, il faut avoir au moins 14 ans (c'était 12 avant). Un enfant plus jeune au guidon, c'est 135 € d'amende »
            'Voie publique : une trottinette électrique n’y est autorisée qu’à partir de 14 ans, depuis le décret du 31 août '
            '2023. Avant cet âge, elle se réserve aux espaces privés.',
            # REG casque « Ailleurs, il reste vivement conseillé » (fiches_isinwheel.CASQUE)
            'Équipement : le casque reste vivement conseillé, même pour de petits trajets.',
        ],
        'faq': [
            # REG « au moins 14 ans (c'était 12 avant). Un enfant plus jeune au guidon, c'est 135 € d'amende »
            ('À quel âge un enfant peut-il rouler en trottinette électrique sur la voie publique ?',
             'À partir de 14 ans, depuis le décret du 31 août 2023 (12 ans auparavant). En dessous, c’est interdit, sous peine d’amende.'),
            # CAT specs age_min
            ('Quel âge pour une moto électrique pour enfant ?',
             'Celui que le fabricant indique sur la fiche du modèle : il varie d’un modèle à l’autre.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ scooters 45 km/h
    'scooters-electriques': {
        'titre': 'Scooters électriques : modèles pliables 45 km/h et à selle',
        'h1': 'Scooters électriques',
        # lot I : la H7 Pro (scooter à selle) rejoint cette catégorie ; les règles ci-dessous visent les scooters 45 km/h
        'chapo': 'Scooters électriques du catalogue, pliables ou à selle. Avant de choisir pour la voie publique, '
                 'vérifiez que le modèle est homologué pour cet usage.',
        'texte': [],
        'puces': [
            # S45 « jusqu'à 45 km/h… c'est un cyclomoteur, catégorie L1e » ; TOS FAQ « circuler sur la chaussée… pas le droit d'emprunter les pistes ou bandes cyclables »
            'Statut : un cyclomoteur électrique homologué à 45 km/h roule sur la chaussée. La vitesse affichée ou la '
            'présence d’une selle ne suffisent pas à établir une homologation.',
            # S45 « permis AM… dès 14 ans après une formation courte, ou le permis B… nées avant le 1er janvier 1988 » ; « immatriculé… plaque… assurance » ; « casque homologué et gants homologués »
            'Obligations : pour un cyclomoteur homologué, immatriculation, assurance, casque et gants homologués. '
            'Il faut aussi le permis AM (dès 14 ans) ou un autre permis de conduire, sauf pour les personnes nées avant 1988.',
            # S45 « Il entre dans un ascenseur » ; « batterie… amovible » ; TOS « ne monter que la batterie chez vous »
            'Pliage : un modèle pliable se range chez soi ou au bureau. Mesurez votre ascenseur ; une batterie amovible se '
            'recharge sans monter le scooter.',
            # TOS en_bref « moins de 6 km en centre-ville, la trottinette est imbattable » / « Au-delà de 8 km… le scooter 45 km/h fait gagner un temps précieux »
            'Trajet : pour un modèle à selle dont l’homologation n’est pas confirmée, réservez l’usage à un terrain '
            'privé fermé à la circulation publique.',
        ],
        'faq': [
            # S45 FAQ « Le permis AM (ex-BSR) ou le permis B. Les personnes nées avant le 1er janvier 1988 en sont dispensées »
            ('Quel permis pour un scooter électrique 45 km/h ?',
             'Pour un cyclomoteur, le permis AM (ex-BSR) ou une autre catégorie de permis de conduire. Les personnes '
             'nées avant le 1er janvier 1988 sont dispensées.'),
            # S45 FAQ « il doit avoir une carte grise, une plaque et une assurance »
            ('Un cyclomoteur électrique pliable doit-il être immatriculé ?',
             'Oui. Pour circuler sur la voie publique, un cyclomoteur homologué doit avoir un certificat d’immatriculation, '
             'une plaque et une assurance. Le pliage ne change pas cette obligation.'),
        ],
    },
}

# Page /catalogue (lot G) : tous les modèles, avec filtres ; pas d’aide au choix ni de FAQ (les pages de catégorie les portent).
CATALOGUE = {
    'titre': 'Catalogue : trottinettes, vélos et scooters électriques comparés',
    'h1': 'Le catalogue',
    # CAT : tous les modèles publiés, toutes catégories et marques
    'chapo': 'Tous les modèles du site, toutes marques : trottinettes, scooters, vélos électriques et véhicules pour enfant.',
    'texte': [],
    'faq': [],
}


# Pages de comparatif (lot J) : un tableau par type de véhicule, miniature du modèle en première colonne.
COMPARATIFS = {
    'comparatif-trottinettes': {
        'titre': 'Comparatif des trottinettes électriques : prix et caractéristiques',
        'h1': 'Comparatif des trottinettes électriques',
        'chapo': 'Tous les modèles du catalogue côte à côte, du moins cher au plus cher : vitesse, autonomie, poids, charge, moteur, batterie et garantie.',
        'texte': [],
        'faq': [],
    },
    'comparatif-velos': {
        'titre': 'Comparatif des vélos électriques : prix et caractéristiques',
        'h1': 'Comparatif des vélos électriques',
        'chapo': 'Tous les vélos électriques du catalogue côte à côte, du moins cher au plus cher : vitesse, autonomie, poids, charge, moteur, batterie, pneus et garantie.',
        'texte': [],
        'faq': [],
    },
}


ISINWHEEL = {
    'titre': 'isinwheel : la marque et tous ses modèles électriques',
    'h1': 'isinwheel : tous les modèles',
    # marques.json vendeur isinwheel.fr ; CAT categories des modèles isinwheel (trottinette, velo, trottinette-enfant, moto-enfant)
    'chapo': 'Trottinettes, vélos électriques et véhicules pour enfant de la marque isinwheel, vendus en France sur '
             'isinwheel.fr.',
    # page de marque (lot M) : photo d'ambiance du bandeau, univers (groupe, libellé, photo), créatives AWIN (id dans bannieres_isinwheel.json)
    'hero': ('produits/isinwheel-s9-g10.webp', 'Un homme casqué roule en trottinette électrique isinwheel devant un château'),
    'univers': [('urbaine', 'Trottinettes urbaines', 'produits/isinwheel-s9max-g2.webp'),
                ('tout-terrain', 'Trottinettes tout-terrain', 'produits/isinwheel-gt2-g2.webp'),
                ('velo', 'Vélos électriques', 'produits/isinwheel-u4-g3.webp'),
                ('trottinette-enfant', 'Enfants', 'produits/isinwheel-a12-g2.webp'),
                ('scooter', 'Scooter électrique', 'produits/isinwheel-h7pro-g7.webp')],
    'campagne': [3444993, 3444994],
    'texte': [],
    'faq': [
        # marques.json ; AVI « livraison gratuite en France » ; fiches « Le prix affiché par isinwheel.fr au moment de la commande fait foi »
        ('Où acheter un modèle isinwheel en France ?',
         'Sur isinwheel.fr, la boutique de la marque, avec une livraison gratuite en France selon isinwheel. Chaque fiche du '
         'catalogue mène à la page du modèle.'),
        # REG « La vitesse maximale est de 25 km/h » ; « au moins 14 ans » ; « assurance responsabilité civile » ; composants VOIE_PRIVEE
        ('Les trottinettes isinwheel sont-elles autorisées sur la voie publique ?',
         'Celles limitées à 25 km/h, oui, dès 14 ans et avec une assurance responsabilité civile. Les modèles plus rapides '
         'sont réservés aux voies privées en France.'),
    ],
}


ELEKWHEELS = {
    'titre': 'Elekwheels : la marque et tous ses vélos électriques',
    'h1': 'Elekwheels : tous les modèles',
    # releve_elekwheels.json (fiches /fr du 20/12/2026) : 6 vélos, 250 W, 25 km/h ; marques.json service (politiques d'expédition et de retour)
    'chapo': 'Vélos électriques urbains et à gros pneus de la marque Elekwheels, vendus sur elekwheels.com et expédiés depuis l’Union européenne.',
    'hero': ('produits/elekwheels-c1-g1.webp', 'Une cycliste roule en ville sur un vélo électrique Elekwheels C1'),
    'univers': [('velo-ville', 'Vélos de ville', 'produits/elekwheels-c3-g1.webp'),
                ('velo-gros-pneus', 'Vélos à gros pneus', 'produits/elekwheels-e6x-g2.webp')],
    'campagne': [],
    'texte': [],
    'faq': [
        # marques.json service : « France 2 à 5 jours ouvrés 3 à 7 jours ouvrés Gratuit » ; « 80 € de frais d'expédition + frais de remise en stock de 10 % »
        ('Où acheter un vélo Elekwheels en France ?',
         'Sur elekwheels.com, la boutique de la marque : livraison gratuite en France en 3 à 7 jours ouvrés selon Elekwheels. '
         'Un retour est possible sous 14 jours, avec 80 € de frais d’envoi et 10 % de frais de remise en stock pour un vélo neuf.'),
        # fiches : « Vitesse maximale 25 km/h », « Moteur sans balais de 250 W », « Certification CE EN15194 » (C1, C2, C3, E3)
        ('Les vélos Elekwheels sont-ils autorisés sur la voie publique ?',
         'Oui : la marque annonce une assistance limitée à 25 km/h et un moteur de 250 W, les limites d’un vélo à assistance électrique en France.'),
    ],
}


FIIDO = {
    'titre': 'Fiido : la marque et ses vélos électriques',
    'h1': 'Fiido : les modèles',
    # releve_fiido.json (fiches fr.fiido.com du 27/12/2026) : 6 vélos, 250 W, 25 km/h
    'chapo': 'Vélos électriques de ville, à gros pneus et cargo de la marque Fiido, vendus sur fr.fiido.com.',
    'hero': ('produits/fiido-c11-pro-g2.webp', 'Vélo électrique Fiido C11 Pro'),
    'univers': [('velo-ville', 'Vélos de ville', 'produits/fiido-c11-g1.webp'),
                ('velo-gros-pneus', 'Gros pneus et cargo', 'produits/fiido-t2-g1.webp')],
    'campagne': [],
    'texte': [],
    'faq': [
        ('Où acheter un vélo Fiido en France ?',
         'Sur fr.fiido.com, la boutique de la marque : livraison gratuite, avec 5 à 10 jours ouvrés annoncés pour les vélos. '
         'Un retour est possible sous 30 jours, avec les frais d’envoi aller-retour à votre charge.'),
        ('Les vélos Fiido sont-ils autorisés sur la voie publique ?',
         'Les six modèles présentés ici sont annoncés avec un moteur de 250 W et une assistance limitée à 25 km/h, '
         'les limites d’un vélo à assistance électrique en France.'),
    ],
}


ENGWE = {
    'titre': 'Engwe : la marque et ses vélos électriques',
    'h1': 'Engwe : les modèles',
    # releve_engwe.json (fiches fr.engwe.com du 27/12/2026) : 24 vélos et 2 trottinettes, 25 km/h
    'chapo': 'Vélos et trottinettes électriques de la marque Engwe, vendus sur fr.engwe.com.',
    'hero': ('produits/engwe-m20-g3.webp', 'Vélo électrique Engwe M20'),
    'univers': [('velo-ville', 'Vélos de ville', 'produits/engwe-p275-se-g1.webp'),
                ('velo-gros-pneus', 'Vélos à gros pneus', 'produits/engwe-m20-g1.webp'),
                ('urbaine', 'Trottinettes', 'produits/engwe-y1000-g1.webp')],
    'campagne': [],
    'texte': [],
    'faq': [
        ('Où acheter un vélo Engwe en France ?',
         'Sur fr.engwe.com, la boutique française de la marque : livraison annoncée gratuite, expédition au troisième jour ouvré. '
         'Un retour est possible sous 30 jours, avec les frais de retour à votre charge.'),
        ('Les vélos Engwe sont-ils autorisés sur la voie publique ?',
         'Les modèles publiés ici sont annoncés à 25 km/h. Un vélo à assistance doit aussi se limiter à 250 W : quand une fiche ne précise pas la puissance, '
         'comme pour le M20 ou la gamme X20, X24 et X26, faites-la confirmer par la marque avant de rouler sur la voie publique.'),
    ],
}


ISCOOTER = {
    'titre': 'iScooter : la marque et ses trottinettes électriques',
    'h1': 'iScooter : les modèles',
    # releve_iscooter.json (fiches iscooterglobal.eu/fr du 27/12/2026) : 6 trottinettes de 16 à 25 km/h
    'chapo': 'Trottinettes électriques pour adulte et pour enfant de la marque iScooter, vendues sur iscooterglobal.eu.',
    'hero': ('produits/iscooter-v5-pro-g10.webp', 'Trottinette électrique iScooter V5 Pro en ville'),
    'univers': [('urbaine', 'Trottinettes urbaines', 'produits/iscooter-v5-pro-g9.webp'),
                ('tout-terrain', 'Trottinettes tout-terrain', 'produits/iscooter-ix7-pro-g11.webp'),
                ('trottinette-enfant', 'Enfants', 'produits/iscooter-k6-g1.webp')],
    'campagne': [],
    'texte': [],
    'faq': [
        ('Où acheter une trottinette iScooter en France ?',
         'Sur iscooterglobal.eu, la boutique de la marque pour l’Europe. Les frais de port dépendent du modèle et s’ajoutent au prix ; '
         'le transport vers la France est annoncé en 3 à 5 jours ouvrés.'),
        ('Les trottinettes iScooter sont-elles autorisées sur la voie publique ?',
         'Les six modèles sont annoncés à 25 km/h au plus. La voie publique reste interdite avant 14 ans : les modèles pour enfant sont réservés au terrain privé. '
         'La certification de l’iX7 Pro est espagnole.'),
    ],
}
