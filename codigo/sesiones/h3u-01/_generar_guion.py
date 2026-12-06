#!/usr/bin/env python3
"""Genera h3u-01/guion.json (corto + largo). Editar aquí y volver a correr."""
import json, os
S  = [448, 150, 1328, 747]    # diapositiva del LIVE (sin la lista lateral ni la barra del LIVE)
W  = [128, 138, 1554, 874]    # contenido del navegador (sin pestañas, menú ni dock)
V  = [780, 214, 360, 560]     # video vertical de la clase (sin controles)
C1 = [720, 160, 820, 461]     # chat del agente (sin la lista de proyectos)
EJ = [300, 138, 1380, 776]    # clips de ejemplo
D  = [760, 205, 410, 660]     # reproductor con el clip del cachorro
WO = [660, 270, 440, 710]     # reproductor con el lobo
K  = [530, 200, 860, 484]     # chat de DeepSeek (solo el texto)


def t(de, a, rec):
    return {"de": de, "a": a, "recorte": rec}


G = {"id": "h3u-01", "leccion": "h3u-01",
     "curso": "H3 UltraLite", "sesion": "Sesión 1 · MiniMax H3 en tu computadora",
     "fecha": "martes 1 de diciembre de 2026", "acento": "#a78bfa",
     "pronuncia": ["MiniMax", "tokens", "DeepSeek Harness", "JM VideoGen"],
     "videos": {}}
LMS = "lms h3u-02 title «Sesión 2 · Del pedido al video con sonido»"
CIERRE_T = "Del pedido al video con sonido"

G["videos"]["corto"] = {
 "titulo": "Un video con IA, <em>en tu computadora</em>", "tag": "Resumen en 1 minuto",
 "segmentos": [
  {"id": "c01", "escena": "portada", "dicho": "H3 UltraLite sesión uno MiniMax H3", "voz": "Hache tres UltraLite, sesión uno: MiniMax hache tres en tu computadora.",
   "texto": "H3 UltraLite, sesión uno: MiniMax H3 en tu computadora."},
  {"id": "c02", "escena": "peso", "fuente": "vtt 05; pantalla 05:35",
   "texto": "Estos modelos pesan mucho. Uno de catorce gigas, en una computadora con veinticuatro de memoria, deja solo diez para todo lo demás; con ocho, ni siquiera entra.",
   "lectura": "Un modelo de 14 GB en un equipo de 24 GB deja solo 10 GB para todo lo demás."},
  {"id": "c02b", "escena": "peso", "dur": 1.5},
  {"id": "c03", "escena": "tokens", "fuente": "vtt 09",
   "texto": "Todo empieza con tu frase. Un codificador de texto la convierte en tokens, y el modelo limpia ruido paso a paso hasta formar video y sonido.",
   "lectura": "Tu frase pasa a tokens y el modelo limpia ruido paso a paso hasta formar video y sonido."},
  {"id": "c03b", "escena": "tokens", "dur": 1.5},
  {"id": "c04", "escena": "instalar", "fuente": "vtt 17-19; vtt 35",
   "voz": "Para usarlo, descargas Jota Eme VideoGen del repositorio y lo instalas; te escanea el equipo y te dice qué puedes hacer. Si usas un agente, pídele: instala este programa en mi computadora.",
   "texto": "Para usarlo, descargas JM VideoGen del repositorio y lo instalas; te escanea el equipo y te dice qué puedes hacer. Si usas un agente, pídele: instala este programa en mi computadora.",
   "lectura": "Descargas JM VideoGen, lo instalas y te escanea el equipo. O le pides a tu agente que lo instale."},
  {"id": "c04b", "escena": "instalar", "dur": 1.5},
  {"id": "c05", "escena": "pedido", "fuente": "vtt 28, 46, 57",
   "texto": "Escribes tu pedido, bien específico, y se pone en cola. En el modo rápido, el clip del cachorro con su pelota salió en unos cuatro minutos.",
   "lectura": "Escribes tu pedido y se pone en cola. En el modo rápido, el clip salió en unos 4 minutos."},
  {"id": "c05b", "escena": "pedido", "dur": 1.5},
  {"id": "c06", "escena": "cierre", "fuente": LMS,
   "texto": "Siguiente: sesión dos, del pedido al video con sonido.",
   "lectura": "Siguiente: sesión 2, del pedido al video con sonido."},
  {"id": "c06b", "escena": "cierre", "dur": 1.5},
 ],
 "escenas": {
  "portada": {"min": 4},
  "peso": {"rotulo": "El modelo pesa más que tu RAM libre", "tomas": [t("5:35", "5:55", S), t("6:25", "6:45", W)]},
  "tokens": {"rotulo": "De tu frase al video", "tomas": [t("8:58", "9:28", V)]},
  "instalar": {"rotulo": "Instalar JM VideoGen", "tomas": [t("18:05", "18:25", W), t("19:30", "19:48", W), t("36:40", "36:55", C1)]},
  "pedido": {"rotulo": "Tu pedido, en cola, y sale el clip", "tomas": [t("46:40", "47:10", W), t("37:35", "37:50", D), t("57:30", "57:50", W)]},
 },
 "cierre": {"titulo": "En esta sesión",
            "puntos": ["Por qué el modelo cabe en tu equipo", "De la frase al video, paso a paso", "Instalar JM VideoGen y pedir tu primer clip"],
            "etiqueta": "Siguiente", "proxima": "Sesión 2", "tema": CIERRE_T, "fuente": LMS},
}

