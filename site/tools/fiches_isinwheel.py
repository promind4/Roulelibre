# -*- coding: utf-8 -*-
"""Textes des fiches isinwheel (S9, S9MAX, GT2), au gabarit page() de pages_produits.py.
Faits : fiches officielles isinwheel.fr vérifiées le 16/12/2026 (plan du lot 2, « Faits vérifiés »), rien d'autre.
Prix : catalogue.offre() (flux AWIN, jamais mentionné dans les pages) ; aucun montant écrit à la main, jamais le prix barré du marchand.
Vitesse : S9 et S9MAX bridées à 25 km/h avec un mode débridé annoncé par isinwheel, signalé sans jamais expliquer
comment l'activer ; GT2 : mode à 45 km/h absent de la fiche officielle mais décrit par l'essai NeozOne (08/12/2025),
signalé de la même façon (décision de l'éditeur : mention honnête du débridage).
Les modèles ne sont écrits dans site/ que s'ils sont publiés (publiees(), appelée par pages_produits.py)."""
import html as H
from catalogue import charger, offre, date_prix, lien_partenaire, eur, releve_augment

TOUS = {p['slug']: p for p in charger(publies_seulement=False)}
EDPM = 'https://www.service-public.gouv.fr/particuliers/vosdroits/F308'
REGLES = '/conseils/trottinette-electrique-assurance-reglementation'
VERIFIE = '16/12/2026'


def num(x):
    """11.3 -> '11,3' ; 20.0 -> '20'."""
    return ('%g' % x).replace('.', ',')


def brut(s):
    """Texte sans entité, pour le titre, la description et les réponses de la FAQ (comme les fiches Augment)."""
    return H.unescape(s).replace('\xa0', ' ')


def ecart(a, b):
    """'environ X de moins que' ou 'environ X de plus que' (a comparé à b, en centimes, arrondi à l'euro)."""
    return 'environ %s de %s que' % (eur(round(abs(a - b) / 100) * 100), 'moins' if a < b else 'plus')


def phrase_vitesse(v):
    return ('Bridée à 25&nbsp;km/h à la livraison. isinwheel annonce un mode débridé (jusqu’à %d&nbsp;km/h)&nbsp;: '
            'au-delà de 25&nbsp;km/h, la trottinette n’est plus autorisée sur la voie publique.') % v


PHRASE_VITESSE_GT2 = ('Bridée à 25&nbsp;km/h à la livraison. La fiche officielle n’en parle pas, mais l’essai de NeozOne décrit un mode débridé '
                      'jusqu’à 45&nbsp;km/h&nbsp;: au-delà de 25&nbsp;km/h, la trottinette n’est plus autorisée sur la voie publique.')
NEOZONE = 'https://www.neozone.org/tests/je-teste-la-trottinette-electrique-isninwheel-gt2-45-km-h-de-vitesse-de-pointe/'


def reponse_debridage(nom, v, origine=None):
    """origine : phrase d'ouverture quand le mode débridé n'est pas annoncé par le fabricant (GT2)."""
    return ((origine or 'isinwheel annonce un mode débridé (jusqu’à %d km/h).' % v) + ' '
            'Sur la voie publique, une trottinette électrique est limitée à 25 km/h : au-delà, elle n’est plus autorisée à y circuler. '
            'En cas d’accident avec un engin modifié, votre assureur peut se retourner contre vous et refuser de couvrir vos propres dommages. Vous restez responsable. '
            'Nous ne donnons aucune indication pour débrider la %s.' % nom)


def source_officielle(p, nom):
    return (p['url_marchand'], 'Fiche officielle %s, isinwheel.fr (caractéristiques vérifiées le %s)' % (nom, VERIFIE))


CASQUE = ('Le casque est obligatoire hors agglomération sur les routes limitées à 80&nbsp;km/h, ainsi qu’à Paris et dans plusieurs départements. '
          'Ailleurs, il reste vivement conseillé.')
SIEGE = ('Avec le siège en option, la GT2 relève a priori du cyclomobile léger&nbsp;: un engin à siège de 30&nbsp;kg au plus à vide, sans selle arrière '
         'ni porte-bagages. Selon service-public.gouv.fr, les règles restent les mêmes&nbsp;: 25&nbsp;km/h, 14&nbsp;ans, assurance responsabilité civile. Signalez l’ajout du siège à votre assureur.')
SOURCE_EDPM = (EDPM, 'Engins de déplacement personnel motorisés, service-public.gouv.fr')
BOUTON_COMPARER = '<a class="btn btn--primary" href="/trottinettes">Comparer les modèles</a>'

