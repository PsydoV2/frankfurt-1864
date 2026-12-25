#!/bin/sh
# Kompletter Durchlauf: Texturen, Stadt mit Licht, Verdichten, Webseite. Danach: cd web && npm run preview
set -e; cd "$(dirname "$0")"
python texturen.py & python bauen.py; wait
cd ../web; npm run -s packen | tail -1; npx vite build | grep built
