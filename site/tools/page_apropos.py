"""Crée a-propos.html (qui sommes-nous, ce que fait le site, méthode, financement, contact) à partir du gabarit des mentions légales."""
import io, re, glob

S = 'D:/AUGMENT ECO/site/'
src = io.open(S + 'mentions-legales.html', encoding='utf-8').read()

head_title = 'Qui sommes-nous : notre méthode et nos sources'
head_desc = 'Qui édite Roulelibre, d’où viennent les caractéristiques et les prix des véhicules présentés, et comment le site est financé.'

body = '''<main id="contenu">
  <div class="wrap legal">
    <header class="legal__head">
      <span class="eyebrow">Qui sommes-nous</span>
      <h1 id="titre-page">Notre méthode, nos sources</h1>
      <p class="lead">Roulelibre présente des trottinettes, vélos et scooters électriques de plusieurs marques vendus en France. Voici qui l’édite, d’où viennent les chiffres et comment le site est financé.</p>
    </header>
    <div class="legal__grid">
      <nav class="legal__toc" aria-label="Sommaire">
        <span class="label">Sommaire</span>
        <a href="#qui">Qui édite le site</a>
        <a href="#site">Ce que fait le site</a>
        <a href="#methode">Notre méthode</a>
        <a href="#financement">Comment le site est financé</a>
        <a href="#contact">Nous écrire</a>
      </nav>
      <div class="prose">
        <section aria-labelledby="qui">
          <h2 id="qui">Qui édite le site</h2>
          <p>Le site est édité par Azura, une entreprise individuelle basée à Bordeaux. Chaque article est relu par l’éditeur avant sa publication et à chaque mise à jour. Coordonnées complètes dans les <a href="/mentions-legales">mentions légales</a>. Nous ne sommes ni un fabricant ni un revendeur&nbsp;: aucun véhicule n’est vendu ici.</p>
        </section>

        <section aria-labelledby="site">
          <h2 id="site">Ce que fait le site</h2>
          <p>Pour chaque modèle, une fiche réunit les caractéristiques annoncées par le fabricant et le prix relevé chez le marchand. La commande se fait toujours chez le marchand, où se trouve le détail de l’offre. Pour Augment, qui propose aussi la location, un simulateur reprend sa grille de mensualités.</p>
        </section>

        <section aria-labelledby="methode">
          <h2 id="methode">Notre méthode</h2>
          <ul>
            <li><strong>Les caractéristiques</strong> viennent des fiches des fabricants, de leurs manuels et de leurs centres d’aide.</li>
            <li><strong>Les prix</strong> sont relevés chez chaque marchand, édition France. Ils changent&nbsp;: en cas d’écart, le prix affiché par le marchand au moment de la commande fait foi.</li>
            <li><strong>Les conditions</strong> (essai, garantie, réparation, location) sont celles annoncées par le marchand, et attribuées comme telles.</li>
            <li><strong>Les règles de circulation et d’assurance</strong> renvoient aux sources officielles (Code de la route, service-public.fr).</li>
            <li><strong>Aucun essai n’est revendiqué.</strong> Nous n’avons pas testé nous-mêmes chaque modèle&nbsp;: nos avis s’appuient sur les sources ci-dessus, citées. Si une page repose un jour sur un essai personnel, elle le dira clairement.</li>
            <li><strong>Les avis de clients</strong> proviennent de Trustpilot, de Google Play ou des fiches marchandes, notamment celles d’isinwheel où ils sont publiés via Judge.me. La source est précisée sur la page qui les cite. Nous ne publions ni avis inventé ni note «&nbsp;maison&nbsp;».</li>
            <li><strong>Les vidéos</strong> viennent de médias et de chaînes indépendantes&nbsp;; celles publiées par une marque ou par ses partenaires sont signalées comme telles.</li>
          </ul>
        </section>

        <section aria-labelledby="financement">
          <h2 id="financement">Comment le site est financé</h2>
          <p>Les boutons vers les sites des marchands sont des liens partenaires (programme d’affiliation AWIN). Si vous commandez après avoir cliqué, le marchand nous verse une commission. Cela ne change rien au prix que vous payez, et cela ne modifie ni nos chiffres ni nos comparaisons.</p>
        </section>

        <section aria-labelledby="contact">
          <h2 id="contact">Nous écrire</h2>
          <p>Une question, un prix qui a changé, une caractéristique inexacte&nbsp;? Écrivez-nous à <a href="mailto:contact@roulelibre.fr">contact@roulelibre.fr</a>&nbsp;: nous corrigeons et nous mettons la page à jour.</p>
        </section>
      </div>
    </div>
  </div>
</main>'''

s = re.sub(r'<main id="contenu">.*?</main>', lambda m: body, src, count=1, flags=re.S)
s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % head_title, s, count=1, flags=re.S)
s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % head_desc, s, count=1)
s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', s, count=1)
s = re.sub(r'\n?<!-- SEO:START -->.*?<!-- SEO:END -->', '', s, flags=re.S)
s = s.replace('aria-current="page"', '')
io.open(S + 'a-propos.html', 'w', encoding='utf-8', newline='').write(s)

# lien dans le pied de page de toutes les pages
for f in glob.glob(S + '*.html') + glob.glob(S + 'tools/partials/*.html'):
    t = io.open(f, encoding='utf-8').read()
    if 'href="/a-propos"' not in t and '<li><a href="/mentions-legales">Mentions légales</a></li>' in t:
        t = t.replace('<li><a href="/mentions-legales">Mentions légales</a></li>',
                      '<li><a href="/a-propos">Qui sommes-nous</a></li>\n        <li><a href="/mentions-legales">Mentions légales</a></li>', 1)
        io.open(f, 'w', encoding='utf-8', newline='').write(t)
print('ok')
