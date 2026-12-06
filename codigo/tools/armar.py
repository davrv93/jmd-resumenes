#!/usr/bin/env python3
"""armar: arma el proyecto HyperFrames de un resumen (1 min = «corto», 5 min = «largo») a partir de <id>/guion.json.

  python3 tools/armar.py <id> <corto|largo> [--sinvoz]     arma <id>/video-<tipo>[-sinvoz]/ (1920×1080, 30 fps)
  python3 tools/armar.py <id> <corto|largo> --validar      solo valida el guion (nombres, palabras prohibidas, cifras sin fuente)

Necesita la voz ya hecha (tools/voz.py o tools/voz_kokoro.mjs → <id>/audio/limpia/<seg>.wav + .palabras.json).
La versión --sinvoz usa los MISMOS tiempos (la voz solo mide), sin pista de voz, con la música sin agachar y subtítulos en modo lectura.
Escribe renders/<leccion>-resumen-<1|5>min.vtt (solo con voz). Formato del guion: tools/LEEME.md.

Un segmento puede llevar "lectura": una versión más corta del texto para los subtítulos del modo sin voz (≤ 17 car/s).
"voz": texto que se manda al TTS si debe sonar distinto de lo que se ve (siglas, nombres).
Rechaza el guion si algún texto o rótulo lleva un nombre de zoom/<id>.nombres.txt, «ya pe», «principiantes» o una cifra sin "fuente".
Avisa: bloques de subtítulos de más de 17 caracteres por segundo, velocidad de toma > 14×, tramos que se repiten, duración fuera de rango.
"""
import array
import difflib
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import unicodedata
import wave
from html import escape

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(BASE, "tools")
FF, FP = "/opt/homebrew/bin/ffmpeg", "/opt/homebrew/bin/ffprobe"
SR = 24000
GAP, GAP_ESC, ANTES, COLA = 0.40, 0.60, 0.35, 2.6
MUSICAS = [os.path.join(TOOLS, "parte1-lyria.mp3"), os.path.join(TOOLS, "musica-lyria-2.mp3")]   # Lyria ya pagado
W, H = 1600, 900          # marco de la toma
VEL_MAX = 14.0
VEL_MIN = 0.7             # si la toma es más corta que la voz se frena hasta 0,7×; más allá, el último cuadro se queda quieto
CPS_MAX = 17.0            # caracteres por segundo que se pueden leer
PROHIBIDAS = ["ya pe", "principiantes", "principiante"]

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 2:
    sys.exit(__doc__)
VID, VIDEO = args[0], args[1]
PASO = VIDEO == "paso"   # PASOAPASO: tutorial paso a paso (barra de pasos arriba, marco 1440×810)
if PASO:
    W, H = 1440, 810
MX, MY = (240, 118) if PASO else (160, 36)
SINVOZ = "--sinvoz" in sys.argv
SOLO_VALIDAR = "--validar" in sys.argv
R = os.path.join(BASE, VID)
G0 = json.load(open(os.path.join(R, "guion.json"), encoding="utf-8"))
V = G0["videos"][VIDEO]
G = dict(G0)
G.update({k: v for k, v in V.items()})          # lo del video manda sobre lo de la clase
LECCION = G.get("leccion", VID)
MIN = {"corto": "1min", "largo": "5min", "paso": "pasoapaso"}[VIDEO]
NOMBRE = f"{LECCION}-pasoapaso" if PASO else f"{LECCION}-resumen-{MIN}"
PROY = os.path.join(R, "video-" + VIDEO + ("-sinvoz" if SINVOZ else ""))
CACHE = os.path.join(R, "clips-cache", VIDEO)     # las tomas son iguales con y sin voz: se hacen una vez
AC = G.get("acento", "#7aa2ff")


def seg(t):
    if isinstance(t, (int, float)):
        return float(t)
    p = [float(x) for x in str(t).split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0]


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def toks(t):
    return re.findall(r"[a-z0-9ñ]+", sin_acentos(t.lower()))


# ───────── validación del guion ─────────
def textos_del_guion():
    """(dónde, texto, tiene_fuente) de todo lo que se dice o se ve."""
    out = []
    for s in V["segmentos"]:
        if s.get("texto"):
            out.append((f"segmento {s['id']}", s["texto"], bool(s.get("fuente"))))
            if s.get("lectura"):
                out.append((f"segmento {s['id']}.lectura", s["lectura"], bool(s.get("fuente"))))
    for cid, e in V["escenas"].items():
        fuente = bool(e.get("fuente"))
        for k in ("rotulo", "cita", "autor", "prompt", "donde", "enlace", "titulo"):
            if e.get(k):
                out.append((f"escena {cid}.{k}", str(e[k]), fuente))
        for k in ("lista", "pasos"):
            for i, x in enumerate(e.get(k, [])):
                out.append((f"escena {cid}.{k}[{i}]", str(x), fuente))
    for k in ("titulo", "tag", "sesion", "fecha", "curso"):
        if V.get(k) or G0.get(k):
            out.append((f"portada.{k}", str(V.get(k) or G0.get(k)), True))   # la fecha de la sesión es la de la clase
    c = V.get("cierre") or {}
    for k in ("titulo", "etiqueta", "proxima", "tema"):
        if c.get(k):
            out.append((f"cierre.{k}", str(c[k]), bool(c.get("fuente"))))
    for i, x in enumerate(c.get("puntos", [])):
        out.append((f"cierre.puntos[{i}]", str(x), bool(c.get("fuente"))))
    return out


def validar_guion():
    errores = []
    nombres = []
    for ruta in (os.path.join(BASE, "zoom", VID + ".nombres.txt"), os.path.join(TOOLS, "nombres-clientes.txt")):
        if os.path.exists(ruta):
            nombres += [l.strip() for l in open(ruta, encoding="utf-8") if l.strip()]
    rn = None
    if nombres:
        alts = "|".join(re.escape(sin_acentos(n)) for n in sorted(set(nombres), key=len, reverse=True))
        rn = re.compile(r"(?<![a-z0-9])(?:" + alts + r")(?![a-z0-9])", re.I)
    else:
        print("  ⚠ no hay zoom/%s.nombres.txt: corre tools/nombres.py %s antes de armar" % (VID, VID))
    for donde, txt, fuente in textos_del_guion():
        plano = sin_acentos(txt.lower())
        for p in PROHIBIDAS:
            if re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", plano):
                errores.append(f"{donde}: lleva «{p}»")
        if rn and rn.search(sin_acentos(txt)):
            errores.append(f"{donde}: lleva un nombre de la lista (alumno o cliente)")
        if re.search(r"(?<![\w.])\d+(?:[.,]\d+)?(?![\w])", re.sub(r"<[^>]+>", "", txt)) and not fuente:
            errores.append(f"{donde}: lleva una cifra y le falta \"fuente\" ({txt[:50]!r})")
    # los segmentos con voz deben existir en el guion de escenas
    for s in V["segmentos"]:
        if s["escena"] not in V["escenas"] and s["escena"] not in ("portada", "cierre"):
            errores.append(f"segmento {s['id']}: la escena «{s['escena']}» no existe")
    if errores:
        print("GUION RECHAZADO:")
        for e in errores:
            print("  ✗ " + e)
        sys.exit(2)
    print("guion válido")


