#!/usr/bin/env python3
"""Genera tw2-01/guion.json (corto + largo). Editar aquí y volver a correr."""
import json, os
SC = [250, 262, 1040, 585]            # SUNAT: zona de la pantalla sin barra del navegador ni banner
NB = [400, 290, 690, 32]              # caja del nombre del usuario (se difumina): x, y, w, h
RB = [100, 260, 960, 540]             # README de GitHub, arriba
RL = [100, 300, 960, 540]             # README de GitHub, lista del perfil demo
CC = [60, 120, 730, 410]              # panel de chat del agente (sin el editor ni la barra lateral)
WC = [0, 126, 1414, 795]              # swagger / SUNAT a pantalla completa del navegador
SF = [340, 176, 1160, 652]            # tienda (panel del navegador integrado)
PV = [275, 150, 1230, 692]            # punto de venta, sin la barra lateral


def blur(de, a):
    return [[de, a] + NB]


def toma(de, a, rec, borrar=False):
    t = {"de": de, "a": a, "recorte": rec}
    if borrar:
        t["difuminar"] = blur(de, a)
    return t


G = {
 "id": "tw2-01", "leccion": "tw2-01",
 "curso": "Tienda web con facturación electrónica · Grupo 2",
 "sesion": "Sesión 1 · Tu tienda y tu catálogo",
 "fecha": "martes 1 de diciembre de 2026",
 "acento": "#5ec8a6",
 "pronuncia": ["Go", "webhooks", "SUNAT"],
 "videos": {"corto": {}, "largo": {}},
}
LMS = "lms tw2-03 starts_at 2026-12-08T19:45:00-05:00"

