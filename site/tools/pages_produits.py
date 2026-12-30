# -*- coding: utf-8 -*-
"""Pages produits (une par véhicule) : avis, prix, location, fiche technique, FAQ.
    python tools/pages_produits.py      ->  agaru-ultra.html (puis lancer tools/set_domain.py)
Gabarit : en-tête et pied de page de mentions-legales.html, mise en forme des articles (css/article.css).
Les prix viennent du relevé augment.eco (tools/data/releve_dernier.json, mis à jour par tools/tracker_prix.py).
Règles : aucune expérience inventée, chiffres de la fiche constructeur ou du tunnel de commande, sources citées."""
import io, os, re, json, html as H

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/') + '/'
R = json.load(io.open(S + 'tools/data/releve_dernier.json', encoding='utf-8'))
import sys
sys.path.insert(0, S + 'tools')
from catalogue import charger, lien_partenaire, eur, url_fiche
from composants import encadre_decision, cartes_alternatives, niveaux_ariane, url_page
from versions import remplacer_versions
from entete import remplacer as remplacer_entete, remplacer_pied
from fichiers import ecrire_texte
CAT = {p['slug']: p for p in charger()}
TOUS = {p['slug']: p for p in charger(publies_seulement=False)}


def grille_html(g, nom):
    acs = sorted(int(a) for a in next(iter(g.values())))
    rows = ''.join('<tr><th scope="row">%s mois</th>%s</tr>' % (d, ''.join('<td>%s</td>' % eur(g[d][str(a)]) for a in acs)) for d in sorted(g, key=int))
    return ('<div class="art-table-wrap"><table class="art-table"><caption>Abonnement %s : mensualité selon la durée et l’acompte (relevé augment.eco)</caption>'
            '<thead><tr><th scope="col">Durée</th>%s</tr></thead><tbody>%s</tbody></table></div>') % (
        nom, ''.join('<th scope="col">Acompte %s</th>' % eur(a) for a in acs), rows)


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')


# ---------------------------------------------------------------------------------------------------- Agaru Ultra
u = R['agaru-ultra']
g = u['grille']
mini = min(v for d in g.values() for v in d.values())
maxi = max(v for d in g.values() for v in d.values())
f = u['financement']
cout36 = 5900 + 36 * g['36']['5900']

