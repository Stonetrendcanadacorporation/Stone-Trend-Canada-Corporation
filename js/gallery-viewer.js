/* Project gallery photo viewer: opens a photo larger with its description and links to the related service.
   Works with the existing filters (it steps through the photos currently shown). Descriptions live in the page HTML
   (<p class="gallery-desc" hidden>), so they stay crawlable; photos without one show their alt text. */
(function () {
  'use strict';
  var grid = document.querySelector('.gallery-grid');
  if (!grid || typeof HTMLDialogElement === 'undefined') return;
  var items = [].slice.call(grid.querySelectorAll('.gallery-item--photo'));
  if (!items.length) return;

  var SERVICE = {};
  [].slice.call(document.querySelectorAll('.filter-btn[data-service]')).forEach(function (b) {
    SERVICE[b.getAttribute('data-filter')] = { href: b.getAttribute('data-service'), label: b.getAttribute('data-service-label') || b.textContent.trim().toLowerCase() };
  });

  var dlg = document.createElement('dialog');
  dlg.className = 'gv';
  dlg.setAttribute('aria-label', 'Project photo viewer');
  dlg.innerHTML =
    '<button type="button" class="gv-x" aria-label="Close photo viewer">×</button>' +
    '<button type="button" class="gv-p" aria-label="Previous photo">‹</button>' +
    '<figure class="gv-f"><img alt="" /><figcaption><p class="gv-t"></p><p class="gv-d"></p><p class="gv-l"></p></figcaption></figure>' +
    '<button type="button" class="gv-n" aria-label="Next photo">›</button>';
  document.body.appendChild(dlg);
  var img = dlg.querySelector('img'), tEl = dlg.querySelector('.gv-t'), dEl = dlg.querySelector('.gv-d'), lEl = dlg.querySelector('.gv-l');
  var cur = null, opener = null;

  function shown() { return items.filter(function (i) { return i.style.display !== 'none'; }); }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function show(item) {
    cur = item;
    var pic = item.querySelector('img');
    var descEl = item.querySelector('.gallery-desc');
    var cats = (item.getAttribute('data-category') || '').split(/\s+/);
    var svc = null;
    for (var i = 0; i < cats.length && !svc; i++) svc = SERVICE[cats[i]] || null;
    img.src = pic.currentSrc || pic.src;
    img.alt = pic.alt;
    tEl.textContent = item.getAttribute('data-title') || (svc ? svc.label.charAt(0).toUpperCase() + svc.label.slice(1) + ' project' : 'Project photo');
    dEl.textContent = descEl ? descEl.textContent : pic.alt;
    lEl.innerHTML = (svc ? '<a href="' + esc(svc.href) + '">Explore ' + esc(svc.label) + ' →</a> ' : '') + '<a href="index.html#quote">Get a free estimate →</a>';
    var many = shown().length > 1;
    dlg.querySelector('.gv-p').hidden = dlg.querySelector('.gv-n').hidden = !many;
  }
  function step(d) {
    var list = shown(), i = list.indexOf(cur);
    if (i < 0 || list.length < 2) return;
    show(list[(i + d + list.length) % list.length]);
  }
  function open(item, from) {
    opener = from || item;
    show(item);
    if (!dlg.open) dlg.showModal();
    dlg.querySelector('.gv-x').focus();
  }

  items.forEach(function (item) {
    var media = item.querySelector('.gallery-media');
    if (!media) return;
    media.setAttribute('tabindex', '0');
    media.setAttribute('role', 'button');
    media.setAttribute('aria-label', 'View photo larger: ' + (item.getAttribute('data-title') || (item.querySelector('img') || {}).alt || 'project photo'));
    media.style.cursor = 'zoom-in';
    media.addEventListener('click', function () { open(item, media); });
    media.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(item, media); } });
  });

  dlg.querySelector('.gv-x').addEventListener('click', function () { dlg.close(); });
  dlg.querySelector('.gv-p').addEventListener('click', function () { step(-1); });
  dlg.querySelector('.gv-n').addEventListener('click', function () { step(1); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
  });
  dlg.addEventListener('close', function () { img.removeAttribute('src'); if (opener && opener.focus) opener.focus(); });
})();
