    (function() {
      const typeSelect = document.getElementById('porcelain-type');
      const categorySelect = document.getElementById('porcelain-category');
      const thicknessSelect = document.getElementById('porcelain-thickness');
      const filterToggle = document.getElementById('porcelain-filter-toggle');
      const colorFilters = document.getElementById('porcelain-color-filters');
      const colorCheckboxes = document.querySelectorAll('[data-filter-color-porcelain]');
      const resultsEl = document.getElementById('porcelain-filter-results');
      const cards = document.querySelectorAll('.porcelain-slab-card');

      function applyFilters() {
        const productType = (typeSelect && typeSelect.value) || '';
        const category = (categorySelect && categorySelect.value) || '';
        const thickness = (thicknessSelect && thicknessSelect.value) || '';
        const selectedColors = Array.from(colorCheckboxes).filter(cb => cb.checked).map(cb => cb.value);
        let visible = 0;
        cards.forEach(function(card) {
          const cardType = card.dataset.productType || '';
          const cardCategory = card.dataset.category || '';
          const cardThickness = (card.dataset.thickness || '').split(/\s+/).filter(Boolean);
          const cardColors = (card.dataset.colors || '').split(/\s+/).filter(Boolean);
          const matchType = !productType || cardType === productType;
          const matchCategory = !category || cardCategory === category;
          const matchThickness = !thickness || cardThickness.includes(thickness);
          const matchColors = selectedColors.length === 0 || selectedColors.some(c => cardColors.includes(c));
          const show = matchType && matchCategory && matchThickness && matchColors;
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
      if (typeSelect) typeSelect.addEventListener('change', applyFilters);
      if (categorySelect) categorySelect.addEventListener('change', applyFilters);
      if (thicknessSelect) thicknessSelect.addEventListener('change', applyFilters);
      colorCheckboxes.forEach(function(cb) {
        cb.addEventListener('change', applyFilters);
      });
      function typeFromHash() {
        var m = /^#(tiles|slabs)$/.exec(window.location.hash);
        if (typeSelect && m) typeSelect.value = m[1];
      }
      window.addEventListener('hashchange', function() { typeFromHash(); applyFilters(); });
      typeFromHash();
      applyFilters();
    })();
