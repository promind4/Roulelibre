# Cycle de l'agent SEO Roulelibre

Objectif : faire progresser **impressions, clics et durée de visite**, semaine après semaine, sans jamais sacrifier la confiance (règles : `ROULELIBRE-REGLES.md`).
Scripts : `D:/CLAUDE/plugins/seo-autopilot/scripts/` (noté `S/` ci-dessous). Profil : `.seo-agent/profile.yaml`. Rapports : `.seo-agent/history/rapports/`.

## 0. Préparer
- `python S/validate-profile.py .seo-agent/profile.yaml` : s'il est invalide, s'arrêter (lecture seule) et le signaler.
- Lire `ROULELIBRE-REGLES.md`, `AUGMENT ECO D/MOTS_CLES.md`, `AUGMENT ECO D/TACHES_SEO.md`, `.seo-agent/history/changes.jsonl` (ce qui a déjà été fait et quand).
- Aucune modification **suivie** non commitée (`git status --porcelain --untracked-files=no` vide ; les fichiers non suivis de l'éditeur sont ignorés et jamais ajoutés) ; partir de `main` à jour (`git pull`). Ne jamais faire `git add -A` : ajouter uniquement les fichiers modifiés par le cycle.

## 1. Observer
- `python S/observe.py --profile .seo-agent/profile.yaml --inspect --write-history --md .seo-agent/history/rapports/<date>-releve.md`
  (Search Console depuis le lancement, Umami, prix, indexation de chaque URL du sitemap.)

## 2. Entretenir
- `python S/maintenance.py --profile .seo-agent/profile.yaml --md .seo-agent/history/rapports/<date>-entretien.md`
  (écarts de prix, liens internes en ligne, liens externes morts, pages anciennes, mesure d'audience.)

## 3. Chercher les mots-clés
- `python S/keywords.py --profile .seo-agent/profile.yaml --md .seo-agent/history/rapports/<date>-mots-cles.md`
  (gains rapides de CTR, positions 4 à 20, cannibalisation, lacunes à combler.)

## 4. Décider : au plus 2 actions par cycle, une page ne revient pas avant 7 jours
Ordre de priorité, on prend la première qui existe :
1. **Faits faux** : écart de prix, lien mort, page non indexée sans raison. Toujours d'abord.
2. **Gain rapide de CTR** : page en position ≤ 10, beaucoup d'impressions, peu de clics. Réécrire titre et description autour de la requête.
3. **Position 4 à 20** : renforcer la page qui porte la requête (une section dédiée, une question de FAQ, 2 ou 3 liens internes depuis des pages proches).
4. **Durée de visite** : page vue souvent mais peu lue (peu d'événements `defilement` 50 % ou `temps-lecture` 60 s dans Umami). Ajouter un « en bref » plus clair, un tableau, un lien vers la suite logique.
5. **Nouvel article** (cadence `cadence.new_articles_per_week`) : choisir dans les lacunes la requête la plus demandée **qui sert un acheteur Augment**, n'est pas déjà couverte et peut être traitée honnêtement sans essai inventé. Pages locales (Bordeaux, Lyon...) : seulement avec une vraie information locale.
Jamais : débridage, marques hors gamme, sujets hors France, promesse de résultat.

## 5. Agir (sur une branche `seo-agent/<date>-<sujet>`, recette de `ROULELIBRE-REGLES.md` §4)
- Modifier la source (jamais le HTML généré), illustration animée pour un nouvel article, générateurs dans l'ordre, version `?v=` si CSS/JS.
- Prix uniquement via le tracker. Sources primaires vérifiées (pas de 404).

## 6. Relire (indépendant)
- Lancer `seo-quality-critic` en sous-agent avec seulement : le diff, le profil, les règles, l'angle visé. Maximum 2 allers-retours ; « bloqué » = on n'envoie pas.

## 7. Vérifier
- `python site/tools/serve.py 8091` puis `python site/tools/verifier_liens.py http://127.0.0.1:8091` : « Tout est bon » obligatoire.
- Regarder la page dans le navigateur (mobile et ordinateur).

## 8. Publier (mode « publication directe », choix de l'éditeur du 07/12/2026)
On ne pousse sur `main` que si TOUT est vrai (sinon l'action est abandonnée et signalée dans le rapport) :
1. le relecteur indépendant a répondu « approve » ;
2. `verifier_liens.py` en local dit « Tout est bon » ;
3. plafonds respectés : 1 nouvel article et 2 pages modifiées au plus par cycle, aucune page retouchée depuis moins de 7 jours ;
4. aucun fichier de `guardrails.direct_publish.never_touch` modifié (`git diff --name-only`).
Puis : fusion de la branche locale dans `main`, `git push origin main`, attendre le déploiement Vercel (la page répond avec le nouveau contenu),
`node S/post-publish-verify.mjs <url> --expected-author "Par la rédaction de Roulelibre|Relu par"` + un `--forbid` par texte de `local.json`.
Échec en ligne : `git revert <commit>` + `git push origin main` immédiatement, puis le signaler. Jamais de force push, jamais de suppression de page.

## 8 bis. Faire indexer (après chaque publication réussie)
- `python S/index-notify.py --profile .seo-agent/profile.yaml --urls <chaque URL publiée ou modifiée>`
  - renvoie le sitemap à Google (API Search Console) : signal officiel de mise à jour ;
  - notifie Bing et les autres moteurs IndexNow page par page ;
  - donne l'état d'indexation Google de chaque URL.
- Le bouton « Demander l'indexation » de Google n'existe pas dans l'API, et l'API Indexing de Google est interdite pour ce site (réservée aux offres d'emploi et vidéos en direct) : ne jamais l'utiliser.
- Au cycle suivant, relancer `index-notify.py --inspect-only --urls ...` sur les URL de la semaine précédente ; celles toujours non indexées vont dans le rapport, rubrique « à demander manuellement dans Search Console ».

## 9. Consigner (pour mesurer dans 4 semaines)
Ajouter une ligne à `.seo-agent/history/changes.jsonl` :
`{"date", "page", "type", "requetes_visees", "avant": {impressions, clics, position, pages_vues}, "commit", "status": "merged", "merged_date"}`.
Sous ~1 000 impressions par mois : ne jamais conclure qu'un changement « a marché », seulement observer la tendance.

## 10. Rendre compte
Un rapport court en français dans `.seo-agent/history/rapports/<date>-cycle.md` et en notification :
chiffres de la semaine (impressions, clics, CTR, pages vues, clics partenaires) et leur évolution, ce qui a été fait et pourquoi, ce qui est parti en ligne (liens), ce qui a été abandonné et pourquoi, ce que l'éditeur seul peut faire (demandes d'indexation, liens externes, essai réel).
