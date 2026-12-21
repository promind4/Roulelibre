/* Roulelibre — comportements communs à toutes les pages :
   en-tête au défilement, menu mobile, apparitions au scroll, bandeau cookies. */
(function () {
  'use strict';
  document.documentElement.classList.remove('no-js');

  /* ---------- En-tête : filet au défilement ---------- */
  var header = document.querySelector('[data-header]');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---------- Menu mobile ---------- */
  var burger = document.querySelector('[data-burger]');
  var nav = document.querySelector('[data-nav]');
  if (burger && nav) {
    var setOpen = function (open) {
      burger.setAttribute('aria-expanded', String(open));
      burger.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
      nav.classList.toggle('is-open', open);
    };
    burger.addEventListener('click', function () {
      setOpen(burger.getAttribute('aria-expanded') !== 'true');
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('is-open')) { setOpen(false); burger.focus(); }
    });
    var desktop = window.matchMedia('(min-width: 1200px)');
    var onChange = function (e) { if (e.matches) setOpen(false); };
    if (desktop.addEventListener) desktop.addEventListener('change', onChange);
    else if (desktop.addListener) desktop.addListener(onChange);
  }

  /* ---------- Sous-menus : ouverture au clic (souris, clavier, tactile), un seul ouvert à la fois ----------
     Bureau : panneau sous le bouton ; mobile : accordéon dans le panneau du burger (voir style.css). */
  if (nav) {
    var subs = Array.prototype.slice.call(nav.querySelectorAll('[data-sub]'));
    var closeSubs = function (except) {
      subs.forEach(function (b) { if (b !== except) b.setAttribute('aria-expanded', 'false'); });
    };
    subs.forEach(function (b) {
      b.addEventListener('click', function () {
        var open = b.getAttribute('aria-expanded') !== 'true';
        closeSubs(b);
        b.setAttribute('aria-expanded', String(open));
      });
    });
    if (subs.length) {
      document.addEventListener('keydown', function (e) {
        if (e.key !== 'Escape') return;
        var ouvert = subs.filter(function (b) { return b.getAttribute('aria-expanded') === 'true'; })[0];
        if (!ouvert) return;
        e.stopImmediatePropagation();          // Échap ferme d'abord le sous-menu, pas le panneau du burger
        closeSubs();
        ouvert.focus();
      }, true);                                 // phase de capture : passe avant la fermeture du burger
      document.addEventListener('click', function (e) { if (!nav.contains(e.target) || e.target.closest('a')) closeSubs(); });
      nav.addEventListener('focusout', function (e) {
        if (desktop && desktop.matches && e.relatedTarget && !nav.contains(e.relatedTarget)) closeSubs();
      });
    }
  }

  /* ---------- Menu : rubrique allumée selon la section visible ----------
     Pour les liens qui pointent vers une ancre de la page courante (page Augment : La gamme,
     Service tout couvert). Avant la première section, la première rubrique reste allumée.
     Les liens des sous-menus sont exclus : la page y est déjà signalée (aria-current posé par tools/entete.py). */
  if (nav) {
    var norm = function (p) { return p.replace(/\.html$/, '').replace(/\/index$/, '/') || '/'; };
    var spy = [];
    nav.querySelectorAll('a[href*="#"]:not(.btn)').forEach(function (a) {
      if (a.closest('.nav__sub')) return;
      var parts = a.getAttribute('href').split('#');
      var target = parts[1] && document.getElementById(parts[1]);
      var same = !parts[0] || norm(new URL(parts[0], location.href).pathname) === norm(location.pathname);
      if (same && target) spy.push({ a: a, el: target });
    });
    if (spy.length) {
      var setCurrent = function (item) {
        spy.forEach(function (s) {
          if (s === item) s.a.setAttribute('aria-current', 'page'); else s.a.removeAttribute('aria-current');
        });
      };
      var onSpy = function () {
        var line = (header ? header.offsetHeight : 0) + window.innerHeight * 0.3;
        var cur = spy[0];
        spy.forEach(function (s) { if (s.el.getBoundingClientRect().top <= line) cur = s; });
        setCurrent(cur);
      };
      var ticking = false;
      window.addEventListener('scroll', function () {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(function () { ticking = false; onSpy(); });
      }, { passive: true });
      window.addEventListener('resize', onSpy);
      window.addEventListener('hashchange', onSpy);
      onSpy();
    }
  }

  /* ---------- Apparitions au scroll ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- Bandeau cookies (refus aussi simple que l'acceptation) ---------- */
  var KEY = 'ae-consent-v1';
  var banner = document.querySelector('[data-cookie]');
  if (!banner) return;
  var prefs = banner.querySelector('[data-cookie-prefs]');
  var more = banner.querySelector('[data-cookie-customize]');
  var opts = banner.querySelectorAll('[data-cookie-opt]');
  var cookieTrigger = null;

  var MAX_AGE = 182 * 24 * 3600 * 1000; /* choix redemandé après 6 mois (recommandation CNIL) */
  var read = function () {
    var c;
    try { c = JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; }
    if (!c || !c.date || Date.now() - Date.parse(c.date) > MAX_AGE) return null;
    return c;
  };
  var write = function (choice) {
    choice.date = new Date().toISOString();
    try { localStorage.setItem(KEY, JSON.stringify(choice)); } catch (e) { /* stockage indisponible */ }
    document.dispatchEvent(new CustomEvent('consent:change', { detail: choice }));
  };
  var show = function () {
    var saved = read();
    opts.forEach(function (o) { o.checked = !!(saved && saved[o.getAttribute('data-cookie-opt')]); });
    banner.hidden = false;
  };
  var hide = function () {
    banner.hidden = true;
    if (prefs) prefs.hidden = true;
    if (more) more.setAttribute('aria-expanded', 'false');
    if (cookieTrigger) { cookieTrigger.focus(); cookieTrigger = null; }
  };
  var all = function (value) {
    var c = {};
    opts.forEach(function (o) { c[o.getAttribute('data-cookie-opt')] = value; });
    return c;
  };

  banner.addEventListener('click', function (e) {
    var t = e.target.closest('button');
    if (!t) return;
    if (t.hasAttribute('data-cookie-accept')) { write(all(true)); hide(); }
    else if (t.hasAttribute('data-cookie-refuse')) { write(all(false)); hide(); }
    else if (t.hasAttribute('data-cookie-customize') && prefs) {
      var open = prefs.hidden;
      prefs.hidden = !open;
      t.setAttribute('aria-expanded', String(open));
      if (open && opts.length) opts[0].focus();
    } else if (t.hasAttribute('data-cookie-save')) {
      var c = {};
      opts.forEach(function (o) { c[o.getAttribute('data-cookie-opt')] = o.checked; });
      write(c); hide();
    }
  });
  banner.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && cookieTrigger) hide();
  });
  document.querySelectorAll('[data-cookie-open]').forEach(function (b) {
    b.addEventListener('click', function () {
      cookieTrigger = b;
      show();
      var refuse = banner.querySelector('[data-cookie-refuse]');
      if (refuse) refuse.focus();
    });
  });

  if (!read()) show();

  /* Mesure d'audience : le script et les événements nécessitent le choix Statistiques. */
  var config = document.querySelector('meta[name="roulelibre-umami"]');
  if (!config) return;
  var choix = read(), script = null, pageVue = false;
  // Interrupteur propriétaire : ouvrir n'importe quelle page avec ?umami=off exclut ce navigateur des statistiques (?umami=on le réactive).
  // Umami lit lui-même la clé « umami.disabled » dans le stockage local.
  try {
    var q = /[?&]umami=(on|off)/.exec(location.search);
    if (q) { if (q[1] === 'off') localStorage.setItem('umami.disabled', '1'); else localStorage.removeItem('umami.disabled'); }
  } catch (e) { /* stockage indisponible */ }
  function exclu() { try { return !!localStorage.getItem('umami.disabled'); } catch (e) { return false; } }
  function autorise() {
    return choix && choix.audience === true && Date.now() - Date.parse(choix.date) <= MAX_AGE &&
      !exclu() && navigator.doNotTrack !== '1' && window.doNotTrack !== '1';
  }
  function ok() { return autorise() && window.umami && typeof window.umami.track === 'function'; }
  function mesurer() {
    if (!autorise()) return;
    if (ok() && !pageVue) {
      pageVue = true;
      window.umami.track();
    }
    if (script) return;
    script = document.createElement('script');
    script.src = config.content;
    script.dataset.websiteId = config.dataset.websiteId;
    script.dataset.domains = config.dataset.domains;
    script.dataset.doNotTrack = 'true';
    script.dataset.autoTrack = 'false';
    script.addEventListener('load', mesurer);
    document.head.appendChild(script);
  }
  document.addEventListener('consent:change', function (e) {
    choix = e.detail;
    mesurer();
  });
  mesurer();
  function track(nom, data) {
    if (!ok()) return;
    data = data || {};
    data.page = location.pathname;
    try { window.umami.track(nom, data); } catch (err) { /* jamais bloquant */ }
  }
  function texte(el) { return ((el && (el.getAttribute('aria-label') || el.textContent)) || '').replace(/\s+/g, ' ').trim().slice(0, 60); }
  function zone(el) {
    if (el.closest('header')) return 'en-tete';
    if (el.closest('footer')) return 'pied';
    if (el.closest('[data-cookie]')) return 'bandeau-cookies';
    var s = el.closest('section[id], section[aria-labelledby], article, aside, main');
    return s ? (s.id || s.getAttribute('aria-labelledby') || s.tagName.toLowerCase()) : 'page';
  }
  function produit(href) {
    var h = decodeURIComponent(href);
    return /agaru-ultra/.test(h) ? 'agaru-ultra' : /agaru-smart/.test(h) ? 'agaru-smart' : /augment-360|360/.test(h) ? 'escooter-360' : 'autre';
  }
  function marque(t, href) {
    var m = t.getAttribute('data-marque');
    if (m) return m;
    var h = decodeURIComponent(href);
    return /isinwheel\.fr|awinmid=59757|[?&]m=59757/.test(h) ? 'isinwheel' : /elekwheels\.com|awinmid=132067|[?&]m=132067/.test(h) ? 'elekwheels' : /augment\.eco|awinmid=131358|mid=131358/.test(h) ? 'augment' : 'inconnue';
  }

  // Clics : liens partenaires, vidéos, liens sortants, menu, liens et boutons internes, galerie, cookies
  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('a[href], button, summary') : null;
    if (!t) return;
    if (t.tagName === 'A') {
      var href = t.getAttribute('href') || '';
      if (/awin1\.com|augment\.eco|isinwheel\.fr|elekwheels\.com/.test(href)) track('clic-partenaire', { marque: marque(t, href), produit: t.getAttribute('data-produit') || produit(href), texte: texte(t), zone: zone(t) });
      else if (/youtube\.com|youtu\.be/.test(href)) track('video-ouverte', { titre: texte(t.closest('article, li') || t), lien: href.slice(0, 80) });
      else if (/^https?:/.test(href) && href.indexOf(location.host) < 0 && href.indexOf('roulelibre.fr') < 0) track('clic-sortant', { domaine: href.split('/')[2], texte: texte(t) });
      else if (t.closest('nav')) track('clic-menu', { cible: href, texte: texte(t), zone: zone(t) });
      else track('clic-interne', { cible: href, texte: texte(t), zone: zone(t) });
      return;
    }
    if (t.tagName === 'SUMMARY') {
      var d = t.parentElement;
      if (d && !d.open) track('faq-ouverte', { question: texte(t) });
      return;
    }
    if (t.closest('[data-cookie]')) return;
    if (t.hasAttribute('data-view') || t.hasAttribute('data-view-prev') || t.hasAttribute('data-view-next')) {
      var m = document.querySelector('input[name="model"]:checked');
      return track('galerie-vue', { vue: t.hasAttribute('data-view') ? texte(t) : (t.hasAttribute('data-view-prev') ? 'precedente' : 'suivante'), modele: m ? m.value : '' });
    }
    if (t.classList.contains('hotspot') || t.hasAttribute('data-goto')) return track('galerie-point', { point: texte(t) });
    if (t.hasAttribute('data-m') || t.closest('.videos__filters')) return track('filtre', { valeur: t.getAttribute('data-m') || texte(t), zone: zone(t) });
    if (t.hasAttribute('data-cookie-open') || t.hasAttribute('data-cookie-customize')) return;
    track('clic-bouton', { texte: texte(t), zone: zone(t) });
  }, true);

  // Simulateur : chaque choix (modèle, formule, durée, apport, options)
  document.addEventListener('change', function (e) {
    var el = e.target;
    if (!el || !el.closest || !el.closest('main') || el.closest('[data-cookie]')) return;
    var champ = el.getAttribute('data-opt') || el.name || el.id || 'champ';
    var valeur = el.type === 'checkbox' ? (el.checked ? 'oui' : 'non') : el.value;
    track('simulateur-choix', { champ: champ, valeur: String(valeur).slice(0, 40) });
  }, true);

  // Défilement : 25, 50, 75 et 100 % de la page, une fois chacun
  var paliers = [25, 50, 75, 100], vus = {};
  function defil() {
    if (!ok()) return;
    var h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    var pct = max > 0 ? Math.round((h.scrollTop || document.body.scrollTop) / max * 100) : 100;
    paliers.forEach(function (p) { if (pct >= p && !vus[p]) { vus[p] = 1; track('defilement', { seuil: p }); } });
  }
  window.addEventListener('scroll', function () { clearTimeout(defil.t); defil.t = setTimeout(defil, 250); }, { passive: true });

  // Temps de lecture réel (onglet visible) : 30 s, 1 min, 2 min, 5 min
  var actif = 0, envoyes = {};
  setInterval(function () {
    if (!ok() || document.visibilityState !== 'visible') return;
    actif += 5;
    [30, 60, 120, 300].forEach(function (s) { if (actif >= s && !envoyes[s]) { envoyes[s] = 1; track('temps-lecture', { secondes: s }); } });
  }, 5000);

  // Fin d'article atteinte (rubrique Conseils)
  var fin = document.querySelector('.art__related, .art__sources, footer');
  if (fin && 'IntersectionObserver' in window && /^\/conseils\/./.test(location.pathname)) {
    var io = new IntersectionObserver(function (en) {
      if (ok() && en[0].isIntersecting) { track('article-lu-fin', {}); io.disconnect(); }
    });
    io.observe(fin);
  }
})();