ULTRA = dict(
    slug='agaru-ultra',
    alternatives=TOUS['agaru-ultra']['alternatives'],
    texte_bouton='Voir l’Agaru Ultra sur augment.eco',
    fichier='agaru-ultra.html',
    nom='Agaru Ultra',
    titre='Agaru Ultra : prix %s, location dès %s/mois, avis'
          % (eur(u['achat']).replace('&nbsp;', ' '), eur(mini).replace('&nbsp;', ' ')),
    description='Agaru Ultra d’Augment : %s comptant ou dès %s/mois, réparations comprises. 70 km d’autonomie, 20,7 kg : notre avis, ses limites et sa fiche technique.'
                % (eur(u['achat']).replace('&nbsp;', ' '), eur(mini).replace('&nbsp;', ' ')),
    eyebrow='Trottinette électrique · Augment',
    h1='Agaru Ultra&nbsp;: notre avis, son prix et la location',
    chapo='La trottinette la plus endurante de la gamme Augment&nbsp;: 70&nbsp;km annoncés, une batterie de 768&nbsp;Wh et un service de réparation compris en location. Ce qu’elle vaut, ce qu’elle coûte et à qui elle convient.',
    hero=('agaru-selection-profil', 1536, 1024, 'Trottinette électrique Augment Agaru Ultra vue de trois quarts arrière'),
    bref=[
        'Trottinette électrique pliable limitée à 25&nbsp;km/h&nbsp;: 70&nbsp;km d’autonomie annoncée, 50 à 60&nbsp;km au quotidien, 20,7&nbsp;kg.',
        '%s à l’achat, ou en abonnement de %s à %s par mois selon la durée et l’acompte, réparations comprises.' % (eur(u['achat']), eur(mini), eur(maxi)),
        'Même cadre que l’Agaru Smart&nbsp;: la différence tient à la batterie (768&nbsp;Wh contre 499&nbsp;Wh) et à la location, ouverte seulement pour l’Ultra.',
        'Nous ne l’avons pas encore essayée sur la durée&nbsp;: cet avis s’appuie sur la fiche technique, les essais vidéo et les avis clients publics.',
    ],
    corps='''
<h2 id="avis">Notre avis sur l’Agaru Ultra</h2>
<p>L’Agaru Ultra vise les trajets quotidiens de 10 à 25&nbsp;km aller-retour, sans recharger tous les soirs. Sa vraie différence n’est pas technique&nbsp;: c’est la formule d’abonnement, qui inclut les réparations et le remplacement des pièces.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>L’autonomie</strong>&nbsp;: 768&nbsp;Wh, soit 70&nbsp;km annoncés et 50 à 60&nbsp;km en usage réel, de quoi tenir plusieurs jours de trajets.</li>
 <li><strong>Le service en location</strong>&nbsp;: réparations et remplacements compris pendant toute la durée de l’abonnement, batterie incluse.</li>
 <li><strong>L’équipement</strong>&nbsp;: écran LED, clignotants intégrés aux poignées (option gratuite), verrouillage et statistiques dans l’application.</li>
 <li><strong>Étanche IPX5</strong>&nbsp;: elle supporte la pluie et les projections d’eau.</li>
 <li><strong>Les conditions</strong>&nbsp;: livraison en 3 à 4 jours ouvrés pour les modèles en stock et 14&nbsp;jours pour changer d’avis, selon Augment.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>20,7&nbsp;kg</strong>&nbsp;: elle se plie vite, mais se porte difficilement sur plusieurs étages.</li>
 <li><strong>Le freinage</strong>&nbsp;: un disque mécanique à l’arrière et un frein électronique à l’avant, sans freins hydrauliques.</li>
 <li><strong>Le coût total en location</strong>&nbsp;: sur 36&nbsp;mois avec le plus petit acompte, vous payez environ %(cout36)s, contre %(achat)s à l’achat comptant. Vous payez le service et la tranquillité.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Les salariés qui roulent tous les jours et ne veulent pas gérer l’entretien. <strong>Pas pour</strong> ceux qui roulent peu ou qui doivent monter leur trottinette chez eux tous les jours&nbsp;: l’<a href="/conseils/agaru-smart-ou-agaru-ultra-difference">Agaru Smart</a> suffit alors, pour 150&nbsp;€ de moins à l’achat.</p>

<h2 id="fiche-technique">Fiche technique de l’Agaru Ultra</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de l’Agaru Ultra (fiche constructeur)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Trottinette électrique (EDPM)</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>25&nbsp;km/h</td></tr>
  <tr><th scope="row">Autonomie</th><td>Jusqu’à 70&nbsp;km (50 à 60&nbsp;km au quotidien)</td></tr>
  <tr><th scope="row">Batterie</th><td>768&nbsp;Wh, fixe, intégrée au plateau</td></tr>
  <tr><th scope="row">Temps de charge</th><td>Environ 7&nbsp;h&nbsp;30 (0 à 100&nbsp;%%)</td></tr>
  <tr><th scope="row">Moteur</th><td>500&nbsp;W (800&nbsp;W en crête), couple 26&nbsp;Nm</td></tr>
  <tr><th scope="row">Pente maximale</th><td>23&nbsp;%%</td></tr>
  <tr><th scope="row">Poids</th><td>20,7&nbsp;kg</td></tr>
  <tr><th scope="row">Pneus</th><td>10 × 2,5 pouces, à air</td></tr>
  <tr><th scope="row">Freinage</th><td>Disque mécanique à l’arrière, frein électronique (eABS) à l’avant</td></tr>
  <tr><th scope="row">Étanchéité</th><td>IPX5</td></tr>
  <tr><th scope="row">Équipements</th><td>Écran LED, clignotants intégrés (option gratuite), application mobile avec antivol digital</td></tr>
 </tbody>
</table>
</div>
<figure class="pgal">
 <img src="/img/agaru-profil-deplie-800.webp" width="800" height="863" alt="Agaru Ultra dépliée, vue de profil" loading="lazy">
 <img src="/img/agaru-cockpit-800.webp" width="800" height="526" alt="Guidon de l’Agaru Ultra avec son écran LED" loading="lazy">
 <img src="/img/agaru-selection-detail-800.webp" width="800" height="533" alt="Plateau et frein à disque arrière de l’Agaru Ultra" loading="lazy">
 <img src="/img/agaru-profil-deplie-800.webp" width="800" height="863" alt="Agaru Ultra dépliée, vue de profil" loading="lazy">
</figure>

<h2 id="prix">Prix de l’Agaru Ultra&nbsp;: achat, financement ou abonnement</h2>
<ul class="check">
 <li><strong>Achat comptant</strong>&nbsp;: %(achat)s.</li>
 <li><strong>Paiement en plusieurs fois</strong>&nbsp;: %(fin_m)s par mois pendant %(fin_n)s&nbsp;mois, crédit PayPal au TAEG fixe de %(taeg)s, soit %(fin_t)s au total. Un crédit vous engage et doit être remboursé.</li>
 <li><strong>Abonnement</strong>&nbsp;: de %(mini)s à %(maxi)s par mois, réparations comprises, avec une option d’achat en fin de contrat.</li>
</ul>
%(grille)s
<p>Plus l’acompte est élevé, plus la mensualité baisse. La couverture contre le vol s’ajoute pour 2,95&nbsp;€ par mois. Pour comparer les formules avec vos propres réglages, utilisez le <a href="/configurateur">simulateur de location</a>.</p>

<h2 id="louer-ou-acheter">Louer ou acheter l’Agaru Ultra&nbsp;?</h2>
<p><strong>La location</strong> convient si vous voulez un budget mensuel fixe, sans frais de réparation imprévus, et la possibilité de changer de modèle plus tard. <strong>L’achat</strong> revient nettement moins cher si vous gardez la trottinette plusieurs années et que vous savez faire l’entretien courant. Nous détaillons le calcul dans <a href="/conseils/louer-ou-acheter-trottinette-electrique">louer ou acheter une trottinette électrique</a>.</p>
<p>Bon à savoir&nbsp;: l’abonnement peut être pris en charge en partie par votre employeur grâce au <a href="/conseils/forfait-mobilites-durables-trottinette-electrique">forfait mobilités durables</a>.</p>

<h2 id="avis-clients">Ce qu’en disent les clients et les essais</h2>
<p>Sur Trustpilot, Augment obtient 4,0 sur 5 sur près de 5&nbsp;300&nbsp;avis, tous modèles et tous pays confondus (le détail, critiques comprises, est dans notre <a href="/conseils/augment-avis-service-client">avis sur Augment et son service client</a>). Les clients citent surtout le rapport qualité-prix, la maintenance comprise, la rapidité de livraison, la facilité de pliage et la qualité de l’application et du support.</p>
<p>Côté essais, le journal La Provence a testé la trottinette d’Augment en conditions réelles. Retrouvez cet essai et les autres sur notre page <a href="/videos">tests en vidéo</a>.</p>

<h2 id="alternatives">Agaru Ultra, Agaru Smart ou E-scooter 360&nbsp;?</h2>
<p>L’<strong>Agaru Smart</strong> a le même cadre avec une batterie plus petite (499&nbsp;Wh, 50&nbsp;km annoncés) pour %(smart)s, mais elle ne se loue pas en France. L’<strong>E-scooter 360</strong> est un scooter pliable à assise qui roule à 45&nbsp;km/h&nbsp;: il demande un permis, une carte grise et une assurance de cyclomoteur. Tous les écarts sont dans notre <a href="/comparateur">comparatif des trois modèles</a>.</p>
''' % dict(cout36=eur(cout36), achat=eur(u['achat']), fin_m=eur(f['mensualite']), fin_n=f['mois'], taeg=('%.2f' % (f['taeg'] * 100)).replace('.', ',') + '&nbsp;%',
           fin_t=eur(f['total']), mini=eur(mini), maxi=eur(maxi), grille=grille_html(g, 'Agaru Ultra'), smart=eur(R['agaru-smart']['achat'])),
    cta_t='Prête à rouler en Agaru Ultra&nbsp;?',
    cta_x='Simulez votre mensualité, puis finalisez votre commande sur le site d’Augment.',
    cta_b=['<a class="btn btn--primary" href="/configurateur?model=ultra">Simuler ma location</a>',
           lien_partenaire(CAT['agaru-ultra'], 'Voir l’Agaru Ultra sur augment.eco')],
    faq=[
        ('Quelle est l’autonomie réelle de l’Agaru Ultra ?', 'Augment annonce jusqu’à 70 km. Au quotidien, comptez 50 à 60 km selon votre poids, le relief, le mode de vitesse et la température : le froid peut retirer 20 à 30 % d’autonomie.'),
        ('Combien coûte la location de l’Agaru Ultra ?', 'De %s à %s par mois selon la durée (12, 24 ou 36 mois) et l’acompte choisi, réparations comprises. La couverture contre le vol s’ajoute pour 2,95 € par mois.' % (H.unescape(eur(mini)), H.unescape(eur(maxi)))),
        ('Combien pèse l’Agaru Ultra ?', '20,7 kg. Elle se plie rapidement pour le train ou le bureau, mais reste lourde à porter dans les escaliers.'),
        ('L’Agaru Ultra est-elle étanche ?', 'Elle est certifiée IPX5 : elle résiste à la pluie et aux projections d’eau, mais ne doit pas être immergée ni passée au jet haute pression.'),
        ('Peut-on acheter l’Agaru Ultra à la fin de la location ?', 'Oui. Augment propose une option d’achat à la fin de l’abonnement, ou à tout moment en réglant le solde restant.'),
        ('Faut-il une assurance pour rouler en Agaru Ultra ?', 'Oui. Comme toute trottinette électrique, elle doit être couverte par une assurance responsabilité civile. La couverture vol d’Augment ne remplace pas cette assurance.'),
    ],
    sources=[
        ('https://augment.eco/fr-fr/agaru-ultra/', 'Fiche Agaru Ultra et tunnel de commande, augment.eco'),
        ('https://www.trustpilot.com/review/augment.eco', 'Avis clients Augment, Trustpilot'),
        ('https://www.service-public.fr/particuliers/vosdroits/F308', 'Engins de déplacement personnel motorisés, service-public.fr'),
    ],
)


