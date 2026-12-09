// Sinks catalogue: click a finish swatch to preview that finish on the card.
// Images follow the pattern images/sinks/<number>.png (stainless) and
// images/sinks/<number>-gold.png / -black.png for other finishes.
(function () {
  var LABELS = { gold: "Gold finish", silver: "Stainless steel", black: "Black finish", white: "White", brown: "Brown" };

  function finishOf(el) {
    var m = el.className.match(/sink-finish-swatch--([a-z]+)/);
    return m ? m[1] : "";
  }

  function init() {
    document.querySelectorAll(".sink-slab-card").forEach(function (card) {
      var img = card.querySelector(".sink-slab-thumb");
      var box = card.querySelector(".sink-finish-swatches");
      if (!img || !box) return;
      var spans = box.querySelectorAll(".sink-finish-swatch");
      if (spans.length < 2) return;

      var m = img.getAttribute("src").match(/^(.*\/)(\d+)(?:-(gold|black))?\.(png|jpe?g|webp)$/i);
      if (!m) return;
      var dir = m[1], num = m[2], ext = m[4];
      var current = m[3] || "silver";

      function srcFor(finish, altExt) {
        var e = altExt ? (ext.toLowerCase() === "png" ? "jpg" : "png") : ext;
        return dir + num + (finish === "silver" ? "" : "-" + finish) + "." + e;
      }

      box.setAttribute("data-catalogue-swatches", "");
      var buttons = [];
      spans.forEach(function (span) {
        var finish = finishOf(span);
        if (["gold", "silver", "black"].indexOf(finish) === -1) return;
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = span.className;
        btn.title = span.title || LABELS[finish] || finish;
        btn.setAttribute("aria-label", "Show " + (LABELS[finish] || finish));
        btn.dataset.finish = finish;
        span.parentNode.replaceChild(btn, span);
        buttons.push(btn);
      });

      function mark(finish) {
        buttons.forEach(function (b) {
          var on = b.dataset.finish === finish;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
      }

      buttons.forEach(function (btn) {
        btn.addEventListener("click", function (e) {
          e.preventDefault();
          var finish = btn.dataset.finish;
          var previous = img.getAttribute("src");
          var test = new Image();
          test.onload = function () {
            img.setAttribute("src", test.src);
            img.alt = "#" + num + " — " + (LABELS[finish] || finish).toLowerCase();
            mark(finish);
          };
          var triedAlt = false;
          test.onerror = function () {
            if (!triedAlt) { triedAlt = true; test.src = srcFor(finish, true); return; }
            img.setAttribute("src", previous);
          };
          test.src = srcFor(finish);
        });
      });

      mark(current);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
