/*
 * Stone Trend: "your slab in a kitchen" preview for product pages.
 *
 * Adds a second picture to a slab page's image carousel: a 3D kitchen with this
 * exact slab applied to the island, backsplash and counters. It is rendered once
 * with three.js (loaded only when needed), saved as a still image, and the GPU
 * context is released straight away, so the page stays light.
 *
 * Markup it looks for (added by scripts/add-kitchen-preview.py):
 *   <div class="slab-detail-media ..." data-kitchen-preview data-slides='[{"src":"..","alt":".."}, ...]'>
 *     <div class="slab-carousel" data-slab-carousel> ... </div>
 *   </div>
 * The first slide must be the photo of the actual slab: it is also the texture.
 */
(function () {
  "use strict";

  var script = document.currentScript;
  var BASE = script && script.src ? script.src.replace(/kitchen-preview\.js[^/]*$/, "") : "js/";
  var THREE_SRC = BASE + "vendor/three.min.js";

  /* ------------------------------------------------------------------ */
  /* Rendering                                                          */
  /* ------------------------------------------------------------------ */

  var threePromise = null;
  function loadThree() {
    if (window.THREE) return Promise.resolve(window.THREE);
    if (threePromise) return threePromise;
    threePromise = new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = THREE_SRC;
      s.async = true;
      s.onload = function () { window.THREE ? resolve(window.THREE) : reject(new Error("three")); };
      s.onerror = function () { reject(new Error("three-load")); };
      document.head.appendChild(s);
    });
    return threePromise;
  }

  function webglOK() {
    try {
      var c = document.createElement("canvas");
      return !!(window.WebGLRenderingContext && (c.getContext("webgl2") || c.getContext("webgl")));
    } catch (e) { return false; }
  }

  /* Crop the middle of the slab photo so frames, labels and the background around it stay out of the stone. */
  function cropTexture(img, opts) {
    var w = img.naturalWidth, h = img.naturalHeight;
    var x0 = 0.14, x1 = 0.86, y0 = 0.16, y1 = 0.84;
    if (opts && opts.pair) { x0 = 0.08; x1 = 0.46; y0 = 0.14; y1 = 0.86; } /* photo of two bookmatched slabs: use the left one */
    var sx = Math.round(w * x0), sy = Math.round(h * y0);
    var sw = Math.round(w * (x1 - x0)), sh = Math.round(h * (y1 - y0));
    var scale = Math.min(1, 1400 / sw);
    var c = document.createElement("canvas");
    c.width = Math.max(16, Math.round(sw * scale));
    c.height = Math.max(16, Math.round(sh * scale));
    c.getContext("2d").drawImage(img, sx, sy, sw, sh, 0, 0, c.width, c.height);
    return c;
  }

  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      var im = new Image();
      im.onload = function () { resolve(im); };
      im.onerror = function () { reject(new Error("img")); };
      im.src = src;
    });
  }

  function buildScene(T, R, tex) {
    var S = new T.Scene();
    S.background = new T.Color(0x14120f);

    var M = function (c, r, m) { return new T.MeshStandardMaterial({ color: c, roughness: r == null ? 0.8 : r, metalness: m || 0 }); };
    var add = function (geo, mat, x, y, z, cs, rs) {
      var o = new T.Mesh(geo, mat); o.position.set(x, y, z);
      o.castShadow = cs !== false; o.receiveShadow = rs !== false; S.add(o); return o;
    };
    var box = function (w, h, d, m, x, y, z, cs, rs) { return add(new T.BoxGeometry(w, h, d), m, x, y, z, cs, rs); };

    var wall = M("#efe9de", 0.92), floor = M("#3d2f24", 0.5), goldM = M("#C9AD72", 0.32, 1), esp = M("#46423d", 0.55);

    /* room */
    box(12.3, 0.1, 12.3, floor, 0, 0.05, -6, false, true);
    box(12.6, 3.6, 0.3, wall, 0, 1.8, -12.15);
    box(0.3, 3.6, 12.3, wall, -6.15, 1.8, -6);
    box(0.3, 3.6, 12.3, wall, 6.15, 1.8, -6);
    box(12.6, 0.32, 12.6, wall, 0, 3.76, -6);

    /* stone: one material per face shape so the veining keeps a believable scale */
    var mk = function (flat) { return new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: flat ? 0.32 : 0.17, clearcoat: flat ? 0.12 : 0.5, clearcoatRoughness: flat ? 0.3 : 0.12 }); };
    var mTop = mk(), mSide = mk(true), mBack = mk(), mSplash = mk(true);
    var faces = [[mTop, 3.5, 1.4], [mSide, 1.4, 0.9], [mBack, 6.1, 0.72], [mSplash, 6, 2.45]];

    /* back run */
    box(8, 0.88, 0.66, esp, 0, 0.44, -11.66);
    box(6.1, 0.05, 0.72, mBack, 0, 0.905, -11.62);
    box(6, 2.45, 0.03, mSplash, 0, 2.16, -11.985, false, true);
    [-3.55, 3.55].forEach(function (x) {
      box(1.1, 3.38, 0.66, esp, x, 1.69, -11.66);
      box(0.03, 1.1, 0.03, goldM, x + (x < 0 ? 0.46 : -0.46), 1.5, -11.31, false, false);
    });
    for (var x = -2.6; x < 2.7; x += 1.3) box(0.5, 0.025, 0.025, goldM, x, 0.78, -11.31, false, false);
    box(4.2, 0.05, 0.28, esp, 0, 2.25, -11.84);
    box(4.2, 0.012, 0.012, goldM, 0, 2.276, -11.7, false, false);
    var strip = new T.Mesh(new T.PlaneGeometry(4, 0.02), new T.MeshBasicMaterial({ color: 0xffcf8a }));
    strip.rotation.x = Math.PI / 2; strip.position.set(0, 2.222, -11.8); S.add(strip);

    /* island */
    box(3.3, 0.86, 1.16, esp, 0, 0.43, -7.5);
    box(3.5, 0.06, 1.4, mTop, 0, 0.89, -7.5);
    [-1.72, 1.72].forEach(function (x) { box(0.06, 0.86, 1.4, mSide, x, 0.43, -7.5); });
    box(1.6, 0.02, 0.02, goldM, 0, 0.7, -6.91, false, false);
    var metal = M("#C9AD72", 0.4, 1), seat = M("#1b1a19", 0.6);
    [-1, 0, 1].forEach(function (x) {
      box(0.035, 0.7, 0.035, metal, x, 0.35, -6.42);
      add(new T.CylinderGeometry(0.2, 0.2, 0.06, 24), seat, x, 0.72, -6.42);
      box(0.01, 0.95, 0.01, metal, x, 2.95, -7.5, false, false);
      var sh = new T.Mesh(new T.CylinderGeometry(0.08, 0.2, 0.22, 24, 1, true), new T.MeshStandardMaterial({ color: 0xC9AD72, metalness: 1, roughness: 0.35, side: T.DoubleSide }));
      sh.position.set(x, 2.42, -7.5); S.add(sh);
      var b = new T.Mesh(new T.SphereGeometry(0.06, 16, 10), new T.MeshBasicMaterial({ color: 0xfff0d0 }));
      b.position.set(x, 2.36, -7.5); S.add(b);
    });

    /* light: soft daylight-white fill so the slab's colour reads true, warm accents from the fixtures */
    S.add(new T.HemisphereLight(0xffffff, 0x7a6a58, 0.5));
    var sun = new T.DirectionalLight(0xfff4e6, 0.45); sun.position.set(-6, 9, 4); S.add(sun);
    var room = new T.PointLight(0xfff3e2, 0.4, 22, 2); room.position.set(0, 3.2, -5); S.add(room);
    [-1, 0, 1].forEach(function (x) { var pl = new T.PointLight(0xffd7a8, 0.35, 4.5, 2); pl.position.set(x, 2.2, -7.5); S.add(pl); });
    var ul = new T.PointLight(0xffc98a, 0.22, 4, 2); ul.position.set(0, 2.1, -11.2); S.add(ul);
    var spot = new T.SpotLight(0xffe2bd, 1.1, 11, Math.PI / 4.4, 0.7, 1.4);
    spot.position.set(0.4, 3.35, -7.2); spot.target.position.set(0, 0.9, -7.5);
    spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.bias = -0.0004;
    S.add(spot); S.add(spot.target);

    /* apply the slab */
    var maxA = R.capabilities.getMaxAnisotropy();
    var base = new T.CanvasTexture(tex);
    faces.forEach(function (f) {
      var m = f[0], fw = f[1], fh = f[2];
      var t = base.clone(); t.needsUpdate = true; t.encoding = T.sRGBEncoding; t.anisotropy = maxA;
      var k = tex.width / tex.height, ru = 1, rv = 1;
      if (fw / fh > k) rv = k * fh / fw; else ru = (fw / fh) / k;
      t.repeat.set(ru, rv); t.offset.set((1 - ru) / 2, (1 - rv) / 2);
      m.map = t; m.needsUpdate = true;
    });
    return S;
  }

  /* Returns a Promise of a JPEG data URL: the kitchen with this slab. */
  function renderKitchen(photoSrc, opts) {
    opts = opts || {};
    var size = opts.size || 1000;
    return Promise.all([loadThree(), loadImage(photoSrc)]).then(function (r) {
      var T = r[0], img = r[1];
      var tex = cropTexture(img, opts);
      var canvas = document.createElement("canvas");
      var R = new T.WebGLRenderer({ canvas: canvas, antialias: true, preserveDrawingBuffer: true });
      try {
        R.setPixelRatio(1); R.setSize(size, size, false);
        R.outputEncoding = T.sRGBEncoding; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.0;
        R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
        var S = buildScene(T, R, tex);
        var cam = new T.PerspectiveCamera(opts.fov || 48, 1, 0.05, 80);
        var p = opts.cam || [1.4, 2.0, -3.0], l = opts.look || [-0.1, 0.85, -8.8];
        cam.position.set(p[0], p[1], p[2]); cam.lookAt(l[0], l[1], l[2]);
        R.render(S, cam); R.render(S, cam);
        return canvas.toDataURL("image/jpeg", 0.9);
      } finally {
        R.dispose();
        try { R.forceContextLoss(); } catch (e) {}
      }
    });
  }

  window.STKitchen = { render: renderKitchen, webgl: webglOK };

  /* ------------------------------------------------------------------ */
  /* Carousel on the product page                                       */
  /* ------------------------------------------------------------------ */

  function init() {
    var host = document.querySelector("[data-kitchen-preview]");
    if (!host) return;
    var root = host.querySelector("[data-slab-carousel]");
    if (!root) return;

    var slides;
    try { slides = JSON.parse(host.getAttribute("data-slides") || "[]"); } catch (e) { slides = []; }
    if (!slides.length) return;

    var viewport = root.querySelector(".slab-carousel-viewport");
    var image = root.querySelector(".slab-carousel-image");
    var count = root.querySelector(".slab-carousel-count");
    var prev = root.querySelector(".slab-carousel-btn--prev");
    var next = root.querySelector(".slab-carousel-btn--next");
    var controls = root.querySelector(".slab-carousel-controls");
    var title = (document.querySelector(".slab-detail-title") || {}).textContent || "this slab";
    var pair = /bookmatch|pair of/i.test(slides[0].alt || "");

    var index = 0, state = "idle", kitchenURL = "";
    var note = document.createElement("p");
    note.className = "kitchen-note";
    note.hidden = true;
    note.textContent = "Digital 3D visualization of " + title.replace(/\s+(engineered\s+)?(quartz|granite|marble|quartzite|porcelain|sintered stone|natural stone|travertine|onyx|gemstone)?\s*slab$/i, "") + " on a sample kitchen. Colour and veining vary from slab to slab.";
    viewport.insertAdjacentElement("afterend", note);

    var wait = document.createElement("div");
    wait.className = "kitchen-wait";
    wait.hidden = true;
    wait.innerHTML = '<span class="kitchen-spinner" aria-hidden="true"></span><span>Preparing your kitchen preview…</span>';
    viewport.appendChild(wait);

    function total() { return slides.length + (state === "failed" ? 0 : 1); }
    function show(i) {
      var n = total();
      index = (i + n) % n;
      var isK = index === slides.length;
      viewport.classList.toggle("is-kitchen", isK);
      note.hidden = !isK;
      if (isK) {
        if (state === "done") { image.src = kitchenURL; image.alt = "3D kitchen preview with " + title + " on the island, backsplash and counters"; wait.hidden = true; }
        else { start(true); wait.hidden = false; }
      } else {
        wait.hidden = true; image.src = slides[index].src; image.alt = slides[index].alt || "";
      }
      count.textContent = (index + 1) + " / " + n;
    }

    function fail() {
      state = "failed";
      if (index === slides.length) show(0);
      if (slides.length < 2) controls.style.display = "none"; else count.textContent = (index + 1) + " / " + slides.length;
      note.hidden = true; wait.hidden = true;
    }

    function start(userAsked) {
      if (state !== "idle") return;
      state = "busy";
      renderKitchen(slides[0].src, { pair: pair }).then(function (url) {
        kitchenURL = url; state = "done";
        if (index === slides.length) show(index);
      }).catch(function () { fail(); });
    }

    if (!webglOK()) {
      state = "failed";
      if (slides.length < 2) controls.style.display = "none";
    }
    count.textContent = "1 / " + total();
    controls.classList.add("is-on");
    prev.addEventListener("click", function () { show(index - 1); });
    next.addEventListener("click", function () { show(index + 1); });
    root.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { show(index - 1); e.preventDefault(); }
      if (e.key === "ArrowRight") { show(index + 1); e.preventDefault(); }
    });

    /* Start rendering in the background when the picture is on screen and the browser is idle (not on slow or data-saving connections). */
    var c = navigator.connection || {};
    var lean = c.saveData || /(^|-)2g$/.test(c.effectiveType || "") || (navigator.deviceMemory && navigator.deviceMemory <= 2);
    if (state === "idle" && !lean && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (en) {
        if (!en.some(function (x) { return x.isIntersecting; })) return;
        io.disconnect();
        (window.requestIdleCallback || function (f) { setTimeout(f, 1200); })(function () { start(false); }, { timeout: 3000 });
      }, { rootMargin: "200px" });
      io.observe(host);
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
