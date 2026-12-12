/* Light / dark theme switch. Dark (midnight and gold) is the default; the choice is remembered on this device. */
(function () {
  var KEY = "st-theme", root = document.documentElement;
  var SUN = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6"/></svg>';
  var MOON = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.2A8 8 0 0 1 9.8 4a8 8 0 1 0 10.2 10.2Z"/></svg>';
  function cur() { return root.getAttribute("data-theme") === "light" ? "light" : "dark"; }
  function apply(t) {
    if (t === "light") root.setAttribute("data-theme", "light"); else root.removeAttribute("data-theme");
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", t === "light" ? "#FAF9F6" : "#080909");
  }
  function build() {
    var host = document.querySelector(".header-inner") || document.querySelector(".hbar");
    if (!host || host.querySelector(".theme-toggle")) return;
    var b = document.createElement("button");
    b.type = "button"; b.className = "theme-toggle";
    function sync() {
      var light = cur() === "light";
      b.innerHTML = light ? MOON : SUN;
      b.setAttribute("aria-label", light ? "Switch to dark theme" : "Switch to light theme");
      b.setAttribute("title", light ? "Dark theme" : "Light theme");
    }
    b.addEventListener("click", function () {
      var next = cur() === "light" ? "dark" : "light";
      apply(next);
      try { localStorage.setItem(KEY, next); } catch (e) {}
      sync();
    });
    var anchor = host.querySelector(".nav-toggle, #mb");
    if (anchor && host.classList.contains("hbar")) host.insertBefore(b, anchor);
    else host.appendChild(b);
    sync();
    apply(cur());
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", build); else build();
})();