validar_guion()
if SOLO_VALIDAR:
    sys.exit(0)


# ───────── fuentes de video ─────────
_sondas = {}


def ruta_fuente(nombre):
    nombre = os.path.expanduser(nombre)
    return nombre if os.path.isabs(nombre) else os.path.join(BASE, "zoom", nombre)


def fuente(x, esc):
    return ruta_fuente(x.get("zoom") or esc.get("zoom") or G.get("zoom") or VID + ".mp4")


def sonda(ruta):
    if ruta not in _sondas:
        o = subprocess.run([FP, "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", ruta],
                           capture_output=True, text=True).stdout.strip().split(",")
        _sondas[ruta] = (int(o[0]), int(o[1]))
    return _sondas[ruta]


def recorte_def(sw, sh):
    """Sin la barra de menús: queda en 16:9. Casi siempre hay que dar "recorte" a mano (hoja.sh para medirlo)."""
    y0 = round(sh * 76 / 982 / 2) * 2
    h = min(round(sw * 9 / 16 / 2) * 2, sh - y0)
    return 0, y0, sw, h


# ───────── tiempos (voz por frase, una tras otra) ─────────
def dur_wav(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


LIMPIA = os.path.join(R, "audio/limpia")
items, escenas = {}, []
t, previa = 0.6, None
for s in V["segmentos"]:
    if s["escena"] != previa:
        if previa is not None:
            t += GAP_ESC - GAP
        escenas.append([s["escena"], 0.0 if previa is None else round(t - ANTES, 3), None, []])
        previa = s["escena"]
    if s.get("texto"):
        pj = os.path.join(LIMPIA, s["id"] + ".palabras.json")
        if not os.path.exists(pj):
            sys.exit(f"Falta la voz de {s['id']}: corre tools/voz.py {VID} (o voz_kokoro.mjs)")
        d = json.load(open(pj, encoding="utf-8"))
        items[s["id"]] = {"t0": round(t, 3), "dur": d["dur"], "palabras": d["palabras"], "texto": s["texto"], "lectura": s.get("lectura")}
        dd = d["dur"]
    else:
        dd = float(s["dur"])
        e_ = V["escenas"].get(s["escena"], {})
        if e_.get("prompt"):
            dd = max(dd, 1.5 + 0.3 * len(re.findall(r"\S+", e_["prompt"])))
    escenas[-1][3].append(s["id"])
    t += dd + GAP
    minimo = V["escenas"].get(s["escena"], {}).get("min")
    nxt = None
    # duración mínima de una escena (p. ej. la portada de ~4 s): se rellena al terminar sus segmentos
    if minimo and (s is V["segmentos"][-1] or V["segmentos"][V["segmentos"].index(s) + 1]["escena"] != s["escena"]):
        falta = escenas[-1][1] + float(minimo) - (t - GAP)
        if falta > 0:
            t += falta
for i in range(len(escenas) - 1):
    escenas[i][2] = escenas[i + 1][1]
TOTAL = round(t - GAP + COLA, 3)
escenas[-1][2] = TOTAL
DUR = {e[0]: round(e[2] - e[1], 3) for e in escenas}
RANGO = {"corto": (55, 65), "largo": (270, 330), "paso": (180, 360)}[VIDEO]
if not RANGO[0] <= TOTAL <= RANGO[1]:
    print(f"  ⚠ duración {TOTAL:.1f} s fuera de {RANGO[0]}–{RANGO[1]} s: ajusta el guion")


# ───────── audio ─────────
def tono_de_sala():
    """Ruido de sala (int16) de ≥ 0,3 s: el tramo más quieto y sin clics del lote de Gemini; si no hay lote o es silencio
    digital (Kokoro), ruido gaussiano suave a ≈ −66 dBFS. Nunca ceros."""
    lote = os.path.join(R, "audio/google/_lote.wav")
    n = int(0.3 * SR)
    if os.path.exists(lote):
        with wave.open(lote) as w:
            sr = w.getframerate()
            a = array.array("h", w.readframes(w.getnframes()))
        if sr == SR:
            mejor, mejor_rms = None, None
            for i in range(0, len(a) - n, SR // 20):
                v = a[i:i + n]
                pico = max(max(v), -min(v))
                if pico > 300:
                    continue
                if any(max(v[k:k + SR // 200]) == 0 and min(v[k:k + SR // 200]) == 0 for k in range(0, n - SR // 200, SR // 200)):
                    continue   # un tramo de 5 ms con ceros exactos (la compuerta digital de Gemini): no sirve de tono de sala
                rms = math.sqrt(sum(x * x for x in v) / n)
                if rms >= 4.0 and (mejor_rms is None or rms < mejor_rms):   # ≥ 4 LSB: con 1–2 LSB salían ventanas de 10 ms con ceros exactos
                    mejor, mejor_rms = i, rms
            if mejor is not None:
                return array.array("h", a[mejor:mejor + n]), "lote"
    rnd = random.Random(7)
    y, out = 0.0, array.array("h")
    for _ in range(n):
        y = 0.85 * y + rnd.gauss(0, 7.0)
        out.append(int(max(-200, min(200, y))))
    return out, "sintético"


def lazo(tono):
    """Tono que se puede repetir sin clic: la cola se funde con el inicio, 12 ms de igual potencia."""
    f = int(0.012 * SR)
    n = len(tono)
    mezcla = array.array("h")
    for i in range(f):
        ang = math.pi / 2 * i / f
        mezcla.append(int(tono[i] * math.sin(ang) + tono[n - f + i] * math.cos(ang)))
    return array.array("h", mezcla.tolist() + tono[f:n - f].tolist())


def escribir_voz(ruta):
    tono, origen = tono_de_sala()
    L = lazo(tono)
    total = int(TOTAL * SR)
    reps = total // len(L) + 1
    bed = array.array("h", L.tolist() * reps)[:total]
    for sid, it in items.items():
        with wave.open(os.path.join(LIMPIA, sid + ".wav")) as w:
            assert w.getframerate() == SR and w.getnchannels() == 1, f"{sid}.wav debe ser 24 kHz mono"
            datos = array.array("h", w.readframes(w.getnframes()))
        i0 = int(it["t0"] * SR)
        for k, x in enumerate(datos):
            j = i0 + k
            if j >= total:
                break
            v = bed[j] + x
            bed[j] = 32767 if v > 32767 else -32768 if v < -32768 else v
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bed.tobytes())
    print(f"  tono de sala: {origen}")


# ───────── subtítulos: el texto del guion con los tiempos de whisper ─────────
def lineas_de(texto, maxl):
    """Texto → lista de líneas de ≤ maxl caracteres (greedy por palabras)."""
    out, act = [], ""
    for w in texto.split():
        if act and len(act) + 1 + len(w) > maxl:
            out.append(act); act = w
        else:
            act = (act + " " + w).strip()
    if act:
        out.append(act)
    return out


def bloques(texto, maxl):
    """Texto de un segmento → bloques de ≤ 2 líneas de ≤ maxl caracteres. Se cierra un bloque al final de una frase si ya tiene
    ≥ 28 caracteres (una frase corta se junta con la siguiente, para que no dure medio segundo)."""
    res, lines, cur = [], [], ""

    def emitir(ls):
        if len(ls) == 2 and len(ls[1]) < 0.4 * len(ls[0]):   # reparte equilibrado cuando la 2.ª línea queda muy corta
            pal = (ls[0] + " " + ls[1]).split()
            k = min(range(1, len(pal)), key=lambda k: max(len(" ".join(pal[:k])), len(" ".join(pal[k:]))))
            ls = [" ".join(pal[:k]), " ".join(pal[k:])]
        res.append(ls)

    for w in texto.split():
        if cur and len(cur) + 1 + len(w) > maxl:
            lines.append(cur); cur = w
            if len(lines) == 2:
                emitir(lines); lines = []
        else:
            cur = (cur + " " + w).strip()
        if re.search(r"[.!?…]$", w) and len(" ".join(lines + [cur])) >= 28:
            emitir(lines + [cur]); lines, cur = [], ""
    if cur or lines:
        emitir(lines + ([cur] if cur else []))
    return res


def subtitulos(maxl):
    """[(inicio, duración, [líneas])] con los tiempos de whisper (o de Kokoro) alineados al texto del guion."""
    filas = []
    for sid, it in items.items():
        wt = []
        for p in it["palabras"]:
            for tk in toks(p["w"]):
                wt.append((tk, p["t0"]))
        bl = bloques((it.get("lectura") if SINVOZ and it.get("lectura") else it["texto"]), maxl)
        gtok, inicio_tok = [], []
        for par in bl:
            inicio_tok.append(len(gtok))
            gtok += toks(" ".join(par))
        mapa = {}
        sm = difflib.SequenceMatcher(None, gtok, [x[0] for x in wt], autojunk=False)
        for a, b, n in sm.get_matching_blocks():
            for k in range(n):
                mapa[a + k] = wt[b + k][1]

        def tiempo(i):
            if i in mapa:
                return mapa[i]
            ant = max([k for k in mapa if k < i], default=None)
            sig = min([k for k in mapa if k > i], default=None)
            if ant is None and sig is None:
                return it["dur"] * i / max(1, len(gtok))
            if ant is None:
                return max(0.0, mapa[sig] - 0.3 * (sig - i))
            if sig is None:
                return min(it["dur"], mapa[ant] + 0.3 * (i - ant))
            return mapa[ant] + (mapa[sig] - mapa[ant]) * (i - ant) / (sig - ant)

        tiempos = [0.0] + [tiempo(k) for k in inicio_tok[1:]]
        for j, par in enumerate(bl):
            a = it["t0"] + tiempos[j]
            b = it["t0"] + (tiempos[j + 1] if j + 1 < len(bl) else it["dur"] + 0.35)
            filas.append([round(a, 3), round(max(0.6, b - a), 3), par])
    # un bloque no se pisa con el siguiente
    for i in range(len(filas) - 1):
        fin = filas[i][0] + filas[i][1]
        if fin > filas[i + 1][0] - 0.02:
            filas[i][1] = round(max(0.3, filas[i + 1][0] - 0.02 - filas[i][0]), 3)
    return filas


def avisar_lectura(filas, etiqueta):
    malos = []
    for a, d, par in filas:
        cps = len(" ".join(par)) / d
        if cps > CPS_MAX:
            malos.append(f"{a:6.1f} s · {cps:4.1f} car/s · {' '.join(par)[:60]!r}")
    if malos:
        print(f"  ⚠ {etiqueta}: {len(malos)} bloques pasan de {CPS_MAX:.0f} caracteres por segundo (acorta el TEXTO del guion, no el video):")
        for m in malos:
            print("     " + m)


def vtt(filas, ruta):
    def f(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as fo:
        fo.write("WEBVTT\n\n")
        for a, d, par in filas:
            fo.write(f"{f(a)} --> {f(a + d)}\n" + "\n".join(par) + "\n\n")


# ───────── tomas de la grabación ─────────
def revisar_tomas():
    """Ningún tramo se repite dentro del mismo video."""
    por_fuente = {}
    for cid, e in V["escenas"].items():
        for x in e.get("tomas", []):
            por_fuente.setdefault(fuente(x, e), []).append((seg(x["de"]), seg(x["a"]), cid))
    for ruta, tr in por_fuente.items():
        tr.sort()
        for (a0, a1, c0), (b0, b1, c1) in zip(tr, tr[1:]):
            if b0 < a1 - 0.5:
                sys.exit(f"Tramo repetido en el mismo video: {c0} ({a0:.0f}–{a1:.0f} s) y {c1} ({b0:.0f}–{b1:.0f} s)")


def hacer_clip(cid, esc, d):
    tomas = esc["tomas"]
    lens = [seg(x["a"]) - seg(x["de"]) for x in tomas]
    S = sum(lens)
    v = max(VEL_MIN, S / d)
    if v > VEL_MAX:
        print(f"  ⚠ {cid}: velocidad {v:.1f}× (tomas de {S:.0f} s para {d:.1f} s)")
    if S / v < d - 0.5:
        print(f"  ⚠ {cid}: las tomas ({S:.0f} s) duran menos que la escena ({d:.1f} s) incluso a {v:.1f}×: el último cuadro se queda quieto")
    destino = os.path.join(CACHE, cid + ".mp4")
    os.makedirs(CACHE, exist_ok=True)
    firma_txt = json.dumps([tomas, d, [os.stat(fuente(x, esc)).st_size for x in tomas], W, H], sort_keys=True)
    firma = hashlib.md5(firma_txt.encode()).hexdigest()
    fpath = destino[:-4] + ".firma"
    if not (os.path.exists(destino) and os.path.exists(fpath) and open(fpath).read() == firma):
        args_, filtros = [FF, "-hide_banner", "-loglevel", "error", "-y"], []
        for i, x in enumerate(tomas):
            src = fuente(x, esc)
            sw, sh = sonda(src)
            args_ += ["-ss", f"{seg(x['de']):.3f}", "-t", f"{lens[i]:.3f}", "-i", src]
            cx, cy, cw, chh = x.get("recorte") or esc.get("recorte") or recorte_def(sw, sh)
            if abs(cw / chh - 16 / 9) > 0.03:
                print(f"  ⚠ {cid} toma {i + 1}: el recorte {cw}×{chh} no es 16:9; va con bandas")
            cadena, ult = [], f"[{i}:v]"
            for j, b in enumerate(x.get("difuminar") or []):
                b0, b1, bx, by, bw, bh = b
                bx, by = max(0, int(bx)), max(0, int(by))
                bw, bh = min(int(bw), sw - bx), min(int(bh), sh - by)
                t0 = max(0.0, seg(b0) - seg(x["de"])); t1 = seg(b1) - seg(x["de"])
                filtros.append(f"{ult}split[a{i}_{j}][b{i}_{j}];[b{i}_{j}]crop={bw}:{bh}:{bx}:{by},"
                               f"scale=1:1:flags=area,scale={bw}:{bh}:flags=neighbor[z{i}_{j}];"
                               f"[a{i}_{j}][z{i}_{j}]overlay={bx}:{by}:enable='between(t,{t0:.3f},{t1:.3f})'[s{i}_{j}]")
                ult = f"[s{i}_{j}]"
            filtros.append(f"{ult}crop={cw}:{chh}:{cx}:{cy},scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
                           f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0b0f17,setsar=1,"
                           f"setpts=(PTS-STARTPTS)/{v:.5f},fps=30[t{i}]")
        filtros.append("".join(f"[t{i}]" for i in range(len(tomas))) + f"concat=n={len(tomas)}:v=1:a=0,"
                       f"tpad=stop_mode=clone:stop_duration={d + 1:.2f},trim=0:{d + 0.2:.3f},setpts=PTS-STARTPTS[o]")
        args_ += ["-filter_complex", ";".join(filtros), "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                  "-pix_fmt", "yuv420p", "-movflags", "+faststart", destino]
        subprocess.run(args_, check=True)
        open(fpath, "w").write(firma)
    dst = os.path.join(PROY, "assets/clips", cid + ".mp4")
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(destino, dst)
    except OSError:
        shutil.copy(destino, dst)
    return v


# ───────── HTML ─────────
COMUN_CSS = f"""
:root {{ --ac: {AC}; }}
.fondo {{ position:absolute; inset:0; background: radial-gradient(1300px 800px at 82% 8%, {AC}30, transparent 62%), radial-gradient(900px 700px at 8% 100%, {AC}18, transparent 60%), #0b0f17; }}
.marco {{ position:absolute; left:{MX}px; top:{MY}px; width:{W}px; height:{H}px; border-radius:18px; overflow:hidden; background:#000;
  box-shadow: 0 30px 80px rgba(0,0,0,.55), 0 0 0 1px rgba(255,255,255,.08); }}
.lente {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; transform-origin:0 0; }}
.chip {{ position:absolute; left:160px; top:960px; height:84px; display:flex; align-items:center; gap:20px; }}
.chip b {{ flex:none; width:66px; height:66px; border-radius:50%; background:var(--ac); color:#0b0f17; font:900 34px "Outfit", sans-serif;
  display:flex; align-items:center; justify-content:center; }}
.chip span {{ font:700 31px/1.08 "Outfit", sans-serif; color:#fff; max-width:420px; }}
"""
if SINVOZ:   # el rótulo sube a la esquina del marco: abajo va la banda de lectura
    COMUN_CSS += """
.chip { left:190px; top:62px; height:auto; padding:10px 26px 10px 12px; border-radius:50px; background:rgba(8,11,18,.78); }
.chip b { width:54px; height:54px; font-size:28px; }
.chip span { font-size:30px; max-width:900px; white-space:nowrap; }
"""
    if PASO:
        COMUN_CSS += ".chip { left:%dpx; top:%dpx; }\n" % (MX + 24, MY + 18)


def escena_html(cid, cuerpo, css, js):
    return f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"></head>
<body><template>
<style>#root {{ position:absolute; inset:0; overflow:hidden; }}
{COMUN_CSS}
{css}</style>
<div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
{cuerpo}
</div>
<script>
(function () {{
  const q = (s) => "#{cid}-" + s;
  const tl = gsap.timeline({{ paused: true }});
{js}
  window.__timelines["{cid}"] = tl;
}})();
</script>
</template></body></html>
'''


def portada(cid, sids):
    d = DUR[cid]
    cuerpo = f'''<div class="fondo" id="{cid}-bg"></div>
<div class="marca" id="{cid}-marca"><img src="assets/img/jmd-logo-blanco.svg" alt=""><span>JMD Learning</span></div>
<div class="curso" id="{cid}-curso">{escape(G["curso"])}</div>
<h1 id="{cid}-tit">{G["titulo"]}</h1>
<div class="sub" id="{cid}-sub">{escape(G["sesion"])} <i>·</i> {escape(G["fecha"])}</div>
<div class="tag" id="{cid}-tag">{escape(G.get("tag", "Resumen de la clase"))}</div>'''
    css = """.marca { position:absolute; left:160px; top:100px; display:flex; align-items:center; gap:18px; }
.marca img { width:84px; height:84px; }
.marca span { font:700 30px "Outfit", sans-serif; color:#fff; letter-spacing:.5px; }
.curso { position:absolute; left:160px; top:270px; font:700 34px "Outfit", sans-serif; color:var(--ac); letter-spacing:2px; text-transform:uppercase; max-width:1500px; }
h1 { position:absolute; left:156px; top:330px; width:1560px; font:900 92px/1.04 "Outfit", sans-serif; color:#fff; letter-spacing:-1px; }
h1 em { font-style:normal; color:var(--ac); }
.sub { position:absolute; left:160px; top:660px; font:400 36px "Inter", sans-serif; color:#c9d1dc; }
.sub i { color:var(--ac); font-style:normal; padding:0 8px; }
.tag { position:absolute; left:160px; top:740px; padding:12px 26px; border-radius:40px; border:2px solid var(--ac); color:#fff; font:600 28px "Inter", sans-serif; }"""
    js = f'''  tl.fromTo(q("bg"), {{ scale: 1.12 }}, {{ scale: 1.0, duration: {d:.2f}, ease: "none" }}, 0);
  tl.from(q("marca"), {{ opacity: 0, y: -20, duration: 0.6, ease: "power2.out" }}, 0.2);
  tl.from(q("curso"), {{ opacity: 0, x: -40, duration: 0.6, ease: "power3.out" }}, 0.45);
  tl.from(q("tit"), {{ opacity: 0, y: 40, duration: 0.8, ease: "power3.out" }}, 0.65);
  tl.from(q("sub"), {{ opacity: 0, y: 20, duration: 0.6, ease: "power2.out" }}, 1.1);
  tl.from(q("tag"), {{ opacity: 0, scale: 0.9, duration: 0.5, ease: "back.out(2)" }}, 1.5);
  tl.to([q("curso"), q("tit"), q("sub"), q("tag"), q("marca")], {{ opacity: 0, y: -16, duration: 0.35, ease: "power2.in", stagger: 0.03 }}, {d - 0.45:.2f});'''
    return escena_html(cid, cuerpo, css, js)


def toma(cid, sids, num):
    e = V["escenas"][cid]
    d = DUR[cid]
    v = hacer_clip(cid, e, d)
    js = [f'  tl.from(q("marco"), {{ opacity: 0, y: 26, duration: 0.45, ease: "power2.out" }}, 0);',
          f'  tl.from(q("chip"), {{ opacity: 0, x: -30, duration: 0.45, ease: "power2.out" }}, 0.15);',
          f'  tl.to([q("marco"), q("chip")], {{ opacity: 0, duration: 0.3, ease: "power1.in" }}, {d - 0.32:.2f});']
    acum = 0.0
    for x in e["tomas"]:
        dur_t = (seg(x["a"]) - seg(x["de"])) / v
        f = x.get("foco")
        if f:
            cx, cy, s = f
            tx = min(0, max(W - s * W, W / 2 - s * cx * W))
            ty = min(0, max(H - s * H, H / 2 - s * cy * H))
            t_in = acum + float(x.get("foco_t", 0.6))
            js.append(f'  tl.to(q("lente"), {{ x: {tx:.1f}, y: {ty:.1f}, scale: {s}, duration: 0.9, ease: "power2.inOut" }}, {t_in:.2f});')
            fin = acum + dur_t - 0.9
            if fin > t_in + 1.2:
                js.append(f'  tl.to(q("lente"), {{ x: 0, y: 0, scale: 1, duration: 0.8, ease: "power2.inOut" }}, {fin:.2f});')
        acum += dur_t
    barra_html, barra_css = "", ""
    if PASO:   # PASOAPASO: lista de pasos arriba (el actual resaltado) y línea de progreso del video
        orden = [c for c, _a, _b, _s in escenas if V["escenas"].get(c, {}).get("tomas")]
        yo = orden.index(cid)
        t0_, t1_ = next((x0, x1) for c, x0, x1, _ in escenas if c == cid)
        lis = "".join(
            f'<li class="{"act" if k == yo else "hecho" if k < yo else ""}"><b>{"✓" if k < yo else k + 1}</b>'
            f'<span>{escape(V["escenas"][c].get("paso") or V["escenas"][c]["rotulo"])}</span></li>' for k, c in enumerate(orden))
        barra_html = (f'<div class="pasos" id="{cid}-pasos"><ol>{lis}</ol>'
                      f'<div class="prog"><div class="fill" id="{cid}-fill"></div></div></div>')
        barra_css = """.pasos { position:absolute; left:80px; top:16px; width:1760px; }
.pasos ol { list-style:none; display:flex; gap:8px; height:66px; }
.pasos li { flex:1 1 0; min-width:0; display:flex; align-items:center; gap:10px; padding:0 14px 0 10px; border-radius:16px;
  background:rgba(255,255,255,.07); color:#8d97a6; font:600 21px "Inter", sans-serif; }
.pasos li.act { flex:2.3 1 0; background:var(--ac); color:#0b0f17; font-weight:800; }
.pasos li.hecho { color:#e8edf4; border:2px solid var(--ac); }
.pasos li b { flex:none; width:34px; height:34px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  background:rgba(255,255,255,.14); font:800 20px "Outfit", sans-serif; color:inherit; }
.pasos li.act b { background:#0b0f17; color:var(--ac); }
.pasos li span { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.prog { margin-top:10px; height:6px; border-radius:3px; background:rgba(255,255,255,.14); overflow:hidden; }
.fill { width:100%; height:100%; background:var(--ac); transform-origin:0 50%; }"""
        js.append(f'  tl.from(q("pasos"), {{ opacity: 0, y: -16, duration: 0.45, ease: "power2.out" }}, 0.05);')
        js.append(f'  tl.fromTo(q("fill"), {{ scaleX: {t0_ / TOTAL:.4f} }}, {{ scaleX: {t1_ / TOTAL:.4f}, duration: {d:.2f}, ease: "none" }}, 0);')
        js.append(f'  tl.to(q("pasos"), {{ opacity: 0, duration: 0.3, ease: "power1.in" }}, {d - 0.32:.2f});')
    cuerpo = f'''<div class="marco" id="{cid}-marco" data-layout-allow-overflow><div class="lente" id="{cid}-lente">
<video id="{cid}-vid" class="clip" src="assets/clips/{cid}.mp4" data-start="0" data-duration="{d:.3f}" muted playsinline style="position:absolute;left:0;top:0;width:{W}px;height:{H}px"></video>
</div></div>
<div class="chip" id="{cid}-chip"><b>{num}</b><span>{escape(e["rotulo"])}</span></div>
{barra_html}'''
    print(f"  {cid}: {d:5.1f} s · toma ×{v:.1f}")
    return escena_html(cid, f'<div class="fondo"></div>\n' + cuerpo, barra_css, "\n".join(js))


def frase(cid, sids):
    e = V["escenas"][cid]
    d = DUR[cid]
    cuerpo = f'''<div class="fondo"></div>
<div class="cita" id="{cid}-cita"><span class="com">“</span>{e["cita"]}</div>
<div class="autor" id="{cid}-autor">{escape(e.get("autor", "El profe, en la clase"))}</div>'''
    css = """.cita { position:absolute; left:200px; top:200px; width:1520px; font:800 76px/1.14 "Outfit", sans-serif; color:#fff; letter-spacing:-.5px; }
.cita .com { color:var(--ac); font-size:150px; line-height:0; vertical-align:-52px; margin-right:12px; }
.cita em { font-style:normal; color:var(--ac); }
.autor { position:absolute; left:204px; top:700px; font:500 32px "Inter", sans-serif; color:#9aa4b2; }"""
    js = f'''  tl.from(q("cita"), {{ opacity: 0, y: 30, duration: 0.7, ease: "power3.out" }}, 0.05);
  tl.from(q("autor"), {{ opacity: 0, duration: 0.5 }}, 0.6);
  tl.to([q("cita"), q("autor")], {{ opacity: 0, duration: 0.3 }}, {d - 0.32:.2f});'''
    return escena_html(cid, cuerpo, css, js)


def prompt(cid, sids):
    e = V["escenas"][cid]
    d = DUR[cid]
    txt = escape(e["prompt"]).replace("\n", "<br>")
    n = len(e["prompt"])
    fs = 38 if n < 160 else 32 if n < 320 else 27 if n < 520 else 24
    num = e.get("num")
    cab = f'<b>{num}</b>' if num is not None else ''
    cuerpo = f'''<div class="fondo"></div>
<div class="cab" id="{cid}-cab">{cab}<span>{escape(e.get("rotulo", "Copia este prompt"))}</span></div>
<div class="tarjeta" id="{cid}-tarjeta">
  <div class="barra"><i></i><i></i><i></i><em>{escape(e.get("donde", "Prompt"))}</em><u>copia y pega</u></div>
  <div class="txt" style="font-size:{fs}px">{txt}</div>
</div>'''
    css = """.cab { position:absolute; left:160px; top:60px; display:flex; align-items:center; gap:20px; }
.cab b { flex:none; width:66px; height:66px; border-radius:50%; background:var(--ac); color:#0b0f17; font:900 34px "Outfit", sans-serif;
  display:flex; align-items:center; justify-content:center; }
.cab span { font:800 44px/1.1 "Outfit", sans-serif; color:#fff; }
.tarjeta { position:absolute; left:160px; top:160px; width:1600px; max-height:660px; border-radius:20px; overflow:hidden;
  background:#11161f; border:2px solid var(--ac); box-shadow:0 30px 80px rgba(0,0,0,.5); }
.barra { height:56px; display:flex; align-items:center; gap:10px; padding:0 24px; background:#1a2130; }
.barra i { width:14px; height:14px; border-radius:50%; background:#3a4458; }
.barra em { margin-left:14px; font:600 24px "Inter", sans-serif; color:#c9d1dc; font-style:normal; }
.barra u { margin-left:auto; text-decoration:none; font:700 20px "Inter", sans-serif; color:var(--ac); letter-spacing:1.5px; text-transform:uppercase; }
.txt { padding:30px 44px 36px; font-family:"JetBrains Mono", monospace; line-height:1.45; color:#e8edf4; white-space:normal; }"""
    js = f'''  tl.from(q("cab"), {{ opacity: 0, x: -30, duration: 0.45, ease: "power2.out" }}, 0.05);
  tl.from(q("tarjeta"), {{ opacity: 0, y: 30, duration: 0.55, ease: "power3.out" }}, 0.2);
  tl.to([q("cab"), q("tarjeta")], {{ opacity: 0, duration: 0.3, ease: "power1.in" }}, {d - 0.32:.2f});'''
    return escena_html(cid, cuerpo, css, js)


def lista(cid, sids):
    """«Qué vas a lograr»: título y 2–4 puntos que entran uno a uno."""
    e = V["escenas"][cid]
    d = DUR[cid]
    puntos = "\n".join(f'<li id="{cid}-p{i}"><b>{i + 1}</b><span>{escape(p)}</span></li>' for i, p in enumerate(e["lista"]))
    cuerpo = f'''<div class="fondo"></div>
<div class="eti" id="{cid}-eti">{escape(e.get("rotulo", "Qué vas a lograr"))}</div>
<ul class="pts">{puntos}</ul>'''
    css = """.eti { position:absolute; left:160px; top:130px; font:800 64px "Outfit", sans-serif; color:#fff; }
.pts { position:absolute; left:160px; top:290px; width:1500px; list-style:none; display:flex; flex-direction:column; gap:36px; }
.pts li { display:flex; gap:28px; align-items:flex-start; font:600 46px/1.2 "Inter", sans-serif; color:#fff; }
.pts li b { flex:none; width:64px; height:64px; border-radius:50%; background:var(--ac); color:#0b0f17; font:900 34px "Outfit", sans-serif;
  display:flex; align-items:center; justify-content:center; margin-top:-2px; }"""
    js = [f'  tl.from(q("eti"), {{ opacity: 0, y: -20, duration: 0.5, ease: "power2.out" }}, 0.1);']
    paso = max(0.5, min(1.6, (d - 1.6) / max(1, len(e["lista"]))))
    for i in range(len(e["lista"])):
        js.append(f'  tl.from(q("p{i}"), {{ opacity: 0, x: -40, duration: 0.55, ease: "power3.out" }}, {0.5 + i * paso:.2f});')
    js.append(f'  tl.to([q("eti"), "#{cid} .pts"], {{ opacity: 0, duration: 0.3 }}, {d - 0.32:.2f});')
    return escena_html(cid, cuerpo, css, "\n".join(js))


def pruebalo(cid, sids):
    """«Pruébalo tú»: el enlace o el comando grande, con 1–3 pasos."""
    e = V["escenas"][cid]
    d = DUR[cid]
    pasos = "\n".join(f'<li id="{cid}-p{i}"><b>{i + 1}</b><span>{escape(p)}</span></li>' for i, p in enumerate(e.get("pasos", [])))
    cuerpo = f'''<div class="fondo"></div>
<div class="eti" id="{cid}-eti">{escape(e.get("rotulo", "Pruébalo tú"))}</div>
<div class="enlace" id="{cid}-enlace">{escape(e["enlace"])}</div>
<ul class="pts">{pasos}</ul>'''
    css = """.eti { position:absolute; left:160px; top:120px; font:800 64px "Outfit", sans-serif; color:#fff; }
.enlace { position:absolute; left:160px; top:260px; max-width:1600px; padding:30px 44px; border-radius:20px; background:#11161f; border:2px solid var(--ac);
  font:600 44px/1.25 "JetBrains Mono", monospace; color:var(--ac); word-break:break-all; }
.pts { position:absolute; left:160px; top:470px; width:1500px; list-style:none; display:flex; flex-direction:column; gap:28px; }
.pts li { display:flex; gap:26px; align-items:flex-start; font:600 40px/1.2 "Inter", sans-serif; color:#fff; }
.pts li b { flex:none; width:56px; height:56px; border-radius:50%; background:var(--ac); color:#0b0f17; font:900 30px "Outfit", sans-serif;
  display:flex; align-items:center; justify-content:center; }"""
    js = [f'  tl.from(q("eti"), {{ opacity: 0, y: -20, duration: 0.5, ease: "power2.out" }}, 0.1);',
          f'  tl.from(q("enlace"), {{ opacity: 0, y: 30, duration: 0.6, ease: "power3.out" }}, 0.4);']
    for i in range(len(e.get("pasos", []))):
        js.append(f'  tl.from(q("p{i}"), {{ opacity: 0, x: -40, duration: 0.55, ease: "power3.out" }}, {1.0 + i * 0.8:.2f});')
    js.append(f'  tl.to([q("eti"), q("enlace"), "#{cid} .pts"], {{ opacity: 0, duration: 0.3 }}, {d - 0.32:.2f});')
    return escena_html(cid, cuerpo, css, "\n".join(js))


def cierre(cid, sids):
    c = V["cierre"]
    d = DUR[cid]
    nb = chr(160)
    prox = escape(c.get("proxima", "")).replace(" a. m.", f"{nb}a.{nb}m.").replace(" p. m.", f"{nb}p.{nb}m.")
    puntos = "\n".join(f'<li id="{cid}-p{i}"><b>✓</b><span>{p}</span></li>' for i, p in enumerate(c["puntos"]))
    fuerte = f"<strong>{prox}</strong>" if prox else ""
    cuerpo = f'''<div class="fondo"></div>
<div class="eti" id="{cid}-eti">{escape(c.get("titulo", "En esta sesión"))}</div>
<ul class="pts">{puntos}</ul>
<div class="prox" id="{cid}-prox"><small>{escape(c.get("etiqueta", "Próxima sesión"))}</small>{fuerte}<span>{escape(c.get("tema", ""))}</span></div>
<div class="marca" id="{cid}-marca"><img src="assets/img/jmd-logo-blanco.svg" alt=""><span>jmd-learn.online</span></div>'''
    css = """.eti { position:absolute; left:160px; top:100px; font:700 34px "Outfit", sans-serif; color:var(--ac); letter-spacing:2px; text-transform:uppercase; }
.pts { position:absolute; left:160px; top:170px; width:900px; list-style:none; display:flex; flex-direction:column; gap:28px; }
.pts li { display:flex; gap:22px; align-items:flex-start; font:600 38px/1.18 "Inter", sans-serif; color:#fff; }
.pts li b { flex:none; width:52px; height:52px; border-radius:50%; background:var(--ac); color:#0b0f17; font:900 28px "Outfit", sans-serif;
  display:flex; align-items:center; justify-content:center; margin-top:-2px; }
.prox { position:absolute; left:1140px; top:190px; width:620px; padding:44px 44px 48px; border-radius:22px; background:rgba(255,255,255,.06);
  border:2px solid var(--ac); display:flex; flex-direction:column; gap:14px; }
.prox small { font:600 28px "Inter", sans-serif; color:#9aa4b2; text-transform:uppercase; letter-spacing:2px; }
.prox strong { font:800 48px/1.08 "Outfit", sans-serif; color:#fff; }
.prox span { font:500 32px/1.25 "Inter", sans-serif; color:#d6dce5; }
.marca { position:absolute; left:160px; top:700px; display:flex; align-items:center; gap:18px; }
.marca img { width:76px; height:76px; }
.marca span { font:700 34px "Outfit", sans-serif; color:#fff; }"""
    if not c["puntos"]:   # sin lista: el recuadro de la próxima sesión va solo, centrado y más grande
        css += """
.eti, .pts { display:none; }
.prox { left:560px; top:220px; width:800px; padding:56px 60px 60px; align-items:center; text-align:center; gap:18px; }
.prox strong { font-size:64px; }
.prox span { font-size:36px; }
.marca { left:50%; transform:translateX(-50%); top:660px; }"""
    js = [f'  tl.from(q("eti"), {{ opacity: 0, y: -16, duration: 0.5 }}, 0.1);'] if c["puntos"] else []
    for i in range(len(c["puntos"])):
        js.append(f'  tl.from(q("p{i}"), {{ opacity: 0, x: -36, duration: 0.55, ease: "power3.out" }}, {0.45 + i * 0.35:.2f});')
    js.append(f'  tl.from(q("prox"), {{ opacity: 0, y: 30, duration: 0.6, ease: "power3.out" }}, {0.6 + len(c["puntos"]) * 0.35:.2f});')
    js.append(f'  tl.from(q("marca"), {{ opacity: 0, duration: 0.6 }}, {1.0 + len(c["puntos"]) * 0.35:.2f});')
    js.append(f'  tl.to("#{cid}-eti, #{cid} .pts, #{cid}-prox", {{ opacity: 0, duration: 0.6 }}, {d - 0.8:.2f});')
    return escena_html(cid, cuerpo, css, "\n".join(js))


def subs_html(filas):
    cuerpo = []
    if not SINVOZ:
        cuerpo.append('<div class="barra" id="subs-barra"></div>')
    for i, (a, dd, par) in enumerate(filas):
        tipo = next((cid for cid, x0, x1, _ in escenas if x0 <= a + 0.05 < x1), "")
        e = V["escenas"].get(tipo, {})
        ancho = " ancho" if tipo in ("portada", "cierre") or e.get("cita") or e.get("prompt") or e.get("lista") or e.get("enlace") else ""
        cuerpo.append(f'<div id="sub{i}" class="clip sub{ancho}" data-start="{a:.3f}" data-duration="{dd:.3f}"><span>{"<br>".join(escape(x) for x in par)}</span></div>')
    if SINVOZ:   # modo lectura: 62 px, banda oscura translúcida centrada abajo
        css = """.sub { position:absolute; left:0; top:860px; width:1920px; height:190px; display:flex; align-items:flex-end; justify-content:center; text-align:center; }
.sub span { font:600 62px/1.2 "Inter", sans-serif; color:#fff; padding:14px 40px 16px; border-radius:20px; background:rgba(8,11,18,.80); }"""
        js = ""
    else:
        css = """.sub { position:absolute; left:720px; top:950px; width:1040px; height:110px; display:flex; align-items:center; justify-content:flex-start; }
.sub.ancho { left:160px; width:1600px; justify-content:center; text-align:center; }
.sub span { font:600 40px/1.18 "Inter", sans-serif; color:#fff; text-shadow:0 2px 8px rgba(0,0,0,.65); }
.barra { position:absolute; left:160px; top:944px; width:1600px; height:4px; border-radius:2px; background:var(--ac); opacity:.85; transform-origin:0 50%; }"""
        js = f'  tl.fromTo(q("barra"), {{ scaleX: 0 }}, {{ scaleX: 1, duration: {TOTAL:.3f}, ease: "none" }}, 0);'
    return escena_html("subs", "\n".join(cuerpo), css, js)


def indice():
    hosts = []
    for cid, a, b, _ in escenas:
        hosts.append(f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{a:.3f}" '
                     f'data-duration="{b - a:.3f}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    hosts.append(f'      <div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" '
                 f'data-duration="{TOTAL:.3f}" data-track-index="2" data-track-kind="captions" data-width="1920" data-height="1080"></div>')
    voz = "" if SINVOZ else f'      <audio id="voz" class="clip" src="assets/audio/voz.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="3" data-volume="1"></audio>\n'
    vol = G.get("musica_vol_sinvoz", 0.9) if SINVOZ else G.get("musica_vol", 0.22)
    return f'''<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>{escape(G["curso"])} · {escape(G["sesion"])} · {VIDEO}{" · sin voz" if SINVOZ else ""}</title>
    <script src="assets/lib/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0f17; }}
      #base {{ position: absolute; inset: 0; background: radial-gradient(1200px 700px at 80% 0%, {AC}22, transparent 60%), #0b0f17; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1920" data-height="1080">
      <div id="base"></div>
{chr(10).join(hosts)}
{voz}      <audio id="musica" class="clip" src="assets/audio/musica.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="4" data-volume="{vol}"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''


def musica():
    """Lyria alargada con cruces de 5 s (alternando las dos pistas) hasta cubrir el video. Con voz se agacha con sidechaincompress.
    Se apaga por completo 1,6 s antes del final: el último tramo queda solo con tono de sala (sin ráfaga)."""
    dst = os.path.join(PROY, "assets/audio")
    larga = os.path.join(dst, "musica-larga.wav")
    durs = {m: float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", m],
                                    capture_output=True, text=True).stdout) for m in MUSICAS}
    seq, L = [MUSICAS[0]], durs[MUSICAS[0]]
    while L < TOTAL + 2:
        m = MUSICAS[len(seq) % len(MUSICAS)]
        seq.append(m); L += durs[m] - 5
    ins = sum([["-i", m] for m in seq], [])
    fc, prev = "", "[0:a]"
    for k in range(1, len(seq)):
        fc += f"{prev}[{k}:a]acrossfade=d=5:c1=tri:c2=tri[x{k}];"
        prev = f"[x{k}]"
    fin = TOTAL - 1.6
    fc += f"{prev}atrim=0:{TOTAL:.3f},afade=t=in:d=1.2,afade=t=out:st={fin - 3:.3f}:d=3,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000[m]"
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", *ins, "-filter_complex", fc, "-map", "[m]", "-ac", "2", larga], check=True)
    if SINVOZ:
        # sin voz tampoco hay ceros digitales: tono de sala (ruido rosa ≈ −66 dBFS) bajo toda la pista
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", larga, "-f", "lavfi", "-i",
                        f"anoisesrc=d={TOTAL:.3f}:c=pink:a=0.0007:r=48000,aformat=channel_layouts=stereo",
                        "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[m]", "-map", "[m]", "-ac", "2",
                        os.path.join(dst, "musica.wav")], check=True)
        os.remove(larga)
        return
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", larga, "-i", os.path.join(dst, "voz.wav"), "-filter_complex",
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo[k];[0:a][k]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=500:makeup=1[d]",
                    "-map", "[d]", "-ac", "2", os.path.join(dst, "musica.wav")], check=True)
    os.remove(larga)