# ---------------------------------------------------------------------------------------------------- E-scooter 360
c = R['augment-360']
g3 = c['grille']
mini3 = min(v for d in g3.values() for v in d.values())
maxi3 = max(v for d in g3.values() for v in d.values())
f3 = c['financement']
ac_min3 = min(int(a) for a in g3['36'])
cout36_3 = ac_min3 + 36 * g3['36'][str(ac_min3)]
batt = c['accessoires'].get('360-1080-Wh-Battery-Extra-Charge-ONE_TIME-69000', [69000])[0]

S360 = dict(
    slug='e-scooter-360',
    alternatives=TOUS['e-scooter-360']['alternatives'],
    texte_bouton='Voir le 360 sur augment.eco',
    fichier='e-scooter-360.html',
    nom='E-scooter 360',
    titre='Augment 360 prix : %s ou dès %s/mois, notre avis'
          % (eur(c['achat']).replace('&nbsp;', ' '), eur(mini3).replace('&nbsp;', ' ')),
    description='Prix de l’Augment 360 : %s comptant ou de %s à %s par mois en location. Notre avis, 53 à 106 km d’autonomie, permis AM et assurance.'
                % (eur(c['achat']).replace('&nbsp;', ' '), eur(mini3).replace('&nbsp;', ' '), eur(maxi3).replace('&nbsp;', ' ')),
    eyebrow='Scooter électrique pliable · Augment',
    h1='Augment E-scooter 360&nbsp;: notre avis, son prix et la location',
    chapo='Un vrai scooter à 45&nbsp;km/h, avec une selle et de grandes roues, qui se replie pour entrer dans un ascenseur. Ce qu’il vaut, ce qu’il coûte, et ce qu’il demande en permis et en assurance.',
    hero=('360-selection-avant', 1536, 1024, 'Scooter électrique pliable Augment E-scooter 360 vu de trois quarts avant'),
    bref=[
        'Scooter électrique pliable à assise, catégorie cyclomoteur (L1e)&nbsp;: 45&nbsp;km/h, 53&nbsp;km d’autonomie, 106&nbsp;km avec une seconde batterie, 36&nbsp;kg.',
        '%s à l’achat, ou en abonnement de %s à %s par mois selon la durée et l’acompte.' % (eur(c['achat']), eur(mini3), eur(maxi3)),
        'Son atout&nbsp;: plié, il mesure 1&nbsp;265 × 350 × 1&nbsp;180&nbsp;mm et se range chez vous, au bureau ou dans un ascenseur.',
        'Il faut le permis AM ou B, une carte grise et une assurance. Nous ne l’avons pas encore essayé&nbsp;: cet avis s’appuie sur la fiche technique, les essais vidéo et les avis publics.',
    ],
    corps='''
<h2 id="avis">Notre avis sur l’Augment 360 (E-scooter 360)</h2>
<p>Le 360 répond à un problème précis&nbsp;: rouler vite en ville sans avoir à garer un scooter dans la rue. On le replie et on le roule jusque chez soi. Pour des trajets quotidiens sur des routes à 50&nbsp;km/h, il remplace un scooter thermique.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>Le pliage</strong>&nbsp;: 1&nbsp;265 × 350 × 1&nbsp;180&nbsp;mm une fois replié, assez pour un ascenseur, un couloir ou un coin de bureau. Plus besoin de le laisser dans la rue.</li>
 <li><strong>45&nbsp;km/h</strong>&nbsp;: il suit la circulation en ville, là où une trottinette est limitée à 25&nbsp;km/h.</li>
 <li><strong>La batterie amovible</strong>&nbsp;: 1&nbsp;080&nbsp;Wh (5,2&nbsp;kg), qui se recharge chez vous. Une seconde batterie en option (%(batt)s) porte l’autonomie à 106&nbsp;km.</li>
 <li><strong>Le châssis</strong>&nbsp;: pneus larges tubeless 120/90-R10, freins à disque hydrauliques, démarrage sans clé par badge NFC.</li>
 <li><strong>La garantie</strong>&nbsp;: 2&nbsp;ans, et 5&nbsp;ans sur le cadre en aluminium.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>36&nbsp;kg</strong>&nbsp;: il se roule une fois plié, mais ne se porte pas dans un escalier.</li>
 <li><strong>Les démarches</strong>&nbsp;: permis AM ou B, carte grise, plaque et assurance de cyclomoteur, comme pour tout scooter 45&nbsp;km/h.</li>
 <li><strong>Pas de réparation tout compris</strong>&nbsp;: contrairement aux trottinettes Agaru, garantie constructeur ; un service de pièces d’usure est proposé en option en location selon Augment. La couverture vol des trottinettes ne s’applique pas automatiquement au 360.</li>
 <li><strong>Le coût total en location</strong>&nbsp;: sur 36&nbsp;mois avec le plus petit acompte, environ %(cout36)s, contre %(achat)s à l’achat comptant.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Les citadins qui veulent la vitesse d’un scooter sans place de parking, et ceux qui vivent en étage avec ascenseur. <strong>Pas pour</strong> ceux qui roulent surtout sur pistes cyclables ou n’ont pas de permis&nbsp;: une trottinette comme l’<a href="/agaru-ultra">Agaru Ultra</a> suffit alors.</p>

<h2 id="fiche-technique">Fiche technique de l’E-scooter 360</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de l’E-scooter 360 (fiche constructeur)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Cyclomoteur (L1e), scooter à assise</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>45&nbsp;km/h</td></tr>
  <tr><th scope="row">Autonomie</th><td>53&nbsp;km, jusqu’à 106&nbsp;km avec une seconde batterie</td></tr>
  <tr><th scope="row">Batterie</th><td>1&nbsp;080&nbsp;Wh, amovible (5,2&nbsp;kg), logement pour 2 batteries</td></tr>
  <tr><th scope="row">Moteur</th><td>2&nbsp;140&nbsp;W, couple 105&nbsp;Nm</td></tr>
  <tr><th scope="row">Poids</th><td>36&nbsp;kg (31&nbsp;kg sans batterie)</td></tr>
  <tr><th scope="row">Dimensions plié</th><td>1&nbsp;265 × 350 × 1&nbsp;180&nbsp;mm</td></tr>
  <tr><th scope="row">Pneus</th><td>120/90-R10 tubeless (18,5 pouces), compatibles pneus hiver</td></tr>
  <tr><th scope="row">Freinage</th><td>Disques hydrauliques</td></tr>
  <tr><th scope="row">Étanchéité</th><td>IPX4</td></tr>
  <tr><th scope="row">Équipements</th><td>Démarrage par badge NFC, selle à ouverture par bouton, application avec blocage antivol de la roue arrière</td></tr>
  <tr><th scope="row">Garantie</th><td>2&nbsp;ans, 5&nbsp;ans sur le cadre aluminium</td></tr>
 </tbody>
</table>
</div>
<figure class="pgal">
 <img src="/img/360-selection-profil-800.webp" width="800" height="533" alt="E-scooter 360 vu de profil" loading="lazy">
 <img src="/img/360-vue-3-4-800.webp" width="800" height="697" alt="E-scooter 360 déplié, vue de trois quarts" loading="lazy">
 <img src="/img/360-roue-arriere-800.webp" width="800" height="906" alt="Roue arrière de l’E-scooter 360 avec frein à disque hydraulique et molette orange de pliage" loading="lazy">
 <img src="/img/augment-app-net-800.webp" width="800" height="872" alt="Application mobile Augment pour l’E-scooter 360" loading="lazy">
</figure>

<h2 id="prix">Prix de l’E-scooter 360&nbsp;: achat, financement ou abonnement</h2>
<ul class="check">
 <li><strong>Achat comptant</strong>&nbsp;: %(achat)s.</li>
 <li><strong>Paiement en plusieurs fois</strong>&nbsp;: %(fin_m)s par mois pendant %(fin_n)s&nbsp;mois, crédit PayPal au TAEG fixe de %(taeg)s, soit %(fin_t)s au total. Un crédit vous engage et doit être remboursé.</li>
 <li><strong>Abonnement</strong>&nbsp;: de %(mini)s à %(maxi)s par mois selon la durée et l’acompte.</li>
 <li><strong>Seconde batterie</strong>&nbsp;: %(batt)s en option.</li>
</ul>
%(grille)s
<p>Les plus petites mensualités demandent un acompte élevé. Pour trouver le bon équilibre, testez vos réglages dans le <a href="/configurateur?model=360">simulateur de location</a>.</p>

<h2 id="permis-assurance">Permis, carte grise et assurance</h2>
<p>Le 360 roule à 45&nbsp;km/h&nbsp;: c’est un cyclomoteur, pas une trottinette. Il faut le <strong>permis AM</strong> (l’ancien BSR) ou le <strong>permis B</strong>&nbsp;; les personnes nées avant le 1<sup>er</sup>&nbsp;janvier 1988 en sont dispensées. Il faut aussi une carte grise, une plaque et une assurance de véhicule motorisé, ainsi qu’un casque homologué et des gants. Tout est détaillé dans notre guide du <a href="/conseils/scooter-electrique-pliable-45-km-h">scooter électrique pliable 45&nbsp;km/h</a>.</p>

<h2 id="avis-clients">Tests de l’Augment 360&nbsp;: essais vidéo et avis clients</h2>
<p>Sur Trustpilot, Augment obtient 4,0 sur 5 sur près de 5&nbsp;300&nbsp;avis, tous modèles et tous pays confondus (le détail, critiques comprises, est dans notre <a href="/conseils/augment-avis-service-client">avis sur Augment et son service client</a>). Le 360 a d’abord été vendu en Allemagne&nbsp;: la plupart des essais vidéo viennent de la chaîne allemande Scooterhelden, qui s’intéresse à la puissance, au confort, à l’autonomie et au pliage. Retrouvez-les, titres traduits, sur notre page <a href="/videos">tests en vidéo</a>.</p>

<h2 id="alternatives">E-scooter 360 ou trottinette Agaru&nbsp;?</h2>
<p>Si vous roulez surtout sur pistes cyclables, sans permis, ou si vous voulez les réparations comprises, une trottinette <a href="/agaru-ultra">Agaru Ultra</a> coûte beaucoup moins cher. Si vous voulez rouler à 45&nbsp;km/h avec une selle, le 360 n’a pas d’équivalent dans la gamme. Notre article <a href="/conseils/trottinette-ou-scooter-electrique-choisir">trottinette ou scooter électrique</a> vous aide à trancher, et le <a href="/comparateur">comparatif</a> met tous les chiffres côte à côte.</p>
''' % dict(cout36=eur(cout36_3), achat=eur(c['achat']), fin_m=eur(f3['mensualite']), fin_n=f3['mois'], taeg=('%.2f' % (f3['taeg'] * 100)).replace('.', ',') + '&nbsp;%',
           fin_t=eur(f3['total']), mini=eur(mini3), maxi=eur(maxi3), grille=grille_html(g3, 'E-scooter 360'), batt=eur(batt)),
    cta_t='Envie de rouler en E-scooter 360&nbsp;?',
    cta_x='Simulez votre mensualité, puis finalisez votre commande sur le site d’Augment.',
    cta_b=['<a class="btn btn--primary" href="/configurateur?model=360">Simuler ma location</a>',
           lien_partenaire(CAT['e-scooter-360'], 'Voir le 360 sur augment.eco')],
    faq=[
        ('Quelle est l’autonomie de l’E-scooter 360 ?', 'Augment annonce 53 km avec une batterie de 1 080 Wh, et jusqu’à 106 km avec une seconde batterie en option. La vitesse, le poids, le relief et le froid réduisent ce chiffre au quotidien.'),
        ('Faut-il un permis pour l’E-scooter 360 ?', 'Oui. Il roule à 45 km/h : il faut le permis AM (ex-BSR) ou le permis B. Les personnes nées avant le 1er janvier 1988 en sont dispensées.'),
        ('Combien coûte la location de l’E-scooter 360 ?', 'De %s à %s par mois selon la durée (12, 24 ou 36 mois) et l’acompte choisi.' % (H.unescape(eur(mini3)), H.unescape(eur(maxi3)))),
        ('Le 360 rentre-t-il dans un ascenseur ?', 'Plié, il mesure 1 265 × 350 × 1 180 mm : il entre dans la plupart des ascenseurs et se range chez soi. Il pèse 36 kg : il se roule plutôt qu’il ne se porte.'),
        ('Les réparations sont-elles comprises avec le 360 ?', 'Non, pas comme pour les trottinettes Agaru. Le 360 bénéficie d’une garantie de 2 ans (5 ans sur le cadre) et d’un service de pièces d’usure, mais pas de la réparation tout compris.'),
        ('Peut-on retirer la batterie du 360 ?', 'Oui. La batterie de 1 080 Wh pèse 5,2 kg et se retire pour être rechargée à la maison ou au bureau. Le logement sous la selle accepte une seconde batterie.'),
        ('Avez-vous testé le scooter Augment 360 ?', 'Non, nous ne l’avons pas encore essayé. Pour voir le 360 rouler, des essais vidéo publics existent, surtout ceux de la chaîne allemande Scooterhelden. Ils sont réunis sur notre page de tests en vidéo, avec des titres traduits.'),
        ('Quel avis sur l’Augment 360 avant de commander ?', 'D’après la fiche technique, ses atouts sont le pliage, les 45 km/h, la batterie amovible et les freins à disque hydrauliques. Ses limites : 36 kg, permis AM ou B, carte grise, assurance, pas de réparation tout compris, et une location qui revient plus cher que le comptant.'),
    ],
    sources=[
        ('https://augment.eco/fr-fr/augment-360/', 'Fiche E-scooter 360 et tunnel de commande, augment.eco'),
        ('https://www.trustpilot.com/review/augment.eco', 'Avis clients Augment, Trustpilot'),
        ('https://www.service-public.gouv.fr/particuliers/vosdroits/F1113', 'Documents pour circuler avec un deux-roues de 50 cm³ ou moins, service-public.gouv.fr'),
    ],
)


