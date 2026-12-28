#!/bin/sh
# Re-applies every site-wide step in the right order. Run after regenerating any pages (e.g. generate-*-detail-pages.py).
# Order matters: shell -> new pages -> kitchen preview -> quote prefill -> product tools -> SEO (it reads the finished pages) -> photo sizes, script files and the 404 page (last).
set -e
cd "$(dirname "$0")/.."
rm -f 404.html
python3 -I scripts/optimize-images.py --strip
python3 -I scripts/apply-redesign.py
python3 -I scripts/build-new-pages.py
python3 -I scripts/build-city-pages.py
python3 -I scripts/add-service-quote-prep.py
python3 -I scripts/add-kitchen-preview.py
python3 -I scripts/add-quote-prefill.py
python3 -I scripts/add-product-tools.py
python3 -I scripts/fix-missing-product-photos.py
python3 -I scripts/apply-site-config.py
python3 -I scripts/add-supplier-notes.py
python3 -I scripts/add-gallery-descriptions.py
python3 -I scripts/add-related-guides.py
python3 -I scripts/add-product-guides.py
python3 -I scripts/add-legal-a11y.py
python3 -I scripts/add-area-links.py
python3 -I scripts/clean-home-links.py
python3 -I scripts/build-seo.py
python3 -I scripts/build-search-index.py
python3 -I scripts/make-redirect-stubs.py
python3 -I scripts/optimize-images.py
python3 -I scripts/externalize-scripts.py
python3 -I scripts/make-404.py
