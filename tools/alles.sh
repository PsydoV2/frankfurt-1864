#!/bin/sh
# Kompletter Durchlauf: Texturen, Stadt mit Licht, Verdichten, Webseite. Danach: cd web && npm run preview
set -e; cd "$(dirname "$0")"
python texturen.py & A=$!; python texturen.py --fein & B=$!; python bauen.py; wait $A; wait $B
cd ../web; npm run -s packen | tail -1; npx vite build
