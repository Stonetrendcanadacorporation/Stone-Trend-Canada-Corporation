// Sinks catalogue: click a finish swatch to preview that finish on the card.
// Each card image lists its finish photos in data-src-<finish> / data-alt-<finish>
// attributes. Older markup without them falls back to the original pattern
// images/sinks/<number>.png (stainless) and <number>-gold.png / -black.png.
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

      var smallSet = img.getAttribute("srcset"), smallFor = img.getAttribute("src");   // the right-sized copies belong to the first photo only
      var explicit = {};
      ["gold", "silver", "black"].forEach(function (f) {
        var src = img.getAttribute("data-src-" + f);
        if (src) explicit[f] = { src: src, alt: img.getAttribute("data-alt-" + f) || "" };
      });
      var hasExplicit = Object.keys(explicit).length > 0;

      var m = img.getAttribute("src").match(/^(.*\/)(\d+)(?:-(gold|black))?\.(png|jpe?g|webp)$/i);
      if (!m && !hasExplicit) return;
      var current = "silver";
      if (hasExplicit) {
        Object.keys(explicit).forEach(function (f) {
          if (explicit[f].src === img.getAttribute("src")) current = f;
        });
      } else {
        current = m[3] || "silver";
      }

      function srcFor(finish, altExt) {
        if (explicit[finish]) return altExt ? null : explicit[finish].src;
        if (!m) return null;
        var ext = m[4];
        var e = altExt ? (ext.toLowerCase() === "png" ? "jpg" : "png") : ext;
        return m[1] + m[2] + (finish === "silver" ? "" : "-" + finish) + "." + e;
      }

      function altFor(finish) {
        if (explicit[finish] && explicit[finish].alt) return explicit[finish].alt;
        return (m ? "#" + m[2] + " — " : "") + (LABELS[finish] || finish).toLowerCase();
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
          var first = srcFor(finish);
          if (!first) return;
          var previous = img.getAttribute("src");
          var test = new Image();
          test.onload = function () {
            if (smallSet && first === smallFor) img.setAttribute("srcset", smallSet); else img.removeAttribute("srcset");
            img.setAttribute("src", test.src);
            img.alt = altFor(finish);
            mark(finish);
          };
          var triedAlt = false;
          test.onerror = function () {
            var fallback = srcFor(finish, true);
            if (!triedAlt && fallback) { triedAlt = true; test.src = fallback; return; }
            img.setAttribute("src", previous);
          };
          test.src = first;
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