# ---------------------------------------------------------------------------------------------------- Agaru Smart
sm = R['agaru-smart']
fs = sm['financement']

SMART = dict(
    slug='agaru-smart',
    alternatives=TOUS['agaru-smart']['alternatives'],
    texte_bouton='Voir l’Agaru Smart sur augment.eco',
    fichier='agaru-smart.html',
    nom='Agaru Smart',
    titre='Agaru Smart : avis détaillé, prix et limites',
    description='Agaru Smart d’Augment : trottinette électrique pliable, 50 km d’autonomie, 499 Wh, 20 kg, %s. Avis, fiche technique et différences avec l’Ultra.'
                % eur(sm['achat']).replace('&nbsp;', ' '),
    eyebrow='Trottinette électrique · Augment',
    h1='Agaru Smart&nbsp;: notre avis, son prix et ses limites',
    chapo='La trottinette d’entrée de gamme d’Augment&nbsp;: le même cadre et le même équipement que l’Agaru Ultra, avec une batterie plus petite, pour 150&nbsp;€ de moins. À qui elle suffit, et quand mieux vaut l’Ultra.',
    hero=('agaru-selection-profil', 1536, 1024, 'Trottinette électrique Augment Agaru Smart vue de trois quarts arrière'),
    bref=[
        'Trottinette électrique pliable limitée à 25&nbsp;km/h&nbsp;: 50&nbsp;km d’autonomie annoncée, 30 à 40&nbsp;km au quotidien, 20&nbsp;kg.',
        '%s à l’achat, ou %s par mois pendant %d&nbsp;mois en paiement en plusieurs fois. Elle ne se loue pas en France.' % (eur(sm['achat']), eur(fs['mensualite']), fs['mois']),
        'Même cadre, même moteur et mêmes équipements que l’Agaru Ultra&nbsp;: seule la batterie change (499&nbsp;Wh contre 768&nbsp;Wh).',
        'Nous ne l’avons pas encore essayée sur la durée&nbsp;: cet avis s’appuie sur la fiche technique, les essais vidéo et les avis clients publics.',
    ],
    corps='''
<h2 id="avis">Notre avis sur l’Agaru Smart</h2>
<p>L’Agaru Smart s’adresse à ceux qui font des trajets courts, jusqu’à une quinzaine de kilomètres aller-retour, et qui préfèrent acheter plutôt que louer. Pour %(achat)s, elle a tout l’équipement de l’Ultra&nbsp;: seule l’autonomie est plus courte.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>Le prix</strong>&nbsp;: %(achat)s, soit 150&nbsp;€ de moins que l’Agaru Ultra pour le même cadre.</li>
 <li><strong>L’équipement</strong>&nbsp;: écran LED, clignotants intégrés (option gratuite), application avec antivol digital, double freinage.</li>
 <li><strong>Étanche IPX5</strong>&nbsp;: elle supporte la pluie et les projections d’eau.</li>
 <li><strong>Une charge plus rapide</strong>&nbsp;: environ 5&nbsp;h pour une charge complète, contre 7&nbsp;h&nbsp;30 pour l’Ultra.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>L’autonomie</strong>&nbsp;: 30 à 40&nbsp;km au quotidien, moins en hiver. Pour des trajets longs, il faudra recharger souvent.</li>
 <li><strong>Pas de location en France</strong>&nbsp;: on ne peut que l’acheter, comptant ou en plusieurs fois. Le service de réparation tout compris est une option à l’achat.</li>
 <li><strong>20&nbsp;kg</strong>&nbsp;: à peine plus légère que l’Ultra (20,7&nbsp;kg), donc toujours lourde à porter dans les escaliers.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Les trajets courts, un budget serré, l’envie d’être propriétaire. <strong>Pas pour</strong> ceux qui roulent plus de 30&nbsp;km par jour ou qui veulent un abonnement avec réparations comprises&nbsp;: l’<a href="/agaru-ultra">Agaru Ultra</a> est alors le meilleur choix.</p>

<h2 id="fiche-technique">Fiche technique de l’Agaru Smart</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de l’Agaru Smart (fiche constructeur)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Trottinette électrique (EDPM)</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>25&nbsp;km/h</td></tr>
  <tr><th scope="row">Autonomie</th><td>Jusqu’à 50&nbsp;km (30 à 40&nbsp;km au quotidien)</td></tr>
  <tr><th scope="row">Batterie</th><td>499&nbsp;Wh, fixe, intégrée au plateau</td></tr>
  <tr><th scope="row">Temps de charge</th><td>Environ 5&nbsp;h (0 à 100&nbsp;%%)</td></tr>
  <tr><th scope="row">Moteur</th><td>500&nbsp;W (800&nbsp;W en crête), couple 26&nbsp;Nm</td></tr>
  <tr><th scope="row">Pente maximale</th><td>23&nbsp;%%</td></tr>
  <tr><th scope="row">Poids</th><td>20&nbsp;kg</td></tr>
  <tr><th scope="row">Pneus</th><td>10 × 2,5 pouces, à air</td></tr>
  <tr><th scope="row">Freinage</th><td>Disque mécanique à l’arrière, frein électronique (eABS) à l’avant</td></tr>
  <tr><th scope="row">Étanchéité</th><td>IPX5</td></tr>
  <tr><th scope="row">Équipements</th><td>Écran LED, clignotants intégrés (option gratuite), application mobile avec antivol digital</td></tr>
 </tbody>
</table>
</div>
<figure class="pgal">
 <img src="/img/agaru-profil-deplie-800.webp" width="800" height="863" alt="Trottinette Agaru dépliée, vue de profil" loading="lazy">
 <img src="/img/agaru-selection-plie-800.webp" width="800" height="533" alt="Trottinette Agaru pliée, vue de profil" loading="lazy">
 <img src="/img/agaru-selection-detail-800.webp" width="800" height="533" alt="Plateau et frein arrière de la trottinette Agaru" loading="lazy">
 <img src="/img/augment-app-net-800.webp" width="800" height="872" alt="Application mobile Augment pour les trottinettes Agaru" loading="lazy">
</figure>

<h2 id="prix">Prix de l’Agaru Smart</h2>
<ul class="check">
 <li><strong>Achat comptant</strong>&nbsp;: %(achat)s.</li>
 <li><strong>Paiement en plusieurs fois</strong>&nbsp;: %(fin_m)s par mois pendant %(fin_n)s&nbsp;mois, crédit PayPal au TAEG fixe de %(taeg)s, soit %(fin_t)s au total. Un crédit vous engage et doit être remboursé.</li>
 <li><strong>Couverture contre le vol</strong>&nbsp;: 70,80&nbsp;€ pour 24&nbsp;mois, réglés à la commande (avec le paiement en plusieurs fois&nbsp;: 22,75&nbsp;€ par mois, 546,11&nbsp;€ au total).</li>
 <li><strong>Abonnement</strong>&nbsp;: non proposé en France pour la Smart.</li>
</ul>
<p>Pour voir le détail selon vos options, utilisez le <a href="/configurateur?model=smart">simulateur</a>.</p>

<h2 id="smart-ou-ultra">Agaru Smart ou Agaru Ultra&nbsp;?</h2>
<p>Tout dépend de vos trajets. Moins de 15&nbsp;km par jour et l’envie d’acheter&nbsp;: la Smart suffit. Plus de 20&nbsp;km par jour, ou l’envie d’un abonnement avec réparations comprises&nbsp;: prenez l’<a href="/agaru-ultra">Agaru Ultra</a>. Nous comparons les deux en détail dans <a href="/conseils/agaru-smart-ou-agaru-ultra-difference">Agaru Smart ou Agaru Ultra&nbsp;: quelle différence&nbsp;?</a></p>

<h2 id="avis-clients">Ce qu’en disent les clients et les essais</h2>
<p>Sur Trustpilot, Augment obtient 4,0 sur 5 sur près de 5&nbsp;300&nbsp;avis, tous modèles et tous pays confondus (le détail, critiques comprises, est dans notre <a href="/conseils/augment-avis-service-client">avis sur Augment et son service client</a>). Les clients citent surtout le rapport qualité-prix, la rapidité de livraison, la facilité de pliage et la qualité de l’application. Le journal La Provence a testé la trottinette d’Augment en conditions réelles&nbsp;: l’essai est sur notre page <a href="/videos">tests en vidéo</a>.</p>
''' % dict(achat=eur(sm['achat']), fin_m=eur(fs['mensualite']), fin_n=fs['mois'], taeg=('%.2f' % (fs['taeg'] * 100)).replace('.', ',') + '&nbsp;%', fin_t=eur(fs['total'])),
    cta_t='L’Agaru Smart vous convient&nbsp;?',
    cta_x='Vérifiez le prix avec vos options, puis commandez sur le site d’Augment.',
    cta_b=['<a class="btn btn--primary" href="/configurateur?model=smart">Voir le prix détaillé</a>',
           lien_partenaire(CAT['agaru-smart'], 'Voir l’Agaru Smart sur augment.eco')],
    faq=[
        ('Quelle est l’autonomie réelle de l’Agaru Smart ?', 'Augment annonce jusqu’à 50 km. Au quotidien, comptez 30 à 40 km selon votre poids, le relief, le mode de vitesse et la température.'),
        ('Peut-on louer l’Agaru Smart ?', 'Non, pas en France : la Smart se vend comptant ou en paiement en plusieurs fois. Pour un abonnement, il faut choisir l’Agaru Ultra.'),
        ('Quelle différence entre l’Agaru Smart et l’Agaru Ultra ?', 'Le cadre, le moteur et l’équipement sont les mêmes. L’Ultra a une plus grosse batterie (768 Wh contre 499 Wh), soit 70 km annoncés contre 50 km, pèse 700 g de plus et coûte 150 € de plus.'),
        ('Combien de temps pour charger l’Agaru Smart ?', 'Environ 5 heures pour une charge complète de 0 à 100 %.'),
        ('L’Agaru Smart est-elle étanche ?', 'Elle est certifiée IPX5 : elle résiste à la pluie et aux projections d’eau, mais ne doit pas être immergée.'),
    ],
    sources=[
        ('https://augment.eco/fr-fr/agaru-smart/', 'Fiche Agaru Smart et tunnel de commande, augment.eco'),
        ('https://www.trustpilot.com/review/augment.eco', 'Avis clients Augment, Trustpilot'),
        ('https://www.service-public.fr/particuliers/vosdroits/F308', 'Engins de déplacement personnel motorisés, service-public.fr'),
    ],
)