# ───────────── 1 MINUTO ─────────────
G["videos"]["corto"] = {
 "titulo": "Empieza a <em>facturar</em> desde tu tienda",
 "tag": "Resumen en 1 minuto",
 "segmentos": [
  {"id": "c01", "escena": "portada", "texto": "Tienda web con facturación electrónica, sesión uno: lo primero que necesitas para facturar."},
  {"id": "c02", "escena": "sunat", "fuente": "vtt 00-04",
   "texto": "Para emitir comprobantes, todo empieza en SUNAT, con un usuario secundario de tu clave SOL. A ese usuario le marcas los permisos de envío por servicio web, de consulta y de guía de remisión, y tardan hasta día y medio en activarse."},
  {"id": "c02b", "escena": "sunat", "dur": 2.5},
  {"id": "c03", "escena": "beta", "fuente": "vtt 05-07",
   "texto": "Para probar no necesitas un negocio formal. El entorno beta de SUNAT trae un usuario de demostración, y con él puedes armar toda la arquitectura sin usar datos reales."},
  {"id": "c03b", "escena": "beta", "dur": 2.5},
  {"id": "c04", "escena": "facturador", "fuente": "vtt 09-15",
   "texto": "El facturador de muestra está hecho en Go y es público. Lo clonas del repositorio y le pides a tu agente: tengo un proyecto Go en esta ruta, por favor, levántalo."},
  {"id": "c04b", "escena": "facturador", "dur": 2.5},
  {"id": "c05", "escena": "cierre", "fuente": LMS,
   "texto": "El martes ocho de diciembre, a las siete y cuarenta y cinco de la noche, seguimos con facturación, cuentas y reportes."},
  {"id": "c05b", "escena": "cierre", "dur": 2.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "sunat": {"rotulo": "Usuario secundario y permisos en SUNAT",
            "tomas": [toma("2:10", "2:35", SC, True), toma("4:15", "4:45", SC, True)]},
  "beta": {"rotulo": "Entorno beta: sin negocio formal", "tomas": [toma("14:09", "14:22", RL)]},
  "facturador": {"rotulo": "Facturador en Go, levantado con tu agente",
                 "tomas": [toma("11:20", "11:45", CC), toma("18:30", "18:50", WC)]},
 },
 "cierre": {"titulo": "En esta sesión",
            "puntos": ["Usuario secundario y permisos en SUNAT", "Pruebas con el entorno beta", "Facturador en Go con tu agente"],
            "etiqueta": "Próxima sesión", "proxima": "Martes 8 de diciembre · 7:45 p. m.",
            "tema": "Facturación, cuentas y reportes", "fuente": LMS},
}

# ───────────── 5 MINUTOS ─────────────
G["videos"]["largo"] = {
 "titulo": "Todo listo para <em>facturar</em> con tu tienda",
 "tag": "Resumen en 5 minutos",
 "segmentos": [
  {"id": "l01", "escena": "portada", "texto": "Tienda web con facturación electrónica, sesión uno. Este es el resumen de cinco minutos: cómo prepararte para emitir comprobantes desde tu propia tienda."},
  {"id": "l02", "escena": "logra", "fuente": "vtt 00-41",
   "texto": "En esta sesión viste cuatro cosas. Primero, el camino para facturar por tu cuenta. Segundo, los permisos que activas en SUNAT. Tercero, cómo probar sin riesgo con el entorno beta. Y cuarto, cómo levantar el facturador de muestra y conectarlo a una tienda."},
  {"id": "l02b", "escena": "logra", "dur": 3.0},
  {"id": "l03", "escena": "porque", "fuente": "vtt 02-03",
   "texto": "¿Por qué un negocio pequeño puede facturar por su cuenta? Porque SUNAT te da dos caminos. Uno es emitir desde el portal SOL, con su propia pantalla. El otro es un sistema propio, como el que armamos aquí, que se conecta por servicio web. Los negocios muy grandes suelen tener contratos con proveedores en la nube, pero tú no necesitas empezar por ahí."},
  {"id": "l03b", "escena": "porque", "dur": 2.5},
  {"id": "l04", "escena": "usuario", "fuente": "vtt 00-01",
   "texto": "El primer pasito es tener un usuario secundario dentro de tu clave SOL. En la opción de administración de usuarios secundarios puedes ponerle el nombre de la empresa. La clave lleva de ocho a doce caracteres, con una mayúscula, una minúscula y un número. Guárdala a la mano, porque la vas a necesitar."},
  {"id": "l05", "escena": "usuario", "fuente": "vtt 03-04",
   "texto": "Después marcas los permisos: el envío de documentos por servicio web, la consulta de comprobantes y, sobre todo, la guía de remisión. Si se te olvida esa última, luego no podrás mover mercadería. Los permisos tardan hasta día y medio en activarse."},
  {"id": "l05b", "escena": "usuario", "dur": 2.5},
  {"id": "l06", "escena": "beta", "fuente": "vtt 05-07",
   "texto": "Para probar no necesitas un negocio formal. SUNAT tiene un entorno beta con un usuario de demostración que es público, y con él puedes validar toda tu facturación electrónica antes de pasar a producción. Usas el RUC de tu empresa, el de tu cliente o el de cualquier otra empresa, y entras con el usuario de demostración."},
  {"id": "l06b", "escena": "beta", "dur": 2.5},
  {"id": "l07", "escena": "cita", "fuente": "vtt 06",
   "texto": "Como dijo el profe en clase: puedes armar toda la infraestructura y la arquitectura, y no necesitas probar con un RUC real."},
  {"id": "l07b", "escena": "cita", "dur": 3.5},
  {"id": "l08", "escena": "facturador", "fuente": "vtt 09-12",
   "voz": "Ahora, el facturador de muestra. Está escrito en Go, reconstruye lo que hace Grínter en PHP, y se expone como un servicio aparte. Así no tienes que pasar toda tu tienda a Go: tu tienda puede estar en PHP o en lo que prefieras, y solo conversa con el facturador.",
   "texto": "Ahora, el facturador de muestra. Está escrito en Go, reconstruye lo que hace Greenter en PHP, y se expone como un servicio aparte. Así no tienes que pasar toda tu tienda a Go: tu tienda puede estar en PHP o en lo que prefieras, y solo conversa con el facturador."},
  {"id": "l09", "escena": "facturador", "fuente": "vtt 12-14",
   "texto": "Además trae eventos en vivo, que funcionan como websockets pero más ligeros, y webhooks, para que tu sistema se entere cuando SUNAT responde. Y un detalle importante: SUNAT lleva la numeración. Si el negocio ya emitió mil facturas, tienes que empezar en la mil uno, o recibirás un error de documento repetido."},
  {"id": "l09b", "escena": "facturador", "dur": 2.5},
  {"id": "l10", "escena": "prompt", "fuente": "vtt 10-15",
   "texto": "Levantarlo es sencillo: clonas el repositorio y le dices a tu agente esto."},
  {"id": "l10b", "escena": "prompt", "dur": 4.0},
  {"id": "l11", "escena": "levantar", "fuente": "vtt 10-20",
   "texto": "El agente lo compila, lo levanta como servidor y abre una pantalla con todas las rutas para que las pruebes. Y es multiempresa: un solo servidor puede atender a varias empresas con muy poca memoria. Y probar es seguro: si cambias un dato después de firmar, SUNAT lo rebota con un error, y si reenvías el mismo documento, te avisa que ya existe."},
  {"id": "l11b", "escena": "levantar", "dur": 2.5},
  {"id": "l12", "escena": "certificado", "fuente": "vtt 21-24",
   "voz": "Para firmar cada comprobante hace falta el certificado digital de la empresa, en formato pe efe equis, pe doce o pem. Lo entrega el cliente, y se solicita en el portal de SUNAT. Se descarga una sola vez, así que guárdalo bien. Si ya lo pediste, no te dejará pedirlo de nuevo: la salida es cancelarlo y volver a generarlo.",
   "texto": "Para firmar cada comprobante hace falta el certificado digital de la empresa, en formato PFX, P12 o PEM. Lo entrega el cliente, y se solicita en el portal de SUNAT. Se descarga una sola vez, así que guárdalo bien. Si ya lo pediste, no te dejará pedirlo de nuevo: la salida es cancelarlo y volver a generarlo."},
  {"id": "l12b", "escena": "certificado", "dur": 2.5},
  {"id": "l13", "escena": "venta", "fuente": "vtt 29-39",
   "texto": "Para vender, solo falta un cliente web conectado al facturador. La tienda que viste es de una perfumería: ya viene limpia, y solo falta llenarla con tus productos y sus fotos. Basta con un punto de venta, que además cuida el stock. En la configuración están los tipos de documento y las series: si el negocio ya facturó antes, escribe el número actual de cada serie. El punto de venta de la clase está pensado para correr muchas instancias con muy poca memoria, y la tienda puede ofrecer recojo, delivery o envío por agencia, como Shalom."},
  {"id": "l13b", "escena": "venta", "dur": 2.5},
  {"id": "l14", "escena": "pruebalo", "fuente": "vtt 15",
   "texto": "Pruébalo tú: el repositorio del facturador es público. Clónalo, pídele a tu agente que lo levante y llama a la ruta de salud."},
  {"id": "l14b", "escena": "pruebalo", "dur": 4.0},
  {"id": "l15", "escena": "cierre", "fuente": LMS + "; vtt 41",
   "texto": "Para cerrar: tienes un usuario secundario con permisos, practicas en el entorno beta y levantas el facturador con tu agente. El martes ocho de diciembre, a las siete y cuarenta y cinco de la noche, creamos boletas, facturas y notas de crédito desde el punto de venta."},
  {"id": "l15b", "escena": "cierre", "dur": 4.0},
 ],
 "escenas": {
  "portada": {"min": 4},
  "logra": {"rotulo": "Qué vas a lograr", "lista": ["Facturar por tu cuenta, sin intermediarios", "Dejar listos tus permisos en SUNAT", "Probar sin riesgo con el entorno beta", "Levantar el facturador y conectarlo a una tienda"]},
  "porque": {"rotulo": "Por qué puedes facturar por tu cuenta",
             "tomas": [toma("3:00", "3:25", SC, True), toma("5:30", "5:50", SC, True)]},
  "usuario": {"rotulo": "Usuario secundario y permisos",
              "tomas": [toma("2:10", "2:35", SC, True), toma("4:15", "4:45", SC, True)]},
  "beta": {"rotulo": "Entorno beta de SUNAT", "tomas": [toma("13:55", "14:08", RL), toma("14:09", "14:22", RL)]},
  "cita": {"cita": "Puedes armar toda la infraestructura y la arquitectura, y <em>no necesitas probar con un RUC real</em>.", "autor": "El profe, en la clase"},
  "facturador": {"rotulo": "El facturador de muestra, en Go",
                 "tomas": [toma("12:50", "13:15", RB), toma("13:20", "13:50", RB)]},
  "prompt": {"rotulo": "Pídeselo a tu agente", "donde": "Chat de tu agente",
             "prompt": "Tengo un proyecto Go en esta ruta. Por favor, levántalo como servidor y muéstrame todas las rutas del facturador."},
  "levantar": {"rotulo": "El agente lo levanta y lo prueba",
               "tomas": [toma("11:20", "11:45", CC), toma("12:05", "12:30", CC), toma("19:55", "20:10", WC)]},
  "certificado": {"rotulo": "El certificado digital de la empresa",
                  "tomas": [toma("21:15", "21:45", WC), {"de": "22:40", "a": "22:55", "recorte": [200, 262, 1040, 585]}]},
  "venta": {"rotulo": "Punto de venta, series y envíos",
            "tomas": [toma("36:12", "36:24", SF), toma("38:15", "38:31", PV)]},
  "pruebalo": {"rotulo": "Pruébalo tú", "enlace": "github.com/davrv93/facturador-go",
               "pasos": ["Clona el repositorio", "Pídele a tu agente que lo levante", "Llama a la ruta de salud: GET /api/salud"]},
 },
 "cierre": {"titulo": "Lo que te llevas",
            "puntos": ["Usuario secundario y permisos en SUNAT", "Pruebas con el entorno beta, sin negocio formal", "Facturador en Go levantado con tu agente"],
            "etiqueta": "Próxima sesión", "proxima": "Martes 8 de diciembre · 7:45 p. m.",
            "tema": "Facturación, cuentas y reportes", "fuente": LMS},
}
LECTURA = {
 "c01": "Tienda web con facturación electrónica, sesión uno.",
 "c02": "Para emitir, empieza en SUNAT con un usuario secundario de tu clave SOL. Marca los permisos de envío por servicio web, consulta y guía de remisión: tardan hasta día y medio.",
 "c03": "No necesitas un negocio formal. El entorno beta de SUNAT trae un usuario de demostración.",
 "c04": "El facturador de muestra está en Go y es público. Lo clonas y le pides a tu agente: tengo un proyecto Go en esta ruta, levántalo.",
 "c05": "El martes 8 de diciembre, 7:45 p. m.: facturación, cuentas y reportes.",
 "l01": "Tienda web con facturación electrónica, sesión uno. Resumen de cinco minutos: prepárate para emitir comprobantes.",
 "l02": "En esta sesión viste cuatro cosas. Primero, cómo facturar por tu cuenta. Segundo, los permisos en SUNAT. Tercero, probar con el entorno beta. Cuarto, levantar el facturador y conectarlo a una tienda.",
 "l03": "¿Por qué un negocio pequeño puede facturar solo? SUNAT te da dos caminos. Uno: emitir desde el portal SOL. Otro: un sistema propio, conectado por servicio web. Los negocios muy grandes suelen usar proveedores en la nube.",
 "l04": "El primer pasito es un usuario secundario de tu clave SOL. Puedes ponerle el nombre de la empresa. La clave: de ocho a doce caracteres, con mayúscula, minúscula y número. Guárdala a la mano.",
 "l05": "Marca los permisos: envío de documentos por servicio web, consulta de comprobantes y, sobre todo, guía de remisión. Sin ella no podrás mover mercadería. Tardan hasta día y medio en activarse.",
 "l06": "Para probar no necesitas un negocio formal. SUNAT tiene un entorno beta con usuario de demostración. Usas el RUC de tu empresa o el de tu cliente.",
 "l07": "Como dijo el profe: puedes armar toda la infraestructura y la arquitectura, y no necesitas probar con un RUC real.",
 "l08": "El facturador de muestra está escrito en Go y reconstruye lo que hace Greenter en PHP. Es un servicio aparte: tu tienda puede estar en PHP o en lo que prefieras.",
 "l09": "Trae eventos en vivo, más ligeros que websockets, y webhooks para saber cuándo SUNAT responde. SUNAT lleva la numeración: si ya emitiste mil facturas, empieza en la mil uno o recibirás un error.",
 "l10": "Clonas el repositorio y le dices esto a tu agente.",
 "l11": "El agente lo compila, lo levanta como servidor y abre una pantalla con todas las rutas. Es multiempresa: un servidor atiende a varias empresas con poca memoria. Si cambias un dato después de firmar, SUNAT lo rebota.",
 "l12": "Para firmar hace falta el certificado digital de la empresa, en formato PFX, P12 o PEM. Lo entrega el cliente y se solicita en el portal de SUNAT. Se descarga una sola vez: guárdalo bien.",
 "l13": "Para vender falta un cliente web conectado al facturador. Basta un punto de venta que cuide el stock. La tienda viene limpia: falta llenarla con productos y fotos. Escribe el número actual de cada serie. Puede ofrecer recojo, delivery o envío por agencia, como Shalom.",
 "l14": "Pruébalo tú: el repositorio del facturador es público. Clónalo, pide que lo levante y llama a la ruta de salud.",
 "l15": "Para cerrar: usuario secundario con permisos, práctica en el beta y facturador con tu agente. El martes 8 de diciembre, 7:45 p. m.: boletas, facturas y notas de crédito."
}
for v in G["videos"].values():
    for s_ in v["segmentos"]:
        if s_["id"] in LECTURA:
            s_["lectura"] = LECTURA[s_["id"]]
    n = sum(len(s.get("texto", "").split()) for s in v["segmentos"])
    print(len(v["segmentos"]), "segmentos,", n, "palabras")
json.dump(G, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
