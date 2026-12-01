#!/bin/sh
# Une los capítulos en un solo archivo: libro/Traicion-Intelectual.md
# Uso: sh herramientas/armar.sh   (desde la carpeta libro/)
set -e
cd "$(dirname "$0")/.."
salida="Traicion-Intelectual.md"
: > "$salida"
for f in capitulos/*.md; do
  sed 's#(\.\./img/#(img/#g' "$f" >> "$salida"
  printf '\n' >> "$salida"
done
echo "$(wc -w < "$salida" | tr -d ' ') palabras en $salida"