# ---------------------------------------------------------------------------------------------------- Circular 210 Super
ci = R['circular-210-super']
gc = ci['grille']
minic = min(v for d in gc.values() for v in d.values())
maxic = max(v for d in gc.values() for v in d.values())
ac_min_c = min(int(a) for a in gc['36'])
ac_max_c = max(int(a) for a in gc['36'])
cout36_c_min = ac_min_c + 36 * gc['36'][str(ac_min_c)]
cout36_c_max = ac_max_c + 36 * gc['36'][str(ac_max_c)]
vol_c = (ci.get('services') or {}).get('Theft-coverage')

CIRCULAR = dict(
    slug='circular-210-super',
    alternatives=TOUS['circular-210-super']['alternatives'],
    texte_bouton='Voir la Circular 210 Super sur augment.eco',
    fichier='circular-210-super.html',
    nom='Circular 210 Super',
    titre='Circular 210 Super : avis, prix et location (reconditionnée)',
    description='Circular 210 Super d’Augment : trottinette électrique reconditionnée, 14,5 kg, 20 à 25 km d’autonomie. Abonnement seul dès %s/mois, réparations comprises.'
                % eur(minic).replace('&nbsp;', ' '),
    eyebrow='Trottinette reconditionnée · Augment',
    h1='Circular 210 Super&nbsp;: notre avis sur la trottinette reconditionnée d’Augment',
    chapo='La plus légère et la moins chère des offres Augment&nbsp;: une trottinette reconditionnée «&nbsp;comme neuve&nbsp;», louée avec les réparations comprises. À qui elle convient, et ce qu’elle ne fait pas.',
    hero=('circular-210-super', 1600, 1054, 'Une femme roule en trottinette électrique Augment Circular 210 Super dans une rue ensoleillée'),
    bref=[
        'Trottinette électrique reconditionnée, limitée à 25&nbsp;km/h&nbsp;: 20 à 25&nbsp;km d’autonomie annoncée, 14,5&nbsp;kg, batterie amovible.',
        'Uniquement en abonnement (12, 24 ou 36&nbsp;mois)&nbsp;: de %s à %s par mois selon la durée et l’acompte, réparations comprises.' % (eur(minic), eur(maxic)),
        'La moins chère et la plus légère de la gamme Augment, mais avec trois fois moins d’autonomie que l’Agaru Ultra.',
        'Nouveauté repérée le 7&nbsp;décembre 2026. Nous ne l’avons pas encore essayée&nbsp;: cette fiche s’appuie sur la fiche officielle d’Augment.',
    ],
    corps='''
<h2 id="avis">Notre avis sur la Circular 210 Super</h2>
<p>La Circular 210 Super vise les petits trajets du quotidien&nbsp;: aller à la gare, au bureau ou en cours, à quelques kilomètres de chez soi. Son intérêt tient en trois mots&nbsp;: légère, reconditionnée et abordable. Elle ne cherche pas à rivaliser avec l’Agaru Ultra sur l’autonomie.</p>
<h3>Les points forts</h3>
<ul class="check">
 <li><strong>Le prix</strong>&nbsp;: dès %(mini)s par mois, c’est l’abonnement le moins cher d’Augment (l’Agaru Ultra commence à %(ultra)s).</li>
 <li><strong>14,5&nbsp;kg</strong>&nbsp;: plus de 6&nbsp;kg de moins que les Agaru, elle se porte beaucoup plus facilement dans un escalier ou un train.</li>
 <li><strong>Reconditionnée</strong>&nbsp;: une trottinette remise en état «&nbsp;comme neuve&nbsp;» plutôt que fabriquée de zéro, un vrai plus pour l’empreinte écologique.</li>
 <li><strong>La batterie amovible</strong>&nbsp;: elle se retire pour être rechargée chez vous ou au bureau.</li>
 <li><strong>Le service compris</strong>&nbsp;: réparations et remplacements gratuits, usure naturelle, accidents et pannes, selon Augment.</li>
</ul>
<h3>Les points faibles</h3>
<ul class="dash">
 <li><strong>L’autonomie</strong>&nbsp;: 20 à 25&nbsp;km annoncés, donc moins au quotidien et encore moins en hiver. Au-delà de 8 à 10&nbsp;km aller-retour, il faudra recharger chaque jour.</li>
 <li><strong>Le freinage</strong>&nbsp;: un frein électronique à l’avant et un frein arrière à pied, sans frein à disque.</li>
 <li><strong>Pas d’achat possible</strong>&nbsp;: elle n’existe qu’en abonnement. Sur 36&nbsp;mois, comptez de %(c36max)s à %(c36min)s au total selon l’acompte.</li>
 <li><strong>Moins de détails publiés</strong>&nbsp;: Augment n’indique ni l’indice d’étanchéité, ni le temps de charge, ni la capacité de la batterie en Wh.</li>
</ul>
<p><strong>Pour qui&nbsp;?</strong> Les trajets courts, ceux qui doivent porter leur trottinette, les petits budgets qui veulent les réparations comprises. <strong>Pas pour</strong> les trajets de plus de 10&nbsp;km par jour ou les fortes pentes&nbsp;: l’<a href="/agaru-ultra">Agaru Ultra</a> est alors plus adaptée.</p>

<h2 id="fiche-technique">Fiche technique de la Circular 210 Super</h2>
<div class="art-table-wrap">
<table class="art-table art-table--fiche">
 <caption>Caractéristiques de la Circular 210 Super (fiche officielle augment.eco)</caption>
 <tbody>
  <tr><th scope="row">Catégorie</th><td>Trottinette électrique (EDPM), reconditionnée</td></tr>
  <tr><th scope="row">Vitesse maximale</th><td>25&nbsp;km/h</td></tr>
  <tr><th scope="row">Autonomie</th><td>20 à 25&nbsp;km (annoncée)</td></tr>
  <tr><th scope="row">Moteur</th><td>400&nbsp;W, couple 21&nbsp;Nm</td></tr>
  <tr><th scope="row">Batterie</th><td>48&nbsp;V, amovible (capacité non communiquée)</td></tr>
  <tr><th scope="row">Pente maximale</th><td>20&nbsp;%%</td></tr>
  <tr><th scope="row">Poids</th><td>14,5&nbsp;kg</td></tr>
  <tr><th scope="row">Pneus</th><td>10 pouces, à air</td></tr>
  <tr><th scope="row">Freinage</th><td>Frein électronique antiblocage (eABS) à l’avant, frein arrière mécanique à pied</td></tr>
  <tr><th scope="row">Étanchéité, temps de charge</th><td>Non communiqués par Augment</td></tr>
 </tbody>
</table>
</div>
<figure class="pgal pgal--un">
 <img src="/img/circular-210-super-portrait-800.webp" width="800" height="1494" alt="Circular 210 Super en mouvement sur un trottoir" loading="lazy">
</figure>

<h2 id="prix">Prix de la Circular 210 Super en abonnement</h2>
<p>La Circular 210 Super ne se vend pas&nbsp;: elle se loue pour 12, 24 ou 36&nbsp;mois, avec un acompte au choix. La mensualité comprend les réparations et les remplacements.</p>
%(grille)s
<p>Avec le plus gros acompte (%(acmax)s), la mensualité tombe à %(mini)s sur 36&nbsp;mois. %(vol)sPour comparer avec les autres modèles, utilisez le <a href="/configurateur">simulateur de location</a> et notre guide <a href="/conseils/trottinette-electrique-loa-leasing-paiement-plusieurs-fois">LOA, leasing ou paiement en plusieurs fois</a>.</p>

<h2 id="reconditionnee">Une trottinette reconditionnée, ça change quoi&nbsp;?</h2>
<p>Une trottinette reconditionnée a déjà servi&nbsp;: elle est contrôlée, remise en état et vendue ou louée à nouveau. Augment la présente comme «&nbsp;reconditionnée comme neuve&nbsp;». Prolonger la vie d’un engin existant évite d’en fabriquer un nouveau, et c’est la fabrication, batterie comprise, qui pèse le plus dans le bilan carbone d’une trottinette (voir notre article sur <a href="/conseils/trottinette-electrique-ecologique">l’impact écologique de la trottinette électrique</a>). Avec l’abonnement, les réparations restent à la charge d’Augment pendant toute la durée du contrat.</p>

<h2 id="alternatives">Circular 210 Super ou Agaru&nbsp;?</h2>
<p>La Circular coûte moins cher chaque mois et pèse 6&nbsp;kg de moins. Les <a href="/agaru-ultra">Agaru Ultra</a> et <a href="/agaru-smart">Agaru Smart</a> offrent deux à trois fois plus d’autonomie, un frein à disque, l’étanchéité IPX5 et des clignotants intégrés. Pour rouler à 45&nbsp;km/h avec une selle, il y a l’<a href="/e-scooter-360">E-scooter 360</a>. Tous les écarts sont dans notre <a href="/comparateur">comparatif</a>.</p>
''' % dict(mini=eur(minic), ultra=eur(min(v for d in R['agaru-ultra']['grille'].values() for v in d.values())), c36min=eur(cout36_c_min), c36max=eur(cout36_c_max),
           grille=grille_html(gc, 'Circular 210 Super'), acmax=eur(ac_max_c),
           vol=('La couverture contre le vol s’ajoute pour %s par mois. ' % eur(vol_c)) if vol_c else ''),
    cta_t='La Circular 210 Super vous tente&nbsp;?',
    cta_x='Vérifiez l’offre et sa disponibilité sur le site d’Augment, puis choisissez votre durée.',
    cta_b=['<a class="btn btn--primary" href="/comparateur">Comparer les modèles</a>',
           lien_partenaire(CAT['circular-210-super'], 'Voir la Circular 210 Super sur augment.eco')],
    faq=[
        ('Qu’est-ce que la Circular 210 Super ?', 'Une trottinette électrique reconditionnée proposée par Augment uniquement en abonnement : 25 km/h, 20 à 25 km d’autonomie, 14,5 kg, batterie amovible, réparations comprises.'),
        ('Combien coûte la Circular 210 Super ?', 'De %s à %s par mois selon la durée (12, 24 ou 36 mois) et l’acompte. Elle ne se vend pas à l’achat.' % (H.unescape(eur(minic)), H.unescape(eur(maxic)))),
        ('Quelle est l’autonomie de la Circular 210 Super ?', 'Augment annonce 20 à 25 km. Au quotidien, comptez moins, surtout en hiver : elle convient aux trajets courts.'),
        ('Une trottinette reconditionnée est-elle fiable ?', 'Elle est contrôlée et remise en état avant d’être relouée, et l’abonnement Augment couvre les réparations et remplacements pendant toute sa durée.'),
        ('Circular 210 Super ou Agaru Ultra ?', 'La Circular est moins chère et plus légère (14,5 kg contre 20,7 kg). L’Agaru Ultra roule deux à trois fois plus loin, freine avec un disque et peut aussi s’acheter.'),
    ],
    sources=[
        ('https://augment.eco/fr-fr/circular-210-super/', 'Fiche Circular 210 Super, augment.eco (caractéristiques), et tunnel de commande'),
        ('https://www.service-public.gouv.fr/particuliers/vosdroits/F308', 'Engins de déplacement personnel motorisés, service-public.gouv.fr'),
    ],
)


