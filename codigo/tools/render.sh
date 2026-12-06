#!/bin/bash
# Render de un resumen con HyperFrames 0.9.41 (1920×1080, 30 fps, -q delivery) y entrega (loudnorm + 720p web).
# Uso: tools/render.sh <id> <corto|largo> [--sinvoz]
#   Semáforo: como mucho 2 renders a la vez en la Mac (renders/.candado-1 y .candado-2, mkdir atómico; un candado de más
#   de 2 h se da por muerto). El candado se libera solo al terminar o fallar.
#   Si falta RAM:  RENDER_FLAGS="-w 2 --protocol-timeout 1200000" tools/render.sh …
set -e
BASE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE"
export PATH=$HOME/.nvm/versions/node/v22.23.1/bin:/opt/homebrew/bin:$PATH
ID="$1"; TIPO="$2"; SV=""; [ "$3" = "--sinvoz" ] && SV="-sinvoz"
[ -n "$ID" ] && [ -n "$TIPO" ] || { sed -n 2,7p "$0"; exit 2; }
PROY="$ID/video-$TIPO$SV"
[ -f "$PROY/index.html" ] || { echo "Falta $PROY: corre tools/armar.py $ID $TIPO ${SV:+--sinvoz}"; exit 2; }
LEC=$(python3 -c "import json; g=json.load(open('$ID/guion.json')); print(g.get('leccion','$ID'))")
DUR=5min; [ "$TIPO" = corto ] && DUR=1min; [ "$TIPO" = paso ] && DUR=pasoapaso   # PASOAPASO
MODO=$([ -n "$SV" ] && echo sinvoz || echo voz)
FLAGS="${RENDER_FLAGS:--w 3}"
mkdir -p renders
MIO=""
liberar(){ [ -n "$MIO" ] && rmdir "renders/$MIO" 2>/dev/null || true; }
trap liberar EXIT INT TERM
echo "esperando un hueco de render…"
while [ -z "$MIO" ]; do
  for n in 1 2; do
    C="renders/.candado-$n"
    # un candado de más de 2 h es de un render muerto
    [ -d "$C" ] && [ -n "$(find "$C" -maxdepth 0 -mmin +120 2>/dev/null)" ] && rmdir "$C" 2>/dev/null || true
    if mkdir "$C" 2>/dev/null; then MIO=".candado-$n"; break; fi
  done
  [ -z "$MIO" ] && sleep 10
done
echo "hueco $MIO · render de $PROY"
CRUDO="renders/$ID-$TIPO$SV-crudo.mp4"
(cd "$PROY" && npx -y hyperframes@0.9.41 render -q delivery $FLAGS -o "../../$CRUDO")
liberar; MIO=""
bash tools/entregar.sh "$CRUDO" "$LEC" "$DUR" "$MODO"
rm -f "$CRUDO"