SMART = TOUS['agaru-smart']
ULTRA = TOUS['agaru-ultra']
smart_achat = offre(SMART)['achat']
ultra = offre(ULTRA)
_grille_ultra = [v for d in releve_augment()['agaru-ultra']['grille'].values() for v in d.values()]
ULTRA_LOC = 'L’<a href="/agaru-ultra">Agaru Ultra</a> d’Augment se loue de %s à %s par mois selon la durée et l’acompte, réparations comprises.' % (
    eur(min(_grille_ultra)), eur(max(_grille_ultra)))
SM = {k: num(v['valeur']) for k, v in SMART['specs'].items() if not isinstance(v['valeur'], str)}
UL = {k: num(v['valeur']) for k, v in ULTRA['specs'].items() if not isinstance(v['valeur'], str)}


# ---------------------------------------------------------------------------------------------------- isinwheel S9
p9 = TOUS['isinwheel-s9']
a9 = offre(p9)['achat']
p9m = TOUS['isinwheel-s9max']
a9m = offre(p9m)['achat']
pg = TOUS['isinwheel-gt2']
ag = offre(pg)['achat']

S9 = dict(
    slug='isinwheel-s9',
    alternatives=TOUS['isinwheel-s9']['alternatives'],
    fichier='isinwheel-s9.html',
    nom='isinwheel S9',
    titre='isinwheel S9 : prix %s, avis détaillé' % brut(eur(a9)),
    description='isinwheel S9 à %s : trottinette électrique pliable de 11,3 kg, 25 km d’autonomie annoncée, garantie 2 ans. Notre avis, ses limites et le débridage.'
                % brut(eur(a9)),
    eyebrow='Trottinette électrique · isinwheel',
    h1='isinwheel S9&nbsp;: notre avis, son prix et ses limites',
    chapo='Une petite trottinette pour les trajets courts&nbsp;: 11,3&nbsp;kg à porter, un moteur de 350&nbsp;W et une garantie de 2&nbsp;ans. Sa limite&nbsp;: une petite batterie, pour 25&nbsp;km d’autonomie annoncée.',
    hero_distant=(p9['image_marchand'], p9['image_marchand_l'], p9['image_marchand_h'], 'Trottinette électrique isinwheel S9, photo du fabricant'),
    hero_photo=('produits/isinwheel-s9-g11.webp', 'Trottinette électrique isinwheel S9 en ville, photo du fabricant'),   # lot I : photo plein cadre (pas de bannière S9)
    bref=[
        'Trottinette électrique pliable de 11,3&nbsp;kg&nbsp;: moteur de 350&nbsp;W, batterie 36&nbsp;V 6&nbsp;Ah, 25&nbsp;km d’autonomie annoncée.',
        '%s à l’achat chez isinwheel, livraison gratuite en France. Pas de location, pas de réparations comprises.' % eur(a9),
        phrase_vitesse(30),
        'Nous ne l’avons pas encore essayée&nbsp;: cette fiche s’appuie sur la fiche officielle d’isinwheel.',
    ],
    corps='''
<h2 id="avis">Notre avis sur l’isinwheel S9</h2>
<p>La S9 vise les petits trajets&nbsp;: rejoindre une gare, un arrêt de tram ou le bureau à quelques kilomètres. Son intérêt tient à son poids et à son prix.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>11,3&nbsp;kg</strong>&nbsp;: elle se porte sans trop de peine dans un escalier ou un train.</li>
 <li><strong>Le prix</strong>&nbsp;: %(achat)s, soit %(ecart_smart)s l’<a href="/agaru-smart">Agaru Smart</a> (%(smart)s).</li>
 <li><strong>La garantie de 2&nbsp;ans</strong>&nbsp;: plus longue que celle de la S9MAX et de la GT2 (1&nbsp;an).</li>
 <li><strong>L’équipement</strong>&nbsp;: frein à disque arrière doublé d’un frein électronique, régulateur de vitesse, protection IP54 contre les projections d’eau.</li>
 <li><strong>La livraison</strong>&nbsp;: gratuite en France, en 2 à 3&nbsp;jours depuis un entrepôt français, selon isinwheel.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>L’autonomie</strong>&nbsp;: 25&nbsp;km annoncés, avec une petite batterie (36&nbsp;V 6&nbsp;Ah). Au quotidien, comptez moins, surtout en hiver. Au-delà de quelques kilomètres aller-retour, il faudra recharger souvent.</li>
 <li><strong>Un moteur modeste</strong>&nbsp;: 350&nbsp;W (500&nbsp;W en crête) et 20&nbsp;%% de pente maximale annoncée. Les côtes raides la ralentiront.</li>
 <li><strong>Achat seul</strong>&nbsp;: pas de location ni de service de réparation compris, contrairement à l’abonnement Augment. L’entretien et les pannes hors garantie sont pour vous.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Les trajets courts, ceux qui doivent porter leur trottinette, les petits budgets. <strong>Pas pour</strong> les trajets de plus d’une dizaine de kilomètres par jour&nbsp;: la <a href="/isinwheel-s9max">S9MAX</a> ou l’<a href="/agaru-smart">Agaru Smart</a> roulent plus loin.</p>

<h2 id="fiche-technique">Fiche technique de l’isinwheel S9</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de l’isinwheel S9 (fiche officielle isinwheel.fr)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Trottinette électrique (EDPM) à la livraison</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>25&nbsp;km/h (modes 6, 15 et 25&nbsp;km/h)</td></tr>
  <tr><th scope="row">Débridage</th><td>%(vitesse)s</td></tr>
  <tr><th scope="row">Autonomie</th><td>25&nbsp;km (annoncée)</td></tr>
  <tr><th scope="row">Batterie</th><td>36&nbsp;V 6&nbsp;Ah (environ 216&nbsp;Wh, calcul de la rédaction)</td></tr>
  <tr><th scope="row">Temps de charge</th><td>4 à 5&nbsp;h</td></tr>
  <tr><th scope="row">Moteur</th><td>350&nbsp;W (500&nbsp;W en crête)</td></tr>
  <tr><th scope="row">Pente maximale</th><td>20&nbsp;%%</td></tr>
  <tr><th scope="row">Poids</th><td>11,3&nbsp;kg (poids net)</td></tr>
  <tr><th scope="row">Dimensions plié</th><td>115 × 43 × 49&nbsp;cm</td></tr>
  <tr><th scope="row">Charge maximale</th><td>120&nbsp;kg</td></tr>
  <tr><th scope="row">Freinage</th><td>Disque à l’arrière et frein électronique</td></tr>
  <tr><th scope="row">Étanchéité</th><td>IP54</td></tr>
  <tr><th scope="row">Équipements</th><td>Régulateur de vitesse, cadre en aluminium</td></tr>
  <tr><th scope="row">Garantie</th><td>2&nbsp;ans</td></tr>
 </tbody>
</table>
</div>

<h2 id="prix">Prix de l’isinwheel S9</h2>
<ul class="check">
 <li><strong>Achat</strong>&nbsp;: %(achat)s chez isinwheel, livraison gratuite en France.</li>
 <li><strong>Location</strong>&nbsp;: non proposée. %(ultra_loc)s</li>
</ul>
<p>Ce prix peut changer d’un jour à l’autre&nbsp;: celui affiché sur isinwheel.fr au moment de la commande fait foi.</p>

<h2 id="reglementation">Ce que dit la loi pour la S9</h2>
<p>À la livraison, la S9 est une trottinette électrique au sens du code de la route (un EDPM)&nbsp;: 25&nbsp;km/h maximum, 14&nbsp;ans minimum, assurance responsabilité civile obligatoire. %(casque)s Le mode débridé à 30&nbsp;km/h la fait sortir de ce cadre&nbsp;: elle n’est alors plus autorisée sur la voie publique. Tout est détaillé dans notre guide <a href="%(regles)s">règles et assurance de la trottinette électrique</a>.</p>

<h2 id="alternatives">S9, S9MAX ou Agaru Smart&nbsp;?</h2>
<p>La <a href="/isinwheel-s9max">S9MAX</a> coûte %(s9max)s, pèse 16,5&nbsp;kg et annonce 40&nbsp;km d’autonomie, avec des pneus pleins et une double suspension. L’<a href="/agaru-smart">Agaru Smart</a> coûte %(smart)s, pèse %(sm_poids)s&nbsp;kg et annonce %(sm_auto)s&nbsp;km. La S9 reste la plus légère des trois. Tous les écarts sont dans notre <a href="/trottinettes">comparatif</a>.</p>
''' % dict(achat=eur(a9), smart=eur(smart_achat), ecart_smart=ecart(a9, smart_achat), vitesse=phrase_vitesse(30), ultra_loc=ULTRA_LOC, casque=CASQUE,
           regles=REGLES, s9max=eur(a9m), sm_poids=SM['poids'], sm_auto=SM['autonomie']),
    cta_t='La S9 vous convient&nbsp;?',
    cta_x='Comparez-la aux autres modèles, puis vérifiez le prix du jour sur le site d’isinwheel.',
    cta_b=[BOUTON_COMPARER, lien_partenaire(p9, 'Voir la S9 sur isinwheel.fr')],
    texte_bouton='Voir la S9 sur isinwheel.fr',
    faq=[
        ('Quelle est l’autonomie de l’isinwheel S9 ?', 'isinwheel annonce 25 km avec une batterie de 36 V et 6 Ah. Au quotidien, comptez moins selon votre poids, le relief et la température : elle convient aux trajets courts.'),
        ('Combien pèse l’isinwheel S9 ?', '11,3 kg (poids net). Pliée, elle mesure 115 × 43 × 49 cm.'),
        ('Peut-on débrider la S9 ?', reponse_debridage('S9', 30)),
        ('Combien coûte l’isinwheel S9 ?', '%s à l’achat chez isinwheel, livraison gratuite en France. Elle ne se loue pas.' % brut(eur(a9))),
        ('Quelle est la garantie de l’isinwheel S9 ?', '2 ans, selon la fiche officielle d’isinwheel. Il n’y a pas de service de réparation compris, contrairement à un abonnement.'),
        ('Faut-il une assurance pour rouler en S9 ?', 'Oui. Comme toute trottinette électrique, elle doit être couverte par une assurance responsabilité civile.'),
    ],
    sources=[source_officielle(p9, 'isinwheel S9'), SOURCE_EDPM],
    marchand='isinwheel.fr',
    date_prix=date_prix(p9),
)


