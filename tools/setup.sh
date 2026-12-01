#!/usr/bin/env bash
# Asentaa riippuvuudet: posterskill-submodule + React/Babel/KaTeX/qrcode paikalliseen vendor/-kansioon.
set -euo pipefail
cd "$(dirname "$0")/.."

git submodule update --init --recursive
npm install --no-audit --no-fund

mkdir -p vendor
cp node_modules/react/umd/react.production.min.js \
   node_modules/react-dom/umd/react-dom.production.min.js \
   node_modules/@babel/standalone/babel.min.js \
   node_modules/katex/dist/katex.min.js \
   node_modules/katex/dist/katex.min.css \
   node_modules/katex/dist/contrib/auto-render.min.js vendor/
cp -r node_modules/katex/dist/fonts vendor/

python3 -c "import playwright" 2>/dev/null || echo "Huom: renderöintiin tarvitaan 'pip install playwright && playwright install chromium'"
ls fonts/*.otf >/dev/null 2>&1 || echo "Huom: Acumin Pro -fontit puuttuvat kansiosta fonts/ (ks. fonts/README.md) — käytetään Arialia"
echo "Valmis."
