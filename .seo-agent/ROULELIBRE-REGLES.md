# Règles propres à Roulelibre (à lire avant toute action)

Ces règles s'ajoutent aux principes d'intégrité du plugin (`seo-loop-orchestrator/references/integrity-principles.md`). En cas de conflit, ce fichier l'emporte.

## 1. Identité et confiance (E-E-A-T)
- **Jamais d'auteur inventé.** Signature unique : « Par la rédaction de Roulelibre · Relu par l'éditeur » (déjà produite par les générateurs).
- **Jamais d'essai, de test ou de photo personnels inventés.** Tant que l'éditeur n'a pas fourni un vrai essai, les contenus disent « nous ne l'avons pas encore essayé » et s'appuient sur : fiche constructeur, essais vidéo publics, avis clients publics.
- **Aucune donnée personnelle publiée** : le nom de l'éditeur n'apparaît que dans les mentions légales. Jamais d'e-mail personnel, de téléphone, d'adresse. Le contact public est `contact@roulelibre.fr`.
- **Pas de note Trustpilot ni de Review/AggregateRating** dans les données structurées. On peut citer la note en texte, avec sa source et sa date.

## 2. Prix et faits
- **Tout prix vient du tracker** (`python site/tools/tracker_prix.py`, source : tunnel de commande augment.eco France). Ne jamais saisir un prix à la main : modifier la source, relancer les générateurs.
- Le site ne vend rien : tout lien d'achat est un lien affilié AWIN avec `rel="sponsored noopener"`.
- Limites toujours dites quand elles existent : la location revient plus cher que le comptant ; l'Agaru Smart ne se loue pas en France ; le 360 n'a pas la réparation tout compris ni la couverture vol des trottinettes.
- Sources : primaires et vérifiées avant publication (service-public, ministère, augment.eco). Un lien 403 d'un robot n'est pas un lien mort ; un 404 l'est.

## 3. Rédaction
- Français, ton amical, phrases courtes. **Pas de tiret long** (— ou –). Pas de tournures « IA » répétitives. Chiffres sourcés.
- Un article = `en_bref` (4 points), corps avec H2 à id, FAQ (5 à 6 questions), sources, 3 articles liés. Titre SEO ≤ 61 caractères, description 140 à 160.
- Illustration d'article : **illustration animée SVG** (`site/tools/illustrations_conseils.py`, une scène par article + image de partage JPG via `rendre_og.py`). Pas de photo générée dans les articles, pas de promotion produit dans l'image.
- Gamme actuelle seulement (Agaru Smart, Agaru Ultra, E-scooter 360).

## 4. Recette de publication (site statique généré)
1. Créer la branche de travail depuis `seo-agent/staging` (jamais depuis `main`).
2. Modifier **la source** (`site/tools/articles_contenu.py` pour un article, `pages_produits.py` pour une fiche) ; ne jamais éditer le HTML généré.
3. Nouvelle illustration : ajouter la scène dans `illustrations_conseils.py` (dictionnaire SCENES), puis `python site/tools/illustrations_conseils.py <id>` et `python site/tools/rendre_og.py <id>` ; relire une planche d'aperçu.
4. Lancer les générateurs dans cet ordre : `pages_produits.py`, `build_articles.py`, `set_domain.py` (jamais l'inverse : `build_articles.py` efface les balises SEO).
5. Si un CSS ou JS a changé : incrémenter la version `?v=` partout (`*.html`, `tools/*.py`, `tools/partials/*.html`).
6. Vérifier en local : `python site/tools/serve.py 8091` (arrière-plan) puis `python site/tools/verifier_liens.py http://127.0.0.1:8091` doit finir par « Tout est bon ». Regarder la page dans le navigateur.
7. Commit, push de la branche de travail, **PR vers `seo-agent/staging`**. L'aperçu Vercel de la branche sert à la relecture. Fusion et passage sur `main` : par l'éditeur uniquement.
8. Après déploiement : `post-publish-verify.mjs <url> --expected-author "Par la rédaction de Roulelibre|Relu par"` avec un `--forbid` pour chaque texte de `.seo-agent/local.json` (`forbidden_texts` : e-mail personnel, nom de l'éditeur...). La page ne doit contenir aucun de ces textes.

## 5. Données et mesure
- Relevé : `python scripts/observe.py --profile .seo-agent/profile.yaml --md rapport.md` (Search Console + Umami + prix), `--inspect` pour l'état d'indexation, `--write-history` pour consigner.
- **Régime « construction »** : sous ~1 000 impressions par mois, on corrige les faits, la cannibalisation et les lacunes, mais on n'attribue AUCUN résultat à un changement (voir `data-sufficiency.md`). Le site a été lancé le 08/11/2026.
- Umami : les visites du propriétaire sont comptées tant que `?umami=off` n'est pas ouvert sur ses navigateurs. Les événements `clic-partenaire` et `simulateur-choix` sont les indicateurs de conversion ; ils sont à zéro ou très bas pour l'instant.
- Search Console : limite d'environ 10 demandes d'indexation par jour (manuelles, par l'éditeur). Ne jamais soumettre de lien en masse.

## 6. Hors périmètre de l'agent
- Netlinking : jamais de lien affilié ni de lien vers le site déposé sur un forum ou un réseau (la charte d'Esprit Roue l'interdit). Voir `LIENS_EXTERNES.md`. L'agent prépare, l'éditeur envoie.
- Pages légales, bandeau cookies, logo : pas de modification automatique.
- Aucun `noindex` automatique, aucune restructuration majeure sans validation.
