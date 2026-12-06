#!/usr/bin/env python3
"""Genera h3u-02/guion.json (corto + largo). Editar aquí y volver a correr."""
import json, os

SL = [4, 68, 1504, 846]        # láminas de la invitada (pantalla compartida, sin la cámara)
PG = [0, 126, 1404, 790]       # navegador del profe: solo la página (sin pestañas, barra de menús ni dock), 16:9
ES = [0, 130, 1000, 562]       # JM VideoGen, panel de Escenas (sin la galería de la derecha)


def t(de, a, rec):
    return {"de": de, "a": a, "recorte": rec}


H3 = "lms h3u-02 title / vtt 98"
LMS = "lms h3u-03 title (la sesión 3 cae el mismo día de la publicación: sin fecha)"

G = {
    "id": "h3u-02", "leccion": "h3u-02",
    "curso": "H3 UltraLite",
    "sesion": "Sesión 2 · Del pedido al video con sonido",
    "fecha": "miércoles 2 de diciembre de 2026",
    "acento": "#a78bfa",
    "pronuncia": ["AnimateDiff-Lightning", "DreamShaper", "MobileStyleGAN", "MicroImage Studio", "DeepSeek"],
    "videos": {},
}

# ───────────── 1 MINUTO ─────────────
G["videos"]["corto"] = {
    "titulo": "Del pedido al <em>video con sonido</em>",
    "tag": "Resumen en 1 minuto",
    "segmentos": [
        {"id": "c01", "escena": "portada", "fuente": H3,
         "texto": "H3 UltraLite, sesión dos: del pedido al video con sonido.",
         "voz": "Hache tres UltraLite, sesión dos: del pedido al video con sonido.",
         "dicho": "H3 UltraLite sesión dos",
         "lectura": "H3 UltraLite, sesión dos."},
        {"id": "c02", "escena": "pedido", "fuente": "vtt 14, 21, 71-76",
         "texto": "Un pedido con estructura gana a uno escrito al azar. Antes de generar, defines la referencia, el estilo de dibujo, la paleta y los detalles que la IA debe respetar. Así no pierdes tiempo iterando.",
         "lectura": "Un pedido con estructura gana a uno al azar: referencia, estilo, paleta y detalles."},
        {"id": "c03", "escena": "modelos", "fuente": "vtt 15",
         "texto": "Para animarlo usamos AnimateDiff-Lightning y DreamShaper: modelos de difusión, ligeros, que dan resultados interesantes.",
         "lectura": "AnimateDiff-Lightning y DreamShaper: modelos de difusión, ligeros."},
        {"id": "c04", "escena": "invitada", "fuente": "vtt 26-31",
         "texto": "Una artista visual invitada mostró qué hace memorable a un personaje: una dicotomía, matices de personalidad y detalles únicos, siempre con criterio humano.",
         "lectura": "Qué hace memorable a un personaje: dicotomía, matices y detalles únicos."},
        {"id": "c05", "escena": "jmvideo", "fuente": "vtt 96-98",
         "texto": "Con JM VideoGen repasamos cómo se anima una mascota y se transforma en un lobo realista, con el pedido que DeepSeek escribe en español y en inglés.",
         "dicho": "Con JM Video Gen repasamos cómo se anima una mascota",
         "voz": "Con Jota Eme VideoGen repasamos cómo se anima una mascota y se transforma en un lobo realista, con el pedido que DeepSeek escribe en español y en inglés.",
         "lectura": "JM VideoGen anima una mascota; DeepSeek escribe el pedido."},
        {"id": "c06", "escena": "filtro", "fuente": "vtt 111-114",
         "texto": "Y el motor de imágenes del profe evalúa cada resultado: si no supera el puntaje mínimo, no lo muestra.",
         "lectura": "Si no supera el puntaje mínimo, el motor no lo muestra."},
        {"id": "c07", "escena": "cierre", "fuente": LMS,
         "texto": "Siguiente: sesión tres, tu video final en vertical HD, con logo y etiqueta.",
         "voz": "Siguiente: sesión tres, tu video final en vertical hache de, con logo y etiqueta.",
         "lectura": "Siguiente: tu video final en vertical HD, con logo y etiqueta."},
        {"id": "c07b", "escena": "cierre", "dur": 1.5},
    ],
    "escenas": {
        "portada": {"min": 4},
        "pedido": {"rotulo": "Un pedido con estructura",
                   "tomas": [t("64:30", "65:10", SL), t("46:50", "47:30", SL)]},
        "modelos": {"rotulo": "AnimateDiff-Lightning y DreamShaper",
                    "tomas": [t("11:00", "11:20", PG), t("15:30", "15:50", PG)]},
        "invitada": {"rotulo": "Qué hace memorable a un personaje",
                     "tomas": [t("22:10", "22:50", SL), t("26:40", "27:20", SL), t("29:30", "30:10", SL)]},
        "jmvideo": {"rotulo": "JM VideoGen: de la ficha al video",
                    "tomas": [t("96:40", "97:20", PG), t("104:10", "104:40", PG)]},
        "filtro": {"rotulo": "Un filtro por puntaje mínimo",
                   "tomas": [t("111:30", "112:00", PG), t("112:30", "113:00", PG)]},
    },
    "cierre": {"titulo": "En esta sesión",
               "puntos": ["Pedido con estructura: referencia, estilo y paleta", "Qué hace memorable a un personaje", "JM VideoGen y el filtro por puntaje"],
               "etiqueta": "Siguiente sesión", "proxima": "",
               "tema": "Tu video final: vertical HD, con logo y etiqueta", "fuente": LMS},
}