# ---------------------------------------------------------------------------------------------------- isinwheel S9MAX
S9MAX = dict(
    slug='isinwheel-s9max',
    alternatives=TOUS['isinwheel-s9max']['alternatives'],
    fichier='isinwheel-s9max.html',
    nom='isinwheel S9MAX',
    titre='isinwheel S9MAX : prix %s, avis détaillé' % brut(eur(a9m)),
    description='isinwheel S9MAX à %s : pneus pleins, double suspension, 40 km d’autonomie annoncée, 16,5 kg. Notre avis, ses limites et la question du débridage.'
                % brut(eur(a9m)),
    eyebrow='Trottinette électrique · isinwheel',
    h1='isinwheel S9MAX&nbsp;: notre avis, son prix et ses limites',
    chapo='Une trottinette urbaine pensée contre les crevaisons&nbsp;: pneus pleins de 10&nbsp;pouces, suspensions avant et arrière, 40&nbsp;km d’autonomie annoncée. En contrepartie, elle roule plus ferme et n’est garantie qu’un an.',
    hero_distant=(p9m['image_marchand'], p9m['image_marchand_l'], p9m['image_marchand_h'], 'Trottinette électrique isinwheel S9MAX, photo du fabricant'),
    bref=[
        'Trottinette électrique pliable de 16,5&nbsp;kg&nbsp;: moteur de 500&nbsp;W, batterie de 374&nbsp;Wh, 40&nbsp;km d’autonomie annoncée, pneus pleins de 10&nbsp;pouces.',
        '%s à l’achat chez isinwheel, livraison gratuite en France. Pas de location, garantie d’un an.' % eur(a9m),
        phrase_vitesse(35),
        'Nous ne l’avons pas encore essayée&nbsp;: cette fiche s’appuie sur la fiche officielle d’isinwheel.',
    ],
    corps='''
<h2 id="avis">Notre avis sur l’isinwheel S9MAX</h2>
<p>La S9MAX s’adresse à ceux qui roulent en ville tous les jours et ne veulent pas gérer de crevaison. C’est le rôle de ses pneus pleins et de sa double suspension. Sur la page du modèle, la boutique d’isinwheel affiche 391&nbsp;avis de clients (au 16&nbsp;décembre 2026)&nbsp;; nous ne les avons pas analysés.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>Pas de crevaison</strong>&nbsp;: pneus pleins de 10&nbsp;pouces, sans chambre à air à réparer.</li>
 <li><strong>Les suspensions</strong>&nbsp;: à l’avant et à l’arrière, pour compenser en partie la fermeté des pneus pleins.</li>
 <li><strong>L’autonomie</strong>&nbsp;: 40&nbsp;km annoncés avec une batterie de 374&nbsp;Wh, de quoi tenir plusieurs petits trajets entre deux charges.</li>
 <li><strong>Le prix</strong>&nbsp;: %(achat)s, soit %(ecart_smart)s l’<a href="/agaru-smart">Agaru Smart</a> (%(smart)s).</li>
 <li><strong>L’équipement</strong>&nbsp;: frein à disque et freinage électronique E-ABS, régulateur de vitesse, protection IP54.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>Des pneus pleins plus fermes</strong>&nbsp;: ils ne crèvent pas, mais filtrent moins les pavés et les bosses que des pneus à air. Les suspensions ne gomment pas tout.</li>
 <li><strong>La garantie d’un an</strong>&nbsp;: deux fois plus courte que celle de la S9 (2&nbsp;ans).</li>
 <li><strong>16,5&nbsp;kg</strong>&nbsp;: plus de 5&nbsp;kg de plus que la S9. Elle se porte encore, mais moins facilement.</li>
 <li><strong>Achat seul</strong>&nbsp;: pas de location ni de service de réparation compris, contrairement à l’abonnement Augment.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Les trajets urbains quotidiens de moyenne distance, ceux qui ne veulent plus entendre parler de crevaison. <strong>Pas pour</strong> ceux qui cherchent le confort sur des rues abîmées ou les réparations comprises&nbsp;: l’<a href="/agaru-ultra">Agaru Ultra</a> en abonnement est alors à regarder.</p>

<h2 id="fiche-technique">Fiche technique de l’isinwheel S9MAX</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de l’isinwheel S9MAX (fiche officielle isinwheel.fr)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Trottinette électrique (EDPM) à la livraison</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>25&nbsp;km/h (modes 6, 15 et 25&nbsp;km/h)</td></tr>
  <tr><th scope="row">Débridage</th><td>%(vitesse)s</td></tr>
  <tr><th scope="row">Autonomie</th><td>40&nbsp;km (annoncée)</td></tr>
  <tr><th scope="row">Batterie</th><td>374&nbsp;Wh (36&nbsp;V 10&nbsp;Ah)</td></tr>
  <tr><th scope="row">Temps de charge</th><td>4 à 6&nbsp;h</td></tr>
  <tr><th scope="row">Moteur</th><td>500&nbsp;W</td></tr>
  <tr><th scope="row">Pente maximale</th><td>20&nbsp;%%</td></tr>
  <tr><th scope="row">Poids</th><td>16,5&nbsp;kg (poids net)</td></tr>
  <tr><th scope="row">Dimensions plié</th><td>114 × 43 × 54&nbsp;cm</td></tr>
  <tr><th scope="row">Charge maximale</th><td>120&nbsp;kg</td></tr>
  <tr><th scope="row">Pneus</th><td>Pleins, 10&nbsp;pouces</td></tr>
  <tr><th scope="row">Suspensions</th><td>Avant et arrière</td></tr>
  <tr><th scope="row">Freinage</th><td>Disque et freinage électronique E-ABS</td></tr>
  <tr><th scope="row">Étanchéité</th><td>IP54</td></tr>
  <tr><th scope="row">Équipements</th><td>Régulateur de vitesse, cadre en aluminium</td></tr>
  <tr><th scope="row">Garantie</th><td>1&nbsp;an</td></tr>
 </tbody>
</table>
</div>

<h2 id="prix">Prix de l’isinwheel S9MAX</h2>
<ul class="check">
 <li><strong>Achat</strong>&nbsp;: %(achat)s chez isinwheel, livraison gratuite en France en 2 à 3&nbsp;jours.</li>
 <li><strong>Location</strong>&nbsp;: non proposée. %(ultra_loc)s</li>
</ul>
<p>Ce prix peut changer d’un jour à l’autre&nbsp;: celui affiché sur isinwheel.fr au moment de la commande fait foi.</p>

<h2 id="reglementation">Ce que dit la loi pour la S9MAX</h2>
<p>À la livraison, la S9MAX est une trottinette électrique au sens du code de la route (un EDPM)&nbsp;: 25&nbsp;km/h maximum, 14&nbsp;ans minimum, assurance responsabilité civile obligatoire. %(casque)s Le mode débridé à 35&nbsp;km/h la fait sortir de ce cadre&nbsp;: elle n’est alors plus autorisée sur la voie publique. Tout est détaillé dans notre guide <a href="%(regles)s">règles et assurance de la trottinette électrique</a>.</p>

<h2 id="alternatives">S9MAX, S9, GT2 ou Agaru Smart&nbsp;?</h2>
<p>La <a href="/isinwheel-s9">S9</a> coûte %(s9)s et pèse 11,3&nbsp;kg, mais n’annonce que 25&nbsp;km d’autonomie. La <a href="/isinwheel-gt2">GT2</a> (%(gt2)s) vise les chemins, avec 60&nbsp;km annoncés et 22 à 22,5&nbsp;kg. L’<a href="/agaru-smart">Agaru Smart</a> (%(smart)s) annonce %(sm_auto)s&nbsp;km pour %(sm_poids)s&nbsp;kg, avec des pneus à air. Tous les écarts sont dans notre <a href="/trottinettes">comparatif</a>.</p>
''' % dict(achat=eur(a9m), smart=eur(smart_achat), ecart_smart=ecart(a9m, smart_achat), vitesse=phrase_vitesse(35), ultra_loc=ULTRA_LOC, casque=CASQUE,
           regles=REGLES, s9=eur(a9), gt2=eur(ag), sm_poids=SM['poids'], sm_auto=SM['autonomie']),
    cta_t='La S9MAX vous convient&nbsp;?',
    cta_x='Comparez-la aux autres modèles, puis vérifiez le prix du jour sur le site d’isinwheel.',
    cta_b=[BOUTON_COMPARER, lien_partenaire(p9m, 'Voir la S9MAX sur isinwheel.fr')],
    texte_bouton='Voir la S9MAX sur isinwheel.fr',
    faq=[
        ('Quelle est l’autonomie de l’isinwheel S9MAX ?', 'isinwheel annonce 40 km avec une batterie de 374 Wh. Au quotidien, comptez moins selon votre poids, le relief, le mode de vitesse et la température.'),
        ('Les pneus pleins de la S9MAX sont-ils confortables ?', 'Ils ne crèvent pas, mais ils sont plus fermes que des pneus à air. Les suspensions avant et arrière compensent en partie, sans tout absorber sur les pavés.'),
        ('Peut-on débrider la S9MAX ?', reponse_debridage('S9MAX', 35)),
        ('Combien coûte l’isinwheel S9MAX ?', '%s à l’achat chez isinwheel, livraison gratuite en France. Elle ne se loue pas.' % brut(eur(a9m))),
        ('Quelle est la garantie de l’isinwheel S9MAX ?', '1 an, selon la fiche officielle d’isinwheel. C’est moins que la S9 (2 ans).'),
        ('Combien pèse l’isinwheel S9MAX ?', '16,5 kg (poids net). Pliée, elle mesure 114 × 43 × 54 cm.'),
    ],
    sources=[source_officielle(p9m, 'isinwheel S9MAX'), SOURCE_EDPM],
    marchand='isinwheel.fr',
    date_prix=date_prix(p9m),
)


