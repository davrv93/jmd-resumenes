#!/bin/bash
# Publica los resúmenes: repo público davrv93/jmd-resumenes, GitHub Pages (vtt), release con los mp4 y vtt.
# Uso: tools/publicar.sh            → solo muestra qué haría (no toca nada)
#      tools/publicar.sh --ejecutar → lo hace
# PUERTA DEL SÁBADO: no publica entre el viernes 18:00 y el sábado 18:45 (hora de Lima), ni antes del sábado 05-12-2026 18:45.
set -e
BASE="$(cd "$(dirname "$0")/.." && pwd)"; cd "$BASE"
TAG="${TAG:-semana-2026-11-30}"; USR=davrv93; REPO=jmd-resumenes
AHORA=$(TZ=America/Lima date +%Y%m%d%H%M); DIA=$(TZ=America/Lima date +%u); HM=$(TZ=America/Lima date +%H%M)
if [ "${PUERTA_ORDEN_USUARIO:-}" = 1 ]; then echo "PUERTA DEL SÁBADO: abierta por orden expresa del usuario ($(TZ=America/Lima date '+%a %d-%m %H:%M'))"
elif [ "$AHORA" -lt 202612051845 ] || { [ "$DIA" = 5 ] && [ "$HM" -ge 1800 ]; } || { [ "$DIA" = 6 ] && [ "$HM" -lt 1845 ]; }; then
  echo "PUERTA DEL SÁBADO: ahora es $(TZ=America/Lima date '+%a %d-%m %H:%M') en Lima. No se publica hasta el sábado 05-12 a las 18:45."; exit 3
fi
python3 tools/indice.py --tag "$TAG"
ASSETS=$(python3 -c "import json; print('\n'.join(json.load(open('repo-assets.json'))))")
FILES=(); while IFS= read -r a; do [ -n "$a" ] && { [ -f "salida/$a" ] && FILES+=("salida/$a"); }; done <<< "$ASSETS"
echo "archivos del release: ${#FILES[@]}"
if [ "$1" != "--ejecutar" ]; then echo "(simulacro: agrega --ejecutar)"; printf '  %s\n' "${FILES[@]}"; exit 0; fi
cd repo
[ -d .git ] || git init -q -b main
if ! gh repo view "$USR/$REPO" >/dev/null 2>&1; then
  gh repo create "$USR/$REPO" --public --description "Resúmenes de 1 y 5 minutos de las clases de JMD Learning, con versión sin voz" --source . --remote origin
fi
git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$USR/$REPO.git"
git add README.md .gitignore vtt
git -c user.name="${GIT_AUTHOR_NAME:-jmd}" commit -q -m "Resúmenes de la semana: índice y subtítulos" || true
git push -u origin main
gh api "repos/$USR/$REPO/pages" >/dev/null 2>&1 || gh api "repos/$USR/$REPO/pages" -X POST -f "source[branch]=main" -f "source[path]=/" >/dev/null
cd ..
if gh release view "$TAG" -R "$USR/$REPO" >/dev/null 2>&1; then
  gh release upload "$TAG" "${FILES[@]}" -R "$USR/$REPO" --clobber
else
  gh release create "$TAG" "${FILES[@]}" -R "$USR/$REPO" --title "Resúmenes · semana del 30-11 al 05-12-2026" --notes "Resúmenes de 1 y 5 minutos de las sesiones de la semana, con voz y sin voz. Índice en el README."
fi
echo "publicado: https://github.com/$USR/$REPO/releases/tag/$TAG"
