# Roulelibre : historique et état des lieux (au 15/12/2026)

Document de reprise pour démarrer une nouvelle conversation sans rien perdre. Rédigé en français, sans aucun identifiant ni donnée personnelle (les chemins d'identifiants sont dans `.seo-agent/local.json`, ignoré par git).

## 1. Le site en une page

| | |
|---|---|
| Nom, adresse | **Roulelibre**, https://www.roulelibre.fr (l'apex `roulelibre.fr` redirige en 308 vers `www`) |
| Sujet | Comparatif et guides affiliés des véhicules **Augment** vendus en France : Agaru Smart, Agaru Ultra (trottinettes), E-scooter 360 (scooter pliable 45 km/h), Circular 210 Super (trottinette reconditionnée, abonnement seul) |
| Modèle économique | Affiliation **AWIN** (France uniquement, 50 € par conversion, liens profonds autorisés). Tous les liens d'achat portent `rel="sponsored noopener"`. |
| Source de vérité des prix | Tunnel de commande d'augment.eco France, relevé par `site/tools/tracker_prix.py` |
| Éditeur | Azura, entreprise individuelle (Bordeaux). Contact public : contact@roulelibre.fr. Le nom de la personne n'apparaît que dans les mentions légales. |
| Technique | Site **statique** HTML/CSS/JS, pages générées par des scripts Python, hébergé sur **Vercel** (déploiement automatique de la branche `main`), dépôt GitHub `promind4/Roulelibre` |
| DNS | IONOS, nom de domaine `roulelibre.fr` |
| Mise en ligne | 08/11/2026 |

## 2. Chiffres au 15/12/2026

- **Google (Search Console, depuis le 08/11)** : 2 094 impressions, 50 clics, CTR 2,39 %. Total lu par la dimension « date » (la liste des requêtes en masque environ la moitié).
- **Indexation** : 23 pages sur 23 du sitemap indexées (inspection d'URL).
- **Requêtes qui marchent** : « augment 360 prix » (105 impressions, position 7,9), « augment 360 avis » (66 impressions, position 5,1, 5 clics), « augment 360 », « agaru ultra ». La fiche `/e-scooter-360` porte l'essentiel du trafic.
- **Umami (depuis le 15/11)** : audience encore très faible (quelques dizaines de pages vues par semaine), quelques clics partenaires (Agaru Ultra, 360). Les visites de l'éditeur sont comptées tant que `?umami=off` n'a pas été ouvert sur ses navigateurs.
- **Régime de mesure** : moins de 1 000 impressions par mois jusqu'ici, donc **tendances seulement**, jamais d'attribution causale d'un résultat à une modification.

## 3. Structure du projet

```
D:\AUGMENT ECO\                 racine git (branche main)
├── site\                       le site déployé (Vercel publie site\ via vercel.json -> dist\)
│   ├── *.html                  pages (index, comparateur, configurateur, videos, a-propos, légales, 4 fiches produits)
│   ├── conseils\               rubrique « Guides & conseils » : 13 articles + index
│   ├── css\ js\ img\           feuilles de style, scripts (configurateur.js, main.js), images (WebP, SVG animés)
│   └── tools\                  générateurs et outils (NON déployés : exclus par vercel.json)
├── .seo-agent\                 profil et règles de l'agent SEO (voir §7)
├── vercel.json                 build, redirections (roulelibree.vercel.app -> www), en-têtes, noindex sur *.vercel.app
├── MOTS_CLES.md  COCON.md  TACHES.md  TACHES_SEO.md  LIENS_EXTERNES.md   documents de pilotage
└── AGARU ULTRA\, E SCOOTER 360\, CIRCULAR 210 SUPER\, visuels\            sources d'images (voir §9 : supprimées du disque)
```

### Générateurs (ne jamais éditer le HTML généré)

| Quoi | Source à modifier | Commande (depuis `D:\AUGMENT ECO`) |
|---|---|---|
| 13 articles + index de la rubrique | `site/tools/articles_contenu.py` | `python site/tools/build_articles.py` |
| 4 fiches produits (avis, prix, fiche technique, FAQ) | `site/tools/pages_produits.py` (prix lus dans `tools/data/releve_dernier.json`) | `python site/tools/pages_produits.py` |
| Balises SEO, JSON-LD, sitemap, robots.txt, llms.txt, balise Umami | `site/tools/set_domain.py` | `python site/tools/set_domain.py` |
| Illustrations animées SVG des articles | `site/tools/illustrations_conseils.py` | `python site/tools/illustrations_conseils.py <id>` puis `python site/tools/rendre_og.py <id>` |
| Prix augment.eco | `site/tools/tracker_prix.py` | `python site/tools/tracker_prix.py` (option `--appliquer`) |

**Ordre obligatoire** : `pages_produits.py`, `build_articles.py`, puis `set_domain.py` (jamais l'inverse : `build_articles.py` efface les balises SEO).
Si un CSS ou un JS change : incrémenter la version `?v=` partout (`*.html`, `tools/*.py`, `tools/partials/*.html`).

### Contrôles locaux

```
python site/tools/serve.py 8091                              # serveur local qui imite Vercel (URL propres, redirections 308)
python site/tools/verifier_liens.py http://127.0.0.1:8091    # doit finir par « Tout est bon »
```

## 4. Chronologie du travail

**Avant la session de reprise** : site créé (accueil, comparatif, simulateur de location, vidéos), noms et domaine choisis, logo (piste D, l'oiseau-roue) et favicons, 11 articles de conseils, mentions légales simplifiées, bandeau de cookies standard, domaine `www` canonique, Search Console (propriété Domaine) avec un compte de service en lecture seule.

**Sessions de novembre 2026**
- **Galerie produit corrigée** : un `srcset` écrit en dur écrasait l'image choisie ; la galerie recalcule maintenant `srcset` et `sizes` à chaque vue. Images ré-exportées depuis les originaux 1920 px (WebP q90, trois tailles), vues « studio » plein cadre, 5 nouvelles photos produit générées avec Codex (seules celles identiques au produit réel ont été gardées). Les photos avec personnes ont été masquées, pas supprimées.
- **10 illustrations animées** (SVG + CSS, une par article), générateur commun, images de partage JPG.
- **Pages produits** Agaru Ultra, Agaru Smart, E-scooter 360 ; articles « Avis Augment et service client » et « LOA, leasing, paiement en plusieurs fois » ; sources mortes corrigées ; redirection de `roulelibree.vercel.app` vers `www` et `noindex` sur les adresses `*.vercel.app`.
- **Umami** (auto-hébergé sur le VPS) branché sur toutes les pages, suivi détaillé anonyme (clics partenaires, simulateur, galerie, FAQ, vidéos, défilement, temps de lecture, fin d'article, cookies), interrupteur `?umami=off` / `?umami=on` (aussi ajouté à L'Espace Libre, commit non poussé de ce côté).
- **Plan de liens externes** (`LIENS_EXTERNES.md`) : la charte d'Esprit Roue interdit toute promotion, donc les forums servent à lire et non à poster des liens.

**Session de décembre 2026**
- Relevé corrigé : total Google par date (et non par somme des requêtes), période depuis le lancement, Umami aligné sur sa date de création (15/11).
- **Circular 210 Super** détectée par le tracker (nouveau modèle, abonnement seul dès 9,95 €/mois) : fiche, encadré « Nouveau chez Augment » sur l'accueil et le comparatif, balisage, sitemap, tracker. Photos officielles téléchargées avec accord. **Non ajoutée au simulateur** (voir §10).
- **Agent SEO autonome** (voir §7), puis indexation automatique après publication (renvoi du sitemap à Google par l'API Search Console, notification IndexNow pour Bing, fichier clé publié à la racine du site).
- Deux entrées de sitemap saisies par erreur dans Search Console ont été supprimées ; seul `https://www.roulelibre.fr/sitemap.xml` reste.

## 5. Contenus publiés (23 URL au sitemap)

- **Pages** : accueil, comparatif (14 critères), simulateur de location, vidéos, qui sommes-nous ; mentions légales et confidentialité en `noindex`.
- **Fiches produits** : `/agaru-ultra`, `/agaru-smart`, `/e-scooter-360`, `/circular-210-super`.
- **13 articles** dans `/conseils/` : location ou achat, assurance et règles, écologie, scooter 45 km/h, vol, pluie, trottinette ou scooter, batterie, Smart ou Ultra, train, forfait mobilités durables, avis Augment et service client, LOA et leasing.
- **Données structurées** : Organization, WebSite, Article, FAQPage, Product, ItemList, BreadcrumbList. Pas de note Trustpilot dans le balisage.

## 6. Règles éditoriales (résumé ; le détail est dans `.seo-agent/ROULELIBRE-REGLES.md`)

- Jamais d'auteur inventé : signature « Par la rédaction de Roulelibre · Relu par l'éditeur ».
- Jamais d'essai, de test ou de photo personnels inventés ; on dit « nous ne l'avons pas encore essayé ».
- Aucune donnée personnelle publiée (nom seulement dans les mentions légales, jamais d'e-mail personnel, téléphone ou adresse).
- Tout prix vient du tracker, jamais saisi à la main. Les limites sont toujours dites (location plus chère que le comptant ; Smart sans abonnement en France ; 360 sans réparation tout compris).
- Français, ton amical, phrases courtes, pas de tiret long. Gamme actuelle seulement. Pas de débridage, pas d'autres marques, pas de sujet hors France.
- Pas de lien affilié ni de lien vers le site posté sur un forum ou un réseau.

## 7. L'agent SEO autonome (plugin `seo-autopilot`, adapté à Roulelibre)

**Plugin** : `D:\CLAUDE\plugins\seo-autopilot` (dossier simple, pas un dépôt git ; la copie installée dans l'application est une ancienne version en mode « Pull Request »).
**Profil du site** : `.seo-agent/profile.yaml`. **Déroulé** : `.seo-agent/AGENT-HEBDO.md`. **Règles** : `.seo-agent/ROULELIBRE-REGLES.md`. **Chemins d'identifiants** : `.seo-agent/local.json` (ignoré par git).

Scripts ajoutés au plugin (v0.2.0), dans `scripts/` :

| Script | Rôle |
|---|---|
| `validate-profile.py` | valide le profil (refuse une publication directe sans garde-fous) |
| `observe.py` | relevé unifié Search Console + Umami + prix + indexation (`--inspect`, `--write-history`, `--md`) |
| `keywords.py` | opportunités de mots-clés : gains de CTR, positions 4 à 20, cannibalisation, lacunes (suggestions Google) |
| `maintenance.py` | prix, liens internes et externes, ancienneté des pages, santé d'Umami |
| `umami-fetch.py` | audience Umami par l'API (clé lue dans un fichier local) |
| `index-notify.py` | après publication : renvoi du sitemap à Google + IndexNow (Bing, etc.) + état d'indexation |
| `adapters/augment-catalog.py` | instantané du catalogue de prix pour l'audit de fraîcheur |
| `gsc-fetch.py`, `post-publish-verify.mjs` | rendus réutilisables (hôte canonique, URL propres, mentions attendues et interdites) |

**Mode de publication : « tout automatique »** (choix explicite de l'éditeur le 07/12/2026), avec garde-fous obligatoires : relecture indépendante par un sous-agent (« approve » exigé), liens locaux « Tout est bon », plafonds de 1 nouvel article et 2 pages modifiées par cycle, page non retouchée depuis 7 jours, fichiers interdits (pages légales, logo, profil, `vercel.json`, simulateur), contrôle de la page en ligne après déploiement, annulation par `git revert` en cas d'échec. Jamais de `force push`, de suppression de page ni de `noindex`.

**Tâche planifiée** : `roulelibre-agent-seo-hebdo`, chaque **lundi à 8 h** (elle tourne quand l'application Claude est ouverte, sinon au prochain lancement). Cadence : 1 article par semaine.

**Limites à connaître**
- Le bouton « Demander l'indexation » de Search Console n'existe pas dans l'API. L'API Indexing de Google est réservée aux offres d'emploi et aux vidéos en direct : **ne jamais l'utiliser** pour ce site. L'agent renvoie le sitemap, contrôle l'indexation et liste dans son rapport les pages à demander à la main.
- Les `git push` de Claude sont parfois refusés par le contrôle d'autorisation de l'application : l'éditeur doit pré-approuver (« Run now » de la tâche) ou pousser lui-même. L'agent ne contourne jamais un refus.

**Cycles réalisés**
- **07/12** : titres et descriptions de `/e-scooter-360` et `/agaru-ultra` recentrés sur le prix (commit `1d9bdff`, relu et publié). Pas d'article (plafond de 2 actions atteint). Rapport : `.seo-agent/history/rapports/2026-12-07-cycle.md`.
- **15/12** : relevé, entretien et mots-clés produits, **pas de rapport final** (cycle interrompu, voir §10, point 1).

## 8. Analytics

- **Umami** : https://stats.lespace-libre.fr, site « roule libre », identifiant `83d57f28-0970-4d96-a352-9bd3412190a3`, mesure depuis le 15/11. Balise écrite par `set_domain.py` et `build_articles.py` à partir de `site/tools/data/umami.json`. Lecture par l'API avec une clé lue dans un fichier local (en-tête `Authorization: Bearer`) ; ne jamais afficher la clé.
- **Search Console** : propriété Domaine `sc-domain:roulelibre.fr`, compte de service avec le droit « utilisateur complet » (lecture et écriture) : il peut renvoyer et supprimer des sitemaps, inspecter des URL.
- **Pas de Google Analytics** sur Roulelibre.

## 9. Ce qui est à votre attention (problèmes constatés)

1. **294 fichiers suivis par git ont disparu du disque** (constaté le 15/12 ; je ne les ai pas supprimés). Ce sont : les images sources des produits (`AGARU ULTRA`, `AGARU SMART`, `E SCOOTER 360`, `CIRCULAR 210 SUPER`, `AUGM IMAGE`), les images générées (`visuels/generes`, `visuels/site-non-utilisees`, `visuels/logo`, `visuels/_sauvegarde_img_avant_perf`, etc.). Sans doute un nettoyage pour libérer de l'espace (les disques étaient à 96 % et 89 %). Conséquences : (a) **l'agent refuse de publier** tant que l'arbre git n'est pas propre, ce qui a interrompu le cycle du 15/12 ; (b) `images_produits.py` ne peut plus régénérer les images depuis les originaux. Tout est récupérable depuis l'historique git. Choix à faire : `git restore` des fichiers, ou valider la suppression (`git rm`) et commiter. Le site en ligne n'est pas touché (les images publiées sont dans `site/img/`).
2. **Commit non poussé** : `350d529` (indexation automatique + fichier clé IndexNow `site/<clé>.txt`). Le fichier clé doit être en ligne pour qu'IndexNow soit accepté. `git push origin main`.
3. **Contrôle après publication** : `post-publish-verify.mjs` signale à tort le logo comme « image cassée » (chemin relatif mal résolu). Une correction a été refusée deux fois pendant la session ; l'agent est prévenu de ce faux positif.
4. **Générateur non idempotent** : `set_domain.py` ajoute une ligne vide avant `<!-- SEO:START -->` à chaque passage, ce qui modifie les 23 pages et bouge leur `dateModified`. L'agent annule ces modifications parasites ; à corriger dans `set_domain.py`.
5. **Circular 210 Super absente du simulateur** : son code ne connaît que deux familles de modèles (Agaru et 360). Chantier réservé à l'éditeur (interdit à l'agent). Le comparatif détaillé à 14 critères n'a pas non plus de colonne Circular.
6. **Hors de portée de l'agent** : demandes manuelles d'indexation dans Search Console, **liens entrants** (le principal frein sur « location » et « abonnement trottinette », positions 70 à 90), essai réel d'un Augment avec photos (meilleur levier de confiance), profils sociaux pour `sameAs`, ouverture de `?umami=off` sur chaque navigateur de l'éditeur.
7. **L'Espace Libre** (autre site, dépôt `D:\Desktop\DOSSIER PRO\ESPACE LIBRE`) : l'interrupteur Umami est commité (`7706bde`) mais pas poussé.

## 10. Documents de pilotage

| Fichier | Contenu |
|---|---|
| `TACHES_SEO.md` | liste de tâches SEO validées point par point |
| `MOTS_CLES.md` | carte des mots-clés par page et validation par Search Console |
| `COCON.md` | cocon sémantique des articles |
| `LIENS_EXTERNES.md` | plan de netlinking (forums, médias, YouTubeurs), règles et modèle de message |
| `.seo-agent/*` | profil, règles et déroulé de l'agent |
| `site/tools/data/` | relevés de prix, états, `gsc_*.json`, `umami.json` |

## 11. Pour reprendre dans une nouvelle conversation

Coller ce message :

> Je reprends le projet **Roulelibre** (D:\AUGMENT ECO, site statique sur Vercel). Lis d'abord `HISTORIQUE_ET_ETAT_DES_LIEUX.md`, puis `.seo-agent/ROULELIBRE-REGLES.md` et `TACHES_SEO.md`. Réponds en français. Ne publie rien sans respecter les règles du fichier. Points en attente : [coller la liste du §9].

Commandes utiles pour se repérer :

```
python D:/CLAUDE/plugins/seo-autopilot/scripts/validate-profile.py "D:/AUGMENT ECO/.seo-agent/profile.yaml"
python D:/CLAUDE/plugins/seo-autopilot/scripts/observe.py --profile "D:/AUGMENT ECO/.seo-agent/profile.yaml" --md rapport.md
git -C "D:/AUGMENT ECO" status -sb
```
