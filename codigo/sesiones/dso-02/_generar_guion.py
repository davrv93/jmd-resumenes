#!/usr/bin/env python3
"""Genera dso-02/guion.json (corto + largo). Editar aquí y volver a correr."""
import json, os

SP  = [0, 40, 1512, 850]      # ventana del Harness partida (chat + navegador interno), sin barra de menús ni dock
CH  = [290, 40, 1222, 688]    # Harness sin partir: sin la barra lateral de sesiones
CR  = [0, 118, 1422, 800]     # Chrome a pantalla completa: solo la página, sin pestañas ni dock
MOD = [455, 114, 1057, 595]   # informe en Markdown (ventana emergente del monitor)
LMS = [303, 137, 1200, 675]   # lámina del LIVE en el LMS (sin pestañas, sin barra del LIVE)

def T(de, a, rec, dif=None):
    t = {"de": de, "a": a, "recorte": rec}
    if dif:
        t["difuminar"] = dif
    return t

# El «ls -l» del informe lleva el usuario de la Mac: se difumina en las dos posiciones de desplazamiento.
LS1 = [["47:07", "47:17", 650, 572, 135, 28]]
LS2 = [["47:18", "47:33", 650, 460, 135, 28]]
# Línea de estado del chat («Preparing to write files · /Users/…»): se difumina la ruta (x 200→600) mientras aparece.
def RUTA(*rangos, y=698):
    return [[a, b, 200, y - 6, 400, 34] for a, b in rangos]

G = {
 "id": "dso-02", "leccion": "dso-02",
 "curso": "DeepSeek, el orquestador",
 "sesion": "Sesión 2 · Mide, encadena y entrega",
 "fecha": "miércoles 2 de diciembre de 2026",
 "acento": "#7aa2ff",
 "pronuncia": ["DeepSeek", "Flash", "Ollama", "OpenRouter", "skill", "plugin", "subagente"],
 "zoom": "dso-02.mp4",
 "videos": {}
}

