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
"""

ACCUEIL = {
    # APR « aucun véhicule n'est vendu ici » ; CAT source_url = fiches des fabricants ; composants « Prix relevé le … »
    'chapo': 'Nous comparons des trottinettes électriques et des scooters pliables de plusieurs marques, à partir des fiches des '
             'fabricants et de prix datés. Aucun véhicule n’est vendu ici : la commande se fait sur le site du marchand.',
    # LA « location longue durée : un acompte, puis une mensualité fixe pendant 12, 24 ou 36 mois » ; AVA Ultra/Circular « réparations comprises »
    'louer': 'Une mensualité fixe sur 12, 24 ou 36 mois, réparations comprises pour les trottinettes : sur le site, la location est '
             'aujourd’hui proposée par Augment seulement.',
    # APR « sur toute la durée du contrat, la location revient plus cher que l'achat comptant » ; AVI S9 « L'entretien et les pannes hors garantie sont pour vous »
    'acheter': 'Sur plusieurs années, l’achat revient moins cher que la location ; en échange, l’entretien et les pannes hors '
               'garantie sont pour vous.',
    'reassurance': [
        # composants.py « Prix relevé le %s » ; AVI « Ce prix vient du flux de notre partenaire… Le prix affiché sur isinwheel.fr… fait foi » ; APR « tunnel de commande »
        ('Prix relevés et datés', 'Chaque prix porte sa date de relevé, sur le site du fabricant ou dans le flux de notre '
                                  'partenaire d’affiliation. Le prix du marchand au moment de la commande fait foi.'),
        # CAT vitesse_max 25 pour toutes les trottinettes ; AVI « Bridée à 25 km/h à la livraison » ; S45 « c'est un cyclomoteur »
        ('Limitées à 25 km/h', 'Les trottinettes du comparatif sont bridées à 25 km/h à la livraison, la limite légale. Les '
                               'scooters 45 km/h sont des cyclomoteurs et ont leur propre page.'),
        # CAT modes (achat / location) ; AVA et AVI : sections « Prix » de chaque avis
        ('Louer ou acheter', 'Pour chaque modèle, nous indiquons s’il se loue, s’il s’achète ou les deux, et ce que chaque '
                             'formule comprend.'),
        # APR « Les boutons vers augment.eco sont des liens partenaires… Cela ne change rien au prix que vous payez »
        ('Liens directs', 'Les boutons mènent à la page du modèle chez le marchand. Ce sont des liens partenaires : ils ne '
                          'changent pas le prix que vous payez.'),
    ],
    'faq': [
        # LA en_bref « Sur 12 mois avec l'acompte maximal… presque le prix d'achat » / « Sur 36 mois, la location revient plus cher » ; LA FAQ 1
        ('Vaut-il mieux louer ou acheter sa trottinette électrique ?',
         'Tout dépend de la durée. Sur 12 mois avec un acompte élevé, louer une Agaru Ultra coûte presque son prix d’achat, '
         'réparations comprises. Sur 24 ou 36 mois, la location revient plus cher que l’achat comptant.'),
        # REG « La vitesse maximale est de 25 km/h » ; « En ville : sur les pistes et bandes cyclables… Sinon, sur les routes limitées à 50 km/h » ; « Sur le trottoir : non, sauf autorisation locale »
        ('À quelle vitesse et où peut rouler une trottinette électrique ?',
         '25 km/h au maximum. En ville, elle roule sur les pistes et bandes cyclables quand il y en a, sinon sur les routes '
         'limitées à 50 km/h. Le trottoir est interdit, sauf autorisation locale.'),
        # REG « doit être couverte par une assurance responsabilité civile » ; « en cas d'accident, les frais seraient pour vous » ; encadré « contrat habitation »
        ('L’assurance est-elle obligatoire pour une trottinette électrique ?',
         'Oui, une assurance responsabilité civile. Sans elle, vous risquez une amende et, en cas d’accident, les frais sont '
         'pour vous. Vérifiez votre contrat habitation : certains couvrent déjà les engins de déplacement personnels.'),
        # REG « Depuis le décret du 31 août 2023, il faut avoir au moins 14 ans » ; S45 « permis AM… dès 14 ans… ou le permis B »
        ('À partir de quel âge peut-on rouler en trottinette électrique ?',
         'À partir de 14 ans, depuis le décret du 31 août 2023. Pour un scooter électrique 45 km/h, il faut en plus le permis '
         'AM, accessible dès 14 ans, ou le permis B.'),
        # APR « Les prix sont relevés dans le tunnel de commande d'augment.eco » ; AVI « Ce prix vient du flux de notre partenaire » ; composants « Prix relevé le »
        ('Comment les prix sont-ils relevés ?',
         'Selon la marque, dans le tunnel de commande du fabricant ou dans le flux de notre partenaire d’affiliation. Chaque '
         'prix est daté, et celui du marchand au moment de la commande fait foi.'),
        # APR « liens partenaires (programme d'affiliation AWIN). Si vous commandez après avoir cliqué, Augment nous verse une commission. Cela ne change rien au prix »
        # marques.json : awinmid pour augment et isinwheel
        ('Comment le site est-il financé ?',
         'Par l’affiliation. Si vous commandez après avoir cliqué sur un de nos liens, le marchand nous verse une commission. '
         'Votre prix ne change pas, et cela ne modifie ni nos chiffres ni nos comparaisons.'),
    ],
}

CATEGORIES = {
    # ------------------------------------------------------------------------------------------ catalogue complet
    'trottinettes': {
        'titre': 'Trottinettes électriques : comparatif, location et achat',
        'h1': 'Toutes les trottinettes électriques comparées',
        'chapo': 'Les trottinettes du site côte à côte : autonomie, poids, garantie, achat ou location. Partez de votre '
                 'trajet, le modèle viendra ensuite.',
        'texte': [
            # BAT « Au quotidien, comptez plutôt 70 à 85 % de ce chiffre… le poids du conducteur, les montées, le mode de vitesse et la température »
            # CAT S9 moins_adapte « Plus d'une dizaine de kilomètres par jour : 25 km annoncés » ; CAT Ultra pour_qui « Trajets quotidiens de 10 à 25 km aller-retour »
            'Commencez par la distance de votre trajet, aller et retour. L’autonomie annoncée est mesurée dans de bonnes '
            'conditions : au quotidien, comptez plutôt 70 à 85 % de ce chiffre, moins en hiver ou dans les côtes. Une '
            'trottinette annoncée à 25 km suffit pour quelques kilomètres par jour. Pour 10 à 25 km aller-retour sans '
            'recharger tous les soirs, il faut une batterie nettement plus grosse.',
            # CAT usage « urbaine » / « tout-terrain » ; AVI GT2 « En ville, ce gabarit devient vite encombrant »
            'Regardez ensuite où vous roulez. Pour la ville, le poids, le pliage et les pneus comptent plus que la puissance : '
            'notre page sur les trottinettes urbaines détaille ces critères. Si vous quittez souvent le bitume, une '
            'trottinette tout-terrain a d’autres priorités, et un autre gabarit, plus lourd à porter et à ranger.',
            # APR « la location revient plus cher que l'achat comptant » ; LA « le service de réparation tout compris est inclus » ; AVI « Achat seul : pas de location »
            'Choisissez aussi la formule. L’achat revient moins cher si vous gardez la trottinette plusieurs années, mais les '
            'pannes hors garantie sont pour vous. La location coûte plus sur la durée et comprend les réparations. Tous les '
            'modèles ne proposent pas les deux : le tableau l’indique pour chacun.',
            # AVI garanties S9 2 ans, S9MAX et GT2 1 an, batterie GT2 6 mois ; CAT S9MAX moins_adapte « les pneus pleins restent plus fermes que des pneus à air »
            'Enfin, comparez la garantie et les pneus. La garantie varie du simple au double selon les modèles achetés, et la '
            'batterie peut être couverte moins longtemps que le reste. Les pneus à air amortissent mieux les pavés ; les '
            'pneus pleins ne crèvent pas, mais roulent plus ferme. Tous les prix affichés sont datés : celui du marchand au '
            'moment de la commande fait foi.',
        ],
        'faq': [
            # BAT « comptez plutôt 70 à 85 % de ce chiffre »
            ('Quelle autonomie attendre au quotidien ?',
             'Plutôt 70 à 85 % de l’autonomie annoncée. Le poids du conducteur, les montées, le mode de vitesse et le froid '
             'la font baisser.'),
            # CAT vitesse_max 25 ; AVI phrase_vitesse « isinwheel annonce un mode débridé… au-delà de 25 km/h, la trottinette n'est plus autorisée sur la voie publique »
            ('Toutes ces trottinettes sont-elles limitées à 25 km/h ?',
             'Oui, à la livraison. Certains modèles annoncent un mode débridé : au-delà de 25 km/h, une trottinette n’est '
             'plus autorisée sur la voie publique.'),
            # CAT Ultra pour_qui « Salariés qui roulent tous les jours et ne veulent pas gérer l'entretien » ; LA « vous roulez tous les jours et une panne vous mettrait dans l'embarras »
            ('Quelle trottinette choisir pour aller au travail ?',
             'Une trottinette dont l’autonomie réelle couvre votre aller-retour avec de la marge, et dont le poids reste '
             'supportable si vous la portez. Si une panne vous mettrait dans l’embarras, regardez la location, réparations '
             'comprises.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ location
    'a-louer': {
        'titre': 'Trottinette électrique à louer : abonnement et réparations comprises',
        'h1': 'Louer une trottinette électrique',
        'chapo': 'Une mensualité fixe et les réparations comprises, sans gérer l’entretien. Sur le site, la location est '
                 'aujourd’hui proposée par Augment seulement.',
        'texte': [
            # LA « La location longue durée (Augment parle d'abonnement ou de leasing) : un acompte, puis une mensualité fixe pendant 12, 24 ou 36 mois »
            # LA tableau 36 mois : acompte 399 → 16,95 / acompte 59 → 29,95 (plus l'acompte est élevé, plus la mensualité baisse)
            'Seule Augment propose aujourd’hui la location sur le site. Son abonnement est une location longue durée : un '
            'acompte, puis une mensualité fixe pendant 12, 24 ou 36 mois. Plus l’acompte est élevé, plus la mensualité est '
            'basse. Vous n’êtes pas propriétaire de la trottinette pendant le contrat.',
            # LA « en location, le service de réparation tout compris est inclus pour l'Agaru Ultra. Pneu crevé, frein usé, batterie fatiguée, accident… trottinette de remplacement »
            # AVA Circular « réparations et remplacements gratuits, usure naturelle, accidents et pannes, selon Augment » ; AVA Ultra FAQ « La couverture contre le vol est en option »
            'Ce que vous payez en plus de l’achat, c’est l’entretien. L’abonnement couvre les réparations et le remplacement '
            'des pièces : pneus, freins, batterie, pannes et accidents. Pour l’Agaru Ultra, Augment envoie une trottinette de '
            'remplacement le temps de la réparation. La couverture contre le vol reste en option.',
            # LA « Sur 12 mois avec l'acompte maximal… presque le prix d'achat » ; « Sur trois ans, la location revient environ deux fois plus cher que l'achat comptant »
            # LA « Louer, c'est fait pour vous si… vous roulez tous les jours… votre situation peut changer d'ici un an ou deux »
            'Le calcul dépend de la durée. Sur 12 mois avec l’acompte le plus élevé, louer une Agaru Ultra coûte presque son '
            'prix d’achat. Sur 36 mois, la location revient environ deux fois plus cher que l’achat comptant. Elle se '
            'justifie si vous roulez tous les jours et qu’une panne vous mettrait dans l’embarras, ou si votre situation peut '
            'changer d’ici un an ou deux.',
            # CAT Ultra pour_qui « 10 à 25 km aller-retour » ; CAT Circular « reconditionnée », « Petits trajets », 14,5 kg
            # LA encadré « retourner le véhicule dans les 14 premiers jours de l'abonnement… racheter la trottinette en payant le solde restant » ; FMD/LA « forfait mobilités durables »
            'Le modèle suit vos trajets : l’Agaru Ultra pour 10 à 25 km aller-retour par jour, la Circular 210 Super, '
            'reconditionnée et plus légère, pour les petits trajets. Augment permet de rendre le véhicule dans les 14 premiers '
            'jours, puis de le racheter en payant le solde. Si votre employeur propose le forfait mobilités durables, une '
            'partie de la location peut être prise en charge.',
        ],
        'faq': [
            # AVA Ultra FAQ « Les réparations et le remplacement des pièces, batterie comprise, pendant toute la durée de l'abonnement… La couverture contre le vol est en option »
            # REG encadré « Elle ne remplace pas la responsabilité civile »
            ('Que comprend la location d’une trottinette électrique ?',
             'Chez Augment, les réparations et le remplacement des pièces, batterie comprise, pendant tout l’abonnement. La '
             'couverture contre le vol est en option et ne remplace pas l’assurance responsabilité civile, obligatoire.'),
            # LA FAQ « Augment propose une option d'achat à la fin de l'abonnement, ou à tout moment en payant le solde restant »
            ('Peut-on acheter la trottinette à la fin de la location ?',
             'Oui. Augment propose une option d’achat à la fin de l’abonnement, ou à tout moment en payant le solde restant.'),
            # LA encadré « Augment permet de retourner le véhicule dans les 14 premiers jours de l'abonnement »
            ('Peut-on changer d’avis après avoir loué ?',
             'Oui. Augment permet de retourner le véhicule dans les 14 premiers jours de l’abonnement.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ achat
    'a-acheter': {
        'titre': 'Trottinette électrique à acheter : comparatif et garanties',
        'h1': 'Acheter une trottinette électrique',
        'chapo': 'Payer une fois et la garder : les trottinettes vendues à l’achat, avec ce que couvre la garantie et ce '
                 'qui reste à votre charge.',
        'texte': [
            # LA « Vous voulez la garder 4 ou 5 ans et bricoler vous-même ? L'achat est plus logique » ; « vous êtes à l'aise avec l'entretien de base (pneus, freins) »
            # BAT « l'élément le plus cher à remplacer : la batterie »
            'L’achat devient plus intéressant que la location dès que vous gardez la trottinette plusieurs années. En '
            'échange, l’entretien vous revient : pneus, freins et, un jour, la batterie, la pièce la plus chère à remplacer. '
            'Si vous êtes à l’aise avec l’entretien de base, c’est la formule logique.',
            # AVI S9 « garantie de 2 ans », S9MAX « 1 an », GT2 « 1 an, et 6 mois seulement pour la batterie » ; AVI S9 « L'entretien et les pannes hors garantie sont pour vous »
            'Comparez d’abord la garantie, qui couvre les premières pannes. Elle change d’un modèle à l’autre : deux ans pour '
            'l’isinwheel S9, un an pour la S9MAX et la GT2, dont la batterie n’est garantie que six mois. Une fois la garantie '
            'passée, les réparations sont à vos frais.',
            # CAT Smart FAQ « le service de réparation tout compris est une option à l'achat » ; « elle ne se loue pas en France »
            # CAT Circular moins_adapte « elle n'existe qu'en abonnement » ; AVI « livraison gratuite en France »
            'Regardez ensuite ce qui accompagne l’achat. L’Agaru Smart ne se loue pas en France, mais son service de '
            'réparation tout compris peut s’ajouter en option. Les trottinettes isinwheel s’achètent seules, livrées '
            'gratuitement en France selon la marque. À l’inverse, la Circular 210 Super ne se vend pas : elle n’existe qu’en '
            'abonnement.',
            # LOA « Le paiement en plusieurs fois est un crédit : vous êtes propriétaire tout de suite, mais vous payez des intérêts » ; CAT Smart FAQ « Un crédit vous engage et doit être remboursé »
            # AVI « Ce prix vient du flux de notre partenaire et peut changer d'un jour à l'autre… fait foi »
            'Si le prix comptant pèse, certaines marques proposent le paiement en plusieurs fois. Chez Augment, c’est un '
            'crédit PayPal : vous êtes propriétaire tout de suite, mais vous payez des intérêts et le crédit vous engage. '
            'Comparez le coût total. Les prix affichés sont datés et peuvent changer d’un jour à l’autre : celui du marchand '
            'au moment de la commande fait foi.',
        ],
        'faq': [
            # AVI garanties ; GT2 « 6 mois pour la batterie »
            ('Quelle garantie pour une trottinette électrique achetée ?',
             'Elle dépend du modèle : chez isinwheel, deux ans pour la S9, un an pour la S9MAX et la GT2. Vérifiez aussi la '
             'batterie : sur la GT2, elle n’est garantie que six mois.'),
            # CAT Smart FAQ « Oui, avec un crédit PayPal sur plusieurs mois. Un crédit vous engage et doit être remboursé » ; LOA « TAEG… intérêts »
            ('Peut-on payer une trottinette électrique en plusieurs fois ?',
             'Chez Augment, oui, avec un crédit PayPal sur plusieurs mois. C’est un crédit : il coûte des intérêts, vous '
             'engage et doit être remboursé.'),
            # LA en_bref « Sur 36 mois, la location revient plus cher que l'achat comptant » ; LA FAQ 1
            ('L’achat revient-il moins cher que la location ?',
             'Sur 24 ou 36 mois, oui. La location ne se rapproche du prix d’achat que sur 12 mois avec un acompte élevé, et '
             'elle comprend alors les réparations.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ ville
    'urbaines': {
        'titre': 'Trottinette électrique urbaine : bien la choisir pour la ville',
        'h1': 'Trottinettes électriques pour la ville',
        'chapo': 'En ville, le poids, les pneus et l’étanchéité comptent plus que la puissance. Voici comment trancher '
                 'selon votre trajet.',
        'texte': [
            # REG « En ville : sur les pistes et bandes cyclables quand il y en a. Sinon, sur les routes limitées à 50 km/h » ; « Sur le trottoir : non, sauf autorisation locale… descendez et marchez à côté »
            # TOS en_bref « Pour les trajets de moins de 6 km en centre-ville, la trottinette est imbattable grâce au réseau cyclable »
            'En ville, une trottinette électrique roule sur les pistes et bandes cyclables quand il y en a, sinon sur les '
            'routes limitées à 50 km/h. Sur les trajets de moins de 6 km en centre-ville, ce réseau lui permet d’éviter les '
            'bouchons. Le trottoir reste interdit, sauf autorisation locale : il faut alors descendre et marcher à côté.',
            # CAT S9 « 11,3 kg : elle se porte sans trop de peine dans un escalier ou un train » ; CAT Circular 14,5 kg « porter leur trottinette dans un escalier ou un train »
            # TOS « Avec ses 20,7 kg, l'Agaru Ultra peut être montée sur un ou deux étages sans ascenseur… un peu d'effort » ; TRA « doit être pliée… Les règles varient selon le transporteur et la ligne »
            'Si votre trajet passe par un escalier, un tram ou un train, le poids décide. L’isinwheel S9 (11,3 kg) et la '
            'Circular 210 Super (14,5 kg) se portent sans trop de peine ; une Agaru, autour de 20 kg, se monte sur un ou deux '
            'étages avec un effort. Dans le train, la trottinette doit être pliée, et les règles varient selon le transporteur '
            'et la ligne.',
            # CAT S9MAX « Pneus pleins de 10 pouces : pas de crevaison » / « les pneus pleins restent plus fermes que des pneus à air » ; AVI S9MAX « suspensions… pour compenser en partie la fermeté »
            # PLU en_bref « les pneus pleins sans air sont de véritables patinoires sur bandes blanches »
            'Les pneus font le confort. Les pneus à air de 10 pouces des Agaru amortissent mieux les pavés et les bosses, mais '
            'peuvent crever. Les pneus pleins de la S9MAX suppriment la crevaison ; ils roulent plus ferme et glissent '
            'davantage sur les bandes blanches mouillées. Ses suspensions avant et arrière compensent en partie.',
            # CAT étanchéité : Agaru IPX5, S9 et S9MAX IP54 ; PLU « IPX5… interdit formellement l'immersion dans les flaques profondes »
            # CAT Circular « Batterie amovible, à recharger chez soi ou au bureau »
            'Pour rouler par tous les temps, regardez l’indice d’étanchéité : IPX5 pour les Agaru, IP54 pour les S9 et S9MAX. '
            'Aucun ne protège d’une immersion, alors évitez les flaques profondes. Enfin, une batterie amovible, comme celle '
            'de la Circular 210 Super, se recharge à la maison ou au bureau quand la trottinette reste en bas.',
        ],
        'faq': [
            # CAT poids S9 11,3 ; Circular 14,5 ; TOS « 20,7 kg… un ou deux étages… un peu d'effort »
            ('Quel poids pour une trottinette de ville ?',
             'Si vous la portez souvent, visez le plus léger : 11,3 kg pour l’isinwheel S9, 14,5 kg pour la Circular 210 '
             'Super. Les Agaru, autour de 20 kg, se montent sur un ou deux étages avec un effort.'),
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
        'texte': [
            # CAT GT2 pour_qui « Ceux qui quittent souvent le bitume : chemins, graviers, routes de campagne » ; CAT GT2 vitesse_max 25
            # REG « Hors agglomération : sur les voies vertes et pistes cyclables. Les routes ne sont autorisées que si le maire ou le préfet l'a prévu »
            'Une trottinette tout-terrain sert à quitter le bitume : chemins, graviers, routes de campagne. Elle reste une '
            'trottinette électrique au sens de la loi, limitée à 25 km/h. Hors agglomération, elle roule sur les voies vertes '
            'et les pistes cyclables ; sur les routes, seulement si le maire ou le préfet l’a prévu.',
            # CAT GT2 pneus « Tout-terrain, 11 pouces », suspensions « Quatre ressorts, avant et arrière » ; CAT Agaru / S9MAX pneus 10 pouces ; AVI GT2 NeozOne « apprécie le confort des suspensions »
            'Commencez par les pneus et les suspensions. La GT2 a des pneus tout-terrain de 11 pouces, quand l’Agaru et la '
            'S9MAX roulent sur des roues de 10 pouces. Elle a aussi quatre ressorts de suspension, à l’avant et à '
            'l’arrière, dont NeozOne souligne le confort dans son essai.',
            # CAT GT2 freins « Disques à l'avant et à l'arrière, freins électroniques » ; CAT Agaru « Disque mécanique à l'arrière, eABS à l'avant » ; CAT S9 « Disque à l'arrière et frein électronique »
            'Regardez ensuite le freinage, surtout si vos chemins descendent. La GT2 a un frein à disque à l’avant et un à '
            'l’arrière, doublés de freins électroniques. Les trottinettes urbaines du site se contentent le plus souvent d’un '
            'seul disque, à l’arrière.',
            # AVI GT2 « 1 200 W », « 35 % de pente maximale » ; AVI S9 « 350 W… 20 % de pente maximale » ; BAT « les montées… la font varier » ; AVI GT2 NeozOne « environ 50 km… usage mixte »
            'Pour les côtes, comparez la puissance et la pente maximale annoncée : 1 200 W et 35 % pour la GT2, contre 350 W '
            'et 20 % pour une petite trottinette de ville comme la S9. Les montées font baisser l’autonomie : la GT2 annonce '
            '60 km, NeozOne en a mesuré environ 50 en usage mixte.',
            # CAT GT2 moins_adapte « elle pèse 22 à 22,5 kg » / « 1 an, et 6 mois pour la batterie » ; AVI GT2 « L'encombrement… moins facile à ranger qu'une trottinette urbaine »
            'Tout cela se paie en poids et en place. La GT2 pèse 22 à 22,5 kg, se porte mal dans un escalier et se range moins '
            'facilement qu’une trottinette urbaine. Sa garantie est d’un an, et de six mois pour la batterie. Si vous roulez '
            'surtout en ville, une trottinette urbaine sera plus simple à vivre.',
        ],
        'faq': [
            # REG « Hors agglomération… Les routes ne sont autorisées que si le maire ou le préfet l'a prévu, et alors casque, équipement réfléchissant et feux allumés sont obligatoires »
            ('Une trottinette tout-terrain peut-elle rouler partout ?',
             'Non. Elle reste limitée à 25 km/h. Hors agglomération, elle roule sur les voies vertes et les pistes cyclables, '
             'et sur route seulement si le maire ou le préfet l’a prévu, avec alors casque, équipement réfléchissant et feux '
             'allumés.'),
            # CAT GT2 FAQ « NeozOne a mesuré environ 50 km en usage mixte, pour 60 km annoncés »
            ('Quelle autonomie pour une trottinette tout-terrain ?',
             'Pour la GT2, isinwheel annonce 60 km avec une batterie de 720 Wh. Dans son essai, NeozOne a mesuré environ 50 km '
             'en usage mixte.'),
            # CAT GT2 moins_adapte « Les trajets urbains avec escaliers ou transports en commun : elle pèse 22 à 22,5 kg »
            ('Une trottinette tout-terrain convient-elle aussi à la ville ?',
             'Elle y roule, mais son poids et son gabarit gênent dans les escaliers et les transports en commun. Pour un '
             'usage surtout urbain, une trottinette de ville est plus pratique.'),
        ],
    },
    # ------------------------------------------------------------------------------------------ scooters 45 km/h
    'scooters-electriques': {
        'titre': 'Scooter électrique pliable 45 km/h : règles et choix',
        'h1': 'Scooters électriques pliables 45 km/h',
        'chapo': 'Plus rapide qu’une trottinette et rangé chez soi une fois plié, le scooter électrique 45 km/h est un '
                 'cyclomoteur : permis, immatriculation et assurance entrent en jeu.',
        'texte': [
            # S45 « Dès qu'un véhicule électrique dépasse 25 km/h et monte jusqu'à 45 km/h… c'est un cyclomoteur, catégorie L1e. Les règles des trottinettes ne s'appliquent plus »
            # TOS FAQ « a l'obligation de circuler sur la chaussée et n'a pas le droit d'emprunter les pistes ou bandes cyclables »
            'Dès qu’un véhicule électrique monte jusqu’à 45 km/h, il change de famille : c’est un cyclomoteur, catégorie L1e. '
            'Les règles des trottinettes ne s’appliquent plus. Il roule sur la chaussée, avec les voitures, et n’a pas le '
            'droit d’emprunter les pistes ou bandes cyclables.',
            # S45 « permis AM (l'ancien BSR), accessible dès 14 ans après une formation courte, ou le permis B… nées avant le 1er janvier 1988 »
            # S45 « doit être immatriculé… Une plaque… assurance de véhicule motorisé, au minimum la responsabilité civile » ; « casque homologué et gants homologués sont obligatoires »
            'Pour le conduire, il faut le permis AM, accessible dès 14 ans après une formation courte, ou le permis B. Les '
            'personnes nées avant le 1er janvier 1988 en sont dispensées. Il doit être immatriculé, porter une plaque et être '
            'assuré comme un véhicule motorisé. Casque homologué et gants homologués sont obligatoires à chaque trajet.',
            # S45 « se replie à 1 265 × 350 × 1 180 mm. Il entre dans un ascenseur » ; « 36 kg batterie comprise : on le roule plus qu'on ne le porte » ; « batterie de 1 080 Wh est amovible »
            # TOS « laisser le châssis dans un local à vélos… ne monter que la batterie chez vous »
            'Le pliage règle la question du stationnement. L’E-scooter 360 d’Augment se replie à 1 265 × 350 × 1 180 mm et '
            'entre dans la plupart des ascenseurs. À 36 kg, il se roule mais ne se porte pas dans un escalier. Sa batterie de 1 080 Wh est '
            'amovible : sans ascenseur, laissez le scooter dans un local à vélos et montez seulement la batterie. Mesurez '
            'votre ascenseur avant de choisir.',
            # TOS en_bref « moins de 6 km en centre-ville, la trottinette est imbattable » / « Au-delà de 8 km ou sur des axes périurbains limités à 50 km/h, le scooter 45 km/h fait gagner un temps précieux »
            # S45 / LA « il n'inclut pas le service de réparation tout compris : garantie constructeur de 2 ans, 5 ans sur le cadre » ; CAT 360 modes achat + location
            'Face à une trottinette, il se justifie au-delà de 8 km ou sur des axes limités à 50 km/h, où il fait gagner du '
            'temps. Sur moins de 6 km en centre-ville, la trottinette reste plus pratique. Il s’achète ou se loue, mais même '
            'en location il n’a pas le service de réparation tout compris des Agaru : il est couvert par une garantie de 2 '
            'ans, 5 ans sur le cadre.',
        ],
        'faq': [
            # S45 FAQ « Le permis AM (ex-BSR) ou le permis B. Les personnes nées avant le 1er janvier 1988 en sont dispensées »
            ('Quel permis pour un scooter électrique 45 km/h ?',
             'Le permis AM (ex-BSR) ou le permis B. Les personnes nées avant le 1er janvier 1988 en sont dispensées pour un '
             'cyclomoteur.'),
            # S45 FAQ « il doit avoir une carte grise, une plaque et une assurance »
            ('Un scooter électrique pliable doit-il être immatriculé ?',
             'Oui. Un scooter électrique qui roule jusqu’à 45 km/h est un cyclomoteur (catégorie L1e) : il lui faut une carte '
             'grise, une plaque et une assurance.'),
            # TOS FAQ « n'a pas le droit d'emprunter les pistes ou bandes cyclables »
            ('Peut-on rouler sur les pistes cyclables avec un scooter 45 km/h ?',
             'Non. Un cyclomoteur circule sur la chaussée et n’a pas le droit d’emprunter les pistes ou bandes cyclables.'),
        ],
    },
}

ISINWHEEL = {
    'titre': 'isinwheel : avis sur la marque et ses trottinettes électriques',
    'h1': 'isinwheel : nos avis sur ses trottinettes électriques',
    # marques.json vendeur isinwheel.fr ; AVI « Pas de location » ; AVI « Peut-on débrider… »
    'chapo': 'Une marque de trottinettes électriques vendue en France sur isinwheel.fr, à l’achat seulement. Ce que nous '
             'savons de ses modèles, de leurs garanties et de la question du débridage.',
    'texte': [
        # marques.json vendeur « https://www.isinwheel.fr/ » ; AVI « Achat seul : pas de location ni de service de réparation compris »
        # AVI S9/S9MAX « livraison gratuite en France, en 2 à 3 jours depuis un entrepôt français, selon isinwheel » ; GT2 « livraison gratuite en France »
        # AVI bref « Nous ne l'avons pas encore essayée : cette fiche s'appuie sur la fiche officielle d'isinwheel (et sur l'essai de NeozOne pour la GT2) »
        'isinwheel vend ses trottinettes électriques en France sur isinwheel.fr, à l’achat seulement : pas de location ni de '
        'service de réparation compris. La livraison est gratuite en France ; pour la S9 et la S9MAX, la marque annonce 2 à 3 '
        'jours depuis un entrepôt français. Nous n’avons pas encore essayé ces modèles : nos avis s’appuient sur les fiches '
        'officielles d’isinwheel et, pour la GT2, sur l’essai de NeozOne.',
        # CAT S9 « Petits trajets » ; CAT S9MAX « Pneus pleins… pas de crevaison », « Suspensions à l'avant et à l'arrière » ; CAT GT2 usage tout-terrain ; AVI GT2 « siège en option »
        'Les modèles que nous suivons couvrent la ville et les chemins. La S9, légère, vise les petits trajets. La S9MAX mise '
        'sur des pneus pleins et une double suspension pour en finir avec les crevaisons. La GT2 est une trottinette '
        'tout-terrain, plus lourde, avec un siège en option.',
        # AVI garanties S9 2 ans, S9MAX 1 an, GT2 1 an et batterie 6 mois ; AVI S9 « L'entretien et les pannes hors garantie sont pour vous »
        'Les garanties diffèrent d’un modèle à l’autre : 2 ans pour la S9, 1 an pour la S9MAX et la GT2, dont la batterie '
        'n’est garantie que 6 mois. Après, l’entretien et les pannes sont pour vous.',
        # AVI « Ce prix vient du flux de notre partenaire et peut changer d'un jour à l'autre. Le prix affiché sur isinwheel.fr au moment de la commande fait foi » ; marques.json flux_awin
        'Les prix affichés viennent du flux du programme d’affiliation d’isinwheel. Ils peuvent changer d’un jour à l’autre : '
        'le prix affiché sur isinwheel.fr au moment de la commande fait foi.',
        # AVI phrase_vitesse « Bridée à 25 km/h à la livraison. isinwheel annonce un mode débridé » ; PHRASE_VITESSE_GT2 « l'essai de NeozOne décrit un mode débridé »
        # AVI reponse_debridage « au-delà, elle n'est plus autorisée à y circuler. En cas d'accident avec un engin modifié, votre assureur peut… refuser de couvrir vos propres dommages »
        'Un point de vigilance : ces trottinettes sont bridées à 25 km/h à la livraison, mais elles se débrident. isinwheel '
        'annonce un mode débridé pour la S9 et la S9MAX, et l’essai de NeozOne en décrit un pour la GT2. Au-delà de 25 km/h, '
        'rouler sur la voie publique est interdit. En cas d’accident avec un engin modifié, votre assureur peut refuser de '
        'couvrir vos propres dommages. Nous ne donnons aucune indication sur le débridage.',
    ],
    'faq': [
        # marques.json ; AVI « livraison gratuite en France » ; AVI boutons « Voir la S9 sur isinwheel.fr »
        ('Où acheter une trottinette isinwheel en France ?',
         'Sur isinwheel.fr, la boutique de la marque, avec une livraison gratuite en France selon isinwheel. Nos boutons '
         'mènent directement à la page du modèle sur isinwheel.fr.'),
        # AVI FAQ garanties
        ('Quelle est la garantie des trottinettes isinwheel ?',
         '2 ans pour la S9, 1 an pour la S9MAX et la GT2, selon les fiches officielles d’isinwheel. La batterie de la GT2 '
         'n’est garantie que 6 mois.'),
        # AVI reponse_debridage
        ('Peut-on débrider une trottinette isinwheel ?',
         'isinwheel annonce un mode débridé sur certains modèles. Au-delà de 25 km/h, une trottinette n’est plus autorisée '
         'sur la voie publique, et votre assureur peut refuser de couvrir vos dommages. Nous ne donnons aucune indication à ce '
         'sujet.'),
        # AVI « Pas de location » ; AVI ULTRA_LOC « L'Agaru Ultra d'Augment se loue… réparations comprises »
        ('Peut-on louer une trottinette isinwheel ?',
         'Non, isinwheel les vend à l’achat seulement. Sur le site, la location est proposée par Augment, avec les '
         'réparations comprises.'),
    ],
}