// Les illustrations des cartes restent fixes jusqu'au survol ou au focus.
document.querySelectorAll('img[data-animation-src]').forEach(function (img) {
  var card = img.closest('a'), still = img.getAttribute('src'), animated = img.dataset.animationSrc;
  if (!card) return;
  function play() { if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) img.src = animated; }
  function stop() { if (!card.matches(':hover') && !card.contains(document.activeElement)) img.src = still; }
  card.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') play(); });
  card.addEventListener('pointerleave', stop);
  card.addEventListener('focusin', play);
  card.addEventListener('focusout', function () { setTimeout(stop, 0); });
});

// Galerie de la fiche produit : vignettes, flèches précédente / suivante (en boucle), compteur, balayage de la grande image.
// Sans JS, chaque vignette ouvre l'image. Variantes (lot L) : un choix de couleur ou de version masque les photos des autres
// variantes (data-cible), place celles du choix en tête, met à jour le prix quand il diffère et garde la variante dans le lien marchand.
document.querySelectorAll('[data-galerie]').forEach(function (zone) {
  var grande = zone.querySelector('.fiche__img img');
  var toutes = [].slice.call(zone.querySelectorAll('[data-vignette]'));
  var compteur = zone.querySelector('[data-compteur]');
  if (!grande || !toutes.length) return;
  var i = 0;
  function visibles() { return toutes.filter(function (a) { return !a.parentNode.hidden; }); }
  function montre(n) {
    var vs = visibles();
    i = (n + vs.length) % vs.length;
    var a = vs[i];
    grande.removeAttribute('srcset');
    grande.src = a.getAttribute('href');
    grande.parentNode.className = 'fiche__img fiche__img--' + a.dataset.cadrage;
    toutes.forEach(function (v) { v.setAttribute('aria-current', v === a ? 'true' : 'false'); });
    if (compteur) compteur.textContent = (i + 1) + ' / ' + vs.length;
    var ul = a.closest('ul'), li = a.parentNode;
    ul.scrollTo({ left: li.offsetLeft - ul.offsetLeft, behavior: 'smooth' });
  }
  zone.addEventListener('click', function (e) {
    var a = e.target.closest('[data-vignette]');
    if (a) { e.preventDefault(); montre(visibles().indexOf(a)); return; }
    if (e.target.closest('[data-prec]')) montre(i - 1);
    if (e.target.closest('[data-suiv]')) montre(i + 1);
  });
  var x0 = null;
  grande.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  grande.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) montre(i + (dx < 0 ? 1 : -1));
  });

  var bloc = document.querySelector('[data-variantes]');
  if (!bloc) return;
  var donnees = {};
  try { donnees = JSON.parse(bloc.getAttribute('data-variantes')); } catch (e) { return; }
  var choix = {};
  bloc.querySelectorAll('.fiche__choix[aria-pressed="true"]').forEach(function (b) { choix[b.dataset.option] = b.dataset.valeur; });
  var liste = toutes[0].closest('ul');
  var lienOffre = document.querySelector('.fiche__btns a[href*="awin1.com"]');
  var base = lienOffre ? new URL(lienOffre.href) : null;
  var cibleBase = base ? base.searchParams.get('ued') : null;
  function concerne(a) {
    var c = a.dataset.cible ? JSON.parse(a.dataset.cible) : null;
    return !c || Object.keys(c).every(function (k) { return !(k in choix) || choix[k] === c[k]; });
  }
  function combo() {
    return (donnees.combos || []).filter(function (c) {
      return Object.keys(choix).every(function (k) { return c.opts[k] === choix[k]; });
    })[0];
  }
  var initial = true;
  function applique(montrePremiere) {
    toutes.forEach(function (a) { a.parentNode.hidden = !concerne(a); });
    var propres = toutes.filter(function (a) { return a.dataset.cible && concerne(a); });
    var autres = toutes.filter(function (a) { return !a.dataset.cible && concerne(a); });
    propres.concat(autres).forEach(function (a) { liste.appendChild(a.parentNode); });
    toutes.filter(function (a) { return !concerne(a); }).forEach(function (a) { liste.appendChild(a.parentNode); });
    toutes.sort(function (x, y) { return [].indexOf.call(liste.children, x.parentNode) - [].indexOf.call(liste.children, y.parentNode); });
    var c = combo();
    if (c && c.img && !initial) {          // la photo de la variante choisie passe en tête (comme chez le marchand)
      var vedette = toutes.filter(function (a) { return a.parentNode.hidden === false && a.getAttribute('href') === '/img/' + c.img; })[0];
      if (vedette) { liste.insertBefore(vedette.parentNode, liste.firstChild); toutes.splice(toutes.indexOf(vedette), 1); toutes.unshift(vedette); }
    }
    var msg = bloc.querySelector('[data-variante-msg]');
    if (msg) msg.hidden = !c || c.dispo !== false;
    var prix = document.querySelector('.fiche__prix .price');
    if (c && c.prix && prix) prix.textContent = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(c.prix / 100);
    if (c && c.id && base && cibleBase && cibleBase.indexOf('?') < 0) {
      var u = new URL(lienOffre.href); u.searchParams.set('ued', cibleBase + '?variant=' + c.id); lienOffre.href = u.toString();
    }
    if (montrePremiere !== false) montre(0);
  }
  bloc.addEventListener('click', function (e) {
    var b = e.target.closest('.fiche__choix');
    if (!b) return;
    bloc.querySelectorAll('.fiche__choix[data-option="' + b.dataset.option + '"]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    choix[b.dataset.option] = b.dataset.valeur;
    initial = false;
    applique();
  });
  applique();
});

