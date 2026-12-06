# Herramientas de los resúmenes de la semana (30-11 → 05-12-2026)

`BASE=/Users/david.roncal/Downloads/resumenes-semana-2026-12-05`. Todo se corre desde `BASE` (`python3 tools/…`, `tools/….sh`).
Python del sistema (3.15) **sin PyYAML, sin PIL, sin numpy**: las herramientas usan solo la librería estándar + ffmpeg. Node: `~/.nvm/versions/node/v22.23.1`.
**No publiques nada antes del sábado 05-12 a las 18:45 (Lima)**; `publicar.sh` se niega a correr antes.

## Flujo por sesión (lo que hizo el piloto tw2-01)

```
python3 tools/bajar.py <id>                    # mp4 + vtt + chat → zoom/   (ya bajados los vtt y chat)
python3 tools/nombres.py <id>                  # zoom/<id>.nombres.txt (local, NUNCA se publica)
tools/hoja.sh <id> hoja.jpg 3:00 5:00 …        # hoja de cuadros para elegir tomas y ver qué se ve
python3 tools/privacidad.py zoom/<id>.mp4 --de 2:10 --a 2:35 --recorte x,y,w,h --nombres zoom/<id>.nombres.txt --salida privacidad/<id>-<etq>.tsv
<id>/guion.json                                 # a mano (ver «Guion»)
python3 tools/armar.py <id> corto --validar    # rechaza nombres, «ya pe», «principiantes», cifras sin fuente
python3 tools/voz.py <id>                      # UN pedido a Gemini con corto+largo (o --kokoro)
python3 tools/armar.py <id> corto|largo [--sinvoz]
python3 tools/privacidad.py <id>/clips-cache/<tipo>/<escena>.mp4 --fps 3 --nombres …   # las tomas YA recortadas y difuminadas
tools/render.sh <id> corto|largo [--sinvoz]    # render 1080p + loudnorm + 720p web  → renders/
python3 tools/verificar.py renders/<leccion>-resumen-1min.mp4 --voz <id>/video-corto/assets/audio/voz.wav
python3 tools/lms_materiales.py <lección.md> <leccion> [--dry]
```
Entrega: `renders/<leccion>-resumen-{1min,5min}[-sinvoz].mp4`, `renders/<leccion>-resumen-{1min,5min}.vtt`; maestros 1080p en `renders/maestros/` (no se publican).

## Herramientas