# ---------------------------------------------------------------------------------------------------- isinwheel GT2
GT2 = dict(
    slug='isinwheel-gt2',
    alternatives=TOUS['isinwheel-gt2']['alternatives'],
    fichier='isinwheel-gt2.html',
    nom='isinwheel GT2',
    titre='isinwheel GT2 tout-terrain : prix %s, avis' % brut(eur(ag)),
    description='isinwheel GT2 à %s : trottinette tout-terrain, 1 200 W, 720 Wh, 60 km annoncés, 22 à 22,5 kg. Notre avis, ses limites et le siège en option.'
                % brut(eur(ag)),
    eyebrow='Trottinette tout-terrain · isinwheel',
    h1='isinwheel GT2&nbsp;: notre avis sur la trottinette tout-terrain',
    chapo='Une trottinette taillée pour les chemins&nbsp;: pneus tout-terrain de 11&nbsp;pouces, quatre ressorts de suspension, batterie amovible de 720&nbsp;Wh. Avec son siège en option, elle relève a priori du cyclomobile léger.',
    hero_distant=(pg['image_marchand'], pg['image_marchand_l'], pg['image_marchand_h'], 'Trottinette électrique tout-terrain isinwheel GT2, photo du fabricant'),
    bref=[
        'Trottinette électrique tout-terrain de 22 à 22,5&nbsp;kg&nbsp;: moteur de 1&nbsp;200&nbsp;W, batterie amovible de 720&nbsp;Wh, 60&nbsp;km d’autonomie annoncée.',
        '%s à l’achat chez isinwheel, siège en option. Garantie d’un an, et de 6&nbsp;mois seulement sur la batterie.' % eur(ag),
        PHRASE_VITESSE_GT2,
        'Nous ne l’avons pas encore essayée&nbsp;: cette fiche s’appuie sur la fiche officielle d’isinwheel et sur l’essai de NeozOne.',
    ],
    corps='''
<h2 id="avis">Notre avis sur l’isinwheel GT2</h2>
<p>La GT2 s’adresse à ceux qui quittent souvent le bitume&nbsp;: chemins, graviers, routes de campagne. Ses gros pneus, ses suspensions et sa batterie de 720&nbsp;Wh vont dans ce sens. En ville, ce gabarit devient vite encombrant. Au 16&nbsp;décembre 2026, la fiche du modèle sur la boutique d’isinwheel compte 756&nbsp;avis de clients, que nous n’avons pas lus en détail.</p>
<p><strong>Ce qu’en dit la presse</strong>&nbsp;: dans son essai publié le 8&nbsp;décembre 2025, NeozOne a mesuré environ 50&nbsp;km d’autonomie en usage mixte. Le testeur apprécie le confort des suspensions et la puissance en côte, et regrette le poids et le siège vendu à part. Note de NeozOne&nbsp;: 3,8/5.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>Le tout-terrain</strong>&nbsp;: pneus de 11&nbsp;pouces, quatre ressorts de suspension à l’avant et à l’arrière, 35&nbsp;%% de pente maximale annoncée.</li>
 <li><strong>L’autonomie</strong>&nbsp;: 60&nbsp;km annoncés avec une batterie de 720&nbsp;Wh (48&nbsp;V 15&nbsp;Ah).</li>
 <li><strong>La batterie amovible</strong>&nbsp;: elle se retire pour être rechargée à la maison.</li>
 <li><strong>Le freinage</strong>&nbsp;: freins à disque à l’avant et à l’arrière, doublés de freins électroniques.</li>
 <li><strong>L’équipement</strong>&nbsp;: application, démarrage NFC, éclairage avant et arrière, clignotants arrière, charge maximale de 150&nbsp;kg.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>22 à 22,5&nbsp;kg</strong>&nbsp;: la page annonce 22&nbsp;kg dans son bandeau et 22,5&nbsp;kg dans sa fiche technique. Dans les deux cas, elle se porte mal dans un escalier.</li>
 <li><strong>La garantie</strong>&nbsp;: 1&nbsp;an, et 6&nbsp;mois seulement pour la batterie.</li>
 <li><strong>L’encombrement</strong>&nbsp;: gros pneus et suspensions à ressorts en font un engin moins facile à ranger qu’une trottinette urbaine.</li>
 <li><strong>Une charge longue</strong>&nbsp;: 6 à 7&nbsp;h pour une charge complète.</li>
 <li><strong>Achat seul</strong>&nbsp;: pas de location ni de service de réparation compris, contrairement à l’abonnement Augment.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Ceux qui roulent sur chemins ou en campagne et qui ont de la place pour la ranger. <strong>Pas pour</strong> les trajets urbains avec escaliers ou transports en commun&nbsp;: la <a href="/isinwheel-s9">S9</a> (%(s9_poids)s&nbsp;kg) ou la <a href="/isinwheel-s9max">S9MAX</a> (%(s9m_poids)s&nbsp;kg) sont plus faciles à vivre.</p>

<h2 id="fiche-technique">Fiche technique de l’isinwheel GT2</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de l’isinwheel GT2 (fiche officielle isinwheel.fr)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Trottinette électrique tout-terrain (EDPM)&nbsp;; cyclomobile léger avec le siège en option</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>25&nbsp;km/h (modes 6, 10, 15 et 25&nbsp;km/h)</td></tr>
  <tr><th scope="row">Débridage</th><td>%(vitesse)s</td></tr>
  <tr><th scope="row">Autonomie</th><td>60&nbsp;km (annoncée)</td></tr>
  <tr><th scope="row">Batterie</th><td>720&nbsp;Wh (48&nbsp;V 15&nbsp;Ah), amovible</td></tr>
  <tr><th scope="row">Temps de charge</th><td>6 à 7&nbsp;h</td></tr>
  <tr><th scope="row">Moteur</th><td>1&nbsp;200&nbsp;W (puissance maximale)</td></tr>
  <tr><th scope="row">Pente maximale</th><td>35&nbsp;%%</td></tr>
  <tr><th scope="row">Poids</th><td>22 à 22,5&nbsp;kg (22&nbsp;kg dans le bandeau, 22,5&nbsp;kg dans la fiche technique)</td></tr>
  <tr><th scope="row">Charge maximale</th><td>150&nbsp;kg</td></tr>
  <tr><th scope="row">Pneus</th><td>Tout-terrain, 11&nbsp;pouces</td></tr>
  <tr><th scope="row">Suspensions</th><td>Quatre ressorts, avant et arrière</td></tr>
  <tr><th scope="row">Freinage</th><td>Disques à l’avant et à l’arrière, freins électroniques</td></tr>
  <tr><th scope="row">Étanchéité</th><td>IPX4 (circuits IP65)</td></tr>
  <tr><th scope="row">Équipements</th><td>Application, démarrage NFC, éclairage avant et arrière, clignotants arrière, cadre en alliage de magnésium</td></tr>
  <tr><th scope="row">Siège</th><td>Amovible, en option (non inclus)</td></tr>
  <tr><th scope="row">Âge recommandé</th><td>14&nbsp;ans et plus</td></tr>
  <tr><th scope="row">Garantie</th><td>1&nbsp;an, batterie 6&nbsp;mois</td></tr>
 </tbody>
</table>
</div>

<h2 id="prix">Prix de l’isinwheel GT2</h2>
<ul class="check">
 <li><strong>Achat</strong>&nbsp;: %(achat)s chez isinwheel, livraison gratuite en France. À titre de repère, l’<a href="/agaru-ultra">Agaru Ultra</a> coûte %(ultra)s à l’achat.</li>
 <li><strong>Siège</strong>&nbsp;: vendu à part, en option.</li>
 <li><strong>Location</strong>&nbsp;: non proposée. %(ultra_loc)s</li>
</ul>
<p>Ce prix peut changer d’un jour à l’autre&nbsp;: celui affiché sur isinwheel.fr au moment de la commande fait foi.</p>

<h2 id="reglementation">Ce que dit la loi pour la GT2</h2>
<p>Sans siège, la GT2 est une trottinette électrique au sens du code de la route (un EDPM)&nbsp;: 25&nbsp;km/h maximum, 14&nbsp;ans minimum, assurance responsabilité civile obligatoire. %(casque)s Le mode débridé à 45&nbsp;km/h décrit par NeozOne la fait sortir de ce cadre&nbsp;: elle n’est alors plus autorisée sur la voie publique.</p>
<p>%(siege)s Tout est détaillé dans notre guide <a href="%(regles)s">règles et assurance de la trottinette électrique</a>.</p>

<h2 id="alternatives">GT2, S9MAX ou Agaru Ultra&nbsp;?</h2>
<p>La <a href="/isinwheel-s9max">S9MAX</a> coûte %(s9max)s, pèse 16,5&nbsp;kg et annonce 40&nbsp;km&nbsp;: elle est faite pour la ville. L’<a href="/agaru-ultra">Agaru Ultra</a> annonce %(ul_auto)s&nbsp;km pour %(ul_poids)s&nbsp;kg et peut se louer avec les réparations comprises. La GT2 reste la seule des trois pensée pour les chemins. Tous les écarts sont dans notre <a href="/trottinettes">comparatif</a>.</p>
''' % dict(achat=eur(ag), vitesse=PHRASE_VITESSE_GT2, ultra=eur(ultra['achat']), ultra_loc=ULTRA_LOC, casque=CASQUE, siege=SIEGE, regles=REGLES, s9max=eur(a9m),
           s9_poids=num(p9['specs']['poids']['valeur']), s9m_poids=num(p9m['specs']['poids']['valeur']),
           ul_auto=UL['autonomie'], ul_poids=UL['poids']),
    cta_t='La GT2 vous convient&nbsp;?',
    cta_x='Comparez-la aux autres modèles, puis vérifiez le prix du jour sur le site d’isinwheel.',
    cta_b=[BOUTON_COMPARER, lien_partenaire(pg, 'Voir la GT2 sur isinwheel.fr')],
    texte_bouton='Voir la GT2 sur isinwheel.fr',
    faq=[
        ('Quelle est l’autonomie de l’isinwheel GT2 ?', 'isinwheel annonce 60 km avec une batterie amovible de 720 Wh. Sur chemin, en côte ou par temps froid, comptez moins.'),
        ('Peut-on débrider la GT2 ?', reponse_debridage('GT2', 45, 'La fiche officielle d’isinwheel n’en parle pas, mais l’essai de NeozOne décrit un mode débridé jusqu’à 45 km/h.')),
        ('Que change le siège en option de la GT2 ?', brut(SIEGE)),
        ('Combien pèse l’isinwheel GT2 ?', 'De 22 à 22,5 kg selon la page officielle (22 kg dans le bandeau, 22,5 kg dans la fiche technique). Elle se porte mal dans un escalier.'),
        ('Quelle est la garantie de l’isinwheel GT2 ?', '1 an, et 6 mois pour la batterie, selon la fiche officielle d’isinwheel.'),
        ('Combien coûte l’isinwheel GT2 ?', '%s à l’achat chez isinwheel, livraison gratuite en France. Le siège est en option et elle ne se loue pas.' % brut(eur(ag))),
    ],
    sources=[source_officielle(pg, 'isinwheel GT2'), (NEOZONE, 'Essai de l’isinwheel GT2, NeozOne (08/12/2025)'), SOURCE_EDPM],
    marchand='isinwheel.fr',
    date_prix=date_prix(pg),
)

FICHES = [S9, S9MAX, GT2]


def publiees():
    """Fiches dont le modèle est publié dans le catalogue : les seules que pages_produits.py écrit dans site/."""
    return [f for f in FICHES if TOUS[f['slug']].get('publie')]


if __name__ == '__main__':
    for f in FICHES:
        print(len(f['titre']), f['titre'])
        print(len(f['description']), f['description'])
