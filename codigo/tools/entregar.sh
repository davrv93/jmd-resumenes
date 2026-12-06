#!/bin/bash
# Normaliza el audio del render crudo, guarda el maestro de 1080p y deja el mp4 web (1280×720) listo para publicar.
# Uso: tools/entregar.sh <crudo.mp4> <leccion> <1min|5min> <voz|sinvoz>
#   Audio: loudnorm en 2 pasadas, TP −1,5 dBTP tras el AAC (el filtro apunta a −2,0) · −14 LUFS con voz, −20 LUFS sin voz. AAC-LC 96k 48 kHz estéreo.
#   Video: 1280×720 lanczos, H.264 High yuv420p, 30 fps, ABR en 2 pasadas (objetivo 5,5 MB el de 1 min, 23 MB el de 5 min),
#          -preset slower, aq-mode=3, -g 60, +faststart.  Si pasa del tope (6 / 25 MB) repite con un objetivo 8 % menor (hasta 2 veces).
#   Salidas: renders/maestros/<leccion>-resumen-<1min|5min>[-sinvoz].mp4 (1080p, NO se publica)
#            renders/<leccion>-resumen-<1min|5min>[-sinvoz].mp4          (web)
set -e
IN="$1"; LEC="$2"; DUR="$3"; MODO="$4"
[ -f "$IN" ] && [ -n "$LEC" ] && [ -n "$DUR" ] && [ -n "$MODO" ] || { sed -n 2,9p "$0"; exit 2; }
BASE="$(cd "$(dirname "$0")/.." && pwd)"
FF=/opt/homebrew/bin/ffmpeg; FP=/opt/homebrew/bin/ffprobe
SUF=""; LUFS=-14; [ "$MODO" = "sinvoz" ] && { SUF="-sinvoz"; LUFS=-20; }
case "$DUR" in 1min) OBJ=5.5; TOPE=6;; 5min|pasoapaso) OBJ=23; TOPE=25;; *) echo "duración debe ser 1min, 5min o pasoapaso"; exit 2;; esac   # PASOAPASO
NOM="$LEC-resumen-$DUR$SUF"; [ "$DUR" = pasoapaso ] && NOM="$LEC-pasoapaso$SUF"
mkdir -p "$BASE/renders/maestros"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT

# 1) audio: medir y aplicar (lineal) → wav 48 kHz estéreo
J=$($FF -hide_banner -i "$IN" -af "loudnorm=I=$LUFS:TP=-2.0:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
LIM=0.77
for v in 1 2 3 4 5 6 7 8 9 10; do
  $FF -hide_banner -loglevel error -y -i "$IN" -vn -af "loudnorm=I=$LUFS:TP=-2.0:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true:print_format=summary,aresample=48000,aformat=channel_layouts=stereo,alimiter=limit=$LIM:level=disabled" -c:a pcm_s16le "$TMP/audio.wav"
  # el AAC (maestro 192k y web 96k) se pasa del pico: se prueba y se baja el limitador hasta que quede ≤ −1,5 dBFS en ambos
  $FF -hide_banner -loglevel error -y -i "$TMP/audio.wav" -c:a aac -b:a 96k -ar 48000 "$TMP/prueba.m4a"
  PK=$($FF -hide_banner -i "$TMP/prueba.m4a" -af astats=metadata=0 -f null - 2>&1 | grep "Peak level dB" | tail -1 | sed 's/.*: //')
  python3 -c "import sys; sys.exit(0 if float('$PK') <= -1.5 else 1)" && break
  echo "pico tras AAC $PK dBFS: limitador más bajo"; LIM=$(python3 -c "print(round($LIM*0.93,3))")
done

# 2) maestro 1080p: video tal cual + audio normalizado
$FF -hide_banner -loglevel error -y -i "$IN" -i "$TMP/audio.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart "$BASE/renders/maestros/$NOM.mp4"

# 3) web: 720p, ABR a 2 pasadas
D=$($FP -v error -show_entries format=duration -of csv=p=0 "$IN")
OUT="$BASE/renders/$NOM.mp4"
for intento in 1 2 3; do
  VK=$(python3 -c "print(max(150, int($OBJ*8192*0.95/$D - 96)))")
  PL="$TMP/x264"
  $FF -hide_banner -loglevel error -y -i "$IN" -an -vf "scale=1280:720:flags=lanczos,setsar=1,fps=30" -c:v libx264 -profile:v high -pix_fmt yuv420p \
    -b:v ${VK}k -preset slower -x264-params aq-mode=3 -g 60 -pass 1 -passlogfile "$PL" -f null /dev/null
  $FF -hide_banner -loglevel error -y -i "$IN" -i "$TMP/audio.wav" -map 0:v:0 -map 1:a:0 -vf "scale=1280:720:flags=lanczos,setsar=1,fps=30" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -b:v ${VK}k -preset slower -x264-params aq-mode=3 -g 60 -pass 2 -passlogfile "$PL" \
    -c:a aac -b:a 96k -ar 48000 -ac 2 -movflags +faststart "$OUT"
  MB=$(python3 -c "import os; print(round(os.path.getsize('$OUT')/1048576,2))")
  echo "$NOM: ${VK} kbps de video → $MB MB (tope $TOPE)"
  python3 -c "import sys; sys.exit(0 if $MB <= $TOPE else 1)" && break
  OBJ=$(python3 -c "print(round($OBJ*0.92,2))")
done
echo "$($FP -v error -show_entries format=duration -of csv=p=0 "$OUT")s  $OUT"