# ───────────────────────── 1 MINUTO ─────────────────────────
corto = {
 "titulo": "Un orquestador que <em>mide</em> y comprueba",
 "tag": "Resumen en 1 minuto",
 "segmentos": [
  {"id": "c01", "escena": "portada",
   "texto": "DeepSeek, el orquestador, sesión dos: mide, encadena y entrega software de calidad."},
  {"id": "c02", "escena": "reparte", "fuente": "vtt 02-04",
   "texto": "Un solo prompt reparte el trabajo. Le pides un scraper con cincuenta direcciones de prueba y un monitor en vivo, y le indicas que lo difícil lo pase al modelo Pro y lo sencillo lo deje en Flash. El agente decide con criterio quién hace cada parte."},
  {"id": "c02b", "escena": "reparte", "dur": 2.5},
  {"id": "c03", "escena": "ids", "fuente": "vtt 12-18",
   "texto": "Cada ejecución y cada subagente tienen su propio identificador. En el panel ves el del trabajo, el del agente y su progreso en tiempo real, porque lo que no se puede medir no se puede mejorar."},
  {"id": "c03b", "escena": "ids", "dur": 2.5},
  {"id": "c04", "escena": "evidencia", "fuente": "vtt 46-47",
   "texto": "Y nada se da por bueno sin evidencia. Un subagente creó un archivo y lo comprobó con cat y con ls: existe y dice justo lo esperado. Esa es la diferencia entre creer y verificar."},
  {"id": "c04b", "escena": "evidencia", "dur": 2.5},
  {"id": "c05", "escena": "cierre", "fuente": "lms deepseek-orquestador: curso de dos sesiones (course.yaml), esta es la segunda",
   "texto": "Con esto termina el curso. Gracias por orquestar con nosotros."},
  {"id": "c05b", "escena": "cierre", "dur": 3.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "reparte": {"rotulo": "Un prompt: lo difícil a Pro, lo sencillo a Flash",
              "tomas": [T("2:28", "2:40", CH), T("3:36", "4:00", CH)]},
  "ids": {"rotulo": "Cada ejecución y cada subagente, con su identificador",
          "tomas": [T("18:20", "19:10", SP), T("19:35", "20:10", SP, RUTA(("19:36", "19:46"), y=291))]},
  "evidencia": {"rotulo": "Se comprueba con cat y ls, no con fe",
                "tomas": [T("47:07", "47:17", MOD, LS1), T("47:18", "47:33", MOD, LS2)]},
 },
 "cierre": {"titulo": "En esta sesión",
            "puntos": ["Un prompt reparte: lo difícil a Pro, lo sencillo a Flash",
                       "Cada ejecución y subagente con su identificador",
                       "Resultados comprobados con evidencia"],
            "etiqueta": "Fin del curso", "proxima": "", "tema": "Gracias por orquestar"},
}
G["videos"]["corto"] = corto

# ───────────────────────── 5 MINUTOS ─────────────────────────
largo = {
 "titulo": "Mide, encadena y <em>entrega</em> con tu orquesta",
 "tag": "Resumen en 5 minutos",
 "segmentos": [
  {"id": "l01", "escena": "portada",
   "texto": "DeepSeek, el orquestador, sesión dos. Este es el resumen de cinco minutos: cómo medir a tus agentes, encadenarlos y entregar software con pruebas."},
  {"id": "l02", "escena": "logra", "fuente": "lms dso-02 objetivos",
   "texto": "En esta sesión viste tres cosas. Primero, medir el trabajo de cada agente: tiempo, tokens, costo y aciertos. Segundo, encadenar los pasos y reparar cuando algo falla. Y tercero, entregar software que pase sus pruebas."},
  {"id": "l02b", "escena": "logra", "dur": 3.0},
  {"id": "l03", "escena": "medir", "fuente": "vtt 01",
   "texto": "Empezamos por un problema real. Cuando ejecutas varias cosas al mismo tiempo, con modelos distintos, y no sabes cuánto consumió cada una, es muy difícil optimizar. Por eso el profe puso el tiempo y el tope como variables importantes."},
  {"id": "l03b", "escena": "medir", "dur": 2.0},
  {"id": "l04", "escena": "cita1", "fuente": "vtt 18",
   "texto": "Como dijo el profe en la clase: lo que no se puede medir no se puede mejorar."},
  {"id": "l04b", "escena": "cita1", "dur": 3.5},
  {"id": "l05", "escena": "reparte", "fuente": "vtt 03-04",
   "texto": "El prompt de la clase pide un scraper en Python. Inventa cincuenta direcciones de prueba, extrae el título y el precio de cada una, y corre en segundo plano. Mientras tanto, genera una página que se actualiza cada dos segundos con la línea del registro. Y trae una variante: lo difícil va al modelo Pro, y lo sencillo se queda en Flash."},
  {"id": "l05b", "escena": "reparte", "dur": 2.0},
  {"id": "l06", "escena": "prompt", "fuente": "vtt 03",
   "texto": "Este es el prompt, resumido, para que lo pruebes."},
  {"id": "l06b", "escena": "prompt", "dur": 4.0},
  {"id": "l07", "escena": "proveedores", "fuente": "vtt 08",
   "texto": "Los modelos no tienen que ser solo de DeepSeek. Agregas proveedores: con OpenRouter usas sus modelos gratuitos, y con Ollama usas los que ya tienes instalados en tu computadora. En el selector aparecen todos juntos."},
  {"id": "l07b", "escena": "proveedores", "dur": 2.0},
  {"id": "l08", "escena": "monitor", "fuente": "vtt 16-18",
   "texto": "Después se pidió un orquestador HTTP en un puerto, con un panel, un botón y los identificadores a la vista. La ejecución tiene el suyo, el trabajo en segundo plano tiene otro, y el subagente de extracción también. Una ejecución puede lanzar varias tareas escalonadas, y por eso necesitas saber cuál es cuál."},
  {"id": "l09", "escena": "monitor", "fuente": "vtt 18-21",
   "texto": "Pero las salidas estaban en inglés y el tablero no se entendía. Así que se pidió que los agentes y las tareas en segundo plano respondan en español, que puedas ver el reporte en Markdown y el JSON de cada tarea, y que el desplazamiento de la interfaz funcione bien."},
  {"id": "l10", "escena": "monitor", "fuente": "vtt 26-27",
   "texto": "¿Plugin o skill? El plugin genera un archivo exportable, pero solo funciona dentro del harness de DeepSeek. El skill es universal: lo puedes llevar a otras herramientas. Por eso se probó hacerlo como skill."},
  {"id": "l10b", "escena": "monitor", "dur": 2.0},
  {"id": "l11", "escena": "web", "fuente": "vtt 37-41",
   "texto": "Desde el monitor web también creas subagentes. Un pipeline muestra las etapas, y si una tarea demora demasiado, la delegas al modelo Pro y cambias de modelo sin perder nada. A un subagente se le pidió agregar un botón de actualizar página. Cuando pasó el minuto y medio, el tablero avisó que estaba demorando, y quedó el informe en Markdown."},
  {"id": "l12", "escena": "web", "fuente": "vtt 41-42",
   "texto": "Ojo con un detalle: el informe trae un aviso por la regla dos de la tarea. Pide verificación manual, porque no hubo pruebas en navegador. Sin pruebas, no se da por hecho."},
  {"id": "l12b", "escena": "web", "dur": 2.0},
  {"id": "l13", "escena": "evidencia", "fuente": "vtt 46-47",
   "texto": "Después se probó con evidencia. Un subagente creó y editó un archivo desde la terminal. Su informe dice que se comprobó con cat que el archivo existe y contiene el texto esperado, y que ls con la opción ele confirmó el archivo. Dar por bueno un resultado con pruebas, no con fe."},
  {"id": "l13b", "escena": "evidencia", "dur": 2.0},
  {"id": "l14", "escena": "equipo", "fuente": "vtt 47-49",
   "texto": "Con todo eso se pidió un skill reutilizable que arma el mismo tablero. Puede delegar a los modelos conectados, de Ollama y de OpenRouter, y lanzar cualquier requerimiento con un rol. El análisis lo hace el modelo Pro, y las ejecuciones las hace Flash en modo low."},
  {"id": "l15", "escena": "equipo", "fuente": "vtt 60",
   "texto": "Si no defines roles, el skill arma un equipo solo. Usualmente pone un investigador, un programador y un especialista en seguridad."},
  {"id": "l16", "escena": "equipo", "fuente": "vtt 64-65",
   "texto": "Al delegar, el cerebro decide las variables. Por ejemplo, Flash programa, un modelo local de código audita y uno gratuito de OpenRouter busca archivos, todos en paralelo. Lo local no te cobra nada."},
  {"id": "l16b", "escena": "equipo", "dur": 2.0},
  {"id": "l17", "escena": "cita2", "fuente": "vtt 65",
   "texto": "Y una advertencia del profe: hay que saber delegar, porque un modelo muy pequeño se empieza a confundir."},
  {"id": "l17b", "escena": "cita2", "dur": 3.5},
  {"id": "l18", "escena": "pruebalo", "fuente": "lms dso-02 prompt Mide y encadena",
   "texto": "Pruébalo tú: en la lección tienes el prompt Mide y encadena. Pídele a tu orquesta un flujo con pasos que se prueban y reparan, con tiempo, tokens y costo por paso."},
  {"id": "l18b", "escena": "pruebalo", "dur": 4.0},
  {"id": "l19", "escena": "cierre", "fuente": "lms deepseek-orquestador: curso de dos sesiones (course.yaml), esta es la segunda",
   "texto": "Para cerrar: mides lo que hace cada agente, encadenas y reparas, y entregas con pruebas. Con esto termina el curso. Gracias por orquestar con nosotros."},
  {"id": "l19b", "escena": "cierre", "dur": 4.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "logra": {"rotulo": "Qué vas a lograr",
            "lista": ["Medir tiempo, tokens, costo y aciertos de cada agente",
                      "Encadenar los pasos y reparar cuando algo falla",
                      "Entregar software verificado con pruebas"]},
  "medir": {"rotulo": "Sin medir, no hay cómo mejorar", "tomas": [T("1:30", "1:58", LMS)]},
  "cita1": {"cita": "Lo que no se puede medir, <em>no se puede mejorar</em>.", "autor": "El profe, en la clase"},
  "reparte": {"rotulo": "Un prompt reparte: Pro para lo difícil, Flash para lo sencillo",
              "tomas": [T("2:28", "2:40", CH), T("3:36", "4:00", CH), T("4:05", "4:35", CH)]},
  "prompt": {"fuente": "vtt 03 y chat de Zoom del profe", "rotulo": "Pruébalo con tu agente", "donde": "Chat de tu agente",
             "prompt": "Crea un script en Python llamado scraper.py que lea urls.txt (inventa 50 URLs de prueba) y extraiga el título y el precio. Ejecútalo en segundo plano y genera un monitor.html que se actualice cada 2 segundos. Delega lo sencillo a v4.1 flash y lo difícil a v4-pro."},
  "proveedores": {"rotulo": "Proveedores: OpenRouter y Ollama", "tomas": [T("2:42", "3:08", CH)]},
  "monitor": {"rotulo": "El monitor: identificadores, español y skill",
              "tomas": [T("16:25", "17:05", SP, RUTA(("16:25", "16:32"), ("16:58", "17:05"))), T("18:20", "19:10", SP),
                        T("19:35", "20:10", SP, RUTA(("19:36", "19:46"), y=291)),
                        T("21:40", "22:40", SP), T("24:20", "25:00", SP, RUTA(("24:20", "24:24"), ("24:26", "24:32"))),
                        T("27:10", "27:55", SP, RUTA(("27:12", "27:14"), ("27:20", "27:30")))]},
  "web": {"rotulo": "Subagentes desde la web y verificación manual",
          "tomas": [T("37:30", "38:05", CR), T("39:30", "40:10", CR), T("41:00", "41:25", CR), T("42:00", "42:40", CR)]},
  "evidencia": {"rotulo": "Evidencia con cat y ls",
                "tomas": [T("47:07", "47:17", MOD, LS1), T("47:18", "47:33", MOD, LS2)]},
  "equipo": {"rotulo": "Un skill con roles: análisis con Pro, ejecución con Flash",
             "tomas": [T("48:30", "49:20", SP), T("63:20", "63:55", SP), T("65:15", "65:55", SP), T("66:00", "66:40", SP)]},
  "cita2": {"cita": "Hay que saber delegar: si le das la tarea a un modelo muy pequeño, <em>se empieza a confundir</em>.",
            "autor": "El profe, en la clase"},
  "pruebalo": {"fuente": "lms dso-02", "rotulo": "Pruébalo tú", "enlace": "jmd-learn.online/lessons/dso-02/",
               "pasos": ["Abre la lección y copia el prompt «Mide y encadena»",
                         "Pídele a tu orquesta un flujo programa, prueba, revisa y repara",
                         "Registra tiempo, tokens y costo de cada paso"]},
 },
 "cierre": {"titulo": "Lo que te llevas",
            "puntos": ["Medir tiempo, tokens, costo y aciertos de cada agente",
                       "Encadenar los pasos y reparar cuando algo falla",
                       "Entregar con pruebas, no con fe"],
            "etiqueta": "Fin del curso", "proxima": "", "tema": "Gracias por orquestar"},
}
G["videos"]["largo"] = largo

LECTURA = {
 "c01": "DeepSeek, el orquestador, sesión dos: mide, encadena y entrega.",
 "c02": "Un solo prompt reparte el trabajo: lo difícil va al modelo Pro y lo sencillo se queda en Flash. El agente decide con criterio.",
 "c03": "Cada ejecución y cada subagente tienen su identificador. Ves el del trabajo y el del agente en vivo. Lo que no se mide no se mejora.",
 "c04": "Nada se da por bueno sin evidencia. Un subagente creó un archivo y lo comprobó con cat y ls. Creer no es verificar.",
 "c05": "Termina el curso. Gracias por orquestar.",
 "l01": "DeepSeek, el orquestador, sesión dos. Resumen de cinco minutos: mide, encadena y entrega con pruebas.",
 "l02": "Viste tres cosas. Primero, medir el trabajo de cada agente. Segundo, encadenar y reparar. Tercero, entregar con pruebas.",
 "l03": "Cuando ejecutas varias cosas con modelos distintos y no sabes cuánto consumió cada una, es difícil optimizar. Importan el tiempo y el tope.",
 "l04": "Lo que no se puede medir no se puede mejorar.",
 "l05": "El prompt pide un scraper en Python con cincuenta direcciones de prueba, que corre en segundo plano y genera una página que se actualiza cada dos segundos. Lo difícil va a Pro y lo sencillo a Flash.",
 "l06": "Este es el prompt, resumido.",
 "l07": "Con OpenRouter usas modelos gratuitos. Con Ollama, los que ya instalaste en tu computadora. En el selector aparecen todos.",
 "l08": "Se pidió un orquestador HTTP en un puerto, con panel, botón e identificadores. La ejecución, el trabajo en segundo plano y el subagente tienen el suyo.",
 "l09": "Las salidas estaban en inglés. Se pidió español, el reporte en Markdown y el JSON de cada tarea, y un desplazamiento que funcione.",
 "l10": "El plugin es exportable, pero solo funciona en el harness de DeepSeek. El skill es universal, por eso se probó como skill.",
 "l11": "Desde la web creas subagentes. Un pipeline muestra las etapas. Si algo demora, lo delegas a Pro. Pasado el minuto y medio, el tablero avisó que demoraba.",
 "l12": "El informe pide verificación manual por la regla dos: no hubo pruebas en navegador. Sin pruebas, no se da por hecho.",
 "l13": "Un subagente creó un archivo. El informe dice que se comprobó con cat y que ls lo confirmó. Resultado con pruebas, no con fe.",
 "l14": "Se pidió un skill reutilizable que arma el tablero y delega a Ollama y OpenRouter. El análisis lo hace Pro y la ejecución, Flash en low.",
 "l15": "Sin roles, el skill arma un equipo: un investigador, un programador y un especialista en seguridad.",
 "l16": "El cerebro decide las variables: Flash programa, un modelo local audita y uno gratuito busca archivos, en paralelo. Lo local no cobra.",
 "l17": "Hay que saber delegar: un modelo muy pequeño se empieza a confundir.",
 "l18": "Pruébalo tú. En la lección: el prompt Mide y encadena. Pide un flujo que se prueba y repara.",
 "l19": "Mides, encadenas y entregas con pruebas. Termina el curso. Gracias por orquestar.",
}
for v in G["videos"].values():
    for s_ in v["segmentos"]:
        if s_["id"] in LECTURA:
            s_["lectura"] = LECTURA[s_["id"]]
    n = sum(len(s.get("texto", "").split()) for s in v["segmentos"])
    print(len(v["segmentos"]), "segmentos,", n, "palabras")
json.dump(G, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
