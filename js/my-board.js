/* My Material Board page: saved slabs live in this browser (localStorage), can be compared, shared by link,
   and sent to the quote form. Shared links carry page paths only; names, photos and specs are read from the product pages. */
(function () {
  "use strict";
  var KEY = "st_board_v1";
  var script = document.currentScript;
  var rootPath = script ? new URL("../", script.src).pathname : "/";
  var FOLDERS = ["quartz", "lucent-quartz", "quartzite", "marble", "granite", "porcelain", "sintered-stone", "natural-stone", "onyx-gemstone", "travertine", "sinks"];
  var LABEL = { quartz: "Quartz", "lucent-quartz": "Quartz", quartzite: "Quartzite", marble: "Marble", granite: "Granite", porcelain: "Porcelain slabs & tiles", "sintered-stone": "Sintered stone", "natural-stone": "Natural stone", "onyx-gemstone": "Onyx & gemstone", travertine: "Travertine", sinks: "" };
  var root = document.getElementById("board-root");
  if (!root) return;

  function read() { try { var a = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function write(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function okPath(p) {
    var m = /^([a-z0-9-]+)\/[A-Za-z0-9_.\-]+\.html$/.exec(p || "");
    return !!m && FOLDERS.indexOf(m[1]) > -1;
  }

  var params = new URLSearchParams(location.search);
  var shared = (params.get("items") || "").split(",").map(decodeURIComponent).filter(okPath).slice(0, 12);
  var isShared = shared.length > 0;
  var items = isShared ? shared.map(function (p) { return { p: p, n: "", m: "", i: "" }; }) : read().filter(function (x) { return x && okPath(x.p); });

  function fetchPage(p) {
    return fetch(rootPath + p).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }).then(function (t) {
      return new DOMParser().parseFromString(t, "text/html");
    });
  }
  function fill(item) {
    if (item.n && item.i) return Promise.resolve(item);
    return fetchPage(item.p).then(function (d) {
      var h1 = d.querySelector(".slab-detail-title") || d.querySelector("h1"), im = d.querySelector(".slab-detail img");
      item.n = h1 ? h1.textContent.replace(/\s+/g, " ").trim() : item.p;
      item.i = im ? new URL(im.getAttribute("src"), new URL(rootPath + item.p, location.origin)).pathname.slice(rootPath.length) : "";
      item.m = LABEL[item.p.split("/")[0]] || "";
      return item;
    }).catch(function () { item.n = item.n || item.p; return item; });
  }

  function render() {
    root.textContent = "";
    if (!items.length) {
      var e = el("div", "board-empty");
      e.appendChild(el("h2", null, "Your board is empty"));
      e.appendChild(el("p", null, "Open any slab and choose “Save to My Material Board”. Your selections stay in this browser, no account needed."));
      var row = el("div", "btn-row");
      [["Browse all materials", "materials.html"], ["Quartz", "quartz-slabs.html"], ["Marble", "marble-slabs.html"], ["Porcelain", "porcelain-slabs.html"]].forEach(function (l, i) {
        var a = el("a", i ? "btn btn-ghost-dark" : "btn btn-cta", l[0]); a.href = rootPath + l[1]; row.appendChild(a);
      });
      e.appendChild(row); root.appendChild(e); return;
    }
    if (isShared) {
      var note = el("p", "board-note", "This is a board someone shared with you. Save it to start your own.");
      root.appendChild(note);
    }
    var grid = el("ul", "board-grid");
    items.forEach(function (it) {
      var li = el("li", "board-card");
      if (it.i) { var im = el("img"); im.src = rootPath + it.i; im.alt = it.n; im.width = 400; im.height = 400; im.loading = "lazy"; li.appendChild(im); }
      var body = el("div", "board-card-body");
      body.appendChild(el("h3", null, it.n));
      if (it.m) body.appendChild(el("p", "board-mat", it.m));
      var a = el("a", "board-view", "View slab"); a.href = rootPath + it.p; body.appendChild(a);
      if (!isShared) {
        var rm = el("button", "board-remove", "Remove"); rm.type = "button";
        rm.addEventListener("click", function () { items = items.filter(function (x) { return x.p !== it.p; }); write(items); render(); });
        body.appendChild(rm);
      }
      li.appendChild(body); grid.appendChild(li);
    });
    root.appendChild(grid);

    var bar = el("div", "btn-row");
    var names = items.map(function (x) { return x.n; }).join("; ");
    var mats = items.map(function (x) { return LABEL[x.p.split("/")[0]]; }).filter(function (v, i, a) { return v && a.indexOf(v) === i; });
    var q = "?product=" + encodeURIComponent(names) + (mats.length === 1 ? "&material=" + encodeURIComponent(mats[0]) : "") + "#quote";
    var quote = el("a", "btn btn-cta", "Request a quote for these"); quote.href = rootPath + "index.html" + q; quote.rel = "nofollow"; bar.appendChild(quote);
    if (isShared) {
      var keep = el("button", "btn btn-ghost-dark", "Save these to my board"); keep.type = "button";
      keep.addEventListener("click", function () { write(items); location.href = rootPath + "my-board.html"; });
      bar.appendChild(keep);
    } else {
      var share = el("button", "btn btn-ghost-dark", "Copy share link"); share.type = "button";
      share.addEventListener("click", function () {
        var url = location.origin + rootPath + "my-board.html?items=" + items.map(function (x) { return encodeURIComponent(x.p); }).join(",");
        function done() { share.textContent = "Link copied"; setTimeout(function () { share.textContent = "Copy share link"; }, 2200); }
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { prompt("Copy this link", url); });
        else prompt("Copy this link", url);
      });
      bar.appendChild(share);
      var clear = el("button", "btn btn-ghost-dark", "Clear board"); clear.type = "button";
      clear.addEventListener("click", function () { if (confirm("Remove every slab from your board?")) { items = []; write(items); render(); } });
      bar.appendChild(clear);
    }
    if (items.length > 1) {
      var cmp = el("button", "btn btn-ghost-dark", "Compare specifications"); cmp.type = "button";
      cmp.addEventListener("click", function () { compare(cmp); });
      bar.appendChild(cmp);
    }
    root.appendChild(bar);
    var holder = el("div", "compare-wrap board-compare"); holder.id = "board-compare"; root.appendChild(holder);
  }

  function compare(btn) {
    var holder = document.getElementById("board-compare");
    btn.disabled = true; btn.textContent = "Loading…";
    Promise.all(items.map(function (it) {
      return fetchPage(it.p).then(function (d) {
        var spec = {}, order = [];
        Array.prototype.forEach.call(d.querySelectorAll(".slab-specs tr"), function (tr) {
          var th = tr.querySelector("th"), td = tr.querySelector("td");
          if (th && td) { var k = th.textContent.trim(); spec[k] = td.textContent.replace(/\s+/g, " ").trim(); order.push(k); }
        });
        return { it: it, spec: spec, order: order };
      }).catch(function () { return { it: it, spec: {}, order: [] }; });
    })).then(function (rows) {
      var keys = [];
      rows.forEach(function (r) { r.order.forEach(function (k) { if (keys.indexOf(k) < 0) keys.push(k); }); });
      var t = el("table", "compare"), thead = el("thead"), hr = el("tr");
      hr.appendChild(el("th", null, ""));
      rows.forEach(function (r) { hr.appendChild(el("th", null, r.it.n)); });
      thead.appendChild(hr); t.appendChild(thead);
      var tb = el("tbody");
      keys.forEach(function (k) {
        var tr = el("tr"); tr.appendChild(el("th", null, k));
        rows.forEach(function (r) { tr.appendChild(el("td", null, r.spec[k] || "—")); });
        tb.appendChild(tr);
      });
      t.appendChild(tb); holder.textContent = ""; holder.appendChild(t);
      btn.disabled = false; btn.textContent = "Compare specifications";
      holder.scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
  }

  if (isShared) root.textContent = "Loading the shared board\u2026"; else render();
  Promise.all(items.map(fill)).then(function () { if (!isShared) write(items); render(); });
})();