// Photos des clients : aperçu dans une fenêtre (photo, avis, auteur) au lieu d'un nouvel onglet ; le bouton mène à l'avis chez le marchand.
(function () {
  var boutons = document.querySelectorAll('[data-avis-photo]');
  if (!boutons.length) return;
  var dlg = document.createElement('dialog');
  dlg.className = 'apercu';
  dlg.setAttribute('aria-label', 'Photo d’un client');
  dlg.innerHTML = '<div class="apercu__box"><button class="apercu__fermer" type="button" data-fermer aria-label="Fermer">&times;</button>' +
    '<img class="apercu__img" alt="" referrerpolicy="no-referrer"><div class="apercu__texte"><p class="apercu__tete"></p><p class="apercu__avis"></p>' +
    '<a class="btn btn--ink apercu__lien" target="_blank" rel="sponsored noopener" data-marque="isinwheel">Voir l’avis sur le site du marchand</a></div></div>';
  document.body.appendChild(dlg);
  var img = dlg.querySelector('.apercu__img'), tete = dlg.querySelector('.apercu__tete'), avis = dlg.querySelector('.apercu__avis'), lien = dlg.querySelector('.apercu__lien');
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-avis-photo]');
    if (b) {
      var d = b.dataset, zone = b.closest('[data-lien-avis]');
      img.src = d.src; img.alt = 'Photo de ' + d.auteur;
      tete.textContent = '★'.repeat(+d.note) + ' ' + d.auteur + (d.date ? ' · ' + d.date : '');
      avis.textContent = d.texte;
      lien.href = zone ? zone.getAttribute('data-lien-avis') : '#';
      lien.setAttribute('data-produit', location.pathname.split('/').pop());
      if (zone && zone.dataset.marque) lien.setAttribute('data-marque', zone.dataset.marque);
      dlg.showModal();
      return;
    }
    if (e.target === dlg || e.target.closest('[data-fermer]')) dlg.close();
  });
})();