| Herramienta | Qué hace |
|---|---|
| `bajar.py [ids] [--solo-texto]` | Zoom → `zoom/`. Las credenciales nunca se imprimen. Partidas: `-parte2`. |
| `texto.py zoom/<id>.vtt` | VTT → transcript por minuto (`textos/`). Las marcas `[012]` son minutos de la grabación: úsalas en `"fuente"`. |
| `ocr` (`ocr.swift`) | Vision de macOS, es-ES + en-US: `archivo⇥confianza⇥x,y,w,h⇥texto`. |
| `nombres.py <id>` | Hablantes del VTT + autores del chat (sin el profe: el del número de documento) + `tools/nombres-extra.json` → `zoom/<id>.nombres.txt`. Solo imprime cuántos. |
| `nombres-clientes.txt` | Nombres de clientes que nunca deben verse (los lee `privacidad.py` y `armar.py`). |
| `hoja.sh <id> out.jpg mm:ss…` | Hoja de cuadros. `ZOOM=<archivo>` cambia la fuente (también sirve con un clip o un mp4 final); `COLS`, `ANCHO`. (Este ffmpeg no trae `drawtext`: los cuadros salen sin hora, en el orden pedido.) |
| `privacidad.py` | OCR de una toma (`--de --a --fps --recorte`) o de un video entero (`--final`, 1 cuadro/s). Busca correos, teléfonos, llaves, URLs con token, «clave/usuario/RUC/DNI/llave/.pem/.pfx», 8 dígitos, RUC de 11, montos S/ con «ventas/cliente/total», WhatsApp/Gmail/«Para: Todos»/«conectados»/«Participantes» y los nombres de la lista. Escribe TSV **enmascarado** (tipo + 4 letras + `***`) y sale con código 1 si queda algo sin permitir. |
| `privacidad/permitidos.txt` | Lo ya visto y público (`moddatos`, `20000000001`, `s/ 0.00`, `user@example.com`…). Una cadena por línea; con `=` delante debe ser IGUAL a toda la línea de OCR (`=clave`). |
| `voz.py <id>` | Gemini TTS, **un pedido** con todas las frases de corto + largo. Orden: `gemini-3.8-flash-lite-tts → 3.8-flash-tts → 3.1-flash-tts-preview → 2.5-flash-preview-tts → Kokoro`. Lee WAV (RIFF) de Flash Lite, whisper en `~/Downloads/modelos-whisper/`, cuota en `cuota.json` (fcntl, día del Pacífico), motor único en `<id>/audio/modelo.txt`. `--rehacer` rehace TODO con el siguiente modelo, `--kokoro`, `--lote _extra-v01`. Imprime por frase el diff de whisper (revisa homófonos y cifras). |
| `voz_kokoro.mjs <id>` | Respaldo local (em_alex ×1,08, q8, CPU). Mismo formato de salida (`audio/limpia/<seg>.wav` + `.palabras.json`). |
| `limpieza.py` | `sin_rafaga()` y quitar respiraciones (lo usa `voz.py`). |
| `armar.py <id> <corto\|largo> [--sinvoz\|--validar]` | Arma el proyecto HyperFrames `<id>/video-<tipo>[-sinvoz]/`, con tono de sala (nunca ceros) bajo la voz, subtítulos (40 px con voz, 62 px de lectura con `--sinvoz`), tomas difuminadas/recortadas y `renders/<leccion>-resumen-<1\|5>min.vtt`. |
| `render.sh <id> <tipo> [--sinvoz]` | Semáforo de 2 espacios (`renders/.candado-1/2`), `hyperframes@0.9.41 render -q delivery -w 3` y `entregar.sh`. `RENDER_FLAGS="-w 2 --protocol-timeout 1200000"` si falta RAM. |
| `entregar.sh <crudo> <leccion> <1min\|5min> <voz\|sinvoz>` | loudnorm 2 pasadas (−14 / −20 LUFS; el filtro apunta a TP −2,0 para que tras el AAC quede ≈ −1,5), maestro 1080p, web 1280×720 ABR 2 pasadas (5,5 MB / 23 MB; repite con −8 % si pasa el tope). |
| `verificar.py <mp4> [--voz wav] [--vtt]` | Duración, tamaño, formato, faststart, LUFS/TP, cola sin ráfaga, silencio digital con voz, VTT y `privacidad.py --final`. Añade una línea JSON `{"archivo","estado":"OK\|FALLA",…}` a `estado.json` (JSONL: vale la última línea de cada archivo). |
| `lms_materiales.py <md> <leccion>` | Pone los 2 materiales al principio de `materials:` (o crea la clave), respeta estilo bloque/flujo, idempotente, valida con la librería `yaml` de Node. `--dry` no escribe. |
| `indice.py` / `publicar.sh` | README del repo `davrv93/jmd-resumenes` + vtt; `publicar.sh` (simulacro por defecto, `--ejecutar`) crea repo, Pages y release `semana-2026-11-30`. Puerta del sábado integrada. Necesita `BASE/lecciones.json`. |

## Guion (`<id>/guion.json`)

```jsonc
{ "id": "tw2-01", "leccion": "tw2-01", "curso": "…", "sesion": "Sesión 1 · …", "fecha": "martes 1 de diciembre de 2026",
  "acento": "#5ec8a6", "pronuncia": ["Go","webhooks"], "zoom": "tw2-01.mp4",          // zoom: nombre en zoom/ o ruta absoluta
  "videos": { "corto": {…}, "largo": {…} } }                                        // ids de segmento únicos: c01… y l01…
// cada video:
{ "titulo": "… <em>…</em>", "tag": "Resumen en 1 minuto",
  "segmentos": [ {"id":"c01","escena":"portada","texto":"…"},                         // con "texto" = lleva voz
                 {"id":"c02","escena":"sunat","texto":"…","fuente":"vtt 00-04",       // "fuente" obligatoria si el texto trae una cifra (dígitos)
                  "lectura":"versión corta para el modo sin voz (≤17 car/s)", "voz":"texto sonoro si difiere (siglas)"},
                 {"id":"c02b","escena":"sunat","dur":2.5} ],                          // sin "texto" = pausa visual con música
  "escenas": { "portada": {"min":4},
     "sunat":  {"rotulo":"…","tomas":[{"de":"2:10","a":"2:35","recorte":[x,y,w,h],"difuminar":[["2:10","2:35",x,y,w,h]]}]},
     "cita":   {"cita":"… <em>…</em>","autor":"El profe, en la clase"},
     "prompt": {"rotulo":"…","donde":"Chat de tu agente","prompt":"…"},
     "logra":  {"rotulo":"Qué vas a lograr","lista":["…"]},
     "pruebalo": {"rotulo":"Pruébalo tú","enlace":"github.com/…","pasos":["…"]} },
  "cierre": {"titulo":"…","puntos":["…"],"etiqueta":"Próxima sesión","proxima":"Martes 8 de diciembre · 7:45 p. m.","tema":"…","fuente":"lms …"} }
```
`recorte` y `difuminar` están en **píxeles del video fuente** (el recorte no necesita ser 16:9: se encaja con bandas). Las escenas deben ser contiguas.
El tiempo de la toma se acelera para durar lo que la voz (`VEL_MAX` 14×) o se frena hasta 0,7× si es más corta.

## Lecciones aprendidas del piloto (tw2-01)

