#!/usr/bin/env python3
"""Genera rsg-03/guion.json (corto + largo). Editar aquí y volver a correr."""
import json, os

C3 = [436, 112, 1356, 900]        # app de DeepSeek: chat + visor, sin la barra lateral (proyectos), sin la ruta del archivo, sin menú ni dock
NS = [136, 105, 1648, 905]      # app con la barra lateral escondida (desde ≈58 min): chat + visor, sin menú ni dock
CP = [520, 330, 1200, 675]        # el cuadro del prompt (centro)
CW = [440, 230, 1040, 585]        # chat web (Chrome) sin pestañas ni barra de direcciones
CM = [160, 140, 1600, 840]        # mapa del juego en el navegador, sin pestañas ni barra
KEY = ["24:20", "25:05", 655, 366, 900, 46]   # línea con la llave en el prompt: se difumina entera


def t(de, a, rec=C3, dif=None):
    x = {"de": de, "a": a, "recorte": rec}
    if dif:
        x["difuminar"] = [dif]
    return x


P1 = t("24:20", "25:05", CP, KEY)      # pedido escribiéndose (con la llave tapada)
P2 = t("25:50", "26:15", CW)           # el prompt negativo en el chat web
H1 = t("33:20", "34:05")               # hoja de personaje: frente, 3/4, perfil, espalda
S1 = t("73:05", "73:55", NS)               # la skill se pide
LMS = "lms rsg-04 starts_at 2026-12-10T21:15:00-05:00"

G = {
 "id": "rsg-03", "leccion": "rsg-03",
 "curso": "Ready Set Go",
 "sesion": "Clase 3 · Arte, animación y música con IA",
 "fecha": "jueves 3 de diciembre de 2026",
 "acento": "#f5a623",
 "pronuncia": ["Ready Set Go", "DeepSeek", "OpenRouter", "Nano Banana", "Blacky", "Phaser", "skill", "sprites"],
 "videos": {},
}