# ---------------------------------------------------------------------------------------------------- gabarit
def fil_avis(p):
    """Fil d'Ariane de l'avis : Accueil / Trottinettes (ou Scooters électriques) / modèle (BreadcrumbList : set_domain.crumbs_avis)."""
    lib, chemin = niveaux_ariane(p)[0]
    return ('<nav class="art__crumbs" aria-label="Fil d’Ariane"><a href="/">Accueil</a><span aria-hidden="true">/</span>'
            '<a href="%s">%s</a><span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>' % (url_page(chemin), lib, H.escape(p['nom'])))


# Bannières de l'annonceur (AWIN, « My Creative ») sur les pages « Notre avis » : grande en haut, verticale sous le sommaire,
# horizontale avant la FAQ. Les créatifs approuvés sont servis localement ; le clic passe par AWIN.
BANNIERES_TOUTES = json.load(io.open(S + 'tools/data/bannieres_isinwheel.json', encoding='utf-8'))
BANNIERES = {k: v for k, v in BANNIERES_TOUTES.items() if not k.startswith('_')}


def banniere(b, slug, priorite=None):
    """Image locale pour éviter le suivi à l'affichage, lien affilié AWIN au clic."""
    params = 's=%d&amp;v=%d&amp;q=%d&amp;r=%d' % (b['s'], b.get('v', 59757), b['q'], b.get('r', 3099440))
    return ('<a class="banniere__lien" href="https://www.awin1.com/cread.php?%s" target="_blank" rel="sponsored noopener" data-marque="%s" '
            'data-produit="%s"><img src="/img/bannieres/awin-%d.jpg" width="%d" height="%d" alt="%s"%s></a>'
            % (params, b.get('marque', 'isinwheel'), slug, b['s'], b['w'], b['h'], esc(b['alt']), ' fetchpriority="high"' if priorite else ' loading="lazy"'))


