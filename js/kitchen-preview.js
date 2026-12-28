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

  /* Tile floors: lay the tile photo out as a real tile layout (grout lines, true tile size, running bond for long tiles). */
  function floorCanvas(img, o) {
    var tw = o.tile[0], th = o.tile[1];                         /* metres, tw >= th */
    var w = img.naturalWidth, h = img.naturalHeight, mg = o.mosaic ? 0.05 : 0.03;
    var sx = Math.round(w * mg), sy = Math.round(h * mg), sw = w - 2 * sx, sh = h - 2 * sy;
    var a = document.createElement("canvas"); a.width = a.height = 8;
    var ag = a.getContext("2d"); ag.drawImage(img, sx, sy, sw, sh, 0, 0, 8, 8);
    var d = ag.getImageData(0, 0, 8, 8).data, r = 0, g = 0, b = 0, i;
    for (i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; }
    r /= 64; g /= 64; b /= 64;
    var lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
    var grout = lum > 0.55
      ? "rgb(" + Math.round(r * 0.72) + "," + Math.round(g * 0.72) + "," + Math.round(b * 0.72) + ")"
      : "rgb(" + Math.min(255, Math.round(r * 1.25 + 34)) + "," + Math.min(255, Math.round(g * 1.25 + 34)) + "," + Math.min(255, Math.round(b * 1.25 + 34)) + ")";

    var ppm = Math.max(400, 56 / th); if (tw * ppm > 760) ppm = 760 / tw;
    var cw = Math.max(8, Math.round(tw * ppm)), ch = Math.max(8, Math.round(th * ppm));
    var ratio = tw / th, shift = o.mosaic ? 0 : (ratio >= 2.9 ? 1 / 3 : ratio >= 1.8 ? 0.5 : 0);
    var cols = Math.max(2, Math.ceil(2.4 / tw)), rows = Math.max(2, Math.ceil(2.4 / th));
    while (cols * cw > 2048 && cols > 1) cols--;
    while (rows * ch > 2048 && rows > 1) rows--;
    if (shift && rows % 2) rows++;
    var gap = o.mosaic ? 1 : Math.max(2, Math.round(0.004 * ppm));
    var canRot = ratio < 1.15 && !o.wood;

    var cv = document.createElement("canvas"); cv.width = cols * cw; cv.height = rows * ch;
    var c2 = cv.getContext("2d"); c2.fillStyle = grout; c2.fillRect(0, 0, cv.width, cv.height);
    var seed = 11; function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
    function put(x, y, k) {
      c2.save();
      c2.beginPath(); c2.rect(x + gap / 2, y + gap / 2, cw - gap, ch - gap); c2.clip();
      c2.translate(x + cw / 2, y + ch / 2);
      if (canRot) c2.rotate([0, Math.PI / 2, Math.PI, -Math.PI / 2][k]);
      else c2.scale((k === 1 || k === 2) ? -1 : 1, k >= 2 ? -1 : 1);
      var sc = Math.max(cw / sw, ch / sh);
      c2.drawImage(img, sx, sy, sw, sh, -sw * sc / 2, -sh * sc / 2, sw * sc, sh * sc);
      c2.restore();
    }
    for (var rr = 0; rr < rows; rr++) {
      var off = (rr % 2) * shift * cw;
      for (var cc = 0; cc < cols; cc++) {
        var k = Math.floor(rnd() * 4), x = cc * cw + off;
        put(x, rr * ch, k);
        if (x + cw > cv.width) put(x - cv.width, rr * ch, k);
      }
    }
    /* power-of-two size, so repeating works on every GPU */
    function pot(n) { var p = 64; while (p < n && p < 2048) p *= 2; return p; }
    var out = document.createElement("canvas"); out.width = pot(cv.width); out.height = pot(cv.height);
    out.getContext("2d").drawImage(cv, 0, 0, out.width, out.height);
    return { canvas: out, spanW: cols * cw / ppm, spanH: rows * ch / ppm };
  }

  function buildScene(T, R, tex, opts, img) {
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
    S.userData.ceil = box(12.6, 0.32, 12.6, wall, 0, 3.76, -6);     /* hidden when the camera rises above it, so the room can be seen from overhead */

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

    var maxA = R.capabilities.getMaxAnisotropy();
    if (opts && opts.floor) {
      /* tile floor: plain pale stone on the counters, so the tile is what you look at */
      faces.forEach(function (f) { f[0].color.set(0xe7e2d9); f[0].roughness = 0.3; f[0].needsUpdate = true; });
      var fc = floorCanvas(img, opts);
      var ft = new T.CanvasTexture(fc.canvas);
      ft.wrapS = ft.wrapT = T.RepeatWrapping; ft.encoding = T.sRGBEncoding; ft.anisotropy = maxA;
      ft.repeat.set(12.3 / fc.spanW, 12.3 / fc.spanH);
      var fm = new T.MeshPhysicalMaterial({ map: ft, roughness: opts.gloss ? 0.22 : 0.62, clearcoat: opts.gloss ? 0.35 : 0, clearcoatRoughness: 0.2 });
      var fl = new T.Mesh(new T.PlaneGeometry(12.3, 12.3), fm);
      fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0.102, -6); fl.receiveShadow = true; S.add(fl);
      return S;
    }
    /* apply the slab */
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

  /*
   * A live kitchen with this slab. Drag to orbit, pinch or buttons or +/- keys to zoom, arrow keys to turn.
   * It draws only while it is on screen and moving, so it costs nothing when idle.
   */
  function createKitchen(photoSrc, opts) {
    opts = opts || {};
    return Promise.all([loadThree(), loadImage(photoSrc)]).then(function (r) {
      var T = r[0], tex = opts.floor ? null : cropTexture(r[1], opts);
      var canvas = document.createElement("canvas");
      var R = new T.WebGLRenderer({ canvas: canvas, antialias: true });
      R.outputEncoding = T.sRGBEncoding; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.0;
      R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
      var S = buildScene(T, R, tex, opts, r[1]);
      var cam = new T.PerspectiveCamera(48, 1, 0.05, 80);
      var TGT = opts.floor ? new T.Vector3(0, 0.3, -7.6) : new T.Vector3(0, 0.9, -8.3);
      var HOME = opts.floor ? { az: 0.24, el: 0.52, r: 6.4 } : { az: 0.26, el: 0.2, r: 5.6 };
      var v = { az: HOME.az, el: HOME.el, r: HOME.r };
      var api = { canvas: canvas, poster: "", lost: false, onuse: null, onlost: null };
      var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
      var active = false, loopOn = false, dragging = false, swaying = !reduce, swayStart = 0, swayAz = 0, vAz = 0, vEl = 0, last = null, used = false, dirty = true;
      var W = 600, H = 600;

      function clamp(x, lo, hi) { return Math.max(lo, Math.min(hi, x)); }
      function place() {
        v.az = clamp(v.az, -1.15, 1.15); v.el = clamp(v.el, 0.03, 1.12); v.r = clamp(v.r, 2.6, 7.2);
        var az = v.az + swayAz, ce = Math.cos(v.el);
        cam.position.set(
          clamp(TGT.x + v.r * Math.sin(az) * ce, -5.6, 5.6),
          clamp(TGT.y + v.r * Math.sin(v.el), 0.5, 6.4),
          clamp(TGT.z + v.r * Math.cos(az) * ce, -11.2, 0.8));
        if (S.userData.ceil) S.userData.ceil.visible = cam.position.y < 3.45;
        cam.lookAt(TGT);
      }
      function draw() { place(); R.render(S, cam); dirty = false; }
      function setSize(w, h) {
        W = Math.max(2, Math.round(w)); H = Math.max(2, Math.round(h));
        R.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
        R.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); dirty = true;
        if (active) wake();
      }
      function use() { if (!used) { used = true; swaying = false; if (api.onuse) api.onuse(); } swaying = false; }
      function tick(now) {
        loopOn = false;
        if (!active) return;
        var more = false;
        if (swaying) {
          if (!swayStart) swayStart = now;
          var t = (now - swayStart) / 1000;
          if (t > 9) { swaying = false; swayAz = 0; }
          else { swayAz = 0.15 * Math.sin(t * 0.95) * Math.min(1, t / 1.2) * Math.min(1, (9 - t) / 1.5); more = true; }
        } else if (swayAz) { swayAz = 0; }
        if (!dragging && (Math.abs(vAz) > 0.0004 || Math.abs(vEl) > 0.0004)) { v.az += vAz; v.el += vEl; vAz *= 0.92; vEl *= 0.92; more = true; }
        draw();
        if (more || dragging) wake();
      }
      function wake() { if (!loopOn && active) { loopOn = true; requestAnimationFrame(tick); } }

      /* One finger or the mouse turns the view; two fingers pinch to zoom; a trackpad pinch or Ctrl + wheel zooms too. */
      var pts = {}, pinch = null;
      function pcount() { var n = 0; for (var id in pts) n++; return n; }
      function two() { var a = [], id; for (id in pts) a.push(pts[id]); return a.length > 1 ? a : null; }
      function gap() { var a = two(); return a ? Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) : 0; }
      canvas.addEventListener("pointerdown", function (e) {
        pts[e.pointerId] = { x: e.clientX, y: e.clientY };
        vAz = vEl = 0; use();
        try { canvas.setPointerCapture(e.pointerId); } catch (x) {}
        if (pcount() >= 2) { dragging = false; pinch = { d: Math.max(gap(), 1), r: v.r }; }
        else { dragging = true; last = { x: e.clientX, y: e.clientY }; canvas.style.cursor = "grabbing"; }
        wake();
      });
      canvas.addEventListener("pointermove", function (e) {
        if (!pts[e.pointerId]) return;
        pts[e.pointerId] = { x: e.clientX, y: e.clientY };
        if (pinch && two()) { v.r = pinch.r * pinch.d / Math.max(gap(), 1); dirty = true; wake(); return; }
        if (!dragging) return;
        var dx = e.clientX - last.x, dy = e.clientY - last.y; last = { x: e.clientX, y: e.clientY };
        var daz = -dx * 0.0065, del = dy * 0.0055;      /* any direction, finger or mouse */
        v.az += daz; v.el += del; vAz = daz; vEl = del; dirty = true; wake();
      });
      var end = function (e) {
        delete pts[e.pointerId];
        var n = pcount();
        if (n < 2) pinch = null;
        if (n === 1) { var id; for (id in pts) { last = { x: pts[id].x, y: pts[id].y }; } dragging = true; vAz = vEl = 0; }
        else { dragging = false; canvas.style.cursor = ""; }
        wake();
      };
      canvas.addEventListener("pointerup", end); canvas.addEventListener("pointercancel", end);
      /* keep the browser from taking a two-finger gesture for itself (page zoom or scroll) */
      canvas.addEventListener("touchstart", function (e) { if (e.touches.length > 1 && e.cancelable) e.preventDefault(); }, { passive: false });
      canvas.addEventListener("touchmove", function (e) { if (e.touches.length > 1 && e.cancelable) e.preventDefault(); }, { passive: false });
      canvas.addEventListener("gesturestart", function (e) { e.preventDefault(); });
      canvas.addEventListener("wheel", function (e) {
        if (!e.ctrlKey) return;
        e.preventDefault(); v.r *= Math.exp(clamp(e.deltaY, -60, 60) * 0.01); use(); dirty = true; wake();
      }, { passive: false });
      canvas.addEventListener("keydown", function (e) {
        var k = e.key, hit = true;
        if (k === "ArrowLeft") v.az -= 0.09; else if (k === "ArrowRight") v.az += 0.09;
        else if (k === "ArrowUp") v.el += 0.05; else if (k === "ArrowDown") v.el -= 0.05;
        else if (k === "+" || k === "=") v.r *= 0.9; else if (k === "-" || k === "_") v.r *= 1.1;
        else if (k === "0" || k === "Home") { v.az = HOME.az; v.el = HOME.el; v.r = HOME.r; }
        else hit = false;
        if (hit) { e.preventDefault(); use(); dirty = true; wake(); }
      });
      canvas.addEventListener("webglcontextlost", function (e) { e.preventDefault(); api.lost = true; if (api.onlost) api.onlost(); });

      api.setSize = setSize;
      api.setActive = function (on) { active = !!on; if (active) { dirty = true; wake(); } };
      api.zoom = function (f) { v.r *= f; use(); dirty = true; wake(); };
      api.reset = function () { v.az = HOME.az; v.el = HOME.el; v.r = HOME.r; vAz = vEl = 0; use(); dirty = true; wake(); };

      setSize(600, 600);
      draw();
      api.poster = canvas.toDataURL("image/jpeg", 0.9);   /* still copy, used only if the GPU context is ever lost */
      return api;
    });
  }

  /* Still JPEG of the home view (used by tests and as a fallback). */
  function renderKitchen(photoSrc, opts) {
    return createKitchen(photoSrc, opts).then(function (k) { var u = k.poster; k.setActive(false); try { k.canvas.getContext("webgl2") || 0; } catch (e) {} return u; });
  }

  window.STKitchen = { render: renderKitchen, create: createKitchen, webgl: webglOK };

  /* ------------------------------------------------------------------ */
  /* Carousel on the product page                                       */
  /* ------------------------------------------------------------------ */

  /* Tile pages: read the tile size, finish and look from the spec table, so the floor is laid out true to size. */
  function tileOptions(title, alt) {
    var spec = {};
    Array.prototype.forEach.call(document.querySelectorAll("th"), function (th) {
      var td = th.nextElementSibling;
      if (td) spec[th.textContent.trim().toLowerCase()] = td.textContent.trim();
    });
    var label = "", text = "";
    ["tile sizes", "tile size", "mosaic sizes", "mosaic size", "piece size", "sizes", "size"].some(function (k) {
      if (spec[k]) { label = k; text = spec[k]; return true; } return false;
    });
    var fmt = (spec["format"] || "").toLowerCase();
    var mosaic = fmt === "mosaic" || /mosaic|piece/.test(label) || /mosaic/i.test(title);
    var wood = /wood|timber|oak|walnut|teak|plank/i.test(title + " " + alt);
    var unit = /\bmm\b/i.test(text) ? 0.001 : /\bcm\b/i.test(text) ? 0.01 : 0.0254;
    var sizes = [], re = /(\d+(?:\.\d+)?)\s*(?:"|″|”|in\b|mm\b|cm\b)?\s*[×xX]\s*(\d+(?:\.\d+)?)/g, m;
    while ((m = re.exec(text))) {
      var a = parseFloat(m[1]) * unit, b = parseFloat(m[2]) * unit;
      sizes.push([Math.max(a, b), Math.min(a, b)]);
    }
    var tile;
    if (mosaic) tile = [0.3048, 0.3048];                       /* a mosaic sheet */
    else if (sizes.length) {
      tile = sizes[0];
      for (var i = 0; i < sizes.length; i++) if (sizes[i][1] >= 0.2) { tile = sizes[i]; break; }
    } else tile = wood ? [1.2, 0.2] : [0.61, 0.61];
    var finish = (spec["finish"] || "") + " " + title;
    return { floor: true, tile: tile, mosaic: mosaic, wood: wood, gloss: /polish|gloss|lappato|lapped/i.test(finish) && !/matte/i.test(spec["finish"] || "") };
  }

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
    var title = ((document.querySelector(".slab-detail-title") || {}).textContent || "this slab").trim();
    var floorMode = host.getAttribute("data-kitchen-mode") === "floor";
    var short = title.replace(/\s+(engineered\s+)?(quartz|granite|marble|quartzite|porcelain|sintered stone|natural stone|travertine|onyx|gemstone)?\s*(slab|tile|mosaic)s?$/i, "");
    var pair = /bookmatch|pair of/i.test(slides[0].alt || "");
    var coarse = window.matchMedia && matchMedia("(pointer: coarse)").matches;

    var index = 0, state = "idle", kitchen = null, inView = true;

    var note = document.createElement("p");
    note.className = "kitchen-note";
    note.hidden = true;
    note.textContent = floorMode
      ? "Digital 3D visualization of " + short + " on a sample kitchen floor. " + (coarse ? "Drag your finger in any direction to look around, and pinch to zoom." : "Drag to look around.") + " Colour and pattern vary from batch to batch."
      : "Digital 3D visualization of " + short + " on a sample kitchen. " + (coarse ? "Drag your finger in any direction to look around, and pinch to zoom." : "Drag to look around.") + " Colour and veining vary from slab to slab.";
    viewport.insertAdjacentElement("afterend", note);

    var wait = document.createElement("div");
    wait.className = "kitchen-wait";
    wait.hidden = true;
    wait.innerHTML = '<span class="kitchen-spinner" aria-hidden="true"></span><span>Preparing your kitchen preview…</span>';
    viewport.appendChild(wait);

    var ui = document.createElement("div");
    ui.className = "kitchen-ui";
    ui.hidden = true;
    ui.innerHTML = '<button type="button" class="kitchen-btn" data-k="in" aria-label="Zoom in">+</button>' +
                   '<button type="button" class="kitchen-btn" data-k="out" aria-label="Zoom out">&minus;</button>' +
                   '<button type="button" class="kitchen-btn kitchen-btn--text" data-k="reset" aria-label="Reset view">Reset</button>';
    viewport.appendChild(ui);
    ui.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || !kitchen) return;
      var k = b.getAttribute("data-k");
      if (k === "in") kitchen.zoom(0.85); else if (k === "out") kitchen.zoom(1.18); else kitchen.reset();
    });

    var hint = document.createElement("div");
    hint.className = "kitchen-hint";
    hint.hidden = true;
    hint.textContent = coarse ? "Drag any way to look around, pinch to zoom" : "Drag to look around";
    viewport.appendChild(hint);

    function total() { return slides.length + (state === "failed" ? 0 : 1); }
    function onKitchen() { return index === slides.length; }
    function live() { return !!kitchen && !kitchen.lost; }

    function sync() {
      var isK = onKitchen();
      viewport.classList.toggle("is-kitchen", isK && state === "done");
      viewport.classList.toggle("is-poster", !!kitchen && kitchen.lost);
      note.hidden = !(isK && state === "done");
      ui.hidden = !(isK && live());
      hint.hidden = !(isK && live() && !kitchen.used);
      if (kitchen) kitchen.setActive(isK && live() && inView && !document.hidden);
      wait.hidden = !(isK && state === "busy");
    }

    /* The right-sized copies (srcset) belong to the first photo only. */
    var small = image.getAttribute("srcset");
    function photo(i) {
      if (small && i === 0) image.setAttribute("srcset", small); else image.removeAttribute("srcset");
      image.src = slides[i].src; image.alt = slides[i].alt || "";
    }

    function show(i) {
      var n = total();
      index = (i + n) % n;
      if (onKitchen()) {
        if (state === "idle") start();
        if (state === "done") {
          image.removeAttribute("srcset"); image.src = kitchen.poster; image.alt = floorMode ? "3D kitchen preview with " + title + " on the floor" : "3D kitchen preview with " + title + " on the island, backsplash and counters";
          if (kitchen.canvas.parentNode !== viewport) mount();
          kitchen.setSize(viewport.clientWidth, viewport.clientHeight);
        }
      } else {
        photo(index);
      }
      count.textContent = (index + 1) + " / " + n;
      sync();
    }

    function mount() {
      var c = kitchen.canvas;
      c.className = "kitchen-canvas";
      c.tabIndex = 0;
      c.setAttribute("role", "img");
      c.setAttribute("aria-label", "Interactive 3D kitchen with " + title + (floorMode ? " on the floor" : "") + ". Drag, or use the arrow keys, to look around. Pinch, or use plus and minus, to zoom.");
      viewport.insertBefore(c, wait);
      kitchen.onuse = function () { kitchen.used = true; hint.hidden = true; };
      kitchen.onlost = function () { sync(); };
      if (window.ResizeObserver) new ResizeObserver(function () { if (kitchen) kitchen.setSize(viewport.clientWidth, viewport.clientHeight); }).observe(viewport);
    }

    function fail() {
      state = "failed";
      if (onKitchen()) index = 0;
      if (slides.length < 2) controls.style.display = "none";
      photo(0);
      count.textContent = (index + 1) + " / " + total();
      sync();
    }

    function start() {
      if (state !== "idle") return;
      state = "busy";
      var kopts = floorMode ? tileOptions(title, slides[0].alt || "") : { pair: pair };
      createKitchen(slides[0].src, kopts).then(function (k) {
        kitchen = k; kitchen.used = false; state = "done";
        mount();
        if (onKitchen()) show(index); else sync();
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
    document.addEventListener("visibilitychange", sync);

    /* Build the scene in the background once the picture is on screen and the browser is idle (not on phones, or slow or data-saving connections). */
    var c = navigator.connection || {};
    var phone = !!(window.matchMedia && window.matchMedia("(max-width: 820px)").matches);   // on phones the 3D scene (about 600 KB of script) is built only when the visitor opens the kitchen slide
    var lean = phone || c.saveData || /(^|-)2g$/.test(c.effectiveType || "") || (navigator.deviceMemory && navigator.deviceMemory <= 2);
    if ("IntersectionObserver" in window) {
      var seen = false;
      new IntersectionObserver(function (en) {
        inView = en.some(function (x) { return x.isIntersecting; });
        if (inView && !seen && state === "idle" && !lean) {
          seen = true;
          (window.requestIdleCallback || function (f) { setTimeout(f, 1200); })(start, { timeout: 3000 });
        }
        sync();
      }, { rootMargin: "200px" }).observe(host);
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
