    (function () {
      const grid = document.getElementById('onyx-gemstone-gallery-grid');
      if (!grid) return;
      const cards = Array.from(grid.querySelectorAll('.onyx-gemstone-slab-card'));
      const categorySelect = document.getElementById('onyx-gemstone-category');
      const filterToggle = document.getElementById('onyx-gemstone-filter-toggle');
      const colorFilters = document.getElementById('onyx-gemstone-color-filters');
      const colorCheckboxes = document.querySelectorAll('[data-filter-color-onyx-gemstone]');
      const resultsEl = document.getElementById('onyx-gemstone-filter-results');

      function applyFilters() {
        const category = categorySelect ? categorySelect.value : '';
        const selectedColors = Array.from(colorCheckboxes).filter(cb => cb.checked).map(cb => cb.value);
        let visible = 0;
        cards.forEach(function (card) {
          const cardCategory = card.dataset.category || '';
          const cardColors = (card.dataset.colors || '').split(/\s+/).filter(Boolean);
          const matchCategory = !category || cardCategory === category;
          const matchColors = selectedColors.length === 0 || selectedColors.some(c => cardColors.includes(c));
          const show = matchCategory && matchColors;
          card.classList.toggle('is-hidden', !show);
          if (show) visible++;
        });
        if (resultsEl) {
          resultsEl.textContent = visible === cards.length ? '' : 'Showing ' + visible + ' of ' + cards.length + ' products';
        }
      }

      if (filterToggle && colorFilters) {
        filterToggle.addEventListener('click', function () {
          const expanded = filterToggle.getAttribute('aria-expanded') === 'true';
          filterToggle.setAttribute('aria-expanded', !expanded);
          colorFilters.hidden = expanded;
        });
      }
      if (categorySelect) categorySelect.addEventListener('change', applyFilters);
      colorCheckboxes.forEach(cb => cb.addEventListener('change', applyFilters));
      applyFilters();
    })();
