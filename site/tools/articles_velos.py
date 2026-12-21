# -*- coding: utf-8 -*-
"""Guides du lot L : vélos électriques (Elekwheels, isinwheel) et casque. Même structure que articles_contenu.py.
Faits : fiches des fabricants (relevées le 20/12/2026) et service-public.gouv.fr ; jamais d'essai ni de témoignage inventé."""

PLUS_VELOS = ('À voir aussi&nbsp;: <a href="/comparatif-velos">le comparatif des vélos électriques</a>, '
              '<a href="/comparatif-trottinettes">le comparatif des trottinettes</a>, <a href="/marques/elekwheels">la gamme Elekwheels</a>, '
              '<a href="/marques/isinwheel">la gamme isinwheel</a> et <a href="/videos">les tests en vidéo</a>.')
SP = 'https://www.service-public.gouv.fr/particuliers/vosdroits/'

ARTICLES_VELOS = [
# ---------------------------------------------------------------------------------------------
dict(
 slug='velo-electrique-ou-trottinette-electrique',
 categorie='Choisir',
 titre_seo='Vélo électrique ou trottinette électrique : lequel choisir ?',
 description='Règles, poids, autonomie, confort et budget : le vélo électrique et la trottinette électrique comparés chiffres à l’appui, pour choisir selon vos trajets.',
 h1='Vélo électrique ou trottinette électrique&nbsp;: lequel choisir&nbsp;?',
 chapo='Les deux vont à 25&nbsp;km/h, mais ils ne se rangent pas, ne se portent pas et ne s’assurent pas de la même façon. Les règles, le poids, l’autonomie et le budget, avec des modèles du catalogue pour comparer.',
 image=('art-velo-ou-trottinette', 'Une cycliste en robe sur un vélo électrique dans une rue de ville et un homme sur une trottinette électrique, côte à côte'),
 lecture=5,
 plus=PLUS_VELOS,
 en_bref=[
  'Une trottinette électrique doit être assurée (responsabilité civile), avec 14&nbsp;ans minimum et 25&nbsp;km/h maximum.',
  'Un vélo à assistance électrique de 250&nbsp;W et 25&nbsp;km/h appartient à la catégorie des cycles&nbsp;: pas d’immatriculation.',
  'La trottinette pèse de 11 à 17&nbsp;kg et se porte&nbsp;; les vélos du catalogue pèsent de 22 à 42&nbsp;kg et se garent.',
  'Les vélos du catalogue annoncent de 50 à 145&nbsp;km d’autonomie&nbsp;; les isinwheel S9 et S9MAX, 25 et 40&nbsp;km.',
 ],
 corps='''
<h2 id="regles">Les règles ne sont pas les mêmes</h2>
<p>Sur la route, les deux engins plafonnent à 25&nbsp;km/h, mais le droit ne les traite pas pareil.</p>
<ul class="check">
 <li><strong>Trottinette électrique</strong>&nbsp;: assurance responsabilité civile obligatoire, 14&nbsp;ans minimum, 25&nbsp;km/h au maximum, et une amende de 135&nbsp;€ si vous roulez en dehors des zones autorisées.</li>
 <li><strong>Vélo à assistance électrique</strong>&nbsp;: avec un moteur de 250&nbsp;W au plus et une assistance qui s’arrête à 25&nbsp;km/h, il appartient à la catégorie des cycles. Vous n’avez pas besoin de le faire immatriculer.</li>
</ul>
<p>Attention aux modèles plus puissants ou plus rapides&nbsp;: au-delà de 250&nbsp;W ou de 25&nbsp;km/h d’assistance, un vélo change de catégorie (cyclomoteur) et doit être immatriculé. Les vélos du catalogue sont tous annoncés à 250&nbsp;W et 25&nbsp;km/h.</p>
<p>Sur l’assurance d’un vélo, renseignez-vous auprès de votre assureur&nbsp;: la responsabilité civile de l’assurance habitation couvre souvent les dégâts causés à autrui à vélo. Le casque, lui, dépend de l’endroit où vous roulez&nbsp;: voir <a href="/conseils/casque-trottinette-electrique-obligatoire">notre guide sur le casque</a>.</p>

<h2 id="poids">Poids, rangement, transports</h2>
<div class="art-table-wrap">
<table class="art-table">
 <caption>Quelques modèles du catalogue (caractéristiques annoncées par les fabricants)</caption>
 <thead><tr><th scope="col">Modèle</th><th scope="col">Poids</th><th scope="col">Autonomie annoncée</th><th scope="col">Moteur</th></tr></thead>
 <tbody>
  <tr><th scope="row">isinwheel S9</th><td>11,3&nbsp;kg</td><td>25&nbsp;km</td><td>350&nbsp;W</td></tr>
  <tr><th scope="row">isinwheel S9MAX</th><td>16,5&nbsp;kg</td><td>40&nbsp;km</td><td>500&nbsp;W</td></tr>
  <tr><th scope="row">isinwheel EB3 (vélo)</th><td>21,9&nbsp;kg</td><td>—</td><td>250&nbsp;W</td></tr>
  <tr><th scope="row">Elekwheels C3 (vélo)</th><td>25&nbsp;kg</td><td>90&nbsp;km</td><td>250&nbsp;W</td></tr>
  <tr><th scope="row">Elekwheels C1 (vélo)</th><td>26,5&nbsp;kg</td><td>80&nbsp;km</td><td>250&nbsp;W</td></tr>
  <tr><th scope="row">Elekwheels E6 X (vélo)</th><td>36,5&nbsp;kg</td><td>100&nbsp;km</td><td>250&nbsp;W</td></tr>
 </tbody>
</table>
</div>
<p>Une trottinette de 11 à 17&nbsp;kg, comme l’isinwheel S9 ou l’isinwheel S9MAX, se monte dans un escalier ou se pose dans un coffre. Un vélo comme l’isinwheel EB3 (21,9&nbsp;kg), et plus encore les modèles de 25&nbsp;kg et plus, se gare plutôt dans une cour, un garage ou un local à vélos. Pour les trajets avec un train, voir <a href="/conseils/prendre-le-train-avec-sa-trottinette-electrique">notre guide train</a>.</p>

<h2 id="autonomie">Autonomie et confort</h2>
<p>Les autonomies sont celles annoncées par les fabricants, mesurées dans leurs conditions&nbsp;: elles baissent avec le poids du conducteur, le relief et la vitesse. Sur le papier, les vélos du catalogue vont plus loin (de 50 à 145&nbsp;km) que les isinwheel S9 et S9MAX (25 et 40&nbsp;km).</p>
<p>Côté confort, un vélo vous assoit sur une selle, avec des roues de 26&nbsp;pouces et souvent une fourche suspendue (60&nbsp;mm de débattement sur l’Elekwheels C1, 120&nbsp;mm sur le C2). Une trottinette se prend debout&nbsp;: sur le S9MAX, les pneus sont pleins (10&nbsp;pouces, pas de crevaison) avec des suspensions à l’avant et à l’arrière.</p>

<h2 id="budget">Budget</h2>
<p>Les prix relevés chez les marchands en décembre 2026 vont d’environ 200 à 300&nbsp;€ pour les isinwheel S9 et S9MAX à 660&nbsp;€ pour l’isinwheel EB3 et de 769 à 1&nbsp;049&nbsp;€ pour les vélos Elekwheels. Ces prix évoluent&nbsp;: les fiches affichent le prix du moment.</p>

<h2 id="choisir">Alors, lequel&nbsp;?</h2>
<ul class="dash">
 <li><strong>La trottinette</strong> si vous faites de courts trajets, si vous prenez les transports ou si vous devez la monter chez vous.</li>
 <li><strong>Le vélo</strong> si vous roulez plus de 10 à 15&nbsp;km, si vous voulez transporter des courses (porte-bagages) ou rester assis.</li>
 <li><strong>Les deux</strong> ne s’excluent pas&nbsp;: comparez les <a href="/comparatif-trottinettes">trottinettes</a> et les <a href="/comparatif-velos">vélos</a> ligne à ligne.</li>
</ul>
''',
 cta=dict(titre='Comparez les vélos électriques', texte='Poids, autonomie, moteur, batterie et prix de tous les vélos du catalogue dans un seul tableau.',
          boutons=['<a class="btn btn--primary" href="../comparatif-velos.html">Comparer les vélos</a>',
                   '<a class="btn btn--ink" href="../comparatif-trottinettes.html">Comparer les trottinettes</a>']),
 faq=[
  ('Faut-il une assurance pour un vélo électrique ?', 'Un vélo à assistance électrique de 250 W et 25 km/h appartient à la catégorie des cycles, sans obligation d’immatriculation. Pour l’assurance, voyez votre assureur : la responsabilité civile de l’assurance habitation couvre souvent les dégâts causés à autrui. Une trottinette électrique, elle, doit être assurée.'),
  ('Un vélo électrique va-t-il plus vite qu’une trottinette ?', 'Non. Les deux sont limités à 25 km/h sur la voie publique : l’assistance d’un vélo s’arrête à cette vitesse, et la vitesse maximale autorisée pour une trottinette est de 25 km/h.'),
  ('Quel est le plus léger ?', 'La trottinette. Dans le catalogue, les trottinettes isinwheel S9 et S9MAX pèsent 11,3 et 16,5 kg, contre 21,9 à 42,1 kg pour les vélos.'),
  ('Peut-on rouler plus de 25 km/h avec un vélo électrique ?', 'Pas avec l’assistance sur un vélo ordinaire : au-delà de 25 km/h d’assistance ou de 250 W, le vélo est classé cyclomoteur et doit être immatriculé.'),
 ],
 sources=[('Trottinette électrique : règles, service-public.gouv.fr', SP + 'F308'),
          ('Vélo à assistance électrique : faut-il l’immatriculer ? service-public.gouv.fr', SP + 'F32294'),
          ('Fiche isinwheel S9MAX, isinwheel.fr', 'https://www.isinwheel.fr/products/s9max-meilleure-trottinette-electrique-adulte-500w'),
          ('Fiche Elekwheels C1, elekwheels.com', 'https://elekwheels.com/fr/products/c1-smart-city-electric-bike-with-app-control')],
 lies=['trottinette-ou-scooter-electrique-choisir', 'trottinette-electrique-assurance-reglementation', 'prendre-le-train-avec-sa-trottinette-electrique'],
 catalogue='velo',
),
# ---------------------------------------------------------------------------------------------
dict(
 slug='elekwheels-c1-c2-c3-quel-velo-electrique-de-ville',
 categorie='Comparatif',
 titre_seo='Elekwheels C1, C2 ou C3 : quel vélo électrique de ville ?',
 description='Elekwheels C1, C2 et C3 comparés : moteur, batterie, fourche, pneus, charge et garantie. Les différences qui comptent pour choisir son vélo de ville.',
 h1='Elekwheels C1, C2 ou C3&nbsp;: quel vélo électrique de ville choisir&nbsp;?',
 chapo='Trois vélos électriques de ville, le même moteur de 250&nbsp;W, la même vitesse de 25&nbsp;km/h&nbsp;: ce qui les sépare tient en quelques lignes. Le tableau, puis le modèle qui convient à chaque usage.',
 image=('art-elekwheels-c', 'Trois photos d’ambiance de vélos électriques de ville Elekwheels : une cycliste en ville, un cycliste au bord d’un lac, une cycliste au bord de la mer'),
 lecture=4,
 plus=PLUS_VELOS,
 en_bref=[
  'Les trois ont un moteur de 250&nbsp;W, 25&nbsp;km/h, des roues de 26&nbsp;pouces, des freins à disque de 160&nbsp;mm et 12&nbsp;mois de garantie.',
  'Le C1 est le seul à annoncer une application (verrouillage, feux, trajets)&nbsp;; sa charge maximale est de 100&nbsp;kg.',
  'Le C2 a la fourche la plus souple (120&nbsp;mm) et les pneus les plus larges (2,35&nbsp;pouces)&nbsp;: il vise aussi les chemins.',
  'Le C3 a un cadre en aluminium, un porte-bagages de 45&nbsp;cm et supporte 150&nbsp;kg.',
 ],
 corps='''
<h2 id="tableau">Les trois modèles côte à côte</h2>
<div class="art-table-wrap">
<table class="art-table">
 <caption>Elekwheels C1, C2 et C3 : caractéristiques annoncées par le fabricant (fiches du 20/12/2026)</caption>
 <thead><tr><th scope="col"></th><th scope="col">C1</th><th scope="col">C2</th><th scope="col">C3</th></tr></thead>
 <tbody>
  <tr><th scope="row">Poids</th><td>26,5&nbsp;kg</td><td>25,5&nbsp;kg</td><td>25&nbsp;kg</td></tr>
  <tr><th scope="row">Charge maximale</th><td>100&nbsp;kg</td><td>150&nbsp;kg</td><td>150&nbsp;kg</td></tr>
  <tr><th scope="row">Batterie</th><td>36&nbsp;V, 10&nbsp;Ah</td><td>36&nbsp;V, 13&nbsp;Ah</td><td>36&nbsp;V, 13&nbsp;Ah</td></tr>
  <tr><th scope="row">Autonomie annoncée</th><td>60 à 80&nbsp;km</td><td>60 à 90&nbsp;km</td><td>60 à 90&nbsp;km</td></tr>
  <tr><th scope="row">Fourche</th><td>60&nbsp;mm</td><td>120&nbsp;mm</td><td>50&nbsp;mm</td></tr>
  <tr><th scope="row">Pneus</th><td>26 × 1,95&nbsp;pouces</td><td>26 × 2,35&nbsp;pouces</td><td>26 × 1,95&nbsp;pouces</td></tr>
  <tr><th scope="row">Cadre</th><td>Acier</td><td>Acier</td><td>Aluminium</td></tr>
  <tr><th scope="row">Porte-bagages arrière</th><td>40&nbsp;cm</td><td>40&nbsp;cm</td><td>45&nbsp;cm</td></tr>
  <tr><th scope="row">Couleurs</th><td>Blanc, noir</td><td>Noir, blanc</td><td>Bleu clair, bleu marine</td></tr>
 </tbody>
</table>
</div>

<h2 id="c1">Elekwheels C1&nbsp;: la ville et l’application</h2>
<p>Le C1 a un cadre bas, facile à enjamber, et une application qui permet de consulter la batterie et la vitesse, de commander les feux, de verrouiller le vélo et de suivre ses trajets. C’est aussi celui qui a la plus petite batterie (10&nbsp;Ah) et la charge maximale la plus faible (100&nbsp;kg).</p>

<h2 id="c2">Elekwheels C2&nbsp;: la ville et les chemins</h2>
<p>Avec ses pneus de 2,35&nbsp;pouces et sa fourche de 120&nbsp;mm, le C2 encaisse mieux les chemins et les pavés. Il garde le même cadre bas et la même batterie de 13&nbsp;Ah que le C3, pour 150&nbsp;kg de charge.</p>

<h2 id="c3">Elekwheels C3&nbsp;: les courses et les trajets quotidiens</h2>
<p>Le C3 est le seul avec un cadre en aluminium et le plus grand porte-bagages (45&nbsp;cm). La batterie de 13&nbsp;Ah et les 150&nbsp;kg de charge en font le plus polyvalent pour transporter un sac ou des courses.</p>

<h2 id="avant">À savoir avant de commander</h2>
<ul class="dash">
 <li><strong>Livraison</strong>&nbsp;: gratuite en France, en 3 à 7 jours ouvrés, depuis un entrepôt de l’Union européenne.</li>
 <li><strong>Retour</strong>&nbsp;: possible sous 14 jours, mais payant (80&nbsp;€ de frais d’envoi et 10&nbsp;% de frais de remise en stock pour un vélo neuf non utilisé).</li>
 <li><strong>Montage</strong>&nbsp;: le vélo arrive à assembler, avec outils, notice et vidéo de montage.</li>
 <li><strong>Garantie</strong>&nbsp;: 12&nbsp;mois annoncés par le fabricant.</li>
</ul>
<aside class="tip"><p class="tip__t">Les avis de clients</p><p>Chaque fiche reprend les avis publiés par Elekwheels sur Judge.me, avec les photos des clients. Nous n’avons pas essayé ces vélos nous-mêmes&nbsp;: nos comparaisons reposent sur les fiches des fabricants.</p></aside>
''',
 cta=dict(titre='Voir les trois vélos', texte='Choisissez la couleur, parcourez toutes les photos, les avis de clients et les vidéos sur chaque fiche.',
          boutons=['<a class="btn btn--primary" href="../marques/elekwheels.html">La gamme Elekwheels</a>',
                   '<a class="btn btn--ink" href="../comparatif-velos.html">Comparer les vélos</a>']),
 faq=[
  ('Quelle est la différence entre l’Elekwheels C1 et le C3 ?', 'Le C1 a une application (verrouillage, feux, trajets), une batterie de 10 Ah et supporte 100 kg. Le C3 a un cadre en aluminium, une batterie de 13 Ah, un porte-bagages de 45 cm et supporte 150 kg.'),
  ('Quel Elekwheels choisir pour les chemins ?', 'Le C2 : sa fourche de 120 mm et ses pneus de 2,35 pouces sont les plus adaptés aux chemins, selon les fiches du fabricant.'),
  ('Ces vélos ont-ils besoin d’être immatriculés ?', 'Non : avec un moteur de 250 W et une assistance jusqu’à 25 km/h, un vélo électrique appartient à la catégorie des cycles.'),
  ('Quelle est l’autonomie annoncée ?', 'De 60 à 80 km pour le C1 et de 60 à 90 km pour les C2 et C3, selon le fabricant. L’autonomie réelle dépend du poids, du relief et du niveau d’assistance.'),
 ],
 sources=[('Fiche Elekwheels C1, elekwheels.com', 'https://elekwheels.com/fr/products/c1-smart-city-electric-bike-with-app-control'),
          ('Fiche Elekwheels C2, elekwheels.com', 'https://elekwheels.com/fr/products/c2-all-terrain-city-electric-bike'),
          ('Fiche Elekwheels C3, elekwheels.com', 'https://elekwheels.com/fr/products/c3-city-electric-bike'),
          ('Politique de retour Elekwheels', 'https://elekwheels.com/fr/policies/refund-policy'),
          ('Vélo à assistance électrique : faut-il l’immatriculer ? service-public.gouv.fr', SP + 'F32294')],
 lies=['velo-electrique-ou-trottinette-electrique', 'velo-electrique-gros-pneus-fat-bike-quel-modele', 'trottinette-ou-scooter-electrique-choisir'],
 catalogue='velo',
),
# ---------------------------------------------------------------------------------------------
dict(
 slug='velo-electrique-gros-pneus-fat-bike-quel-modele',
 categorie='Comparatif',
 titre_seo='Vélo électrique à gros pneus (fat bike) : quel modèle choisir ?',
 description='Fat bike électrique : pneus de 4 pouces, suspension, poids et règles. Elekwheels E3, E6 X, E7 et isinwheel M60, EB8 comparés.',
 h1='Vélo électrique à gros pneus (fat bike)&nbsp;: quel modèle choisir&nbsp;?',
 chapo='Pneus de 4&nbsp;pouces, silhouette de moto, suspension intégrale&nbsp;: les vélos électriques à gros pneus ont un style bien à eux. Ce qu’ils apportent, ce qu’ils pèsent et les modèles du catalogue.',
 image=('art-fat-bike', 'Un cycliste en veste orange sur un vélo électrique à gros pneus sur un sentier de montagne, avec un cycliste sur un chemin poussiéreux'),
 lecture=4,
 plus=PLUS_VELOS,
 en_bref=[
  'Un fat bike a des pneus d’environ 4&nbsp;pouces de large&nbsp;: plus de stabilité et de confort sur les chemins, sable et gravier.',
  'Le prix à payer&nbsp;: de 32 à 42&nbsp;kg sur la balance, contre 25&nbsp;kg pour un vélo de ville.',
  'Pour rester un vélo, il doit garder 250&nbsp;W et 25&nbsp;km/h d’assistance&nbsp;: au-delà, il doit être immatriculé.',
  'L’Elekwheels E3, plus compact, vise les adolescents&nbsp;; l’E6 X et l’E7 ont une suspension intégrale.',
 ],
 corps='''
<h2 id="quoi">Qu’est-ce qu’un vélo à gros pneus&nbsp;?</h2>
<p>On l’appelle fat bike ou vélo de style cyclomoteur. Ses pneus de 4&nbsp;pouces de large (contre moins de 2,5 sur un vélo de ville) épousent mieux les chemins et amortissent les chocs. Leurs roues plus petites (16 ou 20&nbsp;pouces) donnent un cadre compact, et la batterie se loge souvent dans le cadre.</p>

<h2 id="tableau">Les modèles du catalogue</h2>
<div class="art-table-wrap">
<table class="art-table">
 <caption>Vélos à gros pneus : caractéristiques annoncées par les fabricants</caption>
 <thead><tr><th scope="col">Modèle</th><th scope="col">Pneus</th><th scope="col">Poids</th><th scope="col">Charge max</th><th scope="col">Moteur</th></tr></thead>
 <tbody>
  <tr><th scope="row">Elekwheels E3</th><td>16 × 4&nbsp;pouces</td><td>34,5&nbsp;kg</td><td>125&nbsp;kg</td><td>250&nbsp;W, 60&nbsp;Nm</td></tr>
  <tr><th scope="row">Elekwheels E6 X</th><td>20 × 4&nbsp;pouces</td><td>36,5&nbsp;kg</td><td>200&nbsp;kg</td><td>250&nbsp;W, 80&nbsp;Nm</td></tr>
  <tr><th scope="row">Elekwheels E7</th><td>20 × 4&nbsp;pouces</td><td>42,1&nbsp;kg</td><td>200&nbsp;kg</td><td>250&nbsp;W, 80&nbsp;Nm</td></tr>
  <tr><th scope="row">isinwheel M60</th><td>26 × 4&nbsp;pouces</td><td>34,5&nbsp;kg</td><td>150&nbsp;kg</td><td>250&nbsp;W (750&nbsp;W en crête)</td></tr>
  <tr><th scope="row">isinwheel EB8</th><td>20 × 4&nbsp;pouces</td><td>32&nbsp;kg</td><td>150&nbsp;kg</td><td>250&nbsp;W (1&nbsp;000&nbsp;W en crête)</td></tr>
 </tbody>
</table>
</div>

<h2 id="e7">E6 X ou E7&nbsp;: l’autonomie en jeu</h2>
<p>L’Elekwheels E6 X annonce 60 à 100&nbsp;km avec une batterie de 48&nbsp;V et 15&nbsp;Ah. L’Elekwheels E7 existe en deux versions&nbsp;: une batterie (jusqu’à 80&nbsp;km en assistance 1) ou, en version Pro, deux batteries (jusqu’à 160&nbsp;km). La version Pro pèse 46,5&nbsp;kg au lieu de 42,1.</p>

<h2 id="regles">Une règle à ne pas perdre de vue</h2>
<p>Un vélo à assistance électrique de 250&nbsp;W au plus, avec assistance jusqu’à 25&nbsp;km/h, appartient à la catégorie des cycles&nbsp;: pas d’immatriculation. Si la puissance dépasse 250&nbsp;W ou si l’assistance va au-delà de 25&nbsp;km/h, le vélo devient un cyclomoteur qui doit être immatriculé. Les puissances «&nbsp;en crête&nbsp;» annoncées par certaines marques (500, 750 ou 1&nbsp;000&nbsp;W) sont des pics, la puissance nominale reste de 250&nbsp;W.</p>
<p>L’Elekwheels E3 dispose en plus d’un accélérateur limité à 6&nbsp;km/h (aide à la marche), et son assistance au pédalage va jusqu’à 25&nbsp;km/h.</p>

<h2 id="choisir">Comment choisir</h2>
<ul class="dash">
 <li><strong>Pour un adolescent</strong>&nbsp;: l’E3, plus compact, avec des roues de 16&nbsp;pouces.</li>
 <li><strong>Pour rouler sur des chemins</strong>&nbsp;: l’E6 X ou l’E7 et leur suspension intégrale.</li>
 <li><strong>Pour aller loin</strong>&nbsp;: l’E7 Pro à deux batteries, ou l’isinwheel EB8 (145&nbsp;km annoncés).</li>
 <li><strong>Pensez au poids</strong>&nbsp;: de 32 à 46&nbsp;kg, il faut pouvoir le ranger de plain-pied et le charger sur un porte-vélo adapté.</li>
</ul>
''',
 cta=dict(titre='Comparez tous les vélos', texte='Les fat bikes, les vélos de ville et les vélos pliants du catalogue dans un seul tableau.',
          boutons=['<a class="btn btn--primary" href="../comparatif-velos.html">Comparer les vélos</a>',
                   '<a class="btn btn--ink" href="../velos-electriques/index.html">Voir tous les vélos</a>']),
 faq=[
  ('Un fat bike électrique est-il autorisé sur la route ?', 'Oui, s’il reste un vélo à assistance électrique : 250 W au plus et assistance jusqu’à 25 km/h. Au-delà, il est classé cyclomoteur et doit être immatriculé.'),
  ('Quel est le fat bike électrique le plus léger du catalogue ?', 'L’isinwheel EB8, à 32 kg selon la fiche. L’Elekwheels E7 est le plus lourd, à 42,1 kg (46,5 kg en version Pro).'),
  ('Quelle autonomie pour l’Elekwheels E7 Pro ?', 'Jusqu’à 160 km en assistance 1 avec deux batteries, selon Elekwheels. L’autonomie réelle dépend du poids, du relief et du niveau d’assistance.'),
  ('L’Elekwheels E3 convient-il aux enfants ?', 'Le fabricant le présente pour les adolescents. Il pèse 34,5 kg et supporte 125 kg.'),
 ],
 sources=[('Fiche Elekwheels E6 X, elekwheels.com', 'https://elekwheels.com/fr/products/e6-x-fat-electric-bike-moped-style-full-suspension'),
          ('Fiche Elekwheels E7, elekwheels.com', 'https://elekwheels.com/fr/products/e7-fat-tire-all-terrain-electric-bike'),
          ('Fiche Elekwheels E3, elekwheels.com', 'https://elekwheels.com/fr/products/e3-16-inch-moped-style-fat-tire-e-bike-for-teens'),
          ('Fiche isinwheel M60, isinwheel.fr', 'https://www.isinwheel.fr/products/isinwheel-m60-velo-electrique-tout-terrain-a-gros-pneus-750w'),
          ('Vélo à assistance électrique : faut-il l’immatriculer ? service-public.gouv.fr', SP + 'F32294')],
 lies=['velo-electrique-ou-trottinette-electrique', 'elekwheels-c1-c2-c3-quel-velo-electrique-de-ville', 'trottinette-electrique-assurance-reglementation'],
 catalogue='velo',
),
# ---------------------------------------------------------------------------------------------
dict(
 slug='casque-trottinette-electrique-obligatoire',
 categorie='Règles et assurance',
 titre_seo='Casque obligatoire en trottinette électrique ? Où et quand',
 description='Le casque est-il obligatoire en trottinette électrique ? Paris, départements, hors agglomération, équipement rétro-réfléchissant : les règles, sourcées.',
 h1='Casque obligatoire en trottinette électrique&nbsp;: où et quand&nbsp;?',
 chapo='La réponse dépend de l’endroit où vous roulez. À Paris et dans plusieurs départements, le casque est obligatoire en ville&nbsp;; hors agglomération, il l’est sur les routes à 80&nbsp;km/h. Les règles, telles que publiées par service-public.gouv.fr.',
 image=('art-casque', 'Un homme casqué sur une trottinette électrique de ville et un enfant casqué sur une moto électrique pour enfant'),
 lecture=3,
 plus=PLUS_VELOS,
 en_bref=[
  'Casque et équipement rétro-réfléchissant obligatoires à Paris et dans plusieurs départements (Hauts-de-Seine, Seine-Saint-Denis, Val-de-Marne, Alpes-Maritimes, Yonne, liste non exhaustive).',
  'Ailleurs en agglomération&nbsp;: un équipement rétro-réfléchissant la nuit ou quand la visibilité est insuffisante.',
  'Hors agglomération, sur les routes limitées à 80&nbsp;km/h&nbsp;: casque, équipement rétro-réfléchissant et feux de position allumés.',
  'Dans tous les cas, nous recommandons de le porter&nbsp;: à 25&nbsp;km/h, une chute sur la tête n’a rien d’anodin.',
 ],
 corps='''
<h2 id="agglomeration">En agglomération</h2>
<p>Selon service-public.gouv.fr (page vérifiée le 11&nbsp;août 2026), le port du casque et d’un équipement rétro-réfléchissant est <strong>obligatoire</strong> si vous circulez à Paris ou dans plusieurs départements, dont les Hauts-de-Seine, la Seine-Saint-Denis, le Val-de-Marne, les Alpes-Maritimes et l’Yonne. La liste n’est pas exhaustive&nbsp;: renseignez-vous auprès de votre préfecture ou de votre mairie.</p>
<p>Dans les autres régions, la règle est plus légère&nbsp;: un équipement rétro-réfléchissant en cas de circulation la nuit, ou de jour si la visibilité est insuffisante.</p>

<h2 id="hors">Hors agglomération</h2>
<p>Sur les routes dont la vitesse maximale autorisée est de 80&nbsp;km/h, vous devez porter un casque, vous vêtir d’un équipement rétro-réfléchissant et rouler avec les feux de position allumés. Sur les autres zones, l’équipement rétro-réfléchissant n’est demandé qu’en cas de faible visibilité.</p>

<h2 id="choisir">Quel casque choisir&nbsp;?</h2>
<ul class="check">
 <li>Un casque de vélo ou de ville, qui tient bien sur la tête&nbsp;: une sangle réglée, pas de jeu quand on secoue la tête.</li>
 <li>Des couleurs visibles ou des éléments réfléchissants, utiles à la tombée de la nuit.</li>
 <li>Un casque neuf après un choc, même sans trace visible&nbsp;: il a pu absorber l’impact.</li>
</ul>
<aside class="tip"><p class="tip__t">Pour les enfants</p><p>Les motos et trottinettes électriques pour enfant du catalogue (à partir de 3&nbsp;ans selon la fiche de l’isinwheel A12) se portent avec un casque, des gants et des protections. Voir <a href="/enfants">la sélection pour enfants</a>.</p></aside>

<h2 id="autres">Les autres règles</h2>
<p>Âge minimal, assurance, vitesse, trottoirs&nbsp;: tout est dans notre guide <a href="/conseils/trottinette-electrique-assurance-reglementation">sur les règles à respecter</a>.</p>
''',
 cta=dict(titre='Rouler en règle', texte='Assurance, âge, vitesse, trottoirs, écouteurs : le guide complet des règles pour la trottinette électrique.',
          boutons=['<a class="btn btn--primary" href="trottinette-electrique-assurance-reglementation.html">Les règles à respecter</a>',
                   '<a class="btn btn--ink" href="../comparatif-trottinettes.html">Comparer les trottinettes</a>']),
 faq=[
  ('Le casque est-il obligatoire en trottinette électrique ?', 'À Paris et dans plusieurs départements (dont les Hauts-de-Seine, la Seine-Saint-Denis, le Val-de-Marne, les Alpes-Maritimes et l’Yonne), oui, en ville. Hors agglomération, sur les routes limitées à 80 km/h, aussi. Ailleurs, il est fortement recommandé.'),
  ('Que faut-il porter de nuit en trottinette ?', 'Un équipement rétro-réfléchissant la nuit ou quand la visibilité est insuffisante, quelle que soit la région.'),
  ('Comment savoir si mon département impose le casque ?', 'La liste de service-public.gouv.fr n’est pas exhaustive : demandez à votre préfecture ou à votre mairie.'),
 ],
 sources=[('Trottinette électrique, hoverboard, gyropode : règles, service-public.gouv.fr (vérifié le 11 août 2026)', SP + 'F308'),
          ('Réglementation des EDPM, Sécurité routière', 'https://www.securite-routiere.gouv.fr/reglementation-liee-aux-modes-de-deplacements/reglementation-des-edpm')],
 lies=['trottinette-electrique-assurance-reglementation', 'rouler-sous-la-pluie-trottinette-electrique', 'trottinette-electrique-volee-que-faire'],
),
]
