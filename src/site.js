(function () {
  'use strict';
  var d = document;
  function tous(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }

  // Menu
  var burger = d.querySelector('.burger'), menu = d.getElementById('menu');
  function fermer(sauf) { tous('.menu [aria-expanded=true]').forEach(function (b) { if (b !== sauf) b.setAttribute('aria-expanded', 'false'); }); }
  if (burger && menu) burger.addEventListener('click', function () {
    var o = menu.classList.toggle('ouvert'); burger.setAttribute('aria-expanded', o); burger.textContent = o ? 'Fermer' : 'Menu'; if (!o) fermer();
  });
  tous('.menu button').forEach(function (b) {
    b.addEventListener('click', function () { var o = b.getAttribute('aria-expanded') === 'true'; fermer(b); b.setAttribute('aria-expanded', !o); });
  });
  d.addEventListener('click', function (e) { if (menu && !menu.contains(e.target) && window.innerWidth > 1079) fermer(); });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !menu) return;
    var b = d.querySelector('.menu [aria-expanded=true]'); fermer();
    if (b) b.focus(); else if (menu.classList.contains('ouvert')) { burger.click(); burger.focus(); }
  });

  // Accueil : le panneau reprend le nuisible survolé
  var pan = d.querySelector('.heros .panneau'), plaque = d.querySelector('.heros .panonceau');
  if (pan && window.matchMedia('(hover:hover)').matches) {
    var mot = pan.firstElementChild, depart = [mot.textContent, plaque.textContent];
    var ecrire = function (a, b) {
      if (mot.textContent === a) return;
      mot.textContent = a; plaque.textContent = b; pan.classList.remove('trace'); void pan.offsetWidth; pan.classList.add('trace');
    };
    tous('.choix a[data-n]').forEach(function (a) {
      ['mouseenter', 'focus'].forEach(function (ev) { a.addEventListener(ev, function () { ecrire(a.dataset.n, a.dataset.p); }); });
    });
    d.querySelector('.choix ul').addEventListener('mouseleave', function () { ecrire(depart[0], depart[1]); });
  }

  // Formulaires (Formspree)
  tous('form[data-envoi]').forEach(function (f) {
    var bloc = f.parentNode, ok = bloc.querySelector('.ok'), ko = bloc.querySelector('.ko'), bt = f.querySelector('button[type=submit]'), txt = bt.textContent;
    f.addEventListener('submit', function (e) {
      e.preventDefault(); bt.disabled = true; bt.textContent = 'Envoi en cours…'; ko.hidden = true;
      fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        f.reset(); f.hidden = true; ok.hidden = false; ok.focus(); ok.scrollIntoView({ block: 'center' });
      }).catch(function () { ko.hidden = false; ko.focus(); bt.disabled = false; bt.textContent = txt; });
    });
  });

  // Estimation en trois questions
  tous('[data-est]').forEach(function (e) {
    var v = {}, r = e.querySelector('.est-r');
    tous('.opts button', e).forEach(function (b) {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        var g = b.parentNode; tous('button', g).forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        v[g.dataset.k] = b.textContent; if (g.dataset.k === 'n') v.p = b.dataset.p;
        if (!(v.n && v.l && v.u)) return;
        var pro = v.l === 'Commerce ou restaurant' || v.l === 'Immeuble';
        var t = v.p && !pro ? 'À partir de ' + v.p + '\u00a0€\u00a0TTC' : 'Sur devis gratuit';
        var m = 'Bonjour, je souhaite un devis. Nuisible : ' + v.n + '. Lieu : ' + v.l + '. Délai : ' + v.u + '. Ma commune : ';
        r.innerHTML = '<p class="px">' + t + '</p><p>Déplacement et devis gratuits. Le prix exact dépend de la surface et de l’infestation. Il vous est donné avant l’intervention.</p><div class="actions"><a class="bouton rouge" href="tel:+33766502938">Appeler 07 66 50 29 38</a><a class="bouton wa" rel="noopener" href="https://wa.me/33766502938?text=' + encodeURIComponent(m) + '">Envoyer sur WhatsApp</a></div>';
      });
    });
  });
})();