def page(p, dossier=S):
    src = io.open(S + 'mentions-legales.html', encoding='utf-8').read()
    head, rest = src.split('<main id="contenu">', 1)
    foot = remplacer_pied(remplacer_versions(rest.split('</main>', 1)[1]))
    head = remplacer_entete(head.replace('css/legal.css', 'css/article.css'), p['fichier'])
    head = remplacer_versions(head)
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % p['titre'], head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(p['description']), head, count=1)
    head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', head, count=1)
    head = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', head, flags=re.S)
    toc = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', p['corps'])
    faq = ''.join('<details class="hfaq__item"><summary><span class="hfaq__q">%s</span><span class="hfaq__icon" aria-hidden="true">+</span></summary><p class="hfaq__a">%s</p></details>'
                  % (q.replace(' ?', '&nbsp;?'), a) for q, a in p['faq'])
    ban = BANNIERES.get(p['slug'], {})
    marchand = p.get('marchand', 'augment.eco')          # date des prix : JSON-LD (set_domain) seulement, plus affichée (lot F)
    if ban.get('haut'):
        hero_img = banniere(ban['haut'], p['slug'], 'high')
    elif 'hero_photo' in p:
        img, alt = p['hero_photo']
        hero_img = '<img src="/img/%s" width="1000" height="1000" alt="%s" fetchpriority="high">' % (esc(img), esc(alt))
    elif 'hero_distant' in p:
        url, w, h, alt = p['hero_distant']
        hero_img = '<img src="%s" width="%d" height="%d" alt="%s" fetchpriority="high" referrerpolicy="no-referrer">' % (esc(url), w, h, esc(alt))
    else:
        img, w, h, alt = p['hero']
        hero_img = ('<img src="/img/%(img)s.webp" srcset="/img/%(img)s-800.webp 800w, /img/%(img)s.webp %(w)dw" sizes="(max-width: 1100px) 100vw, 1100px" '
                    'width="%(w)d" height="%(h)d" alt="%(alt)s" fetchpriority="high">' % dict(img=img, w=w, h=h, alt=esc(alt)))
    main = '''<main id="contenu">
  <article class="art art--produit">
    <header class="wrap art__head">
      %(fil)s
      <p class="eyebrow">%(eyebrow)s</p>
      <h1>%(h1)s</h1>
      <p class="lead art__chapo">%(chapo)s</p>
      <p class="art__meta"><span>Par <a href="/a-propos">la rédaction de Roulelibre</a></span><span>Relu par <a href="/a-propos#qui">l’éditeur</a></span></p>
    </header>
    <div class="wrap art__decision-wrap"><a class="art__vers-fiche" href="%(fiche)s">Voir la fiche produit, le prix et les caractéristiques</a>%(decision)s</div>
    <figure class="wrap art__hero art__hero--produit%(hero_cls)s">%(mention_haut)s
      %(hero_img)s
    </figure>
    <div class="wrap art__layout">
      <aside class="art__toc" aria-label="Sommaire"><p class="label">Au sommaire</p>%(toc)s%(ban_cote)s</aside>
      <div class="art__body">
        <div class="art__brief"><p class="art__brief-t">En bref</p><ul>%(bref)s</ul></div>
%(corps)s
        %(alts)s
        <section class="art__cta" aria-label="Passer à l’action">
          <p class="art__cta-t">%(cta_t)s</p>
          <p>%(cta_x)s</p>
          <div class="art__cta-btns">%(cta_b)s</div>
        </section>
%(ban_bas)s        <section class="art__faq" aria-labelledby="faq-art"><h2 id="faq-art">Questions fréquentes</h2>%(faq)s</section>
        <section class="art__sources" aria-labelledby="src-art"><h2 id="src-art" class="label">Sources</h2><ul>%(sources)s</ul><p>En cas d’écart, le prix affiché sur %(marchand)s au moment de la commande fait foi. <a href="/a-propos#methode">Notre méthode</a>.</p></section>
      </div>
    </div>
  </article>
</main>''' % dict(p, fil=fil_avis(TOUS[p['slug']]), fiche=url_fiche(TOUS[p['slug']]), hero_img=hero_img, hero_cls=' art__hero--banniere' if ban.get('haut') else ' art__hero--photo' if 'hero_photo' in p else ' art__hero--distant' if 'hero_distant' in p else '',
                  mention_haut='', ban_cote=('<div class="banniere banniere--v">%s</div>' % banniere(ban['cote'], p['slug'])) if ban.get('cote') else '',
                  ban_bas=(('        <div class="banniere banniere--' + ('carre' if ban['bas']['w'] == ban['bas']['h'] else 'h') + '">%s</div>' + chr(10)) % banniere(ban['bas'], p['slug'])) if ban.get('bas') else '', marchand=marchand, toc=''.join('<a href="#%s">%s</a>' % (i, re.sub('<[^>]+>', '', t)) for i, t in toc),
                  bref=''.join('<li>%s</li>' % b for b in p['bref']), cta_b=''.join(p['cta_b']), faq=faq,
                  decision=encadre_decision(TOUS[p['slug']], p['texte_bouton']), alts=cartes_alternatives(p['alternatives'], TOUS),
                  sources=''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % s for s in p['sources']))
    ecrire_texte(dossier + p['fichier'], newline='', texte=head + main + foot)
    print(p['fichier'], 'ok')


if __name__ == '__main__':
    for p in (ULTRA, S360, SMART, CIRCULAR):
        page(p)
    from fiches_isinwheel import publiees
    for p in publiees():  # seulement les modèles isinwheel publiés dans le catalogue (aucun avant la tâche 9 du lot 2)
        page(p)
