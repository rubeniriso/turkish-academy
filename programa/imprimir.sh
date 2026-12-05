#!/bin/sh
# Uso: programa/imprimir.sh dia-01/historia.html [salida.pdf]
set -eu
html=$1
out=${2:-${html%.html}.pdf}
dir=$(CDPATH= cd -- "$(dirname "$html")" && pwd)
file=$(basename "$html")
timeout -k 5 25 google-chrome --headless --disable-gpu --no-sandbox --disable-dev-shm-usage --no-pdf-header-footer \
  --virtual-time-budget=15000 \
  --print-to-pdf="$dir/$(basename "$out")" \
  "file://$dir/$file" || true
test -s "$dir/$(basename "$out")"
echo "$dir/$(basename "$out")"