// Carrousels à flèches (accueil, « Les modèles comparés ») : une page de cartes par clic, flèches masquées aux extrémités.
document.querySelectorAll('[data-defile]').forEach(function (zone) {
  var piste = zone.querySelector('[data-defile-piste]');
  var prec = zone.querySelector('[data-defile-prec]'), suiv = zone.querySelector('[data-defile-suiv]');
  if (!piste || !prec || !suiv) return;
  function page(sens) {
    var carte = piste.firstElementChild;
    var pas = carte ? carte.getBoundingClientRect().width + parseFloat(getComputedStyle(piste).columnGap || 0) : piste.clientWidth;
    var n = Math.max(1, Math.round(piste.clientWidth / pas));
    piste.scrollBy({ left: sens * n * pas, behavior: 'smooth' });
  }
  function maj() {
    prec.disabled = piste.scrollLeft <= 2;
    suiv.disabled = piste.scrollLeft >= piste.scrollWidth - piste.clientWidth - 2;
  }
  prec.addEventListener('click', function () { page(-1); });
  suiv.addEventListener('click', function () { page(1); });
  piste.addEventListener('scroll', function () { window.requestAnimationFrame(maj); }, { passive: true });
  window.addEventListener('resize', maj);
  maj();
});

// Filtres de la page de marque (/marques/isinwheel) : un bouton pressé à la fois (aria-pressed) ; « Tous » montre tous les
// groupes. Sans JS, la barre reste masquée (hidden) et tous les modèles restent visibles, groupés par catégorie.
document.querySelectorAll('[data-filtres]').forEach(function (barre) {
  var zone = document.getElementById(barre.getAttribute('aria-controls'));
  if (!zone) return;
  var boutons = barre.querySelectorAll('[data-filtre]');
  barre.hidden = false;
  barre.addEventListener('click', function (e) {
    var b = e.target.closest('[data-filtre]');
    if (!b) return;
    var f = b.getAttribute('data-filtre');
    boutons.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    zone.querySelectorAll(':scope > [data-filtre]').forEach(function (g) {
      g.hidden = f !== 'tous' && g.getAttribute('data-filtre') !== f;
    });
  });
});

// Pied de page (lot N) : colonnes en <details> ouverts ; sur mobile, repliées en accordéon (un titre ouvre sa liste), rouvertes sur grand écran.
(function () {
  var cols = document.querySelectorAll('[data-pied]');
  if (!cols.length || !window.matchMedia) return;
  var mq = window.matchMedia('(max-width: 720px)');
  function maj() { cols.forEach(function (d) { d.open = !mq.matches; }); }
  maj();
  if (mq.addEventListener) mq.addEventListener('change', maj); else if (mq.addListener) mq.addListener(maj);
})();

// Barre des catégories (lot N) : sur mobile, elle défile à l'horizontale ; la catégorie en cours est ramenée au centre.
document.querySelectorAll('.cat__filtres ul').forEach(function (ul) {
  var a = ul.querySelector('[aria-current="page"]');
  if (a && ul.scrollWidth > ul.clientWidth) ul.scrollLeft = Math.max(0, a.parentNode.offsetLeft - (ul.clientWidth - a.offsetWidth) / 2);
});