G["videos"]["largo"] = {
 "titulo": "MiniMax H3 en <em>tu computadora</em>", "tag": "Resumen en 5 minutos",
 "segmentos": [
  {"id": "l01", "escena": "portada", "fuente": "lms h3u-01 title", "dicho": "H3 UltraLite sesión uno MiniMax H3", "voz": "Hache tres UltraLite, sesión uno. Este es el resumen de cinco minutos: cómo correr MiniMax hache tres en tu propia computadora.",
   "texto": "H3 UltraLite, sesión uno. Este es el resumen de cinco minutos: cómo correr MiniMax H3 en tu propia computadora."},
  {"id": "l02", "escena": "logra", "fuente": "vtt 05-72",
   "texto": "En esta sesión viste cuatro cosas. Primero, por qué un modelo tan pesado cabe en tu equipo. Segundo, cómo una frase se convierte en video con sonido. Tercero, cómo instalar JM VideoGen. Y cuarto, cómo escribir pedidos y animar una foto.",
   "voz": "En esta sesión viste cuatro cosas. Primero, por qué un modelo tan pesado cabe en tu equipo. Segundo, cómo una frase se convierte en video con sonido. Tercero, cómo instalar Jota Eme VideoGen. Y cuarto, cómo escribir pedidos y animar una foto."},
  {"id": "l02b", "escena": "logra", "dur": 3.0},
  {"id": "l03", "escena": "peso", "fuente": "vtt 05; pantalla 05:35",
   "texto": "Empecemos por el problema: el peso. Un modelo de catorce gigas, en una computadora con veinticuatro de memoria, deja solo diez para el sistema y los demás programas. Si tu equipo tiene ocho, ni siquiera entra. Y la nube tampoco es la salida: las cuotas son restrictivas y generar video con audio sale caro."},
  {"id": "l03b", "escena": "peso", "dur": 2.5},
  {"id": "l04", "escena": "tokens", "fuente": "vtt 03, 09; pantalla 04:30",
   "texto": "Entonces, ¿cómo nace un video? Todo empieza con tu frase: un codificador de texto la traduce al idioma del modelo y la convierte en tokens. Después, el modelo arranca de puro ruido, puntitos de colores al azar, y lo limpia en siete pasos hasta formar el video y el audio. Es lo que viste con el zorrito de la demostración: en cada paso se ve más claro."},
  {"id": "l04b", "escena": "tokens", "dur": 2.5},
  {"id": "l05", "escena": "cuant", "fuente": "vtt 07-10; pantalla 06:30",
   "texto": "Para que quepa se usan dos trucos. El primero es cuantizar: cada peso del modelo tiene muchos decimales, y se redondea a pocos niveles. De dieciséis bits por peso se baja a unos tres coma cuatro, y el modelo adelgaza sin perder casi calidad. El segundo es leerlo por partes: cada bloque viaja del disco a la gráfica, calcula y se libera."},
  {"id": "l05b", "escena": "cuant", "dur": 2.5},
  {"id": "l06", "escena": "cita", "fuente": "vtt 11",
   "texto": "Y la regla que más repitió el profe: lo que no le dices al modelo, se lo inventa. Por eso el pedido tiene que ser bien específico."},
  {"id": "l06b", "escena": "cita", "dur": 3.5},
  {"id": "l07", "escena": "ejemplos", "fuente": "vtt 12-15; pantalla 13:00, 17:35",
   "texto": "Mira qué se puede lograr. El profe probó fotos que le enviaron: una perrita negra que camina hacia la puerta, y un gatito persa que cierra los ojos y ronronea. La foto se anima, aunque a veces hay leves distorsiones en el movimiento o en algún rasgo."},
  {"id": "l07b", "escena": "ejemplos", "dur": 2.5},
  {"id": "l08", "escena": "instalar", "fuente": "vtt 18-19",
   "voz": "Para instalarlo, descargas el repositorio público de Jota Eme VideoGen. Dentro hay una carpeta instalador, con un archivo para Windows y otro para Mac. Al abrirlo, escanea tu equipo y te dice qué puedes hacer: foto viva, video rápido, motor de calidad y traductor. El profe recomienda dejar unos veinticinco gigas libres, porque si no se cuelga.",
   "texto": "Para instalarlo, descargas el repositorio público de JM VideoGen. Dentro hay una carpeta instalador, con un archivo para Windows y otro para Mac. Al abrirlo, escanea tu equipo y te dice qué puedes hacer: foto viva, video rápido, motor de calidad y traductor. El profe recomienda dejar unos veinticinco gigas libres, porque si no se cuelga."},
  {"id": "l08b", "escena": "instalar", "dur": 2.5},
  {"id": "l09", "escena": "harness", "fuente": "vtt 31-36; pantalla 38:00",
   "texto": "Si prefieres que alguien lo instale por ti, usa un agente, como DeepSeek Harness. Abres una sesión nueva, eliges la carpeta y escribes: instala este programa en mi computadora, con todos sus prerrequisitos. El agente revisa tu disco, descarga lo que falta y te avisa si algo no cabe."},
  {"id": "l09b", "escena": "harness", "dur": 2.5},
  {"id": "l10", "escena": "prompt", "fuente": "vtt 28",
   "texto": "Así se ve un pedido específico. Describe al cachorro, el prado, la hora del día, la pelota naranja en el hocico y hasta cómo se mueve la cámara. Todo queda dicho en el pedido."},
  {"id": "l10b", "escena": "prompt", "dur": 4.0},
  {"id": "l11", "escena": "cola", "dicho": "JM Video Gen no te obliga", "fuente": "vtt 30, 46; pantalla 47:00",
   "texto": "JM VideoGen no te obliga a esperar frente a la pantalla: cada pedido entra en una cola. Puedes ir creando varias ideas y dejarlo trabajando solo. En pantalla ves en qué paso va y cuánto falta. El primer paso sirve de medida: en la clase tomó un minuto con quince segundos.",
   "voz": "Jota Eme VideoGen no te obliga a esperar frente a la pantalla: cada pedido entra en una cola. Puedes ir creando varias ideas y dejarlo trabajando solo. En pantalla ves en qué paso va y cuánto falta. El primer paso sirve de medida: en la clase tomó un minuto con quince segundos."},
  {"id": "l11b", "escena": "cola", "dur": 2.5},
  {"id": "l12", "escena": "variante", "fuente": "vtt 63; pantalla 63:45",
   "texto": "Antes de crear, eliges la resolución, el formato horizontal o vertical y la duración: tres, cuatro o seis segundos. Más grande demora un poco más. Y está la variante, que es la semilla: si la conservas, repites el mismo resultado; si la cambias, el mismo pedido te da otro."},
  {"id": "l12b", "escena": "variante", "dur": 2.5},
  {"id": "l13", "escena": "foto", "fuente": "vtt 71; pantalla 71:35",
   "texto": "También puedes animar una foto. Un asistente envió la ilustración de un lobo y DeepSeek ayudó a redactar el pedido en inglés: un aullido, sin música y sin deformar el dibujo. Salió un clip de dos segundos en el que el lobo abre la boca y aúlla. Eso sí, el profe aclara que el audio no es lo más fuerte del modelo."},
  {"id": "l13b", "escena": "foto", "dur": 2.5},
  {"id": "l14", "escena": "pruebalo", "fuente": "vtt 17",
   "texto": "Pruébalo tú: el repositorio de JM VideoGen es público. Descárgalo, pídele a tu agente que lo instale y escribe tu primer pedido.",
   "voz": "Pruébalo tú: el repositorio de Jota Eme VideoGen es público. Descárgalo, pídele a tu agente que lo instale y escribe tu primer pedido."},
  {"id": "l14b", "escena": "pruebalo", "dur": 4.0},
  {"id": "l15", "escena": "cierre", "fuente": LMS,
   "texto": "Para cerrar: ya sabes por qué el modelo cabe en tu equipo, cómo instalar JM VideoGen y cómo escribir un pedido específico. Siguiente: sesión dos, del pedido al video con sonido.",
   "voz": "Para cerrar: ya sabes por qué el modelo cabe en tu equipo, cómo instalar Jota Eme VideoGen y cómo escribir un pedido específico. Siguiente: sesión dos, del pedido al video con sonido."},
  {"id": "l15b", "escena": "cierre", "dur": 4.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "logra": {"rotulo": "Qué vas a lograr", "lista": ["Entender por qué el modelo cabe en tu equipo", "Seguir el camino de una frase hasta el video", "Instalar JM VideoGen en tu computadora", "Escribir pedidos y animar una foto"]},
  "peso": {"rotulo": "El problema: el peso", "tomas": [t("5:35", "5:55", S), t("6:00", "6:12", S)]},
  "tokens": {"rotulo": "De la frase al video", "tomas": [t("4:15", "4:45", S), t("8:58", "9:28", V)]},
  "cuant": {"rotulo": "Cuantizar y leer por partes", "tomas": [t("6:25", "6:45", W), t("9:40", "9:58", V), t("10:05", "10:45", V)]},
  "cita": {"cita": "Lo que nosotros no le digamos, <em>se lo va a inventar</em>.", "autor": "El profe, en la clase"},
  "ejemplos": {"rotulo": "Clips hechos desde una foto", "tomas": [t("12:55", "13:15", EJ), t("17:30", "17:45", EJ)]},
  "instalar": {"rotulo": "Instalar JM VideoGen", "tomas": [t("18:05", "18:25", W), t("19:30", "19:48", W)]},
  "harness": {"rotulo": "Un agente lo instala por ti", "tomas": [t("32:00", "32:20", W), t("36:40", "36:55", C1), t("38:00", "38:20", C1)]},
  "prompt": {"rotulo": "Un pedido específico", "donde": "JM VideoGen · ¿Qué quieres ver?",
             "prompt": "Un cachorro golden retriever corriendo alegremente por un prado verde al atardecer, llevando una pelota de tenis naranja en el hocico. Las orejas y la lengua se mueven con el viento. Cámara en travelling lateral siguiendo al perro. Estilo cinematográfico, luz natural cálida."},
  "cola": {"rotulo": "Cada pedido entra en cola", "tomas": [t("46:40", "47:10", W), t("47:30", "47:50", W)]},
  "variante": {"rotulo": "Tamaño, duración y variante", "tomas": [t("63:00", "63:20", W), t("63:40", "64:10", W)]},
  "foto": {"rotulo": "Animar una foto", "tomas": [t("61:30", "61:45", K), t("71:35", "71:55", WO)]},
  "pruebalo": {"rotulo": "Pruébalo tú", "enlace": "github.com/davrv93/jm-videogen",
               "pasos": ["Descarga el repositorio (Code → Download ZIP)", "Pídele a tu agente: instala este programa en mi computadora", "Escribe tu pedido y deja el clip en cola"]},
 },
 "cierre": {"titulo": "Lo que te llevas",
            "puntos": ["Cuantizar y leer por partes hace que el modelo quepa", "Un pedido específico evita que el modelo invente", "JM VideoGen pone tus pedidos en cola"],
            "etiqueta": "Siguiente", "proxima": "Sesión 2", "tema": CIERRE_T, "fuente": LMS},
}

LECTURA = {
 "l01": "H3 UltraLite, sesión 1. Resumen de cinco minutos: MiniMax H3 en tu computadora.",
 "l02": "Viste cuatro cosas: por qué el modelo cabe en tu equipo, de la frase al video, instalar JM VideoGen y escribir pedidos.",
 "l03": "El problema es el peso: un modelo de 14 GB en 24 GB de memoria deja solo 10 GB. Con 8 GB, no entra.",
 "l04": "Tu frase pasa a tokens. El modelo parte de ruido y lo limpia en 7 pasos hasta formar video y audio.",
 "l05": "Truco 1: cuantizar, de 16 bits por peso a unos 3,4. Truco 2: leerlo por partes, bloque a bloque.",
 "l06": "La regla del profe: lo que no le dices al modelo, se lo inventa. Sé específico.",
 "l07": "Fotos que se animan: una perrita que camina y un gatito que ronronea. A veces hay leves distorsiones.",
 "l08": "Descarga el repositorio de JM VideoGen. Al abrirlo escanea tu equipo. Deja unos 25 GB libres.",
 "l09": "Un agente como DeepSeek Harness lo instala por ti: «instala este programa en mi computadora».",
 "l10": "Un pedido específico describe al cachorro, el prado, la hora, la pelota y la cámara.",
 "l11": "Cada pedido entra en una cola y ves en qué paso va. El primer paso tomó 1 min 15 s.",
 "l12": "Elige tamaño, formato y duración de 3, 4 o 6 s. La variante es la semilla: consérvala para repetir.",
 "l13": "También puedes animar una foto: un lobo que aúlla, en un clip de 2 s. El audio no es su fuerte.",
 "l14": "Pruébalo tú: el repositorio es público. Descárgalo y escribe tu primer pedido.",
 "l15": "Ya sabes por qué el modelo cabe, cómo instalarlo y cómo pedir. Siguiente: sesión 2, del pedido al video con sonido.",
}
for v in G["videos"].values():
    for s_ in v["segmentos"]:
        if s_["id"] in LECTURA:
            s_["lectura"] = LECTURA[s_["id"]]
    n = sum(len((s.get("voz") or s.get("texto", "")).split()) for s in v["segmentos"])
    print(len(v["segmentos"]), "segmentos,", n, "palabras")
json.dump(G, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
