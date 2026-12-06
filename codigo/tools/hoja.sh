#!/bin/bash
# Hoja de cuadros de la grabación con la hora de cada uno (elegir tomas y revisar que no se vean claves ni nombres).
# Uso:  tools/hoja.sh <id> <salida.jpg> mm:ss [mm:ss ...]
#       ZOOM=/ruta/otra-fuente.mp4 tools/hoja.sh tvi-01 hoja.jpg 3:00 4:00     (otra fuente que zoom/<id>.mp4)
#       COLS=4 (columnas, 3 por defecto)  ANCHO=640 (ancho de cada cuadro)  ROTULO=1 (pone la hora sobre cada cuadro)
set -e
ID="$1"; OUT="$2"; shift 2
BASE="$(cd "$(dirname "$0")/.." && pwd)"
Z="${ZOOM:-$BASE/zoom/$ID.mp4}"
FF=/opt/homebrew/bin/ffmpeg
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
ANCHO="${ANCHO:-640}"
i=0
for t in "$@"; do
  s=$(python3 -c "p=[float(x) for x in '$t'.split(':')]; print(p[0]*60+p[1] if len(p)==2 else p[0]*3600+p[1]*60+p[2])")
  VF="scale=${ANCHO}:-2"
  if [ "${ROTULO:-1}" = "1" ]; then
    VF="$VF,drawbox=x=0:y=0:w=110:h=26:color=black@0.7:t=fill,drawtext=text='$t':x=6:y=4:fontsize=20:fontcolor=white"
  fi
  $FF -hide_banner -loglevel error -y -ss "$s" -i "$Z" -frames:v 1 -vf "$VF" "$TMP/$(printf %03d $i).png" 2>/dev/null \
    || $FF -hide_banner -loglevel error -y -ss "$s" -i "$Z" -frames:v 1 -vf "scale=${ANCHO}:-2" "$TMP/$(printf %03d $i).png"
  i=$((i+1))
done
COLS=${COLS:-3}
$FF -hide_banner -loglevel error -y -framerate 1 -i "$TMP/%03d.png" \
  -vf "tile=${COLS}x$(( (i + COLS - 1) / COLS )):padding=4:color=white" -frames:v 1 -q:v 3 "$OUT"
echo "$OUT ($i cuadros)"
