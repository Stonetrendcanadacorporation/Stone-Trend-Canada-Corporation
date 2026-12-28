    (function() {
      const categorySelect = document.getElementById('quartzite-category');
      const thicknessSelect = document.getElementById('quartzite-thickness');
      const filterToggle = document.getElementById('quartzite-filter-toggle');
      const colorFilters = document.getElementById('quartzite-color-filters');
      const colorCheckboxes = document.querySelectorAll('[data-filter-color-quartzite]');
      const resultsEl = document.getElementById('quartzite-filter-results');
      const cards = document.querySelectorAll('.quartzite-slab-card');

      function applyFilters() {
        const category = (categorySelect && categorySelect.value) || '';
        const thickness = (thicknessSelect && thicknessSelect.value) || '';
        const selectedColors = Array.from(colorCheckboxes).filter(cb => cb.checked).map(cb => cb.value);
        let visible = 0;
        cards.forEach(function(card) {
          const cardCategory = card.dataset.category || '';
          const cardThickness = (card.dataset.thickness || '').split(/\s+/).filter(Boolean);
          const cardColors = (card.dataset.colors || '').split(/\s+/).filter(Boolean);
          const matchCategory = !category || cardCategory === category;
          const matchThickness = !thickness || cardThickness.includes(thickness);
          const matchColors = selectedColors.length === 0 || selectedColors.some(c => cardColors.includes(c));
          const show = matchCategory && matchThickness && matchColors;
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
      if (thicknessSelect) thicknessSelect.addEventListener('change', applyFilters);
      colorCheckboxes.forEach(function(cb) { cb.addEventListener('change', applyFilters); });
      applyFilters();
    })();
