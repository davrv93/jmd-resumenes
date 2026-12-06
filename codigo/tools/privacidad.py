#!/usr/bin/env python3
"""Revisión de privacidad por OCR (Vision de macOS, tools/ocr) de una toma o de un video terminado.

  Una toma de la grabación:
    python3 tools/privacidad.py zoom/<id>.mp4 --de 3:00 --a 4:30 [--fps 1] [--recorte x,y,w,h] \\
        --nombres zoom/<id>.nombres.txt --salida privacidad/<id>-<etiqueta>.tsv [--permitir privacidad/permitidos.txt]
  El video final (a 1 cuadro por segundo):
    python3 tools/privacidad.py --final renders/<leccion>-resumen-1min.mp4 --nombres zoom/<id>.nombres.txt \\
        [--salida privacidad/<x>.tsv] [--permitir …]

Busca: correos · teléfonos (9xx xxx xxx, +51) · llaves (sk-, sk-or-, AIza, AQ., ghp_, gho_, github_pat_, xox, eyJ, hex o
base64 de 24+ caracteres) · URLs con t=, token, key=, pwd= o /auth/enlace · las palabras contraseña, password, clave, usuario,
RUC, DNI · 8 dígitos seguidos (documento) y RUC de 11 · montos S/ junto a ventas, cliente o total · rastros de WhatsApp, Gmail,
chat de Zoom («Para: Todos»), barra del LIVE («conectados») y «Participantes» · los nombres de la lista.

Salida: TSV «segundo  cuadro  caja(x,y,w,h)  tipo  texto-enmascarado  confianza». NUNCA escribe el texto original de un hallazgo:
lo enmascara (tipo + 4 caracteres + ***). Código de salida 1 si queda algún hallazgo sin permitir, 0 si no hay ninguno.

--permitir <archivo>: una cadena literal por línea (sin distinguir mayúsculas); si empieza con «=», debe ser IGUAL a toda la línea de OCR
(p. ej. «=clave», la etiqueta de un campo, sin permitir «Clave: …»). Un hallazgo se da por resuelto si la cadena aparece
en el texto hallado o en su línea de OCR (p. ej. «moddatos» y «20000000001», que son las credenciales públicas del beta de SUNAT).
Úsalo solo para lo que ya viste que es público.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = "/opt/homebrew/bin/ffmpeg"
OCR = os.path.join(BASE, "tools", "ocr")

# (tipo, patrón compilado). Los de «palabra» y «ui» son más ruidosos: se resuelven con --permitir o con otra toma.
PATRONES = [
    ("correo", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("telefono", re.compile(r"(?<![\d])(?:\+\s?51[\s-]?)?9\d{2}[\s.-]?\d{3}[\s.-]?\d{3}(?!\d)|\+\s?51[\s-]?\d[\d\s-]{7,}")),
    ("llave", re.compile(r"\b(?:sk-or-|sk-|AIza|AQ\.|ghp_|gho_|github_pat_|xox[abprs]-|eyJ)[A-Za-z0-9_.\-]{6,}")),
    ("llave", re.compile(r"(?<![A-Za-z0-9])[0-9a-fA-F]{24,}(?![A-Za-z0-9])")),
    ("llave", re.compile(r"(?<![A-Za-z0-9+/_-])(?=[A-Za-z0-9+/_-]*\d)(?=[A-Za-z0-9+/_-]*[A-Za-z])[A-Za-z0-9+/_-]{24,}={0,2}(?![A-Za-z0-9+/_-])")),
    ("url-secreta", re.compile(r"\S*(?:[?&#](?:t|token|key|pwd|passcode)=|/auth/enlace)\S*", re.I)),
    ("palabra", re.compile(r"contrase[ñn]a|password|passw|\bclave\b|\bllave\b|\busuario\b|\bRUC\b|\bDNI\b|\.(?:pem|pfx|p12)\b", re.I)),
    ("documento", re.compile(r"(?<![\d])\d{8}(?![\d])|(?<![\d])(?:10|20)\d{9}(?![\d])")),
    ("ui", re.compile(r"whatsapp|wasap|escribe un mensaje|gmail|para:\s*todos|conectados|participantes", re.I)),
]
RE_MONTO = re.compile(r"S\s?/\s?\.?\s?\d[\d.,]*")
RE_CONTEXTO = re.compile(r"ventas?|clientes?|total", re.I)


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def seg(t):
    p = [float(x) for x in str(t).split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else (p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0])


def enmascarar(txt, tipo):
    n = 2 if (tipo == "nombre" or len(txt) < 6) else 4
    return f"{txt[:n]}***"


def cargar_lista(ruta):
    if not ruta or not os.path.exists(ruta):
        return []
    return [l.strip() for l in open(ruta, encoding="utf-8") if l.strip() and not l.startswith("#")]


def re_nombres(nombres):
    # coincidencia por palabra completa y sin acentos
    if not nombres:
        return None
    alts = "|".join(re.escape(sin_acentos(n)) for n in sorted(set(nombres), key=len, reverse=True))
    return re.compile(r"(?<![A-Za-z0-9])(?:" + alts + r")(?![A-Za-z0-9])", re.I)


def hallazgos_de_linea(texto, rnom):
    """[(tipo, inicio, fin)] sobre el texto de una línea de OCR (con la versión sin acentos para los nombres)."""
    out = []
    for tipo, rx in PATRONES:
        for m in rx.finditer(texto):
            out.append((tipo, m.start(), m.end()))
    if rnom:
        plano = sin_acentos(texto)
        if len(plano) == len(texto):
            for m in rnom.finditer(plano):
                out.append(("nombre", m.start(), m.end()))
    return out


def extraer_cuadros(video, de, a, fps, recorte, destino):
    vf = [f"fps={fps}"]
    if recorte:
        x, y, w, h = [int(v) for v in recorte.split(",")]
        vf.insert(0, f"crop={w}:{h}:{x}:{y}")
    args = [FF, "-hide_banner", "-loglevel", "error", "-y"]
    if de is not None:
        args += ["-ss", f"{de:.3f}"]
    args += ["-i", video]
    if a is not None:
        args += ["-t", f"{a - (de or 0):.3f}"]
    args += ["-vf", ",".join(vf), "-q:v", "2", os.path.join(destino, "f%05d.jpg")]
    subprocess.run(args, check=True)
    return sorted(os.listdir(destino))


def ocr_lote(rutas):
    p = subprocess.run([OCR, *rutas], capture_output=True, text=True)
    filas = []
    for l in p.stdout.splitlines():
        partes = l.split("\t", 3)
        if len(partes) == 4:
            filas.append(partes)
    return filas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--final")
    ap.add_argument("--de")
    ap.add_argument("--a")
    ap.add_argument("--fps", default="1")
    ap.add_argument("--recorte")
    ap.add_argument("--nombres")
    ap.add_argument("--salida")
    ap.add_argument("--permitir")
    ap.add_argument("--extra", help="palabras sueltas a buscar además (separadas por coma): p. ej. nombres de clientes")
    ar = ap.parse_args()
    video = ar.final or ar.video
    if not video:
        sys.exit(__doc__)
    if not os.path.exists(OCR):
        sys.exit("Falta tools/ocr: swiftc -O tools/ocr.swift -o tools/ocr")
    de = seg(ar.de) if ar.de and not ar.final else None
    a = seg(ar.a) if ar.a and not ar.final else None
    nombres = cargar_lista(ar.nombres)
    if ar.extra:
        nombres += [x.strip() for x in ar.extra.split(",") if x.strip()]
    clientes = os.path.join(BASE, "tools", "nombres-clientes.txt")   # nombres de clientes que nunca deben verse
    nombres += cargar_lista(clientes)
    rnom = re_nombres(nombres)
    permitidos = [p.lower() for p in cargar_lista(ar.permitir or os.path.join(BASE, "privacidad", "permitidos.txt"))]
    tmp = tempfile.mkdtemp(prefix="priv-")
    try:
        cuadros = extraer_cuadros(video, de, a, ar.fps, ar.recorte, tmp)
        fps = float(ar.fps)
        t0 = de or 0.0
        filas_tsv, conteo, sin_resolver = [], {}, 0
        for i in range(0, len(cuadros), 40):
            lote = cuadros[i:i + 40]
            res = ocr_lote([os.path.join(tmp, c) for c in lote])
            por_cuadro = {}
            for ruta, conf, caja, texto in res:
                por_cuadro.setdefault(os.path.basename(ruta), []).append((conf, caja, texto))
            for c in lote:
                k = cuadros.index(c)
                t = t0 + k / fps
                lineas = por_cuadro.get(c, [])
                hay_contexto = any(RE_CONTEXTO.search(tx) for _, _, tx in lineas)
                for conf, caja, texto in lineas:
                    hs = hallazgos_de_linea(texto, rnom)
                    if hay_contexto:
                        hs += [("monto", m.start(), m.end()) for m in RE_MONTO.finditer(texto)]
                    if not hs:
                        continue
                    low = texto.lower()
                    # solo se escribe el comienzo de la línea hasta cada marca (enmascarando las marcas que haya antes) y la marca
                    # enmascarada: lo que sigue a la marca puede ser un nombre o una cifra que no está en la lista
                    spans = sorted({(i2, f2) for _, i2, f2 in hs})

                    def contexto(ini, fin):
                        enm, pos = "", 0
                        for i2, f2 in spans:
                            if i2 >= ini:
                                break
                            if i2 >= pos:
                                enm += texto[pos:i2] + "‹" + enmascarar(texto[i2:f2], "x") + "›"
                                pos = f2
                        enm += texto[pos:ini] + "‹" + enmascarar(texto[ini:fin], "x") + "›"
                        return enm[-70:].replace("\t", " ")
                    visto = set()
                    for tipo, ini, fin in hs:
                        if (tipo, ini) in visto:
                            continue
                        visto.add((tipo, ini))
                        lit = texto[ini:fin]
                        ok = any((p[1:] == low.strip()) if p.startswith("=") else (p in lit.lower() or p in low) for p in permitidos)
                        estado = "permitido" if ok else tipo
                        if not ok:
                            sin_resolver += 1
                        conteo[estado] = conteo.get(estado, 0) + 1
                        filas_tsv.append(f"{t:.1f}\t{c}\t{caja}\t{estado}\t{contexto(ini, fin)}\t{conf}")
        if ar.salida:
            os.makedirs(os.path.dirname(os.path.abspath(ar.salida)), exist_ok=True)
            with open(ar.salida, "w", encoding="utf-8") as f:
                f.write("segundo\tcuadro\tcaja\ttipo\ttexto_enmascarado\tconfianza\n")
                f.write("\n".join(filas_tsv) + ("\n" if filas_tsv else ""))
        resumen = ", ".join(f"{k}={v}" for k, v in sorted(conteo.items())) or "sin hallazgos"
        print(f"privacidad: {len(cuadros)} cuadros de {os.path.basename(video)} → {resumen}"
              + (f" · {ar.salida}" if ar.salida else ""))
        for f in filas_tsv[:25]:
            if "\tpermitido\t" not in f:
                print("  " + f.split("\t", 1)[0] + " s  " + "  ".join(f.split("\t")[3:5]))
        sys.exit(1 if sin_resolver else 0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
