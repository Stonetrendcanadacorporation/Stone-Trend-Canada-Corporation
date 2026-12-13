/* Site search: a search row in the menu (and a magnifier on wide screens) that opens a full-screen search.
   Finds materials, slabs and colours, cabinet styles, services, and blog posts. A plain question
   ("which is better, quartz or quartzite?") points to the blog post or FAQ answer. Also adds a search box
   to The Stone Journal. Data: js/search-index.json (built by scripts/build-search-index.py). */
(function () {
  "use strict";
  var script = document.currentScript;
  var BASE = (script && script.src ? script.src : location.href).replace(/js\/site-search\.js.*$/, "");
  var INDEX_URL = BASE + "js/search-index.json";

  /* ---------- text helpers ---------- */
  var STOP = {};
  ("a an the is are was were do does did can could i my me we our you your to for of in on at with and or but how what which why when where who " +
   "should would will it its this that there these those be been am have has had if so as by from about into than then get got need want looking look find show tell please vs versus whats hows")
    .split(" ").forEach(function (w) { STOP[w] = 1; });
  var SYN = { gray: "grey", greys: "grey", grays: "grey", color: "colour", colors: "colour", colours: "colour", counter: "countertop", counters: "countertop",
              countertops: "countertop", worktop: "countertop", worktops: "countertop", kitchens: "kitchen", cabinetry: "cabinet", cabinets: "cabinet",
              tiles: "tile", slabs: "slab", blogs: "blog", articles: "blog", article: "blog", posts: "blog", post: "blog", guides: "blog", guide: "blog",
              vanities: "vanity", sinks: "sink", islands: "island", backsplashes: "backsplash", splashback: "backsplash", edges: "edge", seal: "sealing", sealed: "sealing", sealer: "sealing",
              cleaning: "clean", cleaner: "clean", quote: "quote", quotes: "quote", price: "pricing", prices: "pricing", cost: "pricing", costs: "pricing" };
  function norm(w) {
    w = w.toLowerCase().replace(/[^a-z0-9]/g, "");
    if (!w) return "";
    if (SYN[w]) return SYN[w];
    if (w.length > 3 && w.charAt(w.length - 1) === "s" && !/(ss|us|is)$/.test(w)) w = w.slice(0, -1);
    return SYN[w] || w;
  }
  function words(s) {
    var out = [], parts = String(s || "").replace(/['’]/g, "").split(/[^A-Za-z0-9]+/);
    for (var i = 0; i < parts.length; i++) { var w = norm(parts[i]); if (w) out.push(w); }
    return out;
  }
  function set(arr) { var o = {}; for (var i = 0; i < arr.length; i++) o[arr[i]] = 1; return o; }
  function hasPrefix(arr, t) { for (var i = 0; i < arr.length; i++) if (arr[i].indexOf(t) === 0) return true; return false; }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function cut(s, n) { s = String(s || ""); return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, "") + "…" : s; }

  /* ---------- index ---------- */
  var docs = null, loading = null;
  function prep(raw) {
    var list = raw.e.map(function (e) {
      var d = { t: e[0], title: e[1], url: e[2], text: e[3] || "", x: e[4] };
      d.k = e[5] || "";
      var tw = words(d.title), bw = words(d.text + " " + d.k);
      if (d.t === "s" || d.t === "c" || d.t === "k") { /* kind words help "quartz slab", "white cabinet" */
        bw.push(d.t === "s" ? "slab" : d.t === "k" ? "sink" : "cabinet");
      }
      d.pr = { quartz: 0, quartzite: 1, marble: 2, granite: 3, porcelain: 4, "sintered-stone": 5, travertine: 6, "natural-stone": 7, "onyx-gemstone": 8, "lucent-quartz": 9 }[d.url.split("/")[0]];
      if (d.pr == null) d.pr = 10;
      d.tw = tw; d.ts = set(tw); d.bw = bw; d.bs = set(bw);
      d.qs = [];
      if (d.t === "g" && d.x && d.x.map) d.qs = d.x.map(function (q) { var w = words(q).filter(function (x) { return !STOP[x]; }); return { q: q, w: w, s: set(w) }; });
      if (d.t === "q") { var w = words(d.title).filter(function (x) { return !STOP[x]; }); d.qs = [{ q: d.title, w: w, s: set(w) }]; }
      return d;
    });
    return list;
  }
  function load() {
    if (docs) return Promise.resolve(docs);
    if (loading) return loading;
    loading = fetch(INDEX_URL, { credentials: "same-origin" })
      .then(function (r) { if (!r.ok) throw new Error("index " + r.status); return r.json(); })
      .then(function (raw) { docs = prep(raw); return docs; })
      .catch(function (e) { loading = null; throw e; });
    return loading;
  }

  /* ---------- search ---------- */
  var QW = /^(what|whats|which|how|hows|why|when|where|who|can|could|should|does|do|is|are|will|would|am|i|im)$/;
  function isQuestion(raw, toks) {
    var r = raw.trim().toLowerCase();
    return /\?$/.test(r) || QW.test(r.split(/\s+/)[0]) && toks.length >= 2 || r.split(/\s+/).length >= 6;
  }
  function scoreDoc(d, qt, lastPartial) {
    var matched = 0, score = 0, i, t, s;
    for (i = 0; i < qt.length; i++) {
      t = qt[i]; s = 0;
      if (d.ts[t]) s = 10;
      else if (d.bs[t]) s = 3;
      else if (lastPartial && i === qt.length - 1 && t.length >= 2) {
        if (hasPrefix(d.tw, t)) s = 6; else if (hasPrefix(d.bw, t)) s = 1.5;
      }
      if (!s && d.qs.length) { for (var k = 0; k < d.qs.length; k++) if (d.qs[k].s[t]) { s = 3; break; } }
      if (s) { matched++; score += s; }
    }
    return { matched: matched, score: score };
  }
  function bestQuestion(d, qt) {
    var best = null, bestN = 0;
    for (var k = 0; k < d.qs.length; k++) {
      var n = 0; for (var i = 0; i < qt.length; i++) if (d.qs[k].s[qt[i]]) n++;
      if (n > bestN) { bestN = n; best = d.qs[k]; }
    }
    return best ? { q: best.q, n: bestN, ratio: bestN / Math.max(1, qt.length) } : null;
  }
  var COLOUR = {};
  "white black grey beige cream gold brown blue green red pink purple taupe ivory silver charcoal navy sage teal walnut oak".split(" ").forEach(function (c) { COLOUR[c] = 1; });
  function run(raw) {
    var all = words(raw), qt = all.filter(function (w) { return !STOP[w]; });
    var colourQ = qt.some(function (w) { return COLOUR[w]; });
    var question = isQuestion(raw, all);
    if (!qt.length) return { qt: qt, question: question, hits: [] };
    var partial = !/[\s?.!]$/.test(raw);
    var out = [];
    for (var i = 0; i < docs.length; i++) {
      var d = docs[i], r = scoreDoc(d, qt, partial);
      if (!r.matched) continue;
      var ratio = r.matched / qt.length, bq = null;
      if (d.qs.length) { bq = bestQuestion(d, qt); if (bq && bq.n >= 2 && bq.ratio >= 0.5) { r.score += bq.n * 4; ratio = Math.max(ratio, Math.min(1, bq.ratio + 0.3)); } }
      var ok = ratio >= 0.999 || (qt.length >= 3 && ratio >= 0.6) || (question && ratio >= 0.5 && r.matched >= 2);
      if (!ok) continue;
      var inTitle = qt.some(function (t, i) { return d.ts[t] || (partial && i === qt.length - 1 && hasPrefix(d.tw, t)); });
      if ((d.t === "s" || d.t === "k") && question && !colourQ) continue;   /* a question points to answers, not slabs */
      if ((d.t === "m" || d.t === "v" || d.t === "p") && colourQ && !inTitle) continue;   /* colour searches show slabs, not hub pages */
      var sc = r.score * (0.4 + 0.6 * ratio);
      if ((d.t === "m" || d.t === "v") && inTitle) sc += 4;       /* hub pages first */
      if (d.t === "g" || d.t === "q") sc += question ? 8 : 0;
      if (/^(slab|tile)$/.test(qt.join(" "))) sc -= 2;
      out.push({ d: d, score: sc, bq: bq && bq.n >= 2 ? bq.q : "" });
    }
    out.sort(function (a, b) { return b.score - a.score || a.d.pr - b.d.pr || (a.d.title < b.d.title ? -1 : 1); });
    return { qt: qt, question: question, colour: colourQ, hits: out };
  }

  /* ---------- UI ---------- */
  var GROUPS = [
    { id: "a", label: "Answers from the blog", types: "qg", qOnly: true },
    { id: "m", label: "Materials", types: "m" },
    { id: "v", label: "Services", types: "v" },
    { id: "c", label: "Cabinet styles", types: "c" },
    { id: "s", label: "Slabs and colours", types: "s" },
    { id: "k", label: "Sinks", types: "k" },
    { id: "g", label: "Blog and guides", types: "g" },
    { id: "q", label: "Questions we get", types: "q" },
    { id: "p", label: "More", types: "p" }
  ];
  var TYPE_LABEL = { m: "Material", v: "Service", c: "Cabinet", s: "Slab", k: "Sink", g: "Blog", q: "Answer", p: "Page" };
  var SUGGEST = ["White quartz", "Black granite", "Marble", "Waterfall island", "Cabinets", "Edge profiles", "Sealing", "Blog"];
  var QUESTIONS = ["Which is better, quartz or quartzite?", "Do countertops need sealing?", "How long does installation take?", "What goes with white cabinets?"];

  var CSS = '' +
    '.st-sx{--sx-bg:#101111;--sx-bg2:#171818;--sx-ink:#F5F2EB;--sx-mute:#B8B1A5;--sx-gold:#C9AD72;--sx-line:rgba(245,242,235,.14);--sx-goldline:rgba(201,173,114,.45);--sx-hover:rgba(201,173,114,.12);font-family:"ST Sans",Inter,system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--sx-ink)}' +
    'html[data-theme="light"] .st-sx{--sx-bg:#FFFFFF;--sx-bg2:#F5F2EB;--sx-ink:#101111;--sx-mute:#57524A;--sx-gold:#7A6232;--sx-line:rgba(16,17,17,.14);--sx-goldline:rgba(122,98,50,.45);--sx-hover:rgba(122,98,50,.1)}' +
    '.st-sx-ov{position:fixed;inset:0;z-index:2147483000;display:none;align-items:flex-start;justify-content:center;background:rgba(8,9,9,.72);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);padding:max(6vh,16px) 16px 16px}' +
    '.st-sx-ov.is-open{display:flex}' +
    '.st-sx-panel{width:min(720px,100%);max-height:calc(100dvh - max(6vh,16px) - 16px);display:flex;flex-direction:column;background:var(--sx-bg);border:1px solid var(--sx-goldline);border-radius:18px;box-shadow:0 30px 80px rgba(0,0,0,.55);overflow:hidden}' +
    '.st-sx-bar{display:flex;align-items:center;gap:10px;padding:12px 12px 12px 18px;border-bottom:1px solid var(--sx-line)}' +
    '.st-sx-bar svg{flex:none;color:var(--sx-gold)}' +
    '.st-sx .st-sx-in[type=search]{flex:1;min-width:0;background:none!important;border:0!important;box-shadow:none!important;border-radius:0!important;height:auto!important;outline:0;color:var(--sx-ink)!important;font-weight:500;font-size:18px;line-height:1.3;font-family:inherit;padding:10px 0;-webkit-appearance:none;appearance:none}' +
    '.st-sx-in::placeholder{color:var(--sx-mute);opacity:.85}' +
    '.st-sx-in::-webkit-search-cancel-button,.st-search-row input::-webkit-search-cancel-button,.journal-search input::-webkit-search-cancel-button{display:none;-webkit-appearance:none}' +
    '.st-sx-x{flex:none;width:40px;height:40px;border-radius:999px;border:1px solid var(--sx-line);background:transparent;color:var(--sx-ink);cursor:pointer;display:grid;place-items:center;font:inherit}' +
    '.st-sx-x:hover,.st-sx-x:focus-visible{border-color:var(--sx-gold);color:var(--sx-gold)}' +
    '.st-sx-body{overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:6px 8px 14px}' +
    '.st-sx-h{margin:14px 10px 4px;font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--sx-gold);font-weight:600}' +
    '.st-sx-r{display:flex;align-items:center;gap:12px;padding:11px 12px;border-radius:12px;color:var(--sx-ink)!important;text-decoration:none!important}' +
    '.st-sx-r:hover,.st-sx-r:focus-visible{background:var(--sx-hover);outline:0}' +
    '.st-sx-rt{min-width:0;flex:1}' +
    '.st-sx-rt b{display:block;font-weight:600;font-size:16px;line-height:1.3}' +
    '.st-sx-rt span{display:block;margin-top:2px;font-size:13.5px;line-height:1.4;color:var(--sx-mute)}' +
    '.st-sx-rt em{font-style:normal;color:var(--sx-gold)}' +
    '.st-sx-tag{flex:none;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--sx-mute);border:1px solid var(--sx-line);border-radius:999px;padding:3px 8px;white-space:nowrap}' +
    '.st-sx-more{display:block;width:calc(100% - 20px);margin:4px 10px 0;padding:10px;border-radius:999px;border:1px solid var(--sx-line);background:transparent;color:var(--sx-gold);font-weight:600;font-size:14px;line-height:1;font-family:inherit;cursor:pointer}' +
    '.st-sx-more:hover{border-color:var(--sx-gold)}' +
    '.st-sx-chips{display:flex;flex-wrap:wrap;gap:8px;margin:8px 10px 0}' +
    '.st-sx-chip{border:1px solid var(--sx-line);background:transparent;color:var(--sx-ink);border-radius:999px;padding:9px 14px;font-weight:500;font-size:14px;line-height:1;font-family:inherit;cursor:pointer}' +
    '.st-sx-chip:hover,.st-sx-chip:focus-visible{border-color:var(--sx-gold);color:var(--sx-gold);outline:0}' +
    '.st-sx-note{margin:12px 12px 4px;color:var(--sx-mute);font-size:14.5px;line-height:1.5}' +
    '.st-sx-note a{color:var(--sx-gold)!important}' +
    '.st-sx-foot{display:flex;flex-wrap:wrap;gap:10px;margin:14px 10px 0}' +
    '.st-sx-foot a{display:inline-flex;align-items:center;min-height:42px;padding:0 18px;border-radius:999px;border:1px solid var(--sx-goldline);color:var(--sx-ink)!important;text-decoration:none!important;font-weight:600;font-size:14.5px}' +
    '.st-sx-foot a:hover{background:var(--sx-gold);color:#080909!important}' +
    /* menu row + header button */
    '.st-search-row{display:none;margin:0}' +
    '.st-search-row label{display:flex;align-items:center;gap:10px;min-height:48px;padding:0 16px;border-radius:999px;border:1px solid var(--goldline,rgba(201,173,114,.45));cursor:pointer;color:var(--ink,var(--ivory,#F5F2EB))}' +
    '.st-search-row svg{flex:none;color:var(--gold,#C9AD72)}' +
    '.st-search-row input[type=search]{flex:1;min-width:0;background:none!important;border:0!important;box-shadow:none!important;border-radius:0!important;outline:0;color:inherit!important;height:auto!important;font-weight:400;font-size:16px;line-height:1;font-family:inherit;padding:0;cursor:pointer}' +
    '.st-search-row input::placeholder{color:var(--mute,#B8B1A5);opacity:1}' +
    '@media(max-width:1080px){.main-nav>.st-search-row,#nav>.st-search-row{display:block;padding:14px clamp(16px,4vw,40px) 6px}#nav>.st-search-row{padding:6px 0 8px}.theme-toggle.st-search-btn{display:none}}' +
    /* journal page box */
    '.journal-search{margin:0 0 22px;max-width:640px}' +
    '.journal-search.is-lightbg{--sx-bg:#FFFFFF;--sx-bg2:#FFFFFF;--sx-ink:#101111;--sx-mute:#57524A;--sx-gold:#7A6232;--sx-line:rgba(16,17,17,.14);--sx-goldline:rgba(122,98,50,.5)}' +
    '.journal-search.is-darkbg{--sx-bg:#101111;--sx-bg2:#171818;--sx-ink:#F5F2EB;--sx-mute:#B8B1A5;--sx-gold:#C9AD72;--sx-line:rgba(245,242,235,.14);--sx-goldline:rgba(201,173,114,.45)}' +
    '.journal-search label{display:flex;align-items:center;gap:10px;min-height:52px;padding:0 18px;border-radius:999px;border:1px solid var(--sx-goldline);background:var(--sx-bg2)}' +
    '.journal-search svg{flex:none;color:var(--sx-gold)}' +
    '.journal-search input[type=search]{flex:1;min-width:0;background:none!important;border:0!important;box-shadow:none!important;border-radius:0!important;height:auto!important;outline:0;color:var(--sx-ink)!important;font-weight:400;font-size:16px;line-height:1.2;font-family:inherit;-webkit-appearance:none;appearance:none}' +
    '.journal-search input::placeholder{color:var(--sx-mute);opacity:1}' +
    '.journal-search-note{margin:10px 6px 0;color:var(--sx-mute);font-size:14.5px;line-height:1.5}' +
    '.journal-search-note button{background:none;border:0;padding:0;color:var(--sx-gold);font:inherit;text-decoration:underline;cursor:pointer}' +
    '.journal-grid .journal-card.is-hidden{display:none}' +
    'html.st-sx-lock,html.st-sx-lock body{overflow:hidden!important}' +
    '@media(max-width:700px){.st-sx-ov{padding:0}.st-sx-panel{width:100%;max-height:100dvh;height:100dvh;border-radius:0;border:0}.st-sx-in{font-size:17px}}' +
    '@media(prefers-reduced-motion:no-preference){.st-sx-ov.is-open .st-sx-panel{animation:stsx .18s ease-out}@keyframes stsx{from{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:none}}}';

  var ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>';
  var ICON_S = ICON.replace('width="20" height="20"', 'width="18" height="18"');
  var CLOSE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>';

  function addStyle() {
    if (document.getElementById("st-sx-css")) return;
    var s = document.createElement("style"); s.id = "st-sx-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  function href(u) { return /^https?:/.test(u) ? u : BASE + u; }
  function external(u) { return /^https?:/.test(u) && u.indexOf(location.origin) !== 0; }

  var ov, panel, input, body, opener, shown = {}, lastRes = null;
  function build() {
    if (ov) return;
    addStyle();
    ov = document.createElement("div");
    ov.className = "st-sx st-sx-ov"; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true"); ov.setAttribute("aria-label", "Search Stone Trend");
    ov.innerHTML = '<div class="st-sx-panel"><div class="st-sx-bar">' + ICON +
      '<input class="st-sx-in" type="search" inputmode="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Search quartz, colours, cabinets, or ask a question" aria-label="Search">' +
      '<button type="button" class="st-sx-x" aria-label="Close search">' + CLOSE + '</button></div><div class="st-sx-body" role="region" aria-live="polite"></div></div>';
    document.body.appendChild(ov);
    panel = ov.firstChild; input = ov.querySelector(".st-sx-in"); body = ov.querySelector(".st-sx-body");
    ov.addEventListener("mousedown", function (e) { if (e.target === ov) close(); });
    ov.querySelector(".st-sx-x").addEventListener("click", close);
    input.addEventListener("input", function () { shown = {}; render(); });
    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { var f = body.querySelector("a.st-sx-r"); if (f) { e.preventDefault(); f.focus(); } }
      else if (e.key === "Enter") { var a = body.querySelector("a.st-sx-r"); if (a && input.value.trim()) { e.preventDefault(); a.click(); } }
    });
    body.addEventListener("keydown", function (e) {
      var a = document.activeElement;
      if (!a || a.className.indexOf("st-sx-r") < 0) return;
      var all = [].slice.call(body.querySelectorAll("a.st-sx-r")), i = all.indexOf(a);
      if (e.key === "ArrowDown" && all[i + 1]) { e.preventDefault(); all[i + 1].focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); (all[i - 1] || input).focus(); }
    });
    body.addEventListener("click", function (e) {
      var chip = e.target.closest && e.target.closest("[data-q]");
      if (chip) { input.value = chip.getAttribute("data-q"); shown = {}; render(); input.focus(); return; }
      var more = e.target.closest && e.target.closest("[data-more]");
      if (more) { var g = more.getAttribute("data-more"); shown[g] = (shown[g] || 6) + 12; render(true); }
    });
    ov.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "Tab") { /* keep focus inside the dialog */
        var f = [].slice.call(ov.querySelectorAll("input,button,a[href]")).filter(function (n) { return n.offsetParent !== null; });
        if (!f.length) return;
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }
  function open(q, from) {
    build();
    opener = from || document.activeElement;
    ov.classList.add("is-open");
    document.documentElement.classList.add("st-sx-lock");
    if (typeof q === "string") input.value = q;
    shown = {};
    render();
    input.focus();           /* inside the tap so phones raise the keyboard */
    if (input.value) { try { input.setSelectionRange(input.value.length, input.value.length); } catch (e) {} }
    load().then(function () { if (ov.classList.contains("is-open")) render(); }, function () { render(); });
    var nav = document.querySelector(".main-nav.is-open, #nav.open");
    if (nav) { var t = document.querySelector(".nav-toggle, #mb"); if (t) t.click(); }
  }
  function close() {
    if (!ov) return;
    ov.classList.remove("is-open");
    document.documentElement.classList.remove("st-sx-lock");
    if (opener && opener.focus) { try { opener.focus({ preventScroll: true }); } catch (e) {} }
  }

  function row(h) {
    var d = h.d, u = href(d.url), ext = external(d.url), sub;
    if (d.t === "q") sub = cut(d.text, 150);
    else if (d.t === "g") sub = h.bq ? "Answers: " + h.bq : cut(d.text, 120);
    else if (d.t === "m" || d.t === "v" || d.t === "p") sub = cut(d.text, 110);
    else if (d.t === "k") sub = cut(d.text.replace(/^Sinks\s+/, ""), 110);
    else sub = cut(d.text.replace(/^(Quartzite|Quartz|Granite|Marble|Porcelain|Sintered Stone|Natural Stone|Onyx and Gemstone|Travertine|Pandora Porcelain and Quartz)\s+/, ""), 110);
    var go = d.t === "q" && d.x ? href(d.x) : u;
    var tag = d.t === "q" && d.x ? "Blog" : TYPE_LABEL[d.t];
    if (d.t === "q" && d.x) sub = cut(d.text, 140);
    return '<a class="st-sx-r" href="' + esc(go) + '"' + (external(go) ? ' target="_blank" rel="noopener"' : '') + '><span class="st-sx-rt"><b>' + esc(d.title) + '</b>' +
      (sub ? '<span>' + esc(sub) + '</span>' : '') + '</span><span class="st-sx-tag">' + esc(tag) + '</span></a>';
  }
  function chips(list, asQ) {
    return '<div class="st-sx-chips">' + list.map(function (c) { return '<button type="button" class="st-sx-chip" data-q="' + esc(c) + '">' + esc(c) + '</button>'; }).join("") + '</div>';
  }
  function footer() {
    return '<div class="st-sx-foot"><a href="' + BASE + 'index.html#quote">Get a quote</a><a href="tel:+1-905-512-5163">Call +1 (905) 512-5163</a></div>';
  }
  function render(keepScroll) {
    var q = input.value.trim(), top = body.scrollTop, html = "";
    if (!docs) { body.innerHTML = '<p class="st-sx-note">' + (loading === null && q ? "Search is not available right now. Try the menu, or call us." : "Loading…") + '</p>'; return; }
    if (!q) {
      html += '<p class="st-sx-h">Popular searches</p>' + chips(SUGGEST);
      html += '<p class="st-sx-h">Ask a question</p>' + chips(QUESTIONS);
      html += '<p class="st-sx-h">From the blog</p>';
      docs.filter(function (d) { return d.t === "g"; }).slice(0, 5).forEach(function (d) { html += row({ d: d, bq: "" }); });
      html += '<div class="st-sx-foot"><a href="' + BASE + 'the-stone-journal.html">All blog posts</a></div>';
      body.innerHTML = html; return;
    }
    var res = run(input.value); lastRes = res;
    if (!res.hits.length) {
      html += '<p class="st-sx-note">Nothing matched “' + esc(q) + '”. Try a material, a colour or a style, or ask us.</p>' + chips(SUGGEST);
      html += '<p class="st-sx-h">Good places to start</p>';
      docs.filter(function (d) { return d.t === "g"; }).slice(0, 4).forEach(function (d) { html += row({ d: d, bq: "" }); });
      html += footer(); body.innerHTML = html; return;
    }
    var used = {}, n = 0, order = GROUPS;
    if (res.colour) { var pick = function (id) { return GROUPS.filter(function (g) { return g.id === id; })[0]; }; order = ["a", "s", "c", "k", "m", "v", "g", "q", "p"].map(pick); }
    var topScore = res.hits[0].score;
    order.forEach(function (g) {
      if (g.qOnly && !res.question) return;
      var items = res.hits.filter(function (h) { return g.types.indexOf(h.d.t) >= 0 && !used[h.d.url + h.d.title] && (g.id !== "a" || h.score >= topScore * 0.45); });
      if (!items.length) return;
      var lim = shown[g.id] || (g.id === "a" ? 4 : g.id === "s" ? 6 : 4);
      var label = g.label + (g.id === "s" && items.length > 1 ? ' <em>(' + items.length + ')</em>' : "");
      html += '<p class="st-sx-h">' + label + '</p>';
      items.slice(0, lim).forEach(function (h) { html += row(h); used[h.d.url + h.d.title] = 1; n++; });
      if (items.length > lim) html += '<button type="button" class="st-sx-more" data-more="' + g.id + '">Show more ' + g.label.toLowerCase() + '</button>';
      if (g.id === "a") items.forEach(function (h) { used[h.d.url + h.d.title] = 1; });
    });
    if (res.question) html += '<p class="st-sx-note">Not the answer you were after? Ask it in the <a href="' + BASE + 'index.html#quote">quote form</a> or call <a href="tel:+1-905-512-5163">+1 (905) 512-5163</a>.</p>';
    body.innerHTML = html;
    if (keepScroll) body.scrollTop = top; else body.scrollTop = 0;
  }

  /* ---------- menu row + header button ---------- */
  function mount() {
    addStyle();
    var nav = document.querySelector(".main-nav") || document.getElementById("nav");
    if (nav && !nav.querySelector(".st-search-row")) {
      var r = document.createElement("div");
      r.className = "st-search-row"; r.setAttribute("role", "search");
      r.innerHTML = '<label>' + ICON_S + '<input type="search" readonly placeholder="Search quartz, colours, blog…" aria-label="Search the site" autocomplete="off"></label>';
      var inp = r.querySelector("input");
      var go = function (e) { e.preventDefault(); open("", inp); };
      r.addEventListener("click", go);
      inp.addEventListener("focus", function () { if (!ov || !ov.classList.contains("is-open")) open("", inp); });
      nav.insertBefore(r, nav.firstChild);
    }
    var host = document.querySelector(".header-inner") || document.querySelector(".hbar");
    if (host && !host.querySelector(".st-search-btn")) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "theme-toggle st-search-btn"; b.setAttribute("aria-label", "Search the site"); b.setAttribute("title", "Search");
      b.innerHTML = ICON_S;
      b.addEventListener("click", function () { open("", b); });
      var tt = host.querySelector(".theme-toggle");
      if (tt) host.insertBefore(b, tt);
      else { var anchor = host.querySelector(".nav-toggle, #mb"); if (anchor && host.classList.contains("hbar")) host.insertBefore(b, anchor); else host.appendChild(b); }
    }
    /* keep the magnifier ahead of the theme toggle if the toggle is added after us */
    var sb = document.querySelector(".st-search-btn"), th = document.querySelector(".theme-toggle:not(.st-search-btn)");
    if (sb && th && sb.compareDocumentPosition(th) & Node.DOCUMENT_POSITION_PRECEDING) th.parentNode.insertBefore(sb, th);
    ["pointerenter", "touchstart", "focusin"].forEach(function (ev) {
      (document.querySelector(".st-search-row") || document).addEventListener(ev, function () { load().catch(function () {}); }, { once: true, passive: true });
    });
  }

  /* ---------- The Stone Journal search box ---------- */
  function journalBox() {
    var grid = document.querySelector(".journal-grid");
    if (!grid || document.querySelector(".journal-search")) return;
    addStyle();
    var wrap = document.createElement("div");
    wrap.className = "st-sx journal-search";
    wrap.innerHTML = '<label>' + ICON_S + '<input type="search" inputmode="search" enterkeyhint="search" autocomplete="off" placeholder="Search the blog, or ask a question" aria-label="Search the blog"></label><p class="journal-search-note" hidden></p>';
    grid.parentNode.insertBefore(wrap, grid);
    /* match whatever is behind the box: light page area or dark one */
    (function () {
      var el = wrap, rgb = null;
      while (el && el !== document.documentElement) {
        var m = getComputedStyle(el).backgroundColor.match(/rgba?\(([^)]+)\)/);
        if (m) { var v = m[1].split(",").map(parseFloat); if (v.length < 4 || v[3] > 0.5) { rgb = v; break; } }
        el = el.parentElement;
      }
      if (!rgb) { var b = getComputedStyle(document.body).backgroundColor.match(/rgba?\(([^)]+)\)/); rgb = b ? b[1].split(",").map(parseFloat) : [8, 9, 9]; }
      var lum = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
      wrap.classList.add(lum > 0.55 ? "is-lightbg" : "is-darkbg");
    })();
    var inp = wrap.querySelector("input"), note = wrap.querySelector(".journal-search-note");
    var cards = [].slice.call(grid.querySelectorAll(".journal-card"));
    function apply() {
      var q = inp.value.trim();
      if (!q) { cards.forEach(function (c) { c.classList.remove("is-hidden"); c.style.order = ""; }); note.hidden = true; return; }
      load().then(function () {
        if (inp.value.trim() !== q) return;
        var res = run(q), rank = {};
        res.hits.forEach(function (h) { if (h.d.t === "g") rank[h.d.url] = h.score; });
        var shownN = 0;
        cards.forEach(function (c) {
          var u = c.getAttribute("href"), key = u.replace(/^(\.\/|\.\.\/)+/, "");
          if (rank[key] != null) { c.classList.remove("is-hidden"); c.style.order = String(-Math.round(rank[key] * 10)); shownN++; }
          else { c.classList.add("is-hidden"); c.style.order = ""; }
        });
        note.hidden = false;
        note.innerHTML = shownN ? shownN + (shownN === 1 ? " article" : " articles") + ' for “' + esc(q) + '”. <button type="button">Search the whole site</button>'
                                : 'No articles match “' + esc(q) + '”. <button type="button">Search the whole site</button> or call +1 (905) 512-5163.';
        note.querySelector("button").onclick = function () { open(q, inp); };
      }, function () { note.hidden = false; note.textContent = "Search is not available right now."; });
    }
    var t; inp.addEventListener("input", function () { clearTimeout(t); t = setTimeout(apply, 120); });
    inp.addEventListener("focus", function () { load().catch(function () {}); }, { once: true });
  }

  document.addEventListener("keydown", function (e) {
    var tag = (e.target && e.target.tagName || "").toLowerCase();
    var typing = tag === "input" || tag === "textarea" || tag === "select" || (e.target && e.target.isContentEditable);
    if (((e.key === "k" || e.key === "K") && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !typing && !e.metaKey && !e.ctrlKey)) { e.preventDefault(); open("", document.activeElement); }
  });

  window.stSearch = { open: open, close: close };
  function init() { mount(); journalBox(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  /* the theme button is added by theme.js; make sure our magnifier ends up before it */
  window.addEventListener("load", function () { mount(); });
})();
