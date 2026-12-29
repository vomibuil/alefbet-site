/* Поиск на /dictionary/ и /slovar/. Данные: search.json (generate_search.py). */
(function () {
  var form = document.querySelector('.ds');
  if (!form) return;
  var ru = form.dataset.lang === 'ru', root = form.dataset.root;
  var input = form.querySelector('input'), out = form.querySelector('.ds-out');
  var rows = null, loading = null, LIMIT = 30;
  var T = ru
    ? { past: 'прош.', pres: 'наст.', fut: 'буд.', listen: 'Слушать произношение', found: 'Найдено: ', first: ', показаны первые ' + LIMIT,
        none: 'На сайте такого слова нет. Попробуйте начальную форму или поищите в приложении: там 12 700+ слов. ', app: 'Открыть AlefBet в App Store',
        fail: 'Не удалось загрузить словарь. Проверьте соединение и попробуйте ещё раз.' }
    : { past: 'past', pres: 'present', fut: 'future', listen: 'Listen', found: 'Results: ', first: ', showing the first ' + LIMIT,
        none: 'That word is not on the site. Try its base form, or search the app, which has 12,700+ words. ', app: 'Get AlefBet on the App Store',
        fail: 'The dictionary did not load. Check your connection and try again.' };

  function he(s) { return s.replace(/[\u0591-\u05C7]/g, '').replace(/[^\u05D0-\u05EA ]/g, ' ').replace(/ +/g, ' ').trim(); }
  function skel(s) { return s.replace(/[\u05D5\u05D9]/g, ''); }
  function text(s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’'`]/g, '').replace(/[^a-zа-я0-9]+/g, ' ').trim(); }
  function sound(s) { return text(s).replace(/kh|ch/g, 'h').replace(/tz/g, 'ts').replace(/([a-z])\1/g, '$1').replace(/ /g, ''); }
  function senses(s) { return s.split(/[,;\/()]/).map(text).filter(Boolean); }

  function load() {
    if (!loading) loading = fetch(root + '/search.json').then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (data) {
      rows = data.filter(function (d) { return !ru || d[3]; }).map(function (d) {
        return { d: d, he: he(d[0]), forms: d[8].map(he), en: senses(d[1]), ru: senses(d[3]), snd: sound(d[2] || d[9]), rtr: text(d[4]).replace(/ /g, '') };
      });
    }).catch(function (e) { loading = null; throw e; });
    return loading;
  }

  // меньше — лучше; -1 — не подходит
  function gloss(list, q) {
    var best = -1;
    list.forEach(function (s, i) {
      var bare = s.replace(/^(to|a|an|the) /, ''), n = -1;
      if (s === q || bare === q) n = 0;
      else if ((' ' + s + ' ').indexOf(' ' + q + ' ') >= 0) n = 20;
      else if (bare.indexOf(q) === 0) n = 30;
      else if (q.length > 2 && s.indexOf(' ' + q) >= 0) n = 40;
      if (n >= 0) { n += Math.min(i, 9); if (best < 0 || n < best) best = n; }
    });
    return best;
  }
  function score(r, q) {
    if (q.he) {
      if (r.he === q.he) return 0;
      if (r.forms.indexOf(q.he) >= 0) return 5;
      if (skel(r.he) === skel(q.he) && skel(q.he).length > 1) return 10;
      if (r.he.indexOf(q.he) === 0) return 30;
      if (q.he.length > 2 && (r.he.indexOf(q.he) > 0 || r.forms.some(function (f) { return f.indexOf(q.he) === 0; }))) return 40;
      return -1;
    }
    var g = gloss(q.cyr ? r.ru : r.en, q.t), s = -1;
    var mine = q.cyr ? r.rtr : r.snd, theirs = q.cyr ? q.t.replace(/ /g, '') : q.snd;
    if (theirs.length > 1) {
      if (mine === theirs) s = 3;
      else if (theirs.length > 2 && mine.indexOf(theirs) === 0) s = 35;
    }
    return g < 0 ? s : s < 0 ? g : Math.min(g, s);
  }

  function el(tag, cls, txt, lang) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt) e.textContent = txt;
    if (lang) { e.lang = 'he'; e.dir = 'rtl'; }
    return e;
  }
  function render(list) {
    out.textContent = '';
    if (!list.length) {
      var p = el('p', 'ds-none', T.none), a = el('a', '', T.app);
      a.href = 'https://apps.apple.com/app/id6782951189?pt=129064266&ct=site_search_' + (ru ? 'ru' : 'en') + '&mt=8';
      p.appendChild(a); out.appendChild(p); return;
    }
    out.appendChild(el('p', 'ds-count', T.found + list.length + (list.length > LIMIT ? T.first : '')));
    list.slice(0, LIMIT).forEach(function (x) {
      var d = x.r.d, row = el('div', 'ds-row'), main = el('div');
      main.appendChild(el('bdi', 'ds-he', d[0], true));
      var tr = ru ? d[4] : d[2];
      if (tr) main.appendChild(el('span', 'ds-tr', tr));
      var g = el('div', 'ds-gloss'), url = ru ? d[6] : d[5], label = (ru ? d[3] : d[1]) || d[1];
      if (url) { var a = el('a', '', label); a.href = root + '/' + url; g.appendChild(a); } else g.textContent = label;
      main.appendChild(g); row.appendChild(main);
      if (d[7]) {
        var b = el('button', 'play play-inline', '▶'); b.type = 'button'; b.setAttribute('aria-label', T.listen + ': ' + label);
        b.onclick = function () { window.pl(b, root + '/audio/w/' + d[7] + '.m4a'); };
        row.appendChild(b);
      }
      if (d[8].length === 3) {
        var f = el('div', 'ds-forms');
        [T.past, T.pres, T.fut].forEach(function (n, i) { f.appendChild(document.createTextNode((i ? ' · ' : '') + n + ' ')); f.appendChild(el('bdi', '', d[8][i], true)); });
        row.appendChild(f);
      }
      out.appendChild(row);
    });
  }

  function run() {
    var v = input.value.trim(), url = new URL(location.href);
    if (v) url.searchParams.set('q', v); else url.searchParams.delete('q');
    history.replaceState(null, '', url);
    if (!v) { out.textContent = ''; return; }
    load().then(function () {
      if (input.value.trim() !== v) return;
      var q = { he: he(v), t: text(v).replace(/^to (?=.)/, ''), snd: sound(v), cyr: /[а-яё]/i.test(v) }, found = [];
      if (!q.he && !q.t) { render([]); return; }
      rows.forEach(function (r, i) { var n = score(r, q); if (n >= 0) found.push({ r: r, n: n, i: i }); });
      found.sort(function (a, b) { return a.n - b.n || a.i - b.i; });
      render(found);
    }).catch(function () { out.textContent = ''; out.appendChild(el('p', 'ds-none', T.fail)); });
  }

  var timer;
  input.addEventListener('focus', function () { load().catch(function () {}); });
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
  form.addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(timer); run(); });
  form.querySelectorAll('.ds-ex').forEach(function (b) { b.addEventListener('click', function () { input.value = b.textContent; run(); }); });
  var start = new URLSearchParams(location.search).get('q');
  if (start) { input.value = start; run(); }
})();