def main():
    for d in ("assets/clips", "assets/img", "assets/audio", "assets/lib", "compositions"):
        os.makedirs(os.path.join(PROY, d), exist_ok=True)
    shutil.copy(os.path.join(TOOLS, "gsap.min.js"), os.path.join(PROY, "assets/lib/gsap.min.js"))
    shutil.copy(os.path.join(TOOLS, "jmd-logo-blanco.svg"), os.path.join(PROY, "assets/img/jmd-logo-blanco.svg"))
    for f in ("hyperframes.json", "package.json"):
        src = os.path.join(TOOLS, "plantilla", f)
        if os.path.exists(src) and not os.path.exists(os.path.join(PROY, f)):
            shutil.copy(src, os.path.join(PROY, f))
    revisar_tomas()
    num, usados = 0, set()
    for cid, a, b, sids in escenas:
        if cid in usados:
            raise SystemExit(f"La escena {cid} aparece dos veces separada: agrupa sus frases.")
        usados.add(cid)
        e = V["escenas"].get(cid, {})
        if cid == "portada":
            html = portada(cid, sids)
        elif cid == "cierre":
            html = cierre(cid, sids)
        elif e.get("cita"):
            html = frase(cid, sids)
        elif e.get("prompt"):
            html = prompt(cid, sids)
        elif e.get("lista"):
            html = lista(cid, sids)
        elif e.get("enlace"):
            html = pruebalo(cid, sids)
        else:
            num += 1
            html = toma(cid, sids, e.get("num", num))
        open(os.path.join(PROY, "compositions", cid + ".html"), "w", encoding="utf-8").write(html)
    maxl = 32 if SINVOZ else 42
    filas = subtitulos(maxl)
    avisar_lectura(filas, "sin voz (lectura)" if SINVOZ else "con voz")
    open(os.path.join(PROY, "compositions/subs.html"), "w", encoding="utf-8").write(subs_html(filas))
    open(os.path.join(PROY, "index.html"), "w", encoding="utf-8").write(indice())
    if not SINVOZ:
        escribir_voz(os.path.join(PROY, "assets/audio/voz.wav"))
        vtt(filas, os.path.join(BASE, "renders", f"{NOMBRE}.vtt"))
        print(f"  vtt → renders/{NOMBRE}.vtt ({len(filas)} bloques)")
    musica()
    print(f"TOTAL {TOTAL:.2f} s · {len(escenas)} escenas · {os.path.relpath(PROY, BASE)}")


main()
