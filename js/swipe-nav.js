/*
 * Swipe from a screen edge to move between pages on a phone, for viewers that do not have the gesture themselves
 * (in-app browsers, or the site shown inside an app or preview frame):
 *   - finger from the LEFT edge, moving right  -> back one page
 *   - finger from the RIGHT edge, moving left  -> forward one page
 * Safari and Chrome already have this swipe and take the touch over, so it is never done twice; on other
 * desktop/Android browsers this file stays off. It never starts on the 3D views, form fields or sideways-scrolling
 * strips, and it ignores mostly-vertical drags, slow drags and pinch-zoomed pages.
 */
(function () {
  "use strict";
  if (window.__stSwipeNav) return;
  window.__stSwipeNav = true;
  if (!(("ontouchstart" in window) || (navigator.maxTouchPoints > 0))) return;
  var framed = false;
  try { framed = window.top !== window.self; } catch (e) { framed = true; }
  // iPhone/iPad: Safari and Chrome cancel the touch when their own edge swipe starts (so this never fires twice),
  // while in-app browsers have no swipe at all and need this. Other browsers (desktop Chrome, Android) have their own.
  var ua = navigator.userAgent || "";
  var ios = /iP(hone|ad|od)/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  if (!framed && !ios && !window.__stSwipeForce) return;

  var EDGE = 26;        // px from the screen edge where a swipe may start
  var MIN_DX = 90;      // px of sideways travel needed
  var MAX_MS = 1000;    // slower than this is a drag, not a swipe
  var startX = 0, startY = 0, startT = 0, side = 0, live = false, busy = false;
  var hints = {};

  function sameSiteReferrer() {
    try { return !!document.referrer && new URL(document.referrer).origin === window.location.origin; }
    catch (e) { return false; }
  }

  function hintFor(which) {
    if (hints[which]) return hints[which];
    var el = document.createElement("div");
    el.className = "swipe-hint swipe-hint--" + which;
    el.setAttribute("aria-hidden", "true");
    el.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" ' +
      'stroke-linecap="round" stroke-linejoin="round"><path d="' + (which === "left" ? "M15 5l-7 7 7 7" : "M9 5l7 7-7 7") + '"/></svg>';
    (document.body || document.documentElement).appendChild(el);
    hints[which] = el;
    return el;
  }

  function showHint(which, progress) {
    var el = hintFor(which);
    el.style.setProperty("--p", String(Math.max(0, Math.min(1, progress))));
    el.classList.toggle("is-on", progress > 0.15);
  }

  function hideHints() {
    for (var k in hints) { if (hints.hasOwnProperty(k)) hints[k].classList.remove("is-on"); }
  }

  // true when a sideways-scrolling element under the finger could still scroll the way the finger is going
  function scrollsSideways(el, towardsLeft) {
    for (var n = el; n && n !== document.documentElement; n = n.parentElement) {
      if (n.scrollWidth <= n.clientWidth + 1) continue;
      var ox = window.getComputedStyle(n).overflowX;
      if (ox !== "auto" && ox !== "scroll") continue;
      if (towardsLeft ? n.scrollLeft > 0 : n.scrollLeft + n.clientWidth < n.scrollWidth - 1) return true;
    }
    return false;
  }

  document.addEventListener("touchstart", function (e) {
    live = false;
    if (busy || e.touches.length !== 1) return;
    if (window.visualViewport && window.visualViewport.scale > 1.02) return;   // pinch-zoomed: the edge is not the page edge
    var t = e.touches[0];
    var w = window.innerWidth;
    if (t.clientX <= EDGE) side = -1;
    else if (t.clientX >= w - EDGE) side = 1;
    else return;
    var target = e.target;
    if (target && target.closest && target.closest("canvas, input, textarea, select, [contenteditable], [data-no-swipe]")) return;
    if (target && scrollsSideways(target, side === -1)) return;
    startX = t.clientX; startY = t.clientY; startT = Date.now();
    live = true;
  }, { passive: true });

  document.addEventListener("touchmove", function (e) {
    if (!live) return;
    var t = e.touches[0];
    var dx = t.clientX - startX, dy = t.clientY - startY;
    if (Math.abs(dy) > Math.abs(dx) * 0.8 && Math.abs(dy) > 14) { live = false; hideHints(); return; }
    var wanted = side === -1 ? dx : -dx;    // positive when moving in the direction that navigates
    if (wanted > 0) showHint(side === -1 ? "left" : "right", wanted / MIN_DX);
    else hideHints();
  }, { passive: true });

  document.addEventListener("touchcancel", function () { live = false; hideHints(); }, { passive: true });
  // a page restored from the back/forward cache comes back with its old state: start clean
  window.addEventListener("pageshow", function () { busy = false; live = false; hideHints(); });

  document.addEventListener("touchend", function (e) {
    if (!live) return;
    live = false;
    hideHints();
    var t = e.changedTouches[0];
    var dx = t.clientX - startX, dy = t.clientY - startY;
    if (Date.now() - startT > MAX_MS) return;
    if (Math.abs(dx) < MIN_DX || Math.abs(dy) > Math.abs(dx) * 0.6) return;
    if (side === -1 && dx > 0) {
      if (!sameSiteReferrer()) return;      // first page of the visit: leave it to the browser
      busy = true; window.history.back();
    } else if (side === 1 && dx < 0) {
      busy = true; window.history.forward();
    } else return;
    window.setTimeout(function () { busy = false; }, 600);
  }, { passive: true });
})();
