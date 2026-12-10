// Sinks catalogue: material tabs plus colour and bowl filters.
(function () {
  function init() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll(".sink-category-tab"));
    var sections = Array.prototype.slice.call(document.querySelectorAll(".sink-category[data-material-section]"));
    var colourSel = document.getElementById("sink-colour");
    var bowlSel = document.getElementById("sink-type");
    var results = document.getElementById("sink-filter-results");
    if (!tabs.length || !sections.length) return;

    var active = (tabs.filter(function (t) { return t.classList.contains("is-active"); })[0] || tabs[0]).dataset.material;

    function emptyMsg(section) {
      var msg = section.querySelector(".sink-category-empty-msg");
      if (!msg) {
        msg = document.createElement("p");
        msg.className = "sink-category-empty-msg";
        msg.textContent = "No sinks match these filters. Try another colour or bowl type.";
        section.appendChild(msg);
      }
      return msg;
    }

    function apply() {
      var colour = colourSel ? colourSel.value : "";
      var bowls = bowlSel ? bowlSel.value : "";
      var shown = 0;

      tabs.forEach(function (t) {
        var on = t.dataset.material === active;
        t.classList.toggle("is-active", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
      });

      sections.forEach(function (section) {
        var on = section.dataset.materialSection === active;
        section.classList.toggle("is-material-active", on);
        section.hidden = !on;
        if (!on) return;
        var count = 0;
        section.querySelectorAll(".sink-slab-card").forEach(function (card) {
          var finishes = (card.dataset.finishes || "").split(/\s+/);
          var ok = (!colour || finishes.indexOf(colour) !== -1) &&
                   (!bowls || card.dataset.bowls === bowls);
          card.classList.toggle("is-hidden", !ok);
          if (ok) count++;
        });
        emptyMsg(section).hidden = count > 0;
        shown += count;
      });

      if (results) {
        results.textContent = shown === 1 ? "Showing 1 sink" : "Showing " + shown + " sinks";
      }
    }

    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        active = t.dataset.material;
        apply();
      });
    });
    if (colourSel) colourSel.addEventListener("change", apply);
    if (bowlSel) bowlSel.addEventListener("change", apply);

    // Open a tab from the URL hash, e.g. sinks.html#granite or #granite-sinks
    var hash = (location.hash || "").replace("#", "").replace(/-sinks$/, "");
    tabs.forEach(function (t) { if (t.dataset.material === hash) active = hash; });

    apply();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
