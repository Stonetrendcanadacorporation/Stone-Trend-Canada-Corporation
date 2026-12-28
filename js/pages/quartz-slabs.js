    (function() {
      const categorySelect = document.getElementById('quartz-category');
      const seriesSelect = document.getElementById('quartz-series');
      const thicknessSelect = document.getElementById('quartz-thickness');
      const filterToggle = document.getElementById('quartz-filter-toggle');
      const colorFilters = document.getElementById('quartz-color-filters');
      const colorCheckboxes = document.querySelectorAll('[data-filter-color-quartz]');
      const resultsEl = document.getElementById('quartz-filter-results');
      const cards = document.querySelectorAll('.quartz-slab-card');

      function applyFilters() {
        const category = (categorySelect && categorySelect.value) || '';
        const series = (seriesSelect && seriesSelect.value) || '';
        const thickness = (thicknessSelect && thicknessSelect.value) || '';
        const selectedColors = Array.from(colorCheckboxes).filter(cb => cb.checked).map(cb => cb.value);
        let visible = 0;
        cards.forEach(function(card) {
          const cardCategory = card.dataset.category || '';
          const cardSeries = card.dataset.series || '';
          const cardThickness = (card.dataset.thickness || '').split(/\s+/).filter(Boolean).map(function(t) { return t === '20mm' ? '2cm' : t === '30mm' ? '3cm' : t; });
          const cardColors = (card.dataset.colors || '').split(/\s+/).filter(Boolean);
          const matchCategory = !category || cardCategory === category;
          const matchSeries = !series || cardSeries === series;
          const matchThickness = !thickness || cardThickness.includes(thickness);
          const matchColors = selectedColors.length === 0 || selectedColors.some(c => cardColors.includes(c));
          const show = matchCategory && matchSeries && matchThickness && matchColors;
          card.classList.toggle('is-hidden', !show);
          if (show) visible++;
        });
        if (resultsEl) {
          resultsEl.textContent = visible === cards.length ? '' : 'Showing ' + visible + ' of ' + cards.length + ' products';
        }
      }

      if (filterToggle && colorFilters) {
        filterToggle.addEventListener('click', function() {
          const expanded = filterToggle.getAttribute('aria-expanded') === 'true';
          filterToggle.setAttribute('aria-expanded', !expanded);
          colorFilters.hidden = expanded;
        });
      }
      if (categorySelect) categorySelect.addEventListener('change', applyFilters);
      if (seriesSelect) seriesSelect.addEventListener('change', applyFilters);
      if (thicknessSelect) thicknessSelect.addEventListener('change', applyFilters);
      colorCheckboxes.forEach(function(cb) { cb.addEventListener('change', applyFilters); });
      applyFilters();
    })();
