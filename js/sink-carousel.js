/* Photo slider and finish buttons on sink pages. The photos come from data-slides on the slider, data-start is the first one shown. */
(function () {
  var root = document.querySelector("[data-slab-carousel][data-slides]");
  if (!root) return;
  var slides = JSON.parse(root.getAttribute("data-slides"));
  var image = root.querySelector(".slab-carousel-image");
  var count = root.querySelector(".slab-carousel-count");
  var prev = root.querySelector(".slab-carousel-btn--prev");
  var next = root.querySelector(".slab-carousel-btn--next");
  var swatches = document.querySelectorAll("[data-sink-finish-swatches] .sink-finish-swatch");
  var index = parseInt(root.getAttribute("data-start") || "0", 10);
  var small = { src: image.getAttribute("src"), srcset: image.getAttribute("srcset") };
  function show(i) {
    index = (i + slides.length) % slides.length;
    var s = slides[index];
    if (small.srcset && s.src === small.src) image.setAttribute("srcset", small.srcset); else image.removeAttribute("srcset");
    if (image.getAttribute("src") !== s.src) image.setAttribute("src", s.src);
    image.alt = s.alt;
    count.textContent = (index + 1) + " / " + slides.length;
    swatches.forEach(function (btn, n) {
      var active = n === index;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }
  show(index);
  prev.addEventListener("click", function () { show(index - 1); });
  next.addEventListener("click", function () { show(index + 1); });
  swatches.forEach(function (btn) {
    btn.addEventListener("click", function () { show(parseInt(btn.getAttribute("data-finish-index"), 10)); });
  });
})();
