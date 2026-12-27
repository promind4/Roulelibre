/* Roulelibre — vidéos YouTube : liste unique, cartes et lecteur intégré.

   Pour ajouter une vidéo : ajouter une ligne à VIDEOS.
   - id : identifiant YouTube (après « v= », ou après « /shorts/ »)
   - start : seconde de départ (facultatif)
   - short : true pour une vidéo verticale (YouTube Shorts)
   - model : 'agaru' ou '360' (uniquement la gamme actuelle)
   - official : true pour une vidéo publiée par Augment
   - title : titre en français (traduit si la vidéo est dans une autre langue)
   - partner : true pour une vidéo d'un partenaire commercial d'Augment (sponsoring, etc.)
   La vidéo doit autoriser l'intégration (vérifier avec https://www.youtube.com/oembed?url=<lien>).
   Le lecteur (youtube-nocookie.com) ne se charge qu'au clic du visiteur.
   Une liste data-videos vide affiche toutes les vidéos ; data-videos="agaru" n'affiche que ce modèle
   (page Vidéos : un groupe [data-video-group] par modèle, masqué quand le filtre n'y laisse aucune vidéo). */
(function () {
  'use strict';

  var VIDEOS = [
    { id: 'mEkZi-Sf6LI', start: 46, model: 'agaru', lang: 'Français', channel: 'La Provence Médias',
      title: '[J’ai testé pour vous] la trottinette d’Augment Eco' },
    { id: 'nDMStkJ8ILA', model: '360', lang: 'Allemand', channel: 'Scooterhelden',
      title: 'Test de l’Augment 360 : puissance, confort et autonomie' },
    { id: 'aj_WF7LTzPU', model: '360', lang: 'Allemand', channel: 'Scooterhelden',
      title: 'L’Augment 360 passé au crible : un scooter à 45 km/h qui se plie facilement ?' },
    { id: '1JlCzkj85z8', model: '360', lang: 'Allemand', channel: 'ScooterheldenLive',
      title: 'Augment 360 : direction Berlin !' },
    { id: 'I5LgCb1vusg', model: '360', lang: 'Anglais', channel: 'Ajo Motorsport', partner: true, short: true,
      title: 'On s’amuse avec notre nouvel Augment 360 !' },
    { id: 'qNRi9uKldvo', model: '360', lang: 'Français', channel: 'Augment', official: true,
      title: 'Puissant. Léger. Compact. Découvrez le scooter électrique 360 d’Augment.' },
    { id: 'fX_IZyXcZLE', model: 'agaru', lang: 'Français', channel: 'Augment', official: true, short: true,
      title: 'Augment, la trottinette sans prise de tête.' },
    { id: 'wXfl3QA_Mfs', model: 'agaru', lang: 'Français', channel: 'Augment', official: true, short: true,
      title: 'La trottinette sans prise de tête' },
    { id: 'Jm-ktmSit1Y', model: 'agaru', lang: 'Français', channel: 'Augment', official: true, short: true,
      title: 'Pourquoi acheter une trottinette alors que vous pouvez louer ?' },
    // ISINWHEEL:START (généré par tools/fiches_produits.py depuis tools/data/releve_isinwheel.json, ne pas modifier à la main)
    {"id": "dI4hiwCT6ZA", "model": "isinwheel-s9", "channel": "isinwheel", "title": "Présentation de l’isinwheel S9", "official": true},
    {"id": "79P3nNr4dXE", "model": "isinwheel-s9", "channel": "isinwheel", "title": "Déballage de l’isinwheel S9", "official": true},
    {"id": "sVCYwaISgKk", "model": "isinwheel-s9", "channel": "Mc Aventure", "title": "Moins de 210 € : une vraie trottinette électrique à ce prix ? Test complet de l’isinwheel S9", "lang": "Français"},
    {"id": "mp4-isinwheel-s9max", "model": "isinwheel-s9max", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/46f5391c79e744288df638ad93d09e60/46f5391c79e744288df638ad93d09e60.HD-720p-1.6Mbps-10188271.mp4", "poster": "/img/produits/isinwheel-s9max-g1.webp"},
    {"id": "8vZvD5YrMAY", "model": "isinwheel-s9max", "channel": "isinwheel", "title": "Présentation de l’isinwheel S9MAX", "official": true},
    {"id": "l2BB4pWUoCw", "model": "isinwheel-s9max", "channel": "isinwheel", "title": "Montage et prise en main de la S9MAX", "official": true},
    {"id": "cmhmkcK9F5w", "model": "isinwheel-gt2", "channel": "isinwheel", "title": "Déballage de l’isinwheel GT2", "official": true},
    {"id": "wUfDuaczta8", "model": "isinwheel-s-nova", "channel": "isinwheel", "title": "isinwheel Commute E-scooter S Nova Pro", "official": true},
    {"id": "mp4-isinwheel-h7pro", "model": "isinwheel-h7pro", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/e8616e4454bc4c5590caba924fa1e428/e8616e4454bc4c5590caba924fa1e428.HD-720p-2.1Mbps-83838403.mp4", "poster": "/img/produits/isinwheel-h7pro-g1.webp"},
    {"id": "xfc88GOOW9c", "model": "isinwheel-h7pro", "channel": "isinwheel", "title": "Présentation de l’isinwheel H7 Pro", "official": true},
    {"id": "__5Rjrz6Bbs", "model": "isinwheel-h7pro", "channel": "Mc Aventure", "title": "Peut-on encore appeler cela une draisienne ? Déballage et test complet de l’isinwheel H7 Pro", "lang": "Français"},
    {"id": "kcGQRZHnUIs", "model": "isinwheel-h7pro", "channel": "PikaShoute", "title": "J’ai trouvé la moto électrique parfaite pour la ville ? isinwheel H7 Pro", "lang": "Français"},
    {"id": "H_cI_LcaFVo", "model": "isinwheel-h7pro", "channel": "Tazkiller85", "title": "isinwheel H7 Pro : test et avis", "lang": "Français"},
    {"id": "PWuKmF4m6Kg", "model": "isinwheel-h7pro", "channel": "isinwheel", "title": "🔧 How to Assemble Your isinwheel H7 Pro in Minutes", "official": true},
    {"id": "RsU0o4ZCbaQ", "model": "isinwheel-h7pro", "channel": "Manureva ", "title": "SCOOTER ÉLECTRIQUE A MOINS DE 750€ ! 😱 ISINWHEEL H7 PRO", "lang": "Français"},
    {"id": "wUfDuaczta8", "model": "isinwheel-s-nova-pro", "channel": "isinwheel", "title": "Présentation de l’isinwheel S-Nova Pro", "official": true},
    {"id": "Z8rrHgwiPqA", "model": "isinwheel-s-nova-pro", "channel": "isinwheel", "title": "Déballage de l’isinwheel S-Nova Pro", "official": true},
    {"id": "mp4-isinwheel-gt1", "model": "isinwheel-gt1", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/d7db5096341c4a7c9acc5d7fb8200eb1/d7db5096341c4a7c9acc5d7fb8200eb1.HD-720p-1.6Mbps-48093662.mp4", "poster": "/img/produits/isinwheel-gt1-g1.webp"},
    {"id": "78570EqEE3o", "model": "isinwheel-gt1", "channel": "isinwheel", "title": "Présentation de l’isinwheel GT1", "official": true},
    {"id": "mp4-isinwheel-gt1-dual", "model": "isinwheel-gt1-dual", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/b9055aa692764b5d9d6589bdb0306db6/b9055aa692764b5d9d6589bdb0306db6.HD-720p-1.6Mbps-83838269.mp4", "poster": "/img/produits/isinwheel-gt1-dual-g1.webp"},
    {"id": "zz9XHusqmvk", "model": "isinwheel-gt1-dual", "channel": "isinwheel", "title": "Présentation de l’isinwheel GT1 Dual", "official": true},
    {"id": "p2DgeBqkMic", "model": "isinwheel-gt1-dual", "channel": "isinwheel", "title": "Déballage de l’isinwheel GT1 Dual", "official": true},
    {"id": "EeOurUmQbB0", "model": "isinwheel-gt1-dual", "channel": "Nord Domotique ", "title": "Test de l’isinwheel GT1 Dual 1600 W : une trottinette tout-terrain qui surprend", "lang": "Français"},
    {"id": "ad07L59U6rE", "model": "isinwheel-gt1-dual", "channel": "Jake Billing", "title": "isinwheel GT1 Review - 1600W Dual Motor Off-Road Beast"},
    {"id": "c-MuRBu5-Ww", "model": "isinwheel-gt1-dual", "channel": "Kelvin Gartei", "title": "The Cheapest Dual-Motor Electric Scooter: Isinwheel GT1 Dual"},
    {"id": "9wJULvnCTbc", "model": "isinwheel-gt1-dual", "channel": "Tools&Targets", "title": "The Cheapest Dual-Motor Electric Scooter Worth Buying?...Isinwheel GT1 Dual-Motor Ride & Review!"},
    {"id": "mp4-isinwheel-gt2-pro", "model": "isinwheel-gt2-pro", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/6c68bad895ec466e906e84b2db2f5c3a/6c68bad895ec466e906e84b2db2f5c3a.HD-720p-1.6Mbps-88105205.mp4", "poster": "/img/produits/isinwheel-gt2-pro-g1.webp"},
    {"id": "h2tGtcv4rlg", "model": "isinwheel-gt2-pro", "channel": "isinwheel", "title": "Déballage de l’isinwheel GT2 Pro", "official": true},
    {"id": "mp4-isinwheel-gt4", "model": "isinwheel-gt4", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/7ac3f1fe68f94a2f8f1e52d5c6d0ce3d/7ac3f1fe68f94a2f8f1e52d5c6d0ce3d.HD-720p-4.5Mbps-59098680.mp4", "poster": "/img/produits/isinwheel-gt4-g1.webp"},
    {"id": "Wk01hbGvDE8", "model": "isinwheel-gt4", "channel": "isinwheel", "title": "Déballage de l’isinwheel GT4", "official": true},
    {"id": "LIKytSdRLRw", "model": "isinwheel-gt4", "channel": "Tazkiller85", "title": "isinwheel GT4 double moteur : test et avis", "lang": "Français"},
    {"id": "slfwJUMeGJc", "model": "isinwheel-gt4", "channel": "CYBERTECH 2099", "title": "isinwheel GT4 : une vraie machine tout-terrain pour ce prix ?", "lang": "Français"},
    {"id": "tRzfAbi4upY", "model": "isinwheel-gt4", "channel": "PikaShoute", "title": "Je ne m’attendais pas à ça… isinwheel GT4, test complet", "lang": "Français"},
    {"id": "0ovG7UGsqHE", "model": "isinwheel-gt4", "channel": "Victorobad", "title": "J’ai reçu la trottinette la plus puissante de chez Isinwheel🤯 La GT4😍 #isinwheel #trottinette", "lang": "Français"},
    {"id": "_tcuzvZSO1w", "model": "isinwheel-gt4", "channel": "TaytechTV", "title": "ISINWHEEL GT4 - ELLE ARRACHE LE BITUME POUR 800 BALLES !!", "lang": "Français"},
    {"id": "nLoNJb0iRks", "model": "isinwheel-gt4", "channel": "DaddyFamtech", "title": "isinwheel GT4 : Un MONSTRE de puissance à ce prix ? 😱 (Test)", "lang": "Français"},
    {"id": "2PiHc5Tbe7s", "model": "isinwheel-gt4", "channel": "YOTECH", "title": "CETTE TROTTINETTE ÉLECTRIQUE TOUT TERRAIN GT4 DE CHEZ ISINWHEEL EST UNE VRAIE MACHINE DE GUERRE ! ✅", "lang": "Français"},
    {"id": "oLYVvs0uBFQ", "model": "isinwheel-gt4", "channel": "Victorobad", "title": "Isinwheel GT4 | Cette trottinette coûte 800€ pour 70km/h sur voie privée !!🤯", "lang": "Français"},
    {"id": "mp4-isinwheel-gt4s", "model": "isinwheel-gt4s", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/08c879e44f4040d38b1ebd70ed0eaefd/08c879e44f4040d38b1ebd70ed0eaefd.HD-720p-4.5Mbps-89459972.mp4", "poster": "/img/produits/isinwheel-gt4s-g1.webp"},
    {"id": "Qcbk7r7_zHM", "model": "isinwheel-d1-plus", "channel": "isinwheel", "title": "Présentation de l’isinwheel D1 Plus", "official": true},
    {"id": "Kgb2LHKY6uA", "model": "isinwheel-d2", "channel": "isinwheel", "title": "Présentation de l’isinwheel D2", "official": true},
    {"id": "eWrcxA8HoQU", "model": "isinwheel-d2", "channel": "isinwheel", "title": "Déballage de l’isinwheel D2", "official": true},
    {"id": "xTwUaA_YyqE", "model": "isinwheel-r3", "channel": "Circooter", "title": "Présentation de la Circooter R3 (Raptor)", "official": true},
    {"id": "RrryvAznsLE", "model": "isinwheel-r3", "channel": "RunPlayBack", "title": "Ride Like a Raptor: Circooter Raptor Electric Scooter Test Ride & Full Review | RunPlayBack", "lang": "Français"},
    {"id": "TIwnmB6YN1g", "model": "isinwheel-r3", "channel": "MrBlack", "title": "Raptor Circooter Scooter... This is so much fun to ride!"},
    {"id": "BMOJFrisvqg", "model": "isinwheel-s7", "channel": "isinwheel", "title": "Présentation de l’isinwheel S7", "official": true},
    {"id": "IHD4BuCUpLs", "model": "isinwheel-s7", "channel": "isinwheel", "title": "Déballage de l’isinwheel S7", "official": true},
    {"id": "j8PlV-M6lYI", "model": "isinwheel-k6", "channel": "isinwheel", "title": "Présentation de l’isinwheel K6", "official": true},
    {"id": "IHD4BuCUpLs", "model": "isinwheel-k6", "channel": "isinwheel", "title": "S7 Unboxing", "official": true},
    {"id": "mp4-isinwheel-mini", "model": "isinwheel-mini", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/32a7afcf973e4efd9d2a9350e6de4a72/32a7afcf973e4efd9d2a9350e6de4a72.SD-480p-1.5Mbps-11179368.mp4", "poster": "/img/produits/isinwheel-mini-g1.webp"},
    {"id": "fgOrooYMfGo", "model": "isinwheel-mini", "channel": "isinwheel", "title": "isinwheel 2-in-1 Electric Scooter - the Best Gift for Kids", "official": true},
    {"id": "XwrHjWhcB-M", "model": "isinwheel-minispider", "channel": "isinwheel", "title": "Présentation de l’isinwheel Mini Spider", "official": true},
    {"id": "Jpf-TrE7Ds0", "model": "isinwheel-minispider", "channel": "isinwheel", "title": "Déballage de l’isinwheel Mini Spider", "official": true},
    {"id": "QcqxoWjAaxg", "model": "isinwheel-a12", "channel": "isinwheel", "title": "Déballage de l’isinwheel A12", "official": true},
    {"id": "WlVrULmljRo", "model": "isinwheel-a14", "channel": "isinwheel", "title": "Présentation de l’isinwheel A14", "official": true},
    {"id": "oe7EOs3_vU0", "model": "isinwheel-a14", "channel": "isinwheel", "title": "UNBOXING | isinwheel Electric Dirt Bike for Kids", "official": true},
    {"id": "mp4-isinwheel-eb1s", "model": "isinwheel-eb1s", "channel": "isinwheel", "title": "Vidéo du produit publiée par isinwheel", "official": true, "mp4": "https://cdn.shopify.com/videos/c/vp/8ea0657ceafd419282064491035e0c5e/8ea0657ceafd419282064491035e0c5e.HD-720p-2.1Mbps-93369019.mp4", "poster": "/img/produits/isinwheel-eb1s-g1.webp"},
    {"id": "jkKTBin757Q", "model": "isinwheel-eb1s", "channel": "isinwheel", "title": "Déballage de l’isinwheel EB1S", "official": true},
    {"id": "ISRJsqEFyZ0", "model": "isinwheel-eb1s", "channel": "isinwheel", "title": "isinwheel EB1S 500W Faltbares E-Bike", "official": true},
    {"id": "9eA5QzZ8KL4", "model": "isinwheel-eb1s", "channel": "GemplayTV", "title": "iSinwheel EB1S 🚵🏼‍♀️ Mały 14' elektryczny rower 250W / Recenzja 4K"},
    {"id": "ijvxUEEB0jU", "model": "isinwheel-eb1s", "channel": "LenArt", "title": "Električni isinwheel EB1S  bicikl za kamper? Unboxing i prva vožnja"},
    {"id": "Pak_wb_AjZk", "model": "isinwheel-eb3", "channel": "isinwheel", "title": "isinwheel EB3 Elektrisches Mountainbike mit 100km Reichweite", "official": true},
    {"id": "CYq8GrBsiF0", "model": "isinwheel-eb8", "channel": "isinwheel", "title": "isinwheel EB8 1000W Faltbares E-Fatbike", "official": true},
    {"id": "Eymz_OLLaGg", "model": "isinwheel-u4", "channel": "isinwheel", "title": "Déballage de l’isinwheel U4", "official": true},
    {"id": "CjgbLFtBGww", "model": "isinwheel-ucitys", "channel": "isinwheel", "title": "Déballage de l’isinwheel U City S", "official": true},
    {"id": "nVYl_E8-Zw0", "model": "isinwheel-m60", "channel": "isinwheel", "title": "Présentation de l’isinwheel M60", "official": true},
    {"id": "BoGMIGO7CxA", "model": "isinwheel-m60", "channel": "isinwheel", "title": "Déballage de l’isinwheel M60", "official": true},
    {"id": "SIyEVW4wUCI", "model": "elekwheels-c1", "channel": "TaytechTV", "title": "ELEKWHEELS C1 - TEST DE CE VÉLO ÉLECTRIQUE LÉGER !", "lang": "Français"},
    {"id": "TMmdltNfk54", "model": "elekwheels-c1", "channel": "Elekwheels Bikes", "title": "Elekwheels C1 Assembly Video | 80KM Smart City Electric Bike with App Control", "official": true},
    {"id": "7k2XtaVqLXo", "model": "elekwheels-c2", "channel": "Elekwheels Bikes", "title": "Elekwheels C2 Assembly Video | Versatile All-Terrain Electric Bike", "official": true},
    {"id": "sAcrfd35aqQ", "model": "elekwheels-c3", "channel": "Eva vlogs & Familia", "title": "😍 ¡ESTRENAMOS BICI ELÉCTRICA! | Unboxing ELEKWHEELS y nuestra experiencia al probarla", "lang": "Espagnol"},
    {"id": "7l-s5-Wnpp4", "model": "elekwheels-c3", "channel": "Elekwheels Bikes", "title": "Elekwheels C3 Assembly Video | Smart & Practical Electric Bike for City Life", "official": true},
    {"id": "QdTjF_rXWGU", "model": "elekwheels-e6x", "channel": "eFatbike und eBikes", "title": "Elekwheels E6 X mit Vollfederung & Moto-Style", "lang": "Allemand"},
    {"id": "6cd8sS3oXtY", "model": "elekwheels-e6x", "channel": "Elekwheels Bikes", "title": "Elekwheels E6 X New 3.0 Version Assembly Video | Long-Range Moped-Style Fat Electric Bike", "official": true},
    {"id": "oaqYpstRViU", "model": "elekwheels-e7", "channel": "LazyTV", "title": "🔋 JE TEST UN FAT BIKE AVEC 2 BATTERIES ! Elekwheels E7 Pro", "lang": "Français"},
    {"id": "-PRJTSyurdg", "model": "elekwheels-e7", "channel": "Elekwheels Bikes", "title": "Elekwheels E7 Pro Assembly Video | 80KM+80KM Long Range Full Suspension Fat Electric Bike", "official": true},
    {"id": "u_c5MeP9t5o", "model": "fiido-c11-pro", "channel": "Adil Moukile", "title": "Montage et Premier Test du Fiido C11 Pro : Ça vaut le coup ?"},
    {"id": "I4XdX9TWfvY", "model": "fiido-c11-pro", "channel": "Lucian", "title": "Review Fiido C11 Pro - Incroyable rapport qualité/prix ! - Déballage, présentation et test complet"},
    {"id": "d6IoyJ3c-v0", "model": "fiido-c11-pro", "channel": "TomRider78", "title": "FIIDO C11 PRO – Le meilleur vélo de ville? (Test & Avis) #bike #vae #veloelectrique"},
    {"id": "IXhMXx7dtIw", "model": "fiido-c11-pro", "channel": "Electroheads", "title": "The best electric bike for newbies? | Fiido C11 Pro"},
    {"id": "CM-zqtbXWY8", "model": "fiido-c11-pro", "channel": "FIIDO E-bike Official", "title": "How to Assemble & Use the Fiido C11 Pro — Step-by-Step Setup Tutorial", "official": true},
    {"id": "uWyPdOaaHzQ", "model": "fiido-c11-pro", "channel": "FIIDO E-bike Official", "title": "Installation Video for C11 Front Basket", "official": true},
    {"id": "r0KvfkPpgjM", "model": "fiido-t2", "channel": "BonheursurSeine", "title": "Ce vélo 🚴 a remplacé ma voiture 🚫🚗!! (Pour transporter mes enfants)"},
    {"id": "0NP5rz4OINA", "model": "fiido-t2", "channel": "TechUtopia", "title": "Best Budget Cargo E-Bike? Fiido T2 Review"},
    {"id": "TSWGRjdTsPM", "model": "fiido-t2", "channel": "Tazkiller85", "title": "FIIDO T2 Longtail 2025  Le vélo cargo PARFAIT ? - Pidzoom TPMS et Attaque surprise !"},
    {"id": "Yx4W-vY1OJU", "model": "fiido-t2", "channel": "FIIDO E-bike Official", "title": "How to Assemble & Use the Fiido T2 Electric Cargo Bike", "official": true},
    {"id": "E3FivhkDo64", "model": "fiido-t2", "channel": "FIIDO E-bike Official", "title": "Vidéo d'instructions sur la façon d'installer la clôture de sécurité pour enfants T2", "official": true},
    {"id": "9Pswb7QVsXU", "model": "fiido-c11", "channel": "Mc Aventure", "title": "Fiido C11 : Cet UNBOXING Nous a Rendus FOUS 🤪 - Déballage et 1er test !"},
    {"id": "gkR_6TTTcD8", "model": "fiido-c11", "channel": "TechLine", "title": "Fiido C11 Review - The Best Value City Cruiser?"},
    {"id": "DjPF48HXbuQ", "model": "fiido-c11", "channel": "BikeRide", "title": "Fiido C11 - Easy-to-Ride Commuter E-Bike Review | BikeRide.com"},
    {"id": "-Ca2AO9a9-I", "model": "fiido-c11", "channel": "Filipe View", "title": "FIIDO C11 - A pasteleira a abater pelas outras marcas"},
    {"id": "EY1HLz_mCcY", "model": "fiido-c11", "channel": "Mark Pulling ", "title": "★ FIIDO C11 ELECTRIC BIKE REVIEW ★"},
    {"id": "qRTQMqTFdQw", "model": "fiido-c11", "channel": "Life of YVI and ROB", "title": "Fiido C11 -  Das City eBike für unter 900€"},
    {"id": "zMIlf3Rfq_g", "model": "fiido-c11", "channel": "Federico Dalla Palma", "title": "La MIGLIORE Bici Elettrica da CITTÀ con ANTIFURTO ! Fiido C11"},
    {"id": "esAtHckuNXw", "model": "fiido-c11", "channel": "FIIDO E-bike Official", "title": "How to Assemble & Use the Fiido C11", "official": true},
    {"id": "0jvad7NwNmA", "model": "fiido-c11", "channel": "FIIDO E-bike Official", "title": "Vidéo d'installation pour le panier avant du C11", "official": true},
    {"id": "msoKdkzci3A", "model": "fiido-c21", "channel": "Hugo_BSQT - iTech / Astuces 📱", "title": "FIIDO C21 : Le Vélo Électrique Urbain qui Réinvente la Mobilité !"},
    {"id": "iFLFNHwpaBs", "model": "fiido-c21", "channel": "TechLine", "title": "Fiido C21 Review - Does Not Look Like an E-bike!"},
    {"id": "XggyukekNG4", "model": "fiido-c21", "channel": "Jason Santos", "title": "Fiido C21 E Gravel & City E Bike | Review | Jason Santos"},
    {"id": "SbQt6BH_9SE", "model": "fiido-c21", "channel": "FIIDO E-bike Official", "title": "How to Assemble & Use the Fiido C21 E-gravel Bike", "official": true},
    {"id": "bcXZPioFZEE", "model": "fiido-c21", "channel": "FIIDO E-bike Official", "title": "Guide d'installation de la batterie Fiido P2", "official": true},
    {"id": "hR927yRy4r4", "model": "fiido-c21", "channel": "FIIDO E-bike Official", "title": "Installation des garde-boues pour Fiido E-GRAVEL", "official": true},
    {"id": "ZY03zuTcrf4", "model": "fiido-c21", "channel": "FIIDO E-bike Official", "title": "Installation du porte-bagages Fiido E-Gravel", "official": true},
    {"id": "K_vSERhx1M8", "model": "fiido-d3-pro", "channel": "Leigh & Nick | The Lodge Guys", "title": "We get new Fiido E-Bikes for our Motorhome trips "},
    {"id": "O1xUUQa3Fuo", "model": "fiido-d3-pro", "channel": "Soldier Knows Best", "title": "Fiido D3 Pro Review - Big Guy, Little Bike"},
    {"id": "4pQuOB4jtnM", "model": "fiido-d3-pro", "channel": "Trucker Cassie", "title": "eBike Review - Fiido D3PRO! Tiny But Efficent!"},
    {"id": "yz5E0XNf8fA", "model": "fiido-d3-pro", "channel": "FoxTech Channel", "title": "Fiido D3 Pro E-bike: Recensione, Motore 250W e Test Reale"},
    {"id": "7hne7lg8AYI", "model": "fiido-d3-pro", "channel": "FIIDO E-bike Official", "title": "How to Assemble & Use the Fiido D3pro Mini Electric Bike", "official": true},
    {"id": "j_q3NygfYjM", "model": "fiido-m1-pro", "channel": "Tazkiller85", "title": "FIIDO M1 PRO 2025 VAE BMX - MON CHOUCHOU ! Autorisé Polyvalent et capteur de couple"},
    {"id": "aXifVmHgWqs", "model": "fiido-m1-pro", "channel": "103 mob stories", "title": "Le fat bike de ville tres confortable ce Fiido M1 pro"},
    {"id": "q7x09RyYN4o", "model": "fiido-m1-pro", "channel": "TechLine", "title": "Fiido M1 Pro 2025 Review - Iconic Fat Tire E-Bike Makes a Retro Comeback"},
    {"id": "rOYBNFVOTj4", "model": "fiido-m1-pro", "channel": "Oh No Another Chateau", "title": "We rode the Fiido M1 Pro to every château in our village - one is yours if you want it!"},
    {"id": "m9e8TFlZm-g", "model": "fiido-m1-pro", "channel": "V-Told's Moto Show", "title": "NEW Fiido M1 Pro E-Bike - Can We All Now Switch to Electric Bikes?"},
    {"id": "GAKUTgn9OhY", "model": "fiido-m1-pro", "channel": "FIIDO E-bike Official", "title": "How to Assemble & Use the Fiido M1 Pro 2025 E-bike", "official": true},
    {"id": "Kbjr1QH8PDE", "model": "engwe-m20", "channel": "103 mob stories", "title": "Fat bike version motocross (Engwe M20)"},
    {"id": "XSWq8AiNGPo", "model": "engwe-m20", "channel": "ENGWE-BIKES", "title": "ENGWE M20💥#fattirebike #ebike #ridewithengwe #engwe #ebike", "official": true},
    {"id": "kC7U4AOrTpo", "model": "engwe-m1", "channel": "ENGWE-BIKES", "title": "💥INTRODUCING M1 | The powerful long-range moped-styled Ebike #ebike #engweebikes #fattirebike #M1", "official": true},
    {"id": "qsB-1LaUNEw", "model": "engwe-p275-se", "channel": "ENGWE Official Support", "title": "ENGWE P275 SE Unboxing & Assembly", "official": true},
    {"id": "Tbfkc5BoSM8", "model": "engwe-o20-boost", "channel": "ENGWE Official Support", "title": "ENGWE O20 Boost Unboxing&Assembly", "official": true},
    {"id": "ZkykPigy7jY", "model": "engwe-o20-boost", "channel": "ENGWE Official Support", "title": "O20 BOOST Kickstand Incorrect Use & Proper Operation", "official": true},
    {"id": "DV3917vvLvg", "model": "engwe-o20-boost", "channel": "ENGWE-BIKES", "title": "Introducing ENGWE O20 Boost 🎉 #ebike #engwe #foldingebike #ridewithengwe #EngweO20Boost", "official": true},
    {"id": "RLvNsES-kWQ", "model": "engwe-l20-boost", "channel": "103 mob stories", "title": "Tu vas adorer ce Fat bike, Engwe L20 boost"},
    {"id": "X_AnW3DDkz4", "model": "engwe-l20-3-0-pro", "channel": "ENGWE-BIKES", "title": "Introducing ENGWE L20 3.0 Pro🔥🔥🔥#fattirebike #ebike #engwe #ridewithengwe #engwel2030", "official": true},
    {"id": "og-33VuiG0U", "model": "engwe-e26-3-0-pro", "channel": "ENGWE Official Support", "title": "ENGWE E26 3.0 Pro Unboxing & Assembly", "official": true},
    {"id": "1cfQ3F5DCgc", "model": "engwe-e26-3-0-pro", "channel": "ENGWE-BIKES", "title": "Introducing Engwe E26 3.0 Pro - your next eSUV #ENGWEE26 #E26eSUV #ENGWE", "official": true},
    {"id": "fTFtDME_lyU", "model": "engwe-zip", "channel": "ENGWE-BIKES", "title": "INTRODUCING ENGWE ZIP💥Your most portable daily transport #engwezip #ebike #commuterebikes", "official": true},
    {"id": "ZecLX_-VcnY", "model": "engwe-le20", "channel": "ENGWE Official Support", "title": "ENGWE LE20 EU version Unboxing & Assembly", "official": true},
    {"id": "Rz3uj9m_YA0", "model": "engwe-le20", "channel": "Homesteading Uncontained", "title": "ENGWE LE20 EU Passenger Ebike |  FULL REVIEW"},
    {"id": "Mly4vB_6WkY", "model": "engwe-le20", "channel": "ENGWE-BIKES", "title": "INTRODUCING THE ALL-NEW LE20 CARGO!  EU&UK Vision🚀", "official": true},
    {"id": "3HuRs3pqRnw", "model": "engwe-ep-2-3-0-boost", "channel": "ENGWE-BIKES", "title": "Introducing ENGWE EP-2 3.0 Boost🎉#ebike #engwe #fattirebike #ridewithengwe #boost #bikelife", "official": true},
    {"id": "B2NWw3Xm7nw", "model": "engwe-engine-pro-3-0-boost", "channel": "ENGWE-BIKES", "title": "Introducing ENGWE Engine Pro 3.0 Boost⚡#ebike #engwe #fattirebike #ridewithengwe #bikelife", "official": true},
    {"id": "ZupLBJR3DGA", "model": "engwe-ep-2-boost", "channel": "ENGWE Official Support", "title": "EP-2 BOOST Unboxing & Assembly", "official": true},
    {"id": "CPFvKP2YEZI", "model": "engwe-ep-2-boost", "channel": "Frandroid", "title": "Ce vélo électrique TOUT TERRAIN peut se PLIER et rouler partout"},
    {"id": "xADvPaW8Zoc", "model": "engwe-engine-pro-2-0", "channel": "ENGWE Official Support", "title": "Engine Pro 2.0 Unboxing & Assembly", "official": true},
    {"id": "0QqxcVw5_N4", "model": "engwe-engine-pro-2-0", "channel": "103 mob stories", "title": "Ce Fat bike électrique est le meilleur rapport qualité prix (Engine pro 2.0)"},
    {"id": "D9NqJdph2gw", "model": "engwe-engine-pro-2-0", "channel": "ENGWE-BIKES", "title": "ENGWE ENGINE PRO 2.0💥💥#ridewithengwe #fattirebike #ebike #engwe #commuterebikes #automobile", "official": true},
    {"id": "7f--Ch_yNXI", "model": "engwe-engine-x", "channel": "XTOM CICOS - Tech", "title": "ENGWE ENGINE X UPGRADE - POWERFUL AND LEGAL - FULL TEST, UNLOCK, TOP SPEED - 4K"},
    {"id": "HcmNPZwM5Es", "model": "engwe-p20", "channel": "ENGWE Official Support", "title": "ENGWE P20 Unboxing & Assembly", "official": true},
    {"id": "R4QGQlhuprg", "model": "engwe-p20", "channel": "ENGWE-BIKES", "title": "INTRODUCING: ENGWE P20 - Cycling never felt so right #engwe #ebike #commuterebikes #p20", "official": true},
    {"id": "NTzPUWlbdHg", "model": "engwe-e26", "channel": "103 mob stories", "title": "Fat bike homologué qui arrache tout (engwe E26)"},
    {"id": "uQ5sEin-6kA", "model": "engwe-n1-air", "channel": "ENGWE Official Support", "title": "ENGWE N1 Air ST Unboxing & Assembly", "official": true},
    {"id": "_XhtjJwkJDE", "model": "engwe-n1-air", "channel": "MapFour E-bikes", "title": "Unboxing & Assembly the RAY Air together - MapFour"},
    {"id": "2SaIfPnG3Bo", "model": "engwe-n1-pro", "channel": "ENGWE Official Support", "title": "ENGWE N1 PRO Unboxing & Assembly", "official": true},
    {"id": "fsfQFJfUICo", "model": "engwe-n1-pro", "channel": "MapFour E-bikes", "title": "Unboxing & Assembly the RAY Pro together - MapFour"},
    {"id": "a42gbC5kfwM", "model": "engwe-p275-pro", "channel": "103 mob stories", "title": "Le vélo électrique avec boite automatique(Engwe P275 Pro)"},
    {"id": "6lhEeVtONK4", "model": "engwe-p275-st", "channel": "ENGWE-BIKES", "title": "INTRODUCING: ENGWE P275 up to 260 km Range Urban Ebike | Range Doubles Ride Always #engwe", "official": true},
    {"id": "5_mzIuhMgSw", "model": "engwe-t14", "channel": "103 mob stories", "title": "Vélo a 5 suspensions(engwe t14)"},
    {"id": "Sq6pxxGto0g", "model": "iscooter-t4", "channel": "iScooter", "title": "iScooter T4 Offroad E-Scooter Mit Straßenzulassung", "official": true},
    {"id": "DS7UoFYMmf8", "model": "iscooter-v5-pro", "channel": "iScooter", "title": "iScooter V5 Pro Electric Scooter | Versatile All-terrain with Nordic 20 km/h Legal Speed Limit", "official": true},
    {"id": "Ks9S-oob6I4", "model": "iscooter-ik5", "channel": "iScooter", "title": "iScooter iK5｜Kids Electric Scooter Foldable & Front Spring Suspension 🆕", "official": true},
    {"id": "43swtONGIEg", "model": "iscooter-ik5", "channel": "iScooter", "title": "How to Assemble iK5 Foldable Kids E-Scooter | iScooter iK5 Unboxing", "official": true},
    {"id": "cgdkV5XcHV4", "model": "iscooter-ik3max", "channel": "iScooter", "title": "iScooter iK3Max Electric Scooter for Kids | Lightweight & Safe Kids E-Scooter Colorful Lights", "official": true},
    {"id": "qzZyy7L6lUw", "model": "iscooter-ik3max", "channel": "iScooter", "title": "How to Assemble iK3Max Kids Electric Scooter | iScooter iK3Max Unboxing Video", "official": true},
    // ISINWHEEL:END
  ];

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
  }
  function watchUrl(v) {
    return v.short ? 'https://www.youtube.com/shorts/' + v.id : 'https://www.youtube.com/watch?v=' + v.id + (v.start ? '&t=' + v.start + 's' : '');
  }
  function embedUrl(v) {
    return 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(v.id) +
      '?autoplay=1&rel=0&modestbranding=1&playsinline=1' + (v.start ? '&start=' + v.start : '');
  }

  function card(v, i) {
    var by = v.channel + (v.official ? ' · vidéo officielle' : '') + (v.partner ? ' · partenaire d’Augment' : '');
    return '<li class="video" data-model="' + v.model + '" data-official="' + (v.official ? '1' : '0') + '">' +
      '<div class="video__frame' + (v.short ? ' video__frame--short' : '') + '">' +
        (v.mp4 ?
          '<video class="video__mp4" controls preload="none" playsinline poster="' + esc(v.poster || '') + '" src="' + esc(v.mp4) + '" aria-label="' + esc(v.title) + '"></video>' :
          '<button class="video__play" type="button" data-video="' + i + '" aria-label="' + esc('Lire la vidéo : ' + v.title + ', ' + v.channel) + '">' +
            '<img src="https://i.ytimg.com/vi/' + v.id + '/hqdefault.jpg" width="480" height="360" alt="" loading="lazy" decoding="async">' +
            '<span class="video__btn" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span>' +
          '</button>') +
      '</div>' +
      '<div class="video__body">' +
        '<h3 class="video__title">' + esc(v.title) + '</h3>' +
        '<p class="video__channel">' + esc(by) + '</p>' +
        (v.mp4 ? '' : '<a class="video__yt" href="' + esc(watchUrl(v)) + '" target="_blank" rel="noopener">Voir sur YouTube <span aria-hidden="true">↗</span></a>') +
      '</div>' +
    '</li>';
  }

  /* ---------- Cartes ---------- */
  var lists = document.querySelectorAll('[data-videos]');
  if (!lists.length) return;
  lists.forEach(function (ul) {
    var m = ul.getAttribute('data-videos'), max = +ul.getAttribute('data-max') || Infinity, n = 0;
    if (m && m.slice(-1) === '*') {        // « marque-* » : vidéos de tous les modèles de la marque, en français d'abord (pages de marque)
      var pre = m.slice(0, -1);
      var sel = VIDEOS.map(function (v, i) { return [v, i]; }).filter(function (x) { return x[0].model.indexOf(pre) === 0; });
      sel.sort(function (a, b) { return (b[0].lang === 'Français') - (a[0].lang === 'Français') || a[1] - b[1]; });
      ul.innerHTML = sel.slice(0, max).map(function (x) { return card(x[0], x[1]); }).join('');
      return;
    }
    ul.innerHTML = VIDEOS.map(function (v, i) { return (!m || v.model === m) && n++ < max ? card(v, i) : ''; }).join('');
  });

  /* ---------- Carrousel (accueil) : flèches à la souris, glisser au doigt ---------- */
  document.querySelectorAll('[data-carousel]').forEach(function (box) {
    var track = box.querySelector('[data-carousel-track]');
    var prev = box.querySelector('[data-carousel-prev]');
    var next = box.querySelector('[data-carousel-next]');
    if (!track || !prev || !next) return;
    prev.hidden = next.hidden = false;
    var page = function (dir) {
      var item = track.querySelector('.video');
      var stepW = item ? item.getBoundingClientRect().width + parseFloat(getComputedStyle(track).columnGap || 0) : track.clientWidth;
      var n = Math.max(1, Math.floor(track.clientWidth / stepW));
      track.scrollBy({ left: dir * n * stepW, behavior: 'smooth' });
    };
    var update = function () {
      var max = track.scrollWidth - track.clientWidth - 2;
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft >= max;
    };
    prev.addEventListener('click', function () { page(-1); });
    next.addEventListener('click', function () { page(1); });
    track.addEventListener('scroll', function () { window.requestAnimationFrame(update); }, { passive: true });
    window.addEventListener('resize', update);
    update();
  });

  /* ---------- Filtres (page Vidéos) ---------- */
  var filters = document.querySelector('[data-video-filters]');
  if (filters) {
    filters.addEventListener('change', function (e) {
      var f = e.target.value;
      document.querySelectorAll('[data-videos] .video').forEach(function (li) {
        var show = f === 'all' || (f === 'official' ? li.dataset.official === '1' :
          (f === 'isinwheel' || f === 'elekwheels') ? li.dataset.model.indexOf(f + '-') === 0 : li.dataset.model === f);
        li.hidden = !show;
      });
      document.querySelectorAll('[data-video-group]').forEach(function (g) {
        g.hidden = !g.querySelector('.video:not([hidden])');
      });
    });
  }

  /* ---------- Lecteur intégré ---------- */
  var dlg = document.createElement('dialog');
  dlg.className = 'player';
  dlg.setAttribute('aria-labelledby', 'player-title');
  dlg.innerHTML =
    '<div class="player__box">' +
      '<div class="player__head">' +
        '<div><p class="player__meta" data-player-meta></p><h2 class="player__title" id="player-title" data-player-title></h2></div>' +
        '<button class="player__close" type="button" data-player-close aria-label="Fermer la vidéo">' +
          '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>' +
      '</div>' +
      '<div class="player__stage" data-player-stage></div>' +
      '<div class="player__foot">' +
        '<button class="btn btn--ghost btn--sm player__nav" type="button" data-player-prev><span aria-hidden="true">←</span> Précédente</button>' +
        '<a class="player__yt" href="https://www.youtube.com/" data-player-yt target="_blank" rel="noopener">Voir sur YouTube <span aria-hidden="true">↗</span></a>' +
        '<button class="btn btn--ghost btn--sm player__nav" type="button" data-player-next>Suivante</button>' +
      '</div>' +
    '</div>';
  document.body.appendChild(dlg);

  var current = -1, opener = null;
  var stage = dlg.querySelector('[data-player-stage]');

  function visible() {
    /* Ordre de lecture : vidéos visibles (filtre en cours) de la liste qui a ouvert le lecteur. */
    var root = opener ? opener.closest('[data-videos]') : null;
    var btns = root ? root.querySelectorAll('.video:not([hidden]) [data-video]') : [];
    var idx = [];
    btns.forEach(function (b) { idx.push(+b.getAttribute('data-video')); });
    return idx.length ? idx : VIDEOS.map(function (_, i) { return i; });
  }
  function load(i) {
    var v = VIDEOS[i];
    current = i;
    dlg.querySelector('[data-player-title]').textContent = v.title;
    dlg.querySelector('[data-player-meta]').textContent = v.channel + (v.official ? ' · vidéo officielle' : '') + (v.partner ? ' · partenaire d’Augment' : '');
    dlg.querySelector('[data-player-yt]').href = watchUrl(v);
    stage.classList.toggle('player__stage--short', !!v.short);
    stage.innerHTML = '';
    var f = document.createElement('iframe');
    f.src = embedUrl(v);
    f.title = v.title;
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    f.allowFullscreen = true;
    stage.appendChild(f);
    var order = visible();
    var single = order.length < 2;
    dlg.querySelector('[data-player-prev]').hidden = single;
    dlg.querySelector('[data-player-next]').hidden = single;
  }
  function step(d) {
    var order = visible();
    var pos = order.indexOf(current);
    load(order[(pos + d + order.length) % order.length]);
  }
  function close() {
    stage.innerHTML = '';            /* coupe le son et décharge le lecteur */
    if (dlg.open) dlg.close();
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-video]');
    if (!b) return;
    opener = b;
    load(+b.getAttribute('data-video'));
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    dlg.querySelector('[data-player-close]').focus();
  });
  dlg.addEventListener('click', function (e) {
    if (e.target === dlg || e.target.closest('[data-player-close]')) close();
    else if (e.target.closest('[data-player-prev]')) step(-1);
    else if (e.target.closest('[data-player-next]')) step(1);
  });
  dlg.addEventListener('keydown', function (e) {
    if (e.target.tagName === 'IFRAME') return;
    if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'ArrowRight') step(1);
  });
  dlg.addEventListener('close', function () {
    stage.innerHTML = '';
    if (opener) opener.focus();
  });
})();
