#!/usr/bin/env python3
"""Genera cli-01/guion.json (corto + largo). Editar aquí y volver a correr."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autoblur
BASE = "/Users/david.roncal/Downloads/resumenes-semana-2026-12-05"
ZOOM = BASE + "/zoom/cli-01.mp4"
AUTO = "--sin-ocr" not in sys.argv
S = [290, 135, 1200, 745]       # lámina del LIVE (sin barra de pestañas, lista de escenas ni barra del LIVE)
D = [290, 690, 450, 200]        # menú de permisos de la app (Read Only / Workspace Write / Full access)
P = [60, 700, 600, 190]        # panel «Permissions» del terminal de VS Code
A = [60, 110, 1440, 670]        # chat de VS Code, sin barras ni caja de escritura
M = [440, 400, 740, 440]        # menú de modos de VS Code
T = [60, 140, 1400, 540]        # tabla de modelos
CMD = [60, 430, 1440, 470]      # terminal de VS Code
U = [60, 500, 1200, 380]        # panel Usage
L = [40, 130, 1470, 760]        # página del laboratorio
TW = [622, 155, 898, 727]       # ventana de Terminal con botica-fefo
TWT = [900, 155, 625, 727]      # solo la ventana de Terminal angosta (sin la página del LMS de al lado)
PL1 = [810, 160, 710, 725]      # Claude Code en modo plan (ventana pequeña)
PW = [10, 190, 1060, 690]        # Claude Code en modo plan (ventana maximizada)
CX = [20, 410, 780, 420]        # salida de /context
LMS = "lms cli-02 starts_at 2026-12-11T14:00:00-05:00"


def toma(de, a, rec, paso=1.0, rec_final=None):
    t = {"de": de, "a": a, "recorte": rec_final or rec}
    if AUTO:
        b = [x for x in autoblur.cajas(ZOOM, de, a, paso) if x[2] < rec[0] + rec[2] and x[2] + x[4] > rec[0] and x[3] < rec[1] + rec[3] and x[3] + x[5] > rec[1]]
        b = [[x[0], x[1], max(0, x[2] - (32 - x[4]) // 2 if x[4] < 32 else x[2]), x[3], max(x[4], 32), x[5]] for x in b]
        b = [[x[0], x[1], x[2], max(0, x[3] - (32 - x[5]) // 2) if x[5] < 32 else x[3], x[4], max(x[5], 32)] for x in b]
        # une las cajas que caen en la misma celda (la captura es estática): una caja por celda, activa de la primera a la última vez
        celdas = {}
        for x in b:
            k = (round(x[2] / 40), round(x[3] / 20))
            c = celdas.get(k)
            if c is None:
                celdas[k] = list(x)
            else:
                x0, y0 = min(c[2], x[2]), min(c[3], x[3])
                x1, y1 = max(c[2] + c[4], x[2] + x[4]), max(c[3] + c[5], x[3] + x[5])
                celdas[k] = [min(c[0], x[0]), max(c[1], x[1]), x0, y0, x1 - x0, y1 - y0]
        b = list(celdas.values())
        if b:
            # el difuminado va aparte, con delogo sobre un fragmento de la grabación (armar.py con split/overlay tarda minutos)
            import subprocess
            d0 = autoblur.seg(de)
            os.makedirs(BASE + "/cli-01/priv", exist_ok=True)
            out = BASE + "/cli-01/priv/" + de.replace(":", "-") + "_" + a.replace(":", "-") + ".mp4"
            f = []
            for b0, b1, x, y, w, h in b:
                x, y = max(2, int(x)), max(2, int(y))
                w, h = min(int(w), 1832 - x - 3), min(int(h), 982 - y - 3)
                f.append(f"delogo=x={x}:y={y}:w={w}:h={h}:enable='between(t,{max(0, b0 - d0):.2f},{b1 - d0:.2f})'")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(d0), "-t", str(autoblur.seg(a) - d0), "-i", ZOOM,
                            "-vf", ",".join(f), "-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True)
            return {"de": "0:00", "a": "%d:%02d" % divmod(int(autoblur.seg(a) - d0), 60), "recorte": rec_final or rec, "zoom": out, "origen": de + "-" + a}
    return t


def dif(t, caja):
    """Difumina una caja (píxeles del video fuente) durante toda la toma: texto diminuto o rejillas que el OCR lee como basura."""
    t.setdefault("difuminar", []).append([t["de"], t["a"], *caja])
    return t


G = {"id": "cli-01", "leccion": "cli-01",
     "curso": "Claude CLI: ingeniería de software agéntica",
     "sesion": "Sesión 1 · Configuración avanzada, agentes, skills, hooks y MCP",
     "fecha": "viernes 4 de diciembre de 2026", "acento": "#e08a5a",
     "pronuncia": ["Claude", "Opus", "Sonnet", "Haiku", "Grep"], "zoom": "cli-01.mp4",
     "videos": {}}

# ───────────── 1 MINUTO ─────────────
G["videos"]["corto"] = {
 "titulo": "El contexto es un <em>presupuesto</em>", "tag": "Resumen en 1 minuto",
 "segmentos": [
  {"id": "c01", "escena": "portada", "fuente": "lms cli-01 título", "texto": "Claude CLI, ingeniería de software agéntica. Sesión uno, en un minuto."},
  {"id": "c02", "escena": "contexto", "fuente": "pantalla 29:35; vtt 29",
   "texto": "El contexto es un presupuesto. Decirle solo «ok» a Claude cuesta cuatro tokens de salida, pero entran unos cuarenta y dos mil: el sistema y las herramientas viajan contigo."},
  {"id": "c03", "escena": "permisos", "fuente": "pantalla 6:00; lms cli-01 objetivos",
   "texto": "Hay tres niveles: solo lectura, escritura en el espacio de trabajo y acceso total. Las reglas se evalúan en orden: negar, preguntar, permitir."},
  {"id": "c04", "escena": "anecdota", "fuente": "vtt 07-09",
   "texto": "Al profe le pasó: pidió liberar espacio y el agente borró la única copia de un experimento, sin pasar por la papelera. Haz respaldos y da permisos mínimos."},
  {"id": "c05", "escena": "plan", "fuente": "pantalla 54:40; chat 52:23",
   "texto": "El modo plan solo lee. En el repositorio botica-fefo, Claude busca con Grep y señala qué reglas incumple el issue cuarenta y dos, sin tocar un archivo.",
   "voz": "El modo plan solo lee. En el repositorio botica fefo, Claude busca con Grep y señala qué reglas incumple el issue cuarenta y dos, sin tocar un archivo."},
  {"id": "c06", "escena": "cierre", "fuente": LMS,
   "texto": "El viernes once de diciembre, a las dos de la tarde: repositorios complejos, contexto, automatización y ahorro de tokens."},
  {"id": "c06b", "escena": "cierre", "dur": 1.5},
 ],
 "escenas": {
  "portada": {"min": 4},
  "contexto": {"rotulo": "El contexto es un presupuesto",
               "tomas": [toma("29:16", "29:32", S), toma("31:00", "31:14", S)]},
  "permisos": {"rotulo": "Permisos: de solo lectura a acceso total",
               "tomas": [toma("5:58", "6:07", D), toma("28:06.7", "28:11.4", P)]},
  "anecdota": {"rotulo": "Una lección cara: borrar de más",
               "tomas": [toma("8:20", "8:36", A), toma("9:05", "9:20", A)]},
  "plan": {"rotulo": "Modo plan: leer sin tocar nada",
           "tomas": [toma("52:08", "52:25", PL1), toma("54:38", "54:58", PW)]},
 },
 "cierre": {"titulo": "En esta sesión",
            "puntos": ["El contexto es un presupuesto", "Permisos mínimos y respaldos", "Modo plan antes de tocar código"],
            "etiqueta": "Próxima sesión", "proxima": "Viernes 11 de diciembre · 2:00 p. m.",
            "tema": "Repositorios complejos, contexto, automatización y ahorro de tokens", "fuente": LMS},
}

# ───────────── 5 MINUTOS ─────────────
PROMPT = ("Sin abrir data/ ni legacy/: usa Grep para ubicar quién define y quién llama a lotesDisponibles y reservar. "
          "Lee solo esos archivos. Dime qué reglas de docs/REGLAS.md incumple el ISSUE-42, con archivo y línea, "
          "y qué otros lugares del repositorio tienen el mismo patrón.")
G["videos"]["largo"] = {
 "titulo": "Claude CLI: contexto, permisos y <em>modo plan</em>", "tag": "Resumen en 5 minutos",
 "segmentos": [
  {"id": "l01", "escena": "portada", "fuente": "lms cli-01 título", "texto": "Claude CLI, ingeniería de software agéntica, sesión uno. Este es el resumen de cinco minutos: contexto, permisos, costos y un plan sobre un repositorio real."},
  {"id": "l02", "escena": "logra",
   "texto": "En esta sesión viste cuatro cosas. Primero, por qué el contexto es un presupuesto. Segundo, cómo elegir permisos sin arriesgar tu trabajo. Tercero, cómo medir lo que gastas. Y cuarto, cómo pedirle a Claude un plan antes de tocar el código."},
  {"id": "l02b", "escena": "logra", "dur": 3.0},
  {"id": "l03", "escena": "contexto", "fuente": "pantalla 29:35; vtt 29-32",
   "texto": "Empecemos por el contexto. Con claude guion p le pedimos una sola palabra, «ok»: la respuesta son cuatro tokens, pero entran unos cuarenta y dos mil, porque el prompt del sistema, las herramientas y la memoria viajan en cada turno. La caché los abarata, pero ocupan ventana.",
   "voz": "Empecemos por el contexto. Con claude guion pe le pedimos una sola palabra, «ok»: la respuesta son cuatro tokens, pero entran unos cuarenta y dos mil, porque el prompt del sistema, las herramientas y la memoria viajan en cada turno. La caché los abarata, pero ocupan ventana."},
  {"id": "l04", "escena": "contexto", "fuente": "pantalla 31:10; vtt 31",
   "texto": "Y hay un mito: que los subagentes te ahorran dinero. Un subagente gasta su propia ventana, no la tuya: protege tu conversación, pero sus tokens sí se cobran."},
  {"id": "l04b", "escena": "contexto", "dur": 2.5},
  {"id": "l05", "escena": "cita1", "fuente": "vtt 29",
   "texto": "Como dijo el profe: cuando hablamos de contexto, es un presupuesto."},
  {"id": "l05b", "escena": "cita1", "dur": 3.5},
  {"id": "l06", "escena": "permisos", "fuente": "pantalla 6:00, 28:05; vtt 26-27; lms cli-01 objetivos",
   "texto": "Segundo, los permisos. Puedes elegir entre solo lectura, escritura en el espacio de trabajo o acceso total. Las reglas se evalúan en orden: primero negar, luego preguntar y al final permitir. Y si apruebas una acción varias veces, Claude te ofrece agregar una regla para que no te siga preguntando."},
  {"id": "l06b", "escena": "permisos", "dur": 2.5},
  {"id": "l07", "escena": "anecdota", "fuente": "vtt 07-10",
   "texto": "La lección más cara le pasó al profe. Pidió liberar espacio en su Mac, con el agente en modo automático. Borró una carpeta que era la única copia de un experimento, con un comando que no pasa por la papelera. Y por un error en su respaldo, se llevó también otras carpetas con modelos propios."},
  {"id": "l07b", "escena": "anecdota", "dur": 2.0},
  {"id": "l08", "escena": "cita2", "fuente": "vtt 09",
   "texto": "Y lo resumió así: aprendí que darle demasiados permisos también es un poco peligroso."},
  {"id": "l08b", "escena": "cita2", "dur": 3.5},
  {"id": "l09", "escena": "modelos", "fuente": "vtt 19-20; pantalla 15:10",
   "texto": "Tercero, el modelo correcto para cada tarea. Haiku es el más rápido y sirve para buscar archivos. Usar Opus o Sonnet solo para buscar sale muchísimo más caro. Pero tampoco le pidas a Haiku que construya un facturador completo: para eso están los modelos más potentes."},
  {"id": "l10", "escena": "modelos", "fuente": "vtt 23-25; pantalla 24:30",
   "texto": "El CLI se maneja con comandos que empiezan con una barra. Clear limpia la conversación y compact la resume para liberar contexto. Y si cambias de carpeta, las herramientas disponibles también cambian: trabaja dentro del proyecto, no desde afuera."},
  {"id": "l10b", "escena": "modelos", "dur": 2.0},
  {"id": "l11", "escena": "costo", "fuente": "pantalla 38:30; vtt 37-39",
   "texto": "Cuarto, medir el costo. El comando cost muestra las métricas de la sesión: la de prueba de la clase llegó a un dólar con sesenta y siete. Por eso conviene medir, y hay un plugin que te muestra cuánta cuota te queda."},
  {"id": "l11b", "escena": "costo", "dur": 2.0},
  {"id": "l12", "escena": "lab", "fuente": "pantalla 46:30, 49:30, 50:40; chat 46:48; vtt 47-48",
   "texto": "Para el laboratorio usamos botica-fefo, un repositorio de práctica. Haces git init y un primer commit, y corres npm test: cinco pruebas en verde. El despacho simulado de paracetamol muestra el defecto: saca ocho unidades de un lote que vence hoy y veintidós de uno que vence en enero.",
   "voz": "Para el laboratorio usamos botica fefo, un repositorio de práctica. Haces guit init y un primer comit, y corres ene pe eme test: cinco pruebas en verde. El despacho simulado de paracetamol muestra el defecto: saca ocho unidades de un lote que vence hoy y veintidós de uno que vence en enero."},
  {"id": "l12b", "escena": "lab", "dur": 2.0},
  {"id": "l13", "escena": "plan", "fuente": "pantalla 52:10; chat 51:35",
   "texto": "Y llegamos al modo plan. Abres Claude con permission-mode plan y en ese modo no se escribe nada en el proyecto. Le das una búsqueda dirigida, sin abrir data ni legacy: usa Grep, lee solo esos archivos y entrega un plan.",
   "voz": "Y llegamos al modo plan. Abres Claude con permission mode plan y en ese modo no se escribe nada en el proyecto. Le das una búsqueda dirigida, sin abrir data ni legacy: usa Grep, lee solo esos archivos y entrega un plan."},
  {"id": "l13b", "escena": "plan", "dur": 1.5},
  {"id": "l14", "escena": "prompt", "fuente": "chat 52:23", "texto": "El pedido fue este."},
  {"id": "l14b", "escena": "prompt", "dur": 5.0},
  {"id": "l15", "escena": "plan2", "fuente": "pantalla 54:40, 55:40",
   "texto": "El plan encontró dos reglas incumplidas. La primera: el que primero vence debe salir primero, pero las fechas se ordenaban como texto y por eso se invertía el orden. La segunda: no se despacha nada vencido ni por vencer hoy. Todo con archivo y línea, sin tocar nada."},
  {"id": "l15b", "escena": "plan2", "dur": 2.0},
  {"id": "l16", "escena": "ventana", "fuente": "pantalla 57:30; vtt 15, 57",
   "texto": "Para cerrar, el comando context desglosa la ventana de un millón de tokens. Solo las skills ocupan unos diez mil y las herramientas unos veintidós mil, sin que hayas escrito nada. Y el autocompactado puede dispararse desde los cuatrocientos mil tokens."},
  {"id": "l16b", "escena": "ventana", "dur": 2.0},
  {"id": "l17", "escena": "pruebalo", "fuente": "lms cli-01 materiales",
   "texto": "Pruébalo tú: descarga botica-fefo desde la lección, haz git init, corre npm test y abre Claude en modo plan con el pedido de arriba.",
   "voz": "Pruébalo tú: descarga botica fefo desde la lección, haz guit init, corre ene pe eme test y abre Claude en modo plan con el pedido de arriba."},
  {"id": "l17b", "escena": "pruebalo", "dur": 4.0},
  {"id": "l18", "escena": "cierre", "fuente": LMS,
   "texto": "Para cerrar: el contexto es un presupuesto, los permisos y los respaldos te protegen, y el modo plan te deja revisar antes de ejecutar. El viernes once de diciembre, a las dos de la tarde, seguimos con repositorios complejos, contexto, automatización y ahorro de tokens."},
  {"id": "l18b", "escena": "cierre", "dur": 4.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "logra": {"rotulo": "Qué vas a lograr",
            "lista": ["Entender el contexto como un presupuesto", "Elegir permisos sin arriesgar tu trabajo",
                      "Medir lo que gastas", "Pedir un plan antes de tocar el código"]},
  "contexto": {"rotulo": "El contexto es un presupuesto",
               "tomas": [dif(dif(toma("29:16", "29:33", S), [860, 795, 610, 70]), [612, 316, 245, 36]), dif(dif(toma("29:51", "30:05", S), [860, 795, 610, 70]), [612, 316, 245, 36]), dif(toma("31:00", "31:22", S), [860, 795, 610, 70])]},
  "cita1": {"cita": "Cuando hablamos de contexto, <em>es un presupuesto</em>.", "autor": "El profe, en la clase"},
  "permisos": {"rotulo": "Permisos y reglas",
               "tomas": [toma("5:58", "6:07", D), toma("28:02", "28:05.2", P), toma("28:06.7", "28:11.4", P), dif(toma("10:20", "10:32", M), [440, 398, 740, 34])]},
  "anecdota": {"rotulo": "Una lección cara: borrar de más",
               "tomas": [toma("7:45", "8:05", A), toma("8:20", "8:40", A), toma("9:05", "9:25", A)]},
  "cita2": {"cita": "Darle demasiados permisos <em>también es un poco peligroso</em>.", "autor": "El profe, en la clase"},
  "modelos": {"rotulo": "El modelo y los comandos",
              "tomas": [toma("15:05", "15:35", T), toma("24:05", "24:35", CMD)]},
  "costo": {"rotulo": "Medir el costo de la sesión", "tomas": [toma("38:25", "38:55", U)]},
  "lab": {"rotulo": "Laboratorio: botica-fefo",
          "tomas": [toma("46:25", "46:45", L), dif(dif(toma("49:20", "49:40", TW, 0.25), [900, 540, 210, 34]), [895, 812, 100, 32]), dif(dif(toma("50:32", "50:46", TW, 0.25), [605, 560, 140, 30]), [615, 812, 100, 32])]},
  "plan": {"rotulo": "Modo plan sobre el repositorio",
           "tomas": [toma("52:08", "52:25", PL1)]},
  "prompt": {"rotulo": "Pídeselo a Claude", "donde": "Claude en modo plan", "prompt": PROMPT, "fuente": "chat 52:23"},
  "plan2": {"rotulo": "El plan: dos reglas incumplidas",
            "tomas": [toma("54:38", "54:58", PW), toma("55:30", "55:50", PW)]},
  "ventana": {"rotulo": "La ventana de contexto con /context", "tomas": [dif(toma("57:10", "57:40", CX), [60, 440, 285, 140])]},
  "pruebalo": {"rotulo": "Pruébalo tú", "enlace": "jmd-learn.online/lessons/cli-01", "fuente": "lms cli-01",
               "pasos": ["Descarga botica-fefo.zip de la lección", "git init, un primer commit y npm test",
                         "claude --permission-mode plan y pega el pedido"]},
 },
 "cierre": {"titulo": "Lo que te llevas",
            "puntos": ["El contexto es un presupuesto", "Permisos mínimos y respaldos antes de dar autonomía", "Modo plan: revisar antes de ejecutar"],
            "etiqueta": "Próxima sesión", "proxima": "Viernes 11 de diciembre · 2:00 p. m.",
            "tema": "Repositorios complejos, contexto, automatización y ahorro de tokens", "fuente": LMS},
}

# ───────────── PASO A PASO ─────────────
G["videos"]["paso"] = {
 "titulo": "Paso a paso: de los permisos al <em>modo plan</em>", "tag": "Paso a paso",
 "segmentos": [
  {"id": "p01", "escena": "portada", "fuente": "lms cli-01 título", "texto": "Claude CLI, ingeniería de software agéntica. Paso a paso: lo que hicimos en la sesión uno."},
  {"id": "p02", "escena": "logra",
   "texto": "Al terminar sabrás elegir tus permisos y tu modelo, medir el contexto y el costo, y pedirle a Claude un plan antes de tocar el código. Son ocho pasos, con las pantallas reales de la clase."},
  {"id": "p02b", "escena": "logra", "dur": 2.0},
  {"id": "p03", "escena": "permisos", "fuente": "pantalla 6:00, 28:05; vtt 05-06, 09-10, 27",
   "texto": "Paso uno: elige tus permisos. Mira el selector de la herramienta: solo lectura, escritura en el espacio de trabajo o acceso total. Si apruebas la misma acción varias veces, Claude te ofrece guardar una regla para no insistir. Y ojo con el modo automático: ejecuta todo sin preguntar. Por eso conviene trabajar con respaldos y con el nivel más bajo que te sirva."},
  {"id": "p04", "escena": "modelos", "fuente": "pantalla 15:10; vtt 12, 15, 19",
   "texto": "Paso dos: elige el modelo. Pídele a Claude la lista de modelos, con su ventana de contexto y su potencia. Haiku es el más rápido y sirve para buscar archivos; Sonnet programa muy bien y Opus razona mejor, pero cuesta más. Fíjate en la ventana: si es corta, el modelo se confunde y olvida cosas. Y no le pidas a Haiku una tarea grande, como un facturador completo."},
  {"id": "p05", "escena": "contexto", "fuente": "pantalla 29:35; vtt 29-31",
   "texto": "Paso tres: mide el contexto con una sola palabra. Ejecuta claude guion p y pídele que responda ok. La respuesta son cuatro tokens, pero entran unos cuarenta y dos mil, porque las herramientas y el sistema viajan en cada turno. Con esto entiendes que el contexto es un presupuesto. Y un subagente no te ahorra dinero: protege tu conversación, pero sus tokens también se cobran.",
   "voz": "Paso tres: mide el contexto con una sola palabra. Ejecuta claude guion pe y pídele que responda ok. La respuesta son cuatro tokens, pero entran unos cuarenta y dos mil, porque las herramientas y el sistema viajan en cada turno. Con esto entiendes que el contexto es un presupuesto. Y un subagente no te ahorra dinero: protege tu conversación, pero sus tokens también se cobran."},
  {"id": "p06", "escena": "costo", "fuente": "pantalla 38:30; vtt 37-39",
   "texto": "Paso cuatro: mide el costo. Escribe barra cost y revisa las métricas de la sesión: el modelo, tu método de ingreso y, en uso, el costo total. En la clase, con solo unas preguntas, la sesión llegó a un dólar con sesenta y siete. Por eso conviene medir, y hay un plugin que te muestra cuánta cuota te queda."},
  {"id": "p07", "escena": "repo", "fuente": "pantalla 48:30; vtt 47-48; lms cli-01",
   "texto": "Paso cinco: prepara el repositorio de práctica. Descarga botica-fefo desde la lección y descomprímelo. No tiene dependencias, así que no hay que instalar nada. En la terminal haz git init, agrega los archivos y crea un primer commit. Luego corre npm test: son cinco pruebas y todas pasan. Esa es tu línea base.",
   "voz": "Paso cinco: prepara el repositorio de práctica. Descarga botica fefo desde la lección y descomprímelo. No tiene dependencias, así que no hay que instalar nada. En la terminal haz guit init, agrega los archivos y crea un primer comit. Luego corre ene pe eme test: son cinco pruebas y todas pasan. Esa es tu línea base."},
  {"id": "p08", "escena": "repo", "fuente": "pantalla 50:40; vtt 50, 54",
   "texto": "Ahora reproduce el defecto: despacha paracetamol de quinientos en modo simulación. Al pedir treinta unidades, el sistema saca ocho de un lote que vence hoy y veintidós de uno que vence en enero, y deja en el anaquel el lote que vence en diciembre. Ese es el error que el plan va a explicar."},
  {"id": "p09", "escena": "plan", "fuente": "pantalla 52:10; vtt 51-52",
   "texto": "Paso seis: abre Claude en modo plan. Escribe claude, permission-mode plan, y acepta confiar en la carpeta. En este modo nada de lo que pidas escribe archivos en el proyecto: si le pides crear algo, rebota.",
   "voz": "Paso seis: abre Claude en modo plan. Escribe claude, permission mode plan, y acepta confiar en la carpeta. En este modo nada de lo que pidas escribe archivos en el proyecto: si le pides crear algo, rebota."},
  {"id": "p10", "escena": "prompt", "fuente": "chat 52:23",
   "texto": "Ahora pega el pedido: una búsqueda dirigida. Que no abra data ni legacy, que use Grep para ubicar las funciones y que diga qué reglas incumple el issue cuarenta y dos, con archivo y línea."},
  {"id": "p10b", "escena": "prompt", "dur": 4.0},
  {"id": "p11", "escena": "plan2", "fuente": "pantalla 54:40, 55:40; vtt 54-55",
   "texto": "Paso siete: lee el plan. Encontró dos reglas incumplidas: el que primero vence debe salir primero, pero las fechas se ordenaban como texto; y no se despacha nada vencido ni por vencer hoy. Todo con archivo y línea, y sin tocar nada. Ahora tú decides: ejecutarlo o pedir ajustes."},
  {"id": "p12", "escena": "ventana", "fuente": "pantalla 57:30; vtt 57",
   "texto": "Paso ocho: revisa tu ventana con barra context. Desglosa el millón de tokens por categoría: solo las skills ocupan unos diez mil y las herramientas unos veintidós mil, sin que hayas escrito nada. El autocompactado puede dispararse desde los cuatrocientos mil. En la próxima sesión recortamos esa carga."},
  {"id": "p13", "escena": "cierre", "fuente": LMS,
   "texto": "Ese fue el recorrido: permisos, modelo, contexto, costo, repositorio, defecto, plan y ventana. El viernes once de diciembre, a las dos de la tarde, seguimos con repositorios complejos, contexto, automatización y ahorro de tokens."},
  {"id": "p13b", "escena": "cierre", "dur": 3.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "logra": {"rotulo": "Lo que vas a lograr",
            "lista": ["Elegir tus permisos y tu modelo", "Medir el contexto y el costo",
                      "Preparar el repositorio de práctica", "Pedir un plan en modo plan"]},
  "permisos": {"rotulo": "Elige tus permisos", "paso": "Permisos",
               "tomas": [toma("5:58", "6:07", D), toma("28:02", "28:05.2", P), toma("28:06.7", "28:11.4", P), dif(toma("10:20", "10:32", M), [440, 398, 740, 34])]},
  "modelos": {"rotulo": "Elige el modelo", "paso": "Modelo", "tomas": [toma("15:05", "15:35", T)]},
  "contexto": {"rotulo": "Mide el contexto", "paso": "Contexto",
               "tomas": [dif(dif(toma("29:16", "29:33", S), [860, 795, 610, 70]), [612, 316, 245, 36]), dif(toma("31:00", "31:22", S), [860, 795, 610, 70])]},
  "costo": {"rotulo": "Mide el costo", "paso": "Costo", "tomas": [toma("38:25", "38:55", U)]},
  "repo": {"rotulo": "Prepara y prueba el repositorio", "paso": "Repositorio",
           "tomas": [toma("46:30", "46:42", L), dif(toma("48:05", "48:35", TW, 0.25, TWT), [900, 548, 210, 34]), dif(dif(toma("49:20", "49:40", TW, 0.25, TWT), [900, 540, 210, 34]), [895, 812, 100, 32]), dif(dif(toma("50:32", "50:46", TW, 0.25), [605, 560, 140, 30]), [615, 812, 100, 32])]},
  "plan": {"rotulo": "Abre el modo plan", "paso": "Modo plan", "tomas": [toma("52:08", "52:25", PL1)]},
  "prompt": {"rotulo": "Pega el pedido", "num": 6, "donde": "Claude en modo plan", "prompt": PROMPT, "fuente": "chat 52:23"},
  "plan2": {"rotulo": "Lee el plan", "paso": "El plan",
            "tomas": [toma("54:40", "54:58", PW), toma("55:30", "55:45", PW)]},
  "ventana": {"rotulo": "Revisa la ventana con /context", "paso": "Ventana", "tomas": [dif(toma("57:12", "57:32", CX), [60, 440, 285, 140])]},
 },
 "cierre": {"titulo": "Lo que te llevas",
            "puntos": ["Permisos mínimos y respaldos", "Medir contexto y costo antes de gastar", "Modo plan: revisar antes de ejecutar"],
            "etiqueta": "Próxima sesión", "proxima": "Viernes 11 de diciembre · 2:00 p. m.",
            "tema": "Repositorios complejos, contexto, automatización y ahorro de tokens", "fuente": LMS},
}

LECTURA = {
 "c01": "Claude CLI · sesión 1 en un minuto.",
 "c02": "El contexto es un presupuesto: decir «ok» cuesta 4 tokens de salida, pero entran unos 42 000.",
 "c03": "Solo lectura, escritura en el espacio de trabajo o acceso total. Orden de reglas: negar, preguntar, permitir.",
 "c04": "Al profe le pasó: el agente borró la única copia de un experimento al liberar espacio. Haz respaldos y da permisos mínimos.",
 "c05": "El modo plan solo lee. En botica-fefo, Claude busca con Grep qué reglas incumple el issue 42, sin tocar nada.",
 "c06": "Viernes 11 de diciembre, 2:00 p. m.: repositorios complejos, contexto y ahorro de tokens.",
 "l01": "Claude CLI, sesión 1. Resumen de cinco minutos: contexto, permisos, costos y un plan sobre un repositorio real.",
 "l02": "Viste cuatro cosas: por qué el contexto es un presupuesto, cómo elegir permisos sin arriesgar tu trabajo, cómo medir lo que gastas y cómo pedirle un plan a Claude antes de tocar el código.",
 "l03": "Con claude -p pedimos «ok»: 4 tokens de salida, pero entran unos 42 000: el sistema, las herramientas y la memoria viajan en cada turno. La caché abarata, pero ocupa ventana.",
 "l04": "Mito: los subagentes ahorran dinero. No: protegen tu conversación, pero sus tokens se cobran.",
 "l05": "Cuando hablamos de contexto, es un presupuesto.",
 "l06": "Permisos: solo lectura, escritura en el espacio de trabajo o acceso total. Las reglas se evalúan en orden: negar, preguntar y permitir. Si apruebas varias veces, Claude te ofrece agregar una regla.",
 "l07": "Al profe le pasó: con el agente en modo automático pidió liberar espacio. Borró la única copia de un experimento, sin papelera, y por un fallo de respaldo, otras carpetas de modelos.",
 "l08": "Darle demasiados permisos también es un poco peligroso.",
 "l09": "Tercero, el modelo correcto. Haiku es el más rápido: sirve para buscar archivos. Opus o Sonnet solo para buscar salen muchísimo más caro. No le pidas a Haiku un facturador completo.",
 "l10": "Los comandos empiezan con una barra: clear limpia la conversación y compact la resume. Si cambias de carpeta, las herramientas cambian: trabaja dentro del proyecto.",
 "l11": "Cuarto, medir el costo. Con /cost ves las métricas: la sesión de prueba llegó a $1,67. Un plugin muestra tu cuota.",
 "l12": "Laboratorio en botica-fefo: git init, un primer commit y npm test, con 5 pruebas en verde. El despacho simulado saca 8 unidades de un lote que vence hoy y 22 de uno que vence en enero.",
 "l13": "Modo plan: con claude --permission-mode plan no se escribe en el proyecto. Pides una búsqueda dirigida, sin abrir data ni legacy, y Claude entrega un plan.",
 "l14": "El pedido fue este.",
 "l15": "El plan halló dos reglas incumplidas: sale primero el que vence primero (las fechas eran texto) y nada vencido ni por vencer hoy. Todo con archivo y línea.",
 "l16": "/context desglosa la ventana de 1 millón de tokens: skills, unos 10 000; herramientas, unos 22 000. El autocompactado puede dispararse desde los 400 000.",
 "l17": "Pruébalo tú: descarga botica-fefo de la lección, haz git init, corre npm test y abre Claude en modo plan.",
 "l18": "El contexto es un presupuesto, los permisos y respaldos te protegen y el modo plan te deja revisar antes de ejecutar. Viernes 11 de diciembre, 2:00 p. m.: repositorios complejos, contexto y ahorro de tokens.",
}
LECTURA.update({
 "p01": "Claude CLI · paso a paso de la sesión 1.",
 "p02": "Al terminar sabrás elegir permisos y modelo, medir contexto y costo, y pedir un plan antes de tocar el código. Son ocho pasos.",
 "p03": "Paso 1: elige tus permisos. Solo lectura, escritura en el espacio de trabajo o acceso total. Si apruebas varias veces, Claude te ofrece guardar una regla. Cuidado con el modo automático: ejecuta todo. Usa respaldos y el nivel más bajo que te sirva.",
 "p04": "Paso 2: elige el modelo. Pide la lista con su ventana y potencia. Haiku es rápido para buscar archivos; Sonnet programa bien; Opus razona mejor, pero cuesta más. No le pidas a Haiku una tarea grande.",
 "p05": "Paso 3: mide el contexto. Con claude -p pide que responda ok: 4 tokens de salida, pero entran unos 42 000. Un subagente no te ahorra dinero: sus tokens se cobran.",
 "p06": "Paso 4: mide el costo. Con /cost ves modelo, ingreso y costo total. En la clase, la sesión llegó a $1,67. Un plugin muestra cuánta cuota te queda.",
 "p07": "Paso 5: prepara el repositorio. Descarga botica-fefo y descomprímelo. Haz git init y un primer commit. Corre npm test: 5 pruebas en verde. Es tu línea base.",
 "p08": "Reproduce el defecto con un despacho simulado de paracetamol. Al pedir 30 unidades, salen 8 de un lote que vence hoy y 22 de uno de enero.",
 "p09": "Paso 6: abre Claude con claude --permission-mode plan y confía en la carpeta. En modo plan no se escribe nada en el proyecto.",
 "p10": "Pega el pedido: sin abrir data ni legacy, usa Grep y dime qué reglas incumple el issue 42, con archivo y línea.",
 "p11": "Paso 7: lee el plan. Dos reglas: sale primero el que vence primero (las fechas eran texto) y nada vencido ni por vencer hoy. Tú decides.",
 "p12": "Paso 8: /context desglosa 1 millón de tokens: skills, unos 10 000; herramientas, unos 22 000. El autocompactado puede dispararse desde 400 000.",
 "p13": "Recorrido: permisos, modelo, contexto, costo, repositorio, defecto, plan y ventana. Viernes 11 de diciembre, 2:00 p. m.: repositorios complejos y ahorro de tokens.",
})
for v in G["videos"].values():
    for s_ in v["segmentos"]:
        if s_["id"] in LECTURA:
            s_["lectura"] = LECTURA[s_["id"]]
    print(sum(len(s.get("texto", "").split()) for s in v["segmentos"]), "palabras")
json.dump(G, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