# ───────────── 5 MINUTOS ─────────────
PROMPT = ("Quiero generar un video con H3: un movimiento de cámara que se aleja mostrando la armadura del soldado, "
          "con un destello de luz, de 4 segundos, y con un efecto de brillo estelar. Dame el prompt en español y en inglés.")
G["videos"]["largo"] = {
    "titulo": "Del pedido al <em>video con sonido</em>",
    "tag": "Resumen en 5 minutos",
    "segmentos": [
        {"id": "l01", "escena": "portada", "fuente": H3,
         "texto": "H3 UltraLite, sesión dos. Este es el resumen de cinco minutos: cómo pasar de un pedido pensado a un video con sonido, en tu propia computadora.",
         "dicho": "H3 UltraLite sesión dos",
         "voz": "Hache tres UltraLite, sesión dos. Este es el resumen de cinco minutos: cómo pasar de un pedido pensado a un video con sonido, en tu propia computadora.",
         "lectura": "H3 UltraLite, sesión dos. Del pedido pensado al video con sonido."},
        {"id": "l02", "escena": "logra", "fuente": "vtt 14, 21, 73, 98, 102",
         "texto": "En esta sesión viste cuatro cosas. Primero, cómo escribir un pedido con estructura. Segundo, cómo elegir referencia, estilo y paleta antes de generar. Tercero, cómo animar tu personaje con JM VideoGen. Y cuarto, cómo leer los errores y conocer los límites del modelo.",
         "voz": "En esta sesión viste cuatro cosas. Primero, cómo escribir un pedido con estructura. Segundo, cómo elegir referencia, estilo y paleta antes de generar. Tercero, cómo animar tu personaje con Jota Eme VideoGen. Y cuarto, cómo leer los errores y conocer los límites del modelo.",
         "lectura": "Viste cuatro cosas: pedido con estructura, referencia, estilo y paleta, JM VideoGen y los límites del modelo."},
        {"id": "l02b", "escena": "logra", "dur": 3.0},
        {"id": "l03", "escena": "azar", "fuente": "vtt 14, 21, 46",
         "texto": "Primero, del azar a la estrategia. Si le das a la IA una imagen cualquiera y un pedido suelto, te devuelve algo muy distinto de lo que tenías en mente, y terminas iterando una y otra vez. Con una estrategia previa ahorras ese tiempo. La artista visual invitada lo planteó así: tú eres el director de arte, y la IA es el ilustrador. Tú defines todo, y la IA dibuja. Esa estrategia es lo que evita que la IA se mande sola.",
         "lectura": "Un pedido suelto te devuelve algo distinto de lo que imaginabas. Con estrategia previa, tú diriges el arte y la IA ilustra."},
        {"id": "l03b", "escena": "azar", "dur": 2.5},
        {"id": "l04", "escena": "modelos", "fuente": "vtt 12, 15",
         "texto": "Segundo, los modelos. Para animar usamos AnimateDiff-Lightning y DreamShaper. Los elegimos por tres razones: son ligeros, dan resultados interesantes y son modelos de difusión, que usan otro tipo de procesamiento que un modelo de texto.",
         "lectura": "Usamos AnimateDiff-Lightning y DreamShaper: ligeros, con buenos resultados y de difusión, otro tipo de procesamiento."},
        {"id": "l04b", "escena": "modelos", "dur": 2.5},
        {"id": "l05", "escena": "memorable", "fuente": "vtt 26-31",
         "texto": "Tercero, qué hace memorable a un personaje. La invitada marcó tres ideas. Una dicotomía: dos rasgos que parecen contradictorios, como un científico que termina siendo místico. Matices de personalidad, que lo alejan de lo genérico. Y detalles únicos, como una capa o una gorra que siempre lleva. Detrás de todo eso hay criterio humano, y esa es la diferencia.",
         "lectura": "Tres ideas: una dicotomía, matices de personalidad y detalles únicos. Detrás hay criterio humano."},
        {"id": "l05b", "escena": "memorable", "dur": 2.5},
        {"id": "l06", "escena": "cita", "fuente": "vtt 57",
         "texto": "Y una frase para quedarse: absolutamente todo nace de referencias.",
         "lectura": "Absolutamente todo nace de referencias."},
        {"id": "l06b", "escena": "cita", "dur": 1.5},
        {"id": "l07", "escena": "estilo", "fuente": "vtt 40-49, 55",
         "texto": "Cuarto, el estilo y la paleta. Eliges un estilo gráfico, como cómic o anime, y una paleta cálida, fría o neutra. No es un proceso lógico, es sensorial: tú decides qué va a sentir quien vea tu imagen. Para reunir las referencias usas Pinterest y una presentación en Google Slides o PowerPoint.",
         "lectura": "Eliges estilo y paleta cálida, fría o neutra. Las referencias van en Pinterest y en una presentación."},
        {"id": "l07b", "escena": "estilo", "dur": 2.0},
        {"id": "l08", "escena": "estilo", "fuente": "vtt 61-76",
         "texto": "Todo eso se junta en la ficha del personaje: la referencia base, el estilo de dibujo, la paleta de color y las características adicionales. El ejemplo fue un gallito de las rocas ninja, con mirada profunda, una cicatriz cerca del ojo izquierdo y una estrella ninja. La IA tiene que respetar esos detalles y no puede inventar.",
         "lectura": "La ficha reúne referencia, estilo, paleta y detalles. Ejemplo: un gallito de las rocas ninja con una cicatriz."},
        {"id": "l08b", "escena": "estilo", "dur": 3.0},
        {"id": "l09", "escena": "jmvideo", "fuente": "vtt 96-99",
         "texto": "Quinto, JM VideoGen. Repasamos cómo se animó una mascota y se transformó en un lobo realista. Para el pedido, usamos DeepSeek Harness: le das la imagen de referencia y te escribe el texto, en español y en inglés.",
         "dicho": "Quinto JM VideoGen Repasamos cómo se animó una mascota",
         "voz": "Quinto, Jota Eme VideoGen. Repasamos cómo se animó una mascota y se transformó en un lobo realista. Para el pedido, usamos DeepSeek Harness: le das la imagen de referencia y te escribe el texto, en español y en inglés.",
         "lectura": "JM VideoGen animó una mascota y la volvió lobo. DeepSeek escribe el pedido con la imagen de referencia."},
        {"id": "l09b", "escena": "jmvideo", "dur": 2.0},
        {"id": "l10", "escena": "prompt", "fuente": "vtt 98",
         "texto": "Este fue el pedido que se armó para animar al caballero.",
         "lectura": "El pedido para animar al caballero."},
        {"id": "l10b", "escena": "prompt", "dur": 2.0},
        {"id": "l11", "escena": "errores", "fuente": "vtt 102-104",
         "texto": "Si algo falla, lee el error. En la demostración, el disco de la computadora estaba casi lleno y el video no salía. Se liberaron cuatro gigas, se volvió a poner en cola y la generación siguió con sus pasos. Más pasos dan más detalle, si tu equipo lo permite. Y así son los talleres en vivo: pasa de todo.",
         "lectura": "Si algo falla, lee el error: aquí el disco estaba lleno. Se liberó espacio y se volvió a poner en cola."},
        {"id": "l11b", "escena": "errores", "dur": 2.5},
        {"id": "l12", "escena": "guia", "fuente": "vtt 108-116",
         "texto": "Sexto, la guía de la que nace todo: MobileStyleGAN, un modelo ligero que sintetiza imágenes con alta fidelidad y tiene artículo publicado. Su punto débil son los lentes, y le cuesta guardar la simetría. Por eso el motor propio del profe, MicroImage Studio, corre en tu navegador, evalúa cada resultado y no muestra lo que no supera el puntaje mínimo.",
         "lectura": "MobileStyleGAN es la base. Su punto débil son los lentes. MicroImage Studio descarta lo que no pasa el puntaje."},
        {"id": "l12b", "escena": "guia", "dur": 3.0},
        {"id": "l13", "escena": "lab", "fuente": "vtt 120-121",
         "texto": "Séptimo, el laboratorio: una escena de varios clips para extender el video. Los videos largos de las redes cambian de fondo de la nada porque cada clip nace sin imágenes de referencia. En el modo Escenas, cada escena empieza donde terminó la anterior. Puedes generar los videos que quieras y hacer tus pruebas.",
         "lectura": "El laboratorio: una escena con varios clips. En el modo Escenas, cada una sigue a la anterior."},
        {"id": "l13b", "escena": "lab", "dur": 2.5},
        {"id": "l14", "escena": "pruebalo", "fuente": "chat 02:00:29, vtt 115",
         "texto": "Pruébalo tú. Arma tu ficha con una referencia, un estilo y una paleta. Pídele a DeepSeek el pedido en español y en inglés, y ponlo en cola en JM VideoGen. Y si quieres ver el motor de imágenes, entra al enlace de MicroImage Studio.",
         "voz": "Pruébalo tú. Arma tu ficha con una referencia, un estilo y una paleta. Pídele a DeepSeek el pedido en español y en inglés, y ponlo en cola en Jota Eme VideoGen. Y si quieres ver el motor de imágenes, entra al enlace de MicroImage Studio.",
         "lectura": "Arma tu ficha, pide el pedido a DeepSeek y ponlo en cola en JM VideoGen."},
        {"id": "l14b", "escena": "pruebalo", "dur": 3.0},
        {"id": "l15", "escena": "cierre", "fuente": LMS,
         "texto": "Te llevas tres ideas: estrategia antes de generar, criterio humano para dirigir a la IA, y límites claros del modelo. Siguiente: sesión tres, tu video final en vertical HD, con logo y etiqueta.",
         "voz": "Te llevas tres ideas: estrategia antes de generar, criterio humano para dirigir a la IA, y límites claros del modelo. Siguiente: sesión tres, tu video final en vertical hache de, con logo y etiqueta.",
         "lectura": "Siguiente: tu video final en vertical HD, con logo y etiqueta."},
        {"id": "l15b", "escena": "cierre", "dur": 2.0},
    ],
    "escenas": {
        "portada": {"min": 4},
        "logra": {"rotulo": "Qué vas a lograr",
                  "lista": ["Escribir un pedido con estructura, no al azar", "Elegir referencia, estilo y paleta antes de generar",
                            "Animar tu personaje con JM VideoGen", "Leer los errores y conocer los límites del modelo"]},
        "azar": {"rotulo": "Del azar a la estrategia", "tomas": [t("22:10", "23:50", SL)]},
        "modelos": {"rotulo": "AnimateDiff-Lightning y DreamShaper",
                    "tomas": [t("10:00", "10:40", PG), t("12:00", "12:40", PG), t("15:30", "16:00", PG)]},
        "memorable": {"rotulo": "Qué hace memorable a un personaje",
                      "tomas": [t("26:40", "28:50", SL), t("29:30", "31:50", SL)]},
        "cita": {"cita": "Absolutamente todo <em>nace de referencias</em>.", "autor": "La artista invitada, en la clase"},
        "estilo": {"rotulo": "Estilo, paleta y ficha del personaje",
                   "tomas": [t("44:55", "46:30", SL), t("46:50", "49:30", SL), t("55:30", "57:30", SL),
                             t("64:30", "66:30", SL), t("69:00", "71:00", SL)]},
        "jmvideo": {"rotulo": "JM VideoGen y la imagen de referencia",
                    "tomas": [t("96:40", "97:22", PG), t("101:30", "102:00", PG)]},
        "prompt": {"rotulo": "El pedido para animar al caballero", "donde": "DeepSeek Harness", "prompt": PROMPT, "fuente": "vtt 98"},
        "errores": {"rotulo": "Cuando falla: lee el error",
                    "tomas": [t("104:10", "105:20", PG), t("105:40", "106:40", PG)]},
        "guia": {"rotulo": "MobileStyleGAN y MicroImage Studio",
                 "tomas": [t("108:28", "108:38", PG), t("111:30", "113:20", PG)]},
        "lab": {"rotulo": "Laboratorio: una escena de varios clips", "tomas": [t("119:55", "121:20", ES)]},
        "pruebalo": {"rotulo": "Pruébalo tú", "enlace": "jmd-learn.online/microimage/v10", "fuente": "chat 02:00:29",
                     "pasos": ["Arma tu ficha: referencia, estilo y paleta", "Pídele a DeepSeek el pedido en español y en inglés",
                               "Ponlo en cola en JM VideoGen"]},
    },
    "cierre": {"titulo": "Lo que te llevas",
               "puntos": ["Estrategia antes de generar", "Criterio humano para dirigir a la IA", "Límites claros del modelo"],
               "etiqueta": "Siguiente sesión", "proxima": "",
               "tema": "Tu video final: vertical HD, con logo y etiqueta", "fuente": LMS},
}

os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
json.dump(G, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for v in ("corto", "largo"):
    s = G["videos"][v]["segmentos"]
    print(v, sum(len(x["texto"].split()) for x in s if x.get("texto")), "palabras")
