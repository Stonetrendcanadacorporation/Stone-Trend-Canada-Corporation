    (function () {
      const grid = document.getElementById('sintered-stone-gallery-grid');
      if (!grid) return;
      const cards = Array.from(grid.querySelectorAll('.sintered-stone-slab-card'));
      const seriesSelect = document.getElementById('sintered-stone-series');
      const categorySelect = document.getElementById('sintered-stone-category');
      const filterToggle = document.getElementById('sintered-stone-filter-toggle');
      const colorFilters = document.getElementById('sintered-stone-color-filters');
      const colorCheckboxes = document.querySelectorAll('[data-filter-color-sintered-stone]');
      const resultsEl = document.getElementById('sintered-stone-filter-results');

      function applyFilters() {
        const series = seriesSelect ? seriesSelect.value : '';
        const category = categorySelect ? categorySelect.value : '';
        const selectedColors = Array.from(colorCheckboxes).filter(cb => cb.checked).map(cb => cb.value);
        let visible = 0;
        cards.forEach(function (card) {
          const cardSeries = card.dataset.series || '';
          const cardCategory = card.dataset.category || '';
          const cardColors = (card.dataset.colors || '').split(/\s+/).filter(Boolean);
          const matchSeries = !series || cardSeries === series;
          const matchCategory = !category || cardCategory === category;
          const matchColors = selectedColors.length === 0 || selectedColors.some(c => cardColors.includes(c));
          const show = matchSeries && matchCategory && matchColors;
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
      if (seriesSelect) seriesSelect.addEventListener('change', applyFilters);
      if (categorySelect) categorySelect.addEventListener('change', applyFilters);
      colorCheckboxes.forEach(cb => cb.addEventListener('change', applyFilters));
      applyFilters();
    })();