**Voz**
- Gemini Flash Lite habla a ~3,2 palabras/s. Planifica ~135 palabras para el corto (59 s) y ~700 para el largo (287 s); lo que falte se llena con pausas visuales (`dur`) sobre música, no con relleno hablado.
- Un solo pedido por sesión (corto + largo). Flash Lite tiene ~10 pedidos/día: `cuota.json` lleva la cuenta; un modelo por sesión (`audio/modelo.txt`).
- Gemini devuelve un WAV completo (RIFF) y a veces lee el prefijo de estilo en voz alta: `voz.py` corta con whisper y avisa. Revisa el diff de whisper por frase: confunde «multiempresa» (multiembrosa); la pronunciación solo se confirma por diff y métricas, no a oído.
- Cifras y siglas: `fuente` obligatoria si el texto trae dígitos; `voz` para lo que se debe decir distinto (siglas, números en letras).

**Privacidad (lo que de verdad apareció)**
- Las pantallas de SUNAT en Zoom traen el nombre de un alumno y el banner de la empresa del cliente: recorte para sacar el banner y `difuminar` (pixelate + boxblur) para el nombre.
- Rangos que NO se usan de tw2-01: formulario de registro SUNAT (0:50–1:50), chat con claves de administrador (~37:30–38:15; también un chat con Claude en 37:40–37:50), POS desde 38:32, README desde 14:24, tienda desde 36:25, panel de cuenta de VS Code (se excluye con el recorte).
- El OCR final marca como `palabra` los PROPIOS subtítulos y rótulos («usuario secundario», «clave SOL»). Se resuelven con `privacidad/permitidos.txt` después de mirar el cuadro; `=` exige línea igual. Con voz y sin voz los saltos de línea cambian, así que cada versión puede pedir entradas propias.
- Antes de pegar nada de la clase en un guion, lee el chat con cuidado: una clave de administrador se pegó en el chat de Zoom. Nunca la copies a logs ni al guion; avisa al instructor para que la cambie.

**Audio y render**
- AAC sube el pico real (hasta +2 dB con mezclas de música densa): `entregar.sh` pone `alimiter` tras el loudnorm, prueba el AAC y baja el límite hasta que el pico decodificado quede ≤ −1,5 dBFS (en el 5 min con voz hizo falta). El render crudo se borra al entregar: si cambias `entregar.sh` hay que volver a renderizar.
- Nunca ceros digitales: con voz va tono de sala bajo la voz; sin voz va ruido rosa ≈ −66 dBFS bajo la música (la entrada con fade-in dejaba 1,4 s de ceros). Cola: la música se apaga 1,6 s antes del final, el último 1,5 s queda < −50 dBFS.
- HyperFrames tiene su propio candado por cuenta: dos renders «en paralelo» se serializan. El semáforo de `render.sh` solo evita que un tercero pise. Un render de 5 min tarda ~20 min; lánzalos en cadena.
- Tomas cortas se congelan en el último cuadro: `VEL_MIN` 0,7 y más tomas; `armar.py` rechaza tomas repetidas.

**Guion**
- Mira SIEMPRE los primeros segundos de cada toma: en Zoom, el cambio de pantalla compartida deja 4–5 s de mosaico negro con el nombre de quien comparte (en tw2-01, 36:06–36:11). Empieza la toma después.
- Si una toma se acorta, el resto de la escena se frena (VEL_MIN 0,7): alarga otra toma segura de la misma escena.
- Los tiempos del brief pueden estar mal: contrástalos con el VTT (en tw2-01 el «≈19–25» pedía usuario secundario y ahí se habla del certificado digital). Los tiempos del chat tampoco coinciden con la grabación.
- Sin voz: usa `lectura` (≤ 17 car/s, ≤ 2 líneas de ≤ 32 caracteres, 62 px). El texto de voz es más largo y no cabe.
- Próxima sesión del cierre: verifica la fecha en el LMS (`starts_at`) y que no caiga en sábado ni cerca; `fuente` obligatoria.

## Voz solo Flash Lite y turno de voz (regla del usuario, cli-01)
- `tools/lock_voz.sh python3 tools/voz.py <id> [--rehacer|--lote …]`: bloqueo exclusivo (`fcntl`) sobre `BASE/voz.lock` (la voz va en serie entre agentes) y fuerza `TTS_SOLO_LITE=1`.
- Con `TTS_SOLO_LITE=1`, `voz.py` usa SOLO `gemini-3.8-flash-lite-tts` (sin respaldo ni Kokoro); ignora el contador local de `cuota.json` y manda la API: un 429 por minuto espera 65 s y reintenta (6 veces); si el 429 dice `PerDay` sale con «falta voz: cuota diaria». Sin la variable todo sigue igual.
- Una sesión rehecha con `--rehacer` borra `audio/modelo.txt` y vuelve a pedir TODO (corto + largo + paso) en un solo pedido.