# ───────────── 1 MINUTO ─────────────
G["videos"]["corto"] = {
 "titulo": "Primero la historia, <em>después</em> el arte",
 "tag": "Resumen en 1 minuto",
 "segmentos": [
  {"id": "c01", "escena": "portada", "texto": "Ready Set Go, clase tres: arte, animación y música con inteligencia artificial.",
   "lectura": "Ready Set Go, clase tres: arte, animación y música con IA."},
  {"id": "c02", "escena": "historia", "fuente": "vtt 02-03",
   "texto": "Primero, la historia; después, el arte. Antes de generar una imagen, define quién es tu personaje, su antagonista y qué premio busca. Eso decide cómo se verá tu juego.",
   "lectura": "Primero la historia, después el arte. Define quién es tu personaje, su antagonista y su premio."},
  {"id": "c03", "escena": "pedido", "fuente": "vtt 24-26",
   "texto": "Luego, un pedido completo: nombre, estilo, proporciones, vestuario, pose, expresión, iluminación, cámara y fondo. Y al final, un prompt negativo, que se escribe con lo contrario de lo que pediste.",
   "lectura": "Un pedido completo: estilo, vestuario, pose, iluminación, cámara y fondo. Y un prompt negativo."},
  {"id": "c04", "escena": "hoja", "fuente": "vtt 31-33",
   "texto": "Para que tu personaje no cambie de una pose a otra, pide primero una hoja de personaje: de frente, de tres cuartos y de espaldas.",
   "lectura": "Pide primero una hoja de personaje: de frente, de tres cuartos y de espaldas."},
  {"id": "c05", "escena": "skill", "fuente": "vtt 83-84",
   "texto": "Y con una skill le das a DeepSeek la habilidad de crear videojuegos. Luego le preguntas qué le falta a tu juego, y te responde: controles, escenarios, vidas y sonido.",
   "lectura": "Una skill le da a DeepSeek la habilidad de crear videojuegos y te dice qué le falta a tu juego."},
  {"id": "c05b", "escena": "skill", "dur": 1.0},
  {"id": "c06", "escena": "cierre", "fuente": LMS,
   "texto": "El jueves diez de diciembre, a las nueve y cuarto de la noche, cerramos con tu juego terminado y publicado.",
   "lectura": "Jueves 10 de diciembre, 9:15 p. m.: tu juego terminado y publicado."},
  {"id": "c06b", "escena": "cierre", "dur": 1.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "historia": {"rotulo": "Primero la historia", "fuente": "vtt 02-03",
               "lista": ["¿Quién es tu personaje principal?", "¿Quién es su antagonista?", "¿Qué premio busca?", "¿Qué tipo de juego es?"]},
  "pedido": {"rotulo": "Un pedido completo, con prompt negativo", "tomas": [P1, P2]},
  "hoja": {"rotulo": "Hoja de personaje: frente, tres cuartos y espalda", "tomas": [H1]},
  "skill": {"rotulo": "Una skill para crear videojuegos", "tomas": [S1]},
 },
 "cierre": {"titulo": "En esta clase",
            "puntos": ["La historia define el arte", "Un pedido completo, con prompt negativo", "Hoja de personaje y una skill"],
            "etiqueta": "Próxima clase", "proxima": "Jueves 10 de diciembre · 9:15 p. m.",
            "tema": "Tu juego terminado y publicado", "fuente": LMS},
}

# ───────────── 5 MINUTOS ─────────────
G["videos"]["largo"] = {
 "titulo": "Dale arte y vida a tu <em>videojuego</em> con IA",
 "tag": "Resumen en 5 minutos",
 "segmentos": [
  {"id": "l01", "escena": "portada",
   "texto": "Ready Set Go, clase tres. Este es el resumen de cinco minutos: cómo darle arte, animación y vida a tu videojuego con inteligencia artificial.",
   "lectura": "Ready Set Go, clase tres. Resumen de cinco minutos: arte, animación y vida para tu videojuego."},
  {"id": "l02", "escena": "logra", "fuente": "vtt 02-84",
   "texto": "En esta clase viste cuatro cosas. Primero, cómo la historia define el arte. Segundo, cómo pedir un personaje completo y mantenerlo igual en cada pose. Tercero, cómo generar todos los cuadros de animación en una sola petición. Y cuarto, cómo documentar tu juego y darle a tu agente una skill.",
   "lectura": "Viste cuatro cosas. Primero, cómo la historia define el arte. Segundo, un personaje completo y coherente. Tercero, todos los cuadros en una sola petición. Cuarto, documentar tu juego y darle una skill a tu agente."},
  {"id": "l02b", "escena": "logra", "dur": 2.5},
  {"id": "l03", "escena": "historia", "fuente": "vtt 02-03; vtt 21",
   "texto": "Todo empieza con la historia. El profe pidió definir quién es tu personaje principal, quién es su antagonista, qué lo motiva, cuál es el premio al final de la aventura y qué tipo de juego estás haciendo: plataformas, exploración, deportes o peleas. De esas respuestas sale tu identidad visual.",
   "lectura": "Todo empieza con la historia: quién es tu personaje, quién es su antagonista, qué lo motiva, cuál es su premio y qué tipo de juego haces. De ahí sale tu identidad visual."},
  {"id": "l03b", "escena": "historia", "dur": 2.5},
  {"id": "l04", "escena": "pedido", "fuente": "vtt 23-25; vtt 46-47",
   "texto": "Luego viene el pedido a la IA. Con su gato como ejemplo, el profe escribió el nombre, el estilo, que era cubismo, inspirado en Picasso, las proporciones, un vestuario de ninja con bandana, la pose, la expresión y la iluminación. Después se suman la cámara, el fondo y la calidad. Y al final, el prompt negativo: no se escribe con noes, sino con lo contrario de lo que pediste. Si tu personaje es cubista, el negativo habla de fotorrealista, hiperrealista y anime.",
   "lectura": "El pedido: nombre, estilo cubista al estilo Picasso, proporciones, vestuario de ninja, pose, expresión, iluminación, cámara, fondo y calidad. Y un prompt negativo con lo contrario: fotorrealista, hiperrealista, anime."},
  {"id": "l04b", "escena": "pedido", "dur": 3.0},
  {"id": "l05", "escena": "costo", "fuente": "vtt 29:17; pantalla 29:20",
   "texto": "Esa imagen se generó con Nano Banana, a través de OpenRouter. La petición, con cuatro variantes del gato, costó unos quince centavos de dólar, y el profe lo dijo claro: piénsalo bien antes de generar.",
   "lectura": "Nano Banana, por OpenRouter: cuatro variantes del gato por unos quince centavos de dólar. Piénsalo bien antes de generar."},
  {"id": "l05b", "escena": "costo", "dur": 2.5},
  {"id": "l06", "escena": "hoja", "fuente": "vtt 31-36",
   "texto": "Después, la continuidad. Para que el personaje se vea igual en cada pose, pides una hoja de personaje: de frente, de tres cuartos y de espaldas. Es la base canónica antes de animar. Si una vista sale incompleta, se lo dices al agente y la corrige.",
   "lectura": "Para que el personaje se vea igual, pides una hoja de personaje: de frente, de tres cuartos y de espaldas. Si una vista sale incompleta, el agente la corrige."},
  {"id": "l06b", "escena": "hoja", "dur": 2.5},
  {"id": "l07", "escena": "mapa", "fuente": "vtt 38; vtt 49-50",
   "texto": "Con esa base, el profe le pidió una página con Phaser para mover al gato por un mapa simple y validar colisiones: el muro detiene al gato, y el suelo libre lo deja avanzar. Pero el gato no movía las patitas, porque la hoja base no tenía ese movimiento. Ahí se vio por qué hace falta una hoja de animación.",
   "lectura": "Con Phaser, el gato se mueve por un mapa y choca con los muros. Pero no movía las patitas: faltaba una hoja de animación."},
  {"id": "l07b", "escena": "mapa", "dur": 2.5},
  {"id": "l08", "escena": "peticion", "fuente": "vtt 32; vtt 52-57",
   "texto": "Lo que más ahorra es pedirlo todo junto. En vez de dieciséis peticiones, el profe hizo una sola para toda la hoja de animación: quieto, caminar, correr, saltar, atacar y recibir un golpe. Dieciséis cuadros en un solo pedido, y así se llama optimizar.",
   "lectura": "Una sola petición para toda la hoja de animación: quieto, caminar, correr, saltar, atacar y golpe. Dieciséis cuadros en un pedido: optimizar."},
  {"id": "l08b", "escena": "peticion", "dur": 2.5},
  {"id": "l09", "escena": "cita", "fuente": "vtt 57",
   "texto": "Y una lección del profe: empieza por los controles. Él hizo primero todo el motor, dejó los controles para el final, y casi tuvo que rehacerlo todo.",
   "lectura": "Una lección del profe: empieza por los controles."},
  {"id": "l09b", "escena": "cita", "dur": 3.5},
  {"id": "l10", "escena": "premisa", "fuente": "vtt 58-61",
   "texto": "Con la hoja lista, pidió un prompt maestro y documentó el videojuego en un archivo. Así nació la premisa: un gato ninja negro, perseguido por su némesis, que lo encerró en un tablero atemporal con perros ninja. Para ganar, debe cruzar cinco niveles y encontrar la puerta de salida, donde lo espera el enfrentamiento final.",
   "lectura": "Un prompt maestro documenta el juego: un gato ninja atrapado en un tablero con perros ninja. Cruza cinco niveles hasta la puerta de salida."},
  {"id": "l10b", "escena": "premisa", "dur": 2.5},
  {"id": "l11", "escena": "prompt", "fuente": "vtt 67-68",
   "texto": "Con ese documento, pidió los sprites de los cuatro perros ninja con este pedido.",
   "lectura": "Con el documento, pidió los sprites de los cuatro perros."},
  {"id": "l11b", "escena": "prompt", "dur": 3.0},
  {"id": "l12", "escena": "perros", "fuente": "vtt 70-71",
   "texto": "La validación encontró defectos, como el sangrado entre celdas: cada celda llevaba fragmentos del perro vecino. Se regeneró con el pedido corregido, y el nuevo atlas, de dieciséis celdas, quedó mucho mejor.",
   "lectura": "La validación halló defectos, como el sangrado entre celdas. Se regeneró y el atlas de dieciséis celdas quedó mucho mejor."},
  {"id": "l12b", "escena": "perros", "dur": 2.5},
  {"id": "l13", "escena": "skill", "fuente": "vtt 72-73; vtt 83-84",
   "texto": "Para cerrar el proceso, pidió una skill que permita crear el videojuego a medida que agregas recursos y trama, y que documente y actualice el script. Con ella le preguntas a DeepSeek qué le falta a tu juego, y responde: controles, escenarios, vidas, puntos.",
   "lectura": "Una skill crea el juego a medida que sumas recursos y trama, y documenta el script. Le preguntas qué falta: controles, escenarios, vidas y puntos."},
  {"id": "l13b", "escena": "skill", "dur": 2.5},
  {"id": "l14", "escena": "pruebalo", "fuente": "vtt 86-87",
   "texto": "Pruébalo tú: define tres cosas de tu juego. Cuántas vidas tienes, cómo se gana el puntaje y qué pasa cuando pierdes todas las vidas.",
   "lectura": "Pruébalo tú: define cuántas vidas tienes, cómo se gana puntaje y qué pasa al perder todas."},
  {"id": "l14b", "escena": "pruebalo", "dur": 3.5},
  {"id": "l15", "escena": "cierre", "fuente": LMS,
   "texto": "Para cerrar: la historia define el arte, una hoja de personaje mantiene tu diseño coherente y una sola petición ahorra tiempo. El jueves diez de diciembre, a las nueve y cuarto de la noche, vemos tu juego terminado y publicado.",
   "lectura": "La historia define el arte, la hoja de personaje da coherencia y una sola petición ahorra tiempo. Jueves 10 de diciembre, 9:15 p. m."},
  {"id": "l15b", "escena": "cierre", "dur": 4.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "logra": {"rotulo": "Qué vas a lograr", "fuente": "vtt 02-84",
            "lista": ["La historia define el arte", "Un personaje completo y coherente", "Todos los cuadros en una sola petición", "Un documento maestro y una skill"]},
  "historia": {"rotulo": "La historia define el arte", "fuente": "vtt 02-03",
               "lista": ["Tu personaje principal", "Su antagonista", "Lo que lo motiva y su premio", "El tipo de juego"]},
  "pedido": {"rotulo": "El pedido a la IA, con prompt negativo", "tomas": [P1, P2]},
  "costo": {"rotulo": "Cuatro variantes por unos 15 centavos de dólar", "fuente": "vtt 29:17; pantalla 29:20",
            "tomas": [t("29:10", "29:45"), t("29:50", "30:20")]},
  "hoja": {"rotulo": "Hoja de personaje: frente, tres cuartos y espalda", "tomas": [H1]},
  "mapa": {"rotulo": "El gato en un mapa, con colisiones", "tomas": [t("49:40", "50:21", CM)]},
  "peticion": {"rotulo": "Toda la animación en una sola petición", "fuente": "vtt 52-57",
               "tomas": [t("52:30", "53:40"), t("57:15", "57:45")]},
  "cita": {"cita": "Mi error fue hacer todo el motor y dejar <em>los controles para el final</em>.", "autor": "El profe, en la clase"},
  "premisa": {"rotulo": "La premisa y el documento maestro", "tomas": [t("62:30", "63:20", NS), t("65:20", "66:00", NS)]},
  "prompt": {"rotulo": "Pídeselo a tu agente", "donde": "Chat de tu agente",
             "prompt": "Genera en una sola petición los sprites de distintas acciones para los personajes rivales, los cuatro perros ninja. Valida luego de la generación que las formas sean completas."},
  "perros": {"rotulo": "Validar los sprites antes de usarlos", "tomas": [t("70:50", "72:40", NS)]},
  "skill": {"rotulo": "Una skill para crear videojuegos", "tomas": [S1]},
  "pruebalo": {"rotulo": "Pruébalo tú", "enlace": "Vidas · Puntaje · Fin del juego",
               "pasos": ["¿Cuántas vidas tienes?", "¿Cómo se gana el puntaje?", "¿Qué pasa cuando pierdes todas las vidas?"]},
 },
 "cierre": {"titulo": "Lo que te llevas",
            "puntos": ["La historia define el arte de tu juego", "Una hoja de personaje mantiene tu diseño coherente", "Una sola petición ahorra tiempo y dinero"],
            "etiqueta": "Próxima clase", "proxima": "Jueves 10 de diciembre · 9:15 p. m.",
            "tema": "Tu juego terminado y publicado", "fuente": LMS},
}
for k, v in G["videos"].items():
    n = sum(len(s.get("texto", "").split()) for s in v["segmentos"])
    print(k, len(v["segmentos"]), "segmentos,", n, "palabras")
json.dump(G, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
