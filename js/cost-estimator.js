/* Countertop cost estimator (Kitchen Countertops page).
   Rates, names and limits come from js/pricing-config.js, which is generated from scripts/site-config.json.
   Estimate = area x the collection's starting rate. Nothing else is priced here, and nothing is sent anywhere:
   "Get My Personalized Estimate" only opens the existing quote form with a summary the visitor can edit. */
(function () {
  'use strict';
  var C = window.ST_PRICING;
  var root = document.getElementById('estimate');
  if (!C || !root) return;

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var areaIn = $('#est-area'), range = $('#est-range'), errEl = $('#est-err');
  var nameEl = $('#est-name'), condEl = $('#est-cond');
  var featNote = $('#est-fn'), cta = $('#est-go');
  var tiers = C.tiers, rateOf = {};
  tiers.forEach(function (t) { rateOf[t.key] = t; });
  var cols = {};
  $$('.ec').forEach(function (b) { cols[b.getAttribute('data-tier')] = b; });
  var sel = 'essential';
  // phones: the cards are a compact row, so the selected collection's description sits on one line beneath it
  var seld = null, gridEl = $('.pc-grid');
  if (gridEl) {
    seld = document.createElement('p');
    seld.className = 'pc-seld';
    gridEl.parentNode.insertBefore(seld, gridEl.nextSibling);
  }
  var measApplied = false;

  /* ---------- helpers ---------- */
  function parseNum(raw, max) {
    var t = String(raw == null ? '' : raw).trim().replace(/\s+/g, '').replace(/(sq\.?ft\.?|sqft|in(ches)?)$/i, '');
    if (t === '') return { empty: true };
    if (/^[-−]/.test(t)) return { error: 'neg' };
    if (/^\d{1,3}(,\d{3})+(\.\d+)?$/.test(t)) t = t.replace(/,/g, '');
    else if (/^\d+,\d{1,2}$/.test(t)) t = t.replace(',', '.');
    if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) return { error: 'nan' };
    var n = Math.round(parseFloat(t) * 100) / 100;
    if (!isFinite(n)) return { error: 'nan' };
    if (n <= 0) return { error: 'zero' };
    if (n > max) return { error: 'big', n: n };
    return { n: n };
  }
  function cents(a, rate) { return Math.round(a * rate * 100); }
  function money(c) {
    var d = c / 100;
    return '$' + (c % 100 === 0 ? d.toLocaleString('en-CA') : d.toLocaleString('en-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
  }
  function fmtArea(n) { return (Math.round(n * 100) / 100).toLocaleString('en-CA', { maximumFractionDigits: 2 }); }
  function setText(el, t) { if (el) el.textContent = t; }

  /* ---------- measurement helper ---------- */
  var rowsEl = $('#m-rows'), totalEl = $('#m-total'), useBtn = $('#m-use');
  var rowCount = 0;
  function addRow() {
    rowCount++;
    var n = rowCount;
    var row = document.createElement('div');
    row.className = 'mrow';
    row.innerHTML =
      '<span class="mn">Section ' + n + '</span>' +
      '<label class="sr" for="m-l' + n + '">Section ' + n + ' length in inches</label>' +
      '<input id="m-l' + n + '" class="m-l" inputmode="decimal" autocomplete="off" placeholder="Length" />' +
      '<span class="mx" aria-hidden="true">×</span>' +
      '<label class="sr" for="m-d' + n + '">Section ' + n + ' depth in inches</label>' +
      '<input id="m-d' + n + '" class="m-d" inputmode="decimal" autocomplete="off" placeholder="Depth" />' +
      '<span class="mu" aria-hidden="true">in</span>' +
      '<span class="ma" aria-live="off">—</span>' +
      '<button type="button" class="mrm" aria-label="Remove section ' + n + '">×</button>';
    rowsEl.appendChild(row);
    return row;
  }
  function sections() {
    var out = [], bad = false;
    $$('.mrow', rowsEl).forEach(function (row, i) {
      var l = parseNum($('.m-l', row).value, 2400), d = parseNum($('.m-d', row).value, 600);
      var ma = $('.ma', row);
      if (l.n && d.n) {
        var a = l.n * d.n / 144;
        setText(ma, fmtArea(a) + ' sq. ft.');
        out.push({ label: 'Section ' + (i + 1), l: l.n, d: d.n, a: a });
      } else {
        setText(ma, '—');
        if (!l.empty || !d.empty) bad = bad || !(l.empty && d.empty);
      }
    });
    return out;
  }
  function measTotal(list) { return list.reduce(function (s, x) { return s + x.a; }, 0); }
  function recalcMeas() {
    var list = sections(), tot = measTotal(list);
    setText(totalEl, tot > 0 ? fmtArea(tot) + ' sq. ft.' : '—');
    useBtn.disabled = !(tot > 0);
  }

  /* ---------- main calculation ---------- */
  function current() {
    var p = parseNum(areaIn.value, C.maxArea);
    return p;
  }
  function featureList() {
    return $$('.est-feat input:checked').map(function (i) { return i.value; });
  }
  function update() {
    var p = current(), valid = !p.error && !p.empty && !!p.n;
    var msg = '';
    if (p.empty) msg = 'Enter your countertop area in square feet to see an estimate.';
    else if (p.error === 'nan') msg = 'Please enter a number, for example 42 or 42.5.';
    else if (p.error === 'neg') msg = 'Area cannot be negative. Enter a number greater than zero.';
    else if (p.error === 'zero') msg = 'Area must be greater than zero.';
    else if (p.error === 'big') msg = 'That is a larger project than this estimator covers. Please contact us for a personalized quotation.';
    errEl.hidden = !msg;
    setText(errEl, msg);
    areaIn.setAttribute('aria-invalid', msg ? 'true' : 'false');
    root.classList.toggle('est-bad', !!msg);

    // slider follows the number (clamped to its own range)
    if (valid) {
      var s = Math.min(Math.max(p.n, +range.min), +range.max);
      if (+range.value !== s) range.value = s;
    }

    tiers.forEach(function (t) {
      var card = $('.pc[data-tier="' + t.key + '"]');
      if (!card) return;
      var e = $('.pc-est', card);
      card.classList.toggle('is-sel', t.key === sel);
      if (e) {
        e.hidden = !valid;
        if (valid) e.innerHTML = 'Estimated from <b>' + money(cents(p.n, t.rate)) + '</b> CAD at ' + fmtArea(p.n) + ' sq. ft.';
      }
    });

    // All three collections side by side, at the same area. Only exact arithmetic is shown: the difference
    // from the lowest starting rate, never a saving, a discount or urgency.
    var lowest = tiers.reduce(function (m, x) { return x.rate < m.rate ? x : m; }, tiers[0]);
    tiers.forEach(function (x) {
      var col = cols[x.key];
      if (!col) return;
      var on = x.key === sel, d = $('.ec-d', col);
      col.setAttribute('aria-pressed', on ? 'true' : 'false');
      col.classList.toggle('is-sel', on);
      col.classList.toggle('is-empty', !valid);
      setText($('.ec-n', col), x.short);
      setText($('.ec-r', col), '$' + x.rate + ' / sq. ft.');
      setText($('.ec-p', col), valid ? money(cents(p.n, x.rate)) : '\u2014');
      if (valid && x === lowest) { setText($('b', d), 'Lowest'); setText($('i', d), 'starting rate'); }
      else if (valid) { setText($('b', d), '+' + money(cents(p.n, x.rate) - cents(p.n, lowest.rate))); setText($('i', d), 'more than ' + lowest.short); }
      else { setText($('b', d), ''); setText($('i', d), ''); }
    });
    if (seld) {
      var dsrc = $('.pc[data-tier="' + sel + '"] .pc-d');
      seld.textContent = '';
      var lb = document.createElement('b');
      lb.textContent = rateOf[sel].short + ': ';
      seld.appendChild(lb);
      seld.appendChild(document.createTextNode(dsrc ? dsrc.textContent : ''));
    }
    var cmp = $('.est-cmp');
    if (cmp) cmp.style.setProperty('--n', String(Math.max.apply(null, [6].concat(tiers.map(function (x) {
      return valid ? money(cents(p.n, x.rate)).length : 0;
    })))));
    var t = rateOf[sel];
    setText(nameEl, valid
      ? 'Selected for your quote: ' + t.name + ' \u00b7 ' + fmtArea(p.n) + ' sq. ft. \u00d7 $' + t.rate + '/sq. ft.'
      : 'Selected for your quote: ' + t.name);
    setText(condEl, C.conditions);

    var feats = featureList();
    if (feats.length) {
      var txt = C.featuresNote + ' Selected: ' + feats.join(', ') + '.';
      if (feats.indexOf('Premium designer material') > -1) txt += ' Designer-brand and premium natural stone selections are quoted individually and may sit outside these starting rates.';
      setText(featNote, txt);
    }
    featNote.hidden = !feats.length;

    cta.href = buildLink(valid ? p.n : null, feats);
  }

  function buildLink(area, feats) {
    var t = rateOf[sel], L = [];
    L.push('Estimate from the website cost estimator');
    L.push('Collection: ' + t.name + ' (from $' + t.rate + '/sq. ft. CAD)');
    if (area) {
      L.push('Countertop area: ' + fmtArea(area) + ' sq. ft.');
      L.push('Estimated starting price: From ' + money(cents(area, t.rate)) + ' CAD, before any applicable minimums or mandatory charges');
    }
    if (feats.length) L.push('Also interested in (not included in the estimate): ' + feats.join(', '));
    var list = sections();
    if (measApplied && list.length) {
      L.push('Measurements (inches): ' + list.map(function (x) { return x.label + ' ' + fmtArea(x.l) + ' x ' + fmtArea(x.d); }).join('; '));
    }
    L.push('');
    L.push('Rooms, edge style, sink and other details:');
    var text = L.join('\n');
    return 'index.html?type=' + encodeURIComponent('Kitchen countertops') + '&details=' + encodeURIComponent(text) + '#quote';
  }

  /* ---------- wiring ---------- */
  areaIn.addEventListener('input', function () { measApplied = false; update(); });
  areaIn.addEventListener('blur', function () {
    var p = current();
    if (p.n) areaIn.value = String(p.n);
    update();
  });
  range.addEventListener('input', function () {
    measApplied = false;
    areaIn.value = String(+range.value);
    update();
  });
  $$('.pc-in').forEach(function (r) {
    r.addEventListener('change', function () { if (r.checked) { sel = r.value; update(); } });
  });
  $$('.ec').forEach(function (b) {
    b.addEventListener('click', function () {
      sel = b.getAttribute('data-tier');
      var r = document.getElementById('tier-' + sel);
      if (r) r.checked = true;
      update();
    });
  });
  $$('.est-feat input').forEach(function (i) { i.addEventListener('change', update); });

  if (rowsEl) {
    addRow();
    $('#m-add').addEventListener('click', function () { var r = addRow(); $('.m-l', r).focus(); recalcMeas(); });
    rowsEl.addEventListener('input', function () { recalcMeas(); });
    rowsEl.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.mrm');
      if (!b) return;
      var rows = $$('.mrow', rowsEl);
      if (rows.length > 1) b.parentNode.parentNode.removeChild(b.parentNode);
      else { $$('input', rows[0]).forEach(function (i) { i.value = ''; }); }
      $$('.mrow', rowsEl).forEach(function (row, i) {
        setText($('.mn', row), 'Section ' + (i + 1));
      });
      recalcMeas();
    });
    useBtn.addEventListener('click', function () {
      var tot = measTotal(sections());
      if (!(tot > 0)) return;
      areaIn.value = String(Math.round(tot * 100) / 100);
      measApplied = true;
      update();
      areaIn.focus();
    });
  }

  areaIn.value = String(C.defaultArea);
  range.min = C.slider.min; range.max = C.slider.max; range.step = C.slider.step; range.value = C.defaultArea;
  root.hidden = false;
  document.documentElement.classList.add('est-on');
  recalcMeas();
  update();
})();
