/* Stone Trend product pages: image zoom and "My Material Board" (saved slabs, kept in this browser only).
   No accounts and no tracking. Everything degrades gracefully: without JavaScript the page is unchanged. */
(function () {
  "use strict";
  var KEY = "st_board_v1", MAX = 12;
  var script = document.currentScript;
  var rootPath = script ? new URL("../", script.src).pathname : "/";
  var MATERIAL = {
    quartz: "Quartz", "lucent-quartz": "Quartz", quartzite: "Quartzite", marble: "Marble", granite: "Granite",
    porcelain: "Porcelain", "sintered-stone": "Sintered stone", "natural-stone": "Natural stone",
    "onyx-gemstone": "Onyx & gemstone", travertine: "Travertine", sinks: "Sinks"
  };

  function read() { try { var a = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function write(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) { /* private mode: board just won't persist */ } }
  function rel(url) { return new URL(url, location.href).pathname.slice(rootPath.length); }
  function el(tag, attrs, html) { var n = document.createElement(tag); for (var k in attrs) n.setAttribute(k, attrs[k]); if (html) n.innerHTML = html; return n; }

  /* ---------- image zoom ---------- */
  var lastFocus = null;
  function openZoom(src, alt) {
    lastFocus = document.activeElement;
    var ov = el("div", { "class": "zoom-ov", role: "dialog", "aria-modal": "true", "aria-label": "Enlarged photo" });
    var im = el("img", { src: src, alt: alt || "" });
    var close = el("button", { type: "button", "class": "zoom-close", "aria-label": "Close enlarged photo" }, "&times;");
    ov.appendChild(im); ov.appendChild(close);
    function shut() { document.removeEventListener("keydown", onKey); ov.remove(); document.body.classList.remove("zoom-open"); if (lastFocus && lastFocus.focus) lastFocus.focus(); }
    function onKey(e) { if (e.key === "Escape") shut(); else if (e.key === "Tab") { e.preventDefault(); close.focus(); } }
    ov.addEventListener("click", shut);
    document.addEventListener("keydown", onKey);
    document.body.appendChild(ov); document.body.classList.add("zoom-open"); close.focus();
  }
  function initZoom() {
    var views = document.querySelectorAll(".slab-detail-media .slab-carousel-viewport");
    Array.prototype.forEach.call(views, function (vp) {
      var b = el("button", { type: "button", "class": "zoom-btn", "aria-label": "Enlarge photo" },
        '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5M10.5 8v5M8 10.5h5"/></svg>');
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var im = vp.querySelector("img.slab-carousel-image, img");
        if (im) openZoom(im.currentSrc || im.src, im.alt);
      });
      vp.appendChild(b);
    });
  }

  /* ---------- My Material Board ---------- */
  function productInfo() {
    var h1 = document.querySelector(".slab-detail-title") || document.querySelector("h1");
    var im = document.querySelector(".slab-detail img");
    if (!h1) return null;
    var folder = location.pathname.slice(rootPath.length).split("/")[0];
    return { p: location.pathname.slice(rootPath.length), n: h1.textContent.replace(/\s+/g, " ").trim(), m: MATERIAL[folder] || "", i: im ? rel(im.getAttribute("src")) : "" };
  }
  function has(a, p) { return a.some(function (x) { return x.p === p; }); }
  function pill(count) {
    var p = document.querySelector(".board-pill");
    if (!count) { if (p) p.remove(); return; }
    if (!p) { p = el("a", { "class": "board-pill", href: rootPath + "my-board.html" }); document.body.appendChild(p); }
    p.innerHTML = '<span aria-hidden="true">&#9825;</span> My Material Board <b>' + count + "</b>";
  }
  function initBoard() {
    var info = productInfo(), actions = document.querySelector(".slab-detail-actions");
    var list = read(); pill(list.length);
    if (!info || !actions) return;
    var btn = el("button", { type: "button", "class": "board-btn", "aria-pressed": "false" });
    function paint() {
      var on = has(read(), info.p);
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.8a4.3 4.3 0 0 1 7.5 2.7c0 5.4-7.5 10-7.5 10z"/></svg> ' + (on ? "Saved to My Material Board" : "Save to My Material Board");
    }
    btn.addEventListener("click", function () {
      var a = read();
      if (has(a, info.p)) a = a.filter(function (x) { return x.p !== info.p; });
      else if (a.length >= MAX) { alert("Your board holds up to " + MAX + " slabs. Remove one to add another."); return; }
      else a.push(info);
      write(a); paint(); pill(a.length);
    });
    actions.appendChild(btn); paint();
  }

  function init() { initZoom(); initBoard(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
