#!/usr/bin/env python3
"""Voz de una sesión (corto + largo juntos) con Gemini TTS por la API GRATIS de Google AI Studio, en UN pedido.

  python3 tools/voz.py <id>            pide la voz (si falta), la corta por frase, recorta, transcribe y limpia
  python3 tools/voz.py <id> --rehacer  borra TODO el audio de la sesión y lo pide de nuevo con el siguiente modelo con cuota
  python3 tools/voz.py <id> --kokoro   hace la sesión completa con Kokoro local (voz_kokoro.mjs), sin gastar cuota
  python3 tools/voz.py <id> --lote _extra-v01   pide solo ese lote (frases con "lote": "_extra-v01"), con el MISMO modelo

Lee <id>/guion.json (videos.corto y videos.largo; cada segmento con "texto" lleva voz). Un solo motor por sesión: se anota en
<id>/audio/modelo.txt y los lotes extra usan ese mismo. Si ese modelo ya no tiene cuota: --rehacer (rehace TODO con el siguiente).
Orden: gemini-3.8-flash-lite-tts → gemini-3.8-flash-tts → gemini-3.1-flash-tts-preview → gemini-2.5-flash-preview-tts → Kokoro.
Cuota compartida en BASE/cuota.json (bloqueo fcntl, día del Pacífico): un modelo con 429 hoy no se vuelve a probar hoy.
Flash Lite devuelve un WAV completo (RIFF), no PCM crudo; y lee en voz alta el prefijo de estilo: se corta con whisper y se verifica.

Pasos: <id>/audio/guion.json → audio/google/_lote.wav (un pedido) → whisper → audio/v/<seg>.wav (corte en el silencio
antes de la primera palabra de cada frase) → audio/proc (sin silencios en los bordes + palabras de whisper) →
audio/limpia (sin respiraciones ni chasquidos; es lo que usa armar.py).
La cuota gratis es de ~10 pedidos por día y modelo: si responde 429 se prueba el siguiente modelo de MODELOS.
La llave se lee de ~/.config/jmd/gemini.env (GEMINI_API_KEY=...) y nunca se imprime.
"""
import base64, difflib, fcntl, io, json, math, os, re, shutil, subprocess, sys, time, unicodedata, urllib.error, urllib.request, wave
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from limpieza import limpiar, cargar, guardar  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
FF, FP, WH = "/opt/homebrew/bin/ffmpeg", "/opt/homebrew/bin/ffprobe", "/opt/homebrew/bin/whisper-cli"
MOD = str(Path.home() / "Downloads/modelos-whisper/ggml-large-v3-turbo-q5_0.bin")
CUOTA = BASE / "cuota.json"
TOPE_DIA = int(os.environ.get("TTS_TOPE_DIA", "10"))   # pedidos gratis por día y modelo (precedente)
ENV = Path.home() / ".config/jmd/gemini.env"
MODELOS = os.environ.get("TTS_MODELOS", "gemini-3.8-flash-lite-tts,gemini-3.8-flash-tts,gemini-3.1-flash-tts-preview,gemini-2.5-flash-preview-tts").split(",")
VOZ = os.environ.get("TTS_VOZ", "Sulafat")
# TTS_SOLO_LITE=1 (lo pone tools/lock_voz.sh): ÚNICO modelo gemini-3.8-flash-lite-tts, sin respaldo ni Kokoro. Un 429 por minuto espera 65 s
# y reintenta (hasta 6 veces); si el 429 dice PerDay (cuota diaria) sale con «falta voz: cuota diaria». Sin esta variable todo sigue igual.
SOLO_LITE = os.environ.get("TTS_SOLO_LITE") == "1"
LITE = "gemini-3.8-flash-lite-tts"
if SOLO_LITE:
    MODELOS = [LITE]


def llave():
    for l in ENV.read_text().splitlines():
        if l.startswith("GEMINI_API_KEY="):
            return l.split("=", 1)[1].strip().strip("\"'")
    sys.exit("Falta GEMINI_API_KEY en " + str(ENV))


def estilo(g):
    p = ", ".join(g.get("pronuncia", []))
    if os.environ.get("TTS_ESTILO"):
        return os.environ["TTS_ESTILO"] + (f" Pronuncia en inglés: {p}." if p else "") + " Texto: "
    return ("Lee en español de Perú, tuteando, con voz de profesora joven, amable, alegre y confiable que les cuenta a sus "
            "alumnos lo que hicieron en clase: cálida, clara y sonriente, ritmo natural y ágil, sin apurarte. Haz una pausa "
            "breve entre párrafos." + (f" Pronuncia en inglés: {p}." if p else "") + " Texto: ")


def _cuota(fn):
    """Abre cuota.json con bloqueo exclusivo, la pone al día (día del Pacífico) y aplica fn(datos). Devuelve lo que devuelva fn."""
    hoy = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
    with open(CUOTA, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            d = json.loads(f.read() or "{}")
        except json.JSONDecodeError:
            d = {}
        if d.get("dia") != hoy:
            d = {"dia": hoy, "modelos": {}}
        r = fn(d)
        f.seek(0); f.truncate(); f.write(json.dumps(d, ensure_ascii=False, indent=1))
        return r


def _m(d, modelo):
    return d["modelos"].setdefault(modelo, {"pedidos": 0, "429": 0})


def modelo_libre(modelo):
    if SOLO_LITE:   # manda la API (429 por minuto o por día), no el contador local
        return True

    def f(d):
        m = _m(d, modelo)
        return m["429"] == 0 and m["pedidos"] < TOPE_DIA
    return _cuota(f)


def anotar(modelo, evento):
    def f(d):
        m = _m(d, modelo)
        if evento == "pedido":
            m["pedidos"] += 1
        elif evento == "429":
            m["429"] += 1
    _cuota(f)


def wav_de_respuesta(data, mime):
    """(pcm16, hz). Flash Lite devuelve un WAV completo (RIFF); los demás, PCM crudo (audio/L16;rate=24000)."""
    if data[:4] == b"RIFF":
        with wave.open(io.BytesIO(data)) as w:
            assert w.getsampwidth() == 2, "WAV de respuesta que no es de 16 bits"
            pcm, hz, ch = w.readframes(w.getnframes()), w.getframerate(), w.getnchannels()
        if ch != 1:   # mezcla a mono por si acaso
            import array
            a = array.array("h", pcm)
            pcm = array.array("h", [sum(a[i:i + ch]) // ch for i in range(0, len(a), ch)]).tobytes()
        return pcm, hz
    hz = 24000
    m = re.search(r"rate=(\d+)", mime or "")
    if m:
        hz = int(m.group(1))
    return data, hz


def motor_de_sesion(R):
    p = R / "audio/modelo.txt"
    return p.read_text().strip() if p.exists() else None


def tts(texto, salida, R):
    """Pide `texto` al motor de la sesión (o, si aún no hay, al primer modelo con cuota). Devuelve (modelo, segundos)."""
    if os.environ.get("TTS_OPENROUTER") == "1":
        return tts_openrouter(texto, salida, R)
    fijo = motor_de_sesion(R)
    if SOLO_LITE and fijo and fijo != LITE:
        sys.exit(f"audio/modelo.txt dice «{fijo}», no Flash Lite: rehaz la sesión con --rehacer (solo gemini-3.8-flash-lite-tts).")
    candidatos = [fijo] if fijo else MODELOS
    for modelo in candidatos:
        if modelo not in MODELOS:
            sys.exit(f"audio/modelo.txt dice «{modelo}», que no es de Gemini: no se pide por la API.")
        if not modelo_libre(modelo):
            print(f"  {modelo}: sin cuota hoy según cuota.json, pruebo el siguiente" if not fijo else f"  {modelo}: sin cuota hoy", flush=True)
            if fijo:
                sys.exit(f"El motor de la sesión ({fijo}) no tiene cuota hoy. Usa --rehacer para rehacer TODA la sesión con el siguiente.")
            continue
        cuerpo = {"contents": [{"parts": [{"text": texto}]}],
                  "generationConfig": {"responseModalities": ["AUDIO"],
                                       "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}}
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                                     data=json.dumps(cuerpo).encode(),
                                     headers={"x-goog-api-key": llave(), "Content-Type": "application/json"})
        anotar(modelo, "pedido")
        try:
            d = None
            for intento in range(6 if SOLO_LITE else 1):
                try:
                    d = json.load(urllib.request.urlopen(req, timeout=900))
                    break
                except urllib.error.HTTPError as e:
                    if not (SOLO_LITE and e.code == 429):
                        raise
                    cuerpo429 = e.read().decode()
                    if "PerDay" in cuerpo429:
                        anotar(modelo, "429")
                        sys.exit("falta voz: cuota diaria (gemini-3.8-flash-lite-tts, PerDay)")
                    if intento == 5:
                        sys.exit("falta voz: 429 por minuto seis veces seguidas (gemini-3.8-flash-lite-tts)")
                    print(f"  {modelo}: HTTP 429 por minuto, espero 65 s (intento {intento + 1}/6)", flush=True)
                    time.sleep(65)
        except urllib.error.HTTPError as e:
            cuerpo_err = re.sub(r"(AIza|AQ\.)[0-9A-Za-z_.-]+", "***", e.read().decode()[:400])
            if e.code in (429, 404):
                if e.code == 429:
                    anotar(modelo, "429")
                print(f"  {modelo}: HTTP {e.code}, {'pruebo el siguiente' if not fijo else 'sin cuota'}", flush=True)
                if fijo:
                    sys.exit(f"El motor de la sesión ({fijo}) respondió {e.code}. Usa --rehacer para rehacer TODA la sesión con el siguiente.")
                continue
            sys.exit(f"HTTP {e.code}: {cuerpo_err}")
        try:
            parte = d["candidates"][0]["content"]["parts"][0]["inlineData"]
        except (KeyError, IndexError):
            print(f"  {modelo}: respuesta sin audio ({str(d)[:200]}), pruebo el siguiente", flush=True)
            if fijo:
                sys.exit("La respuesta no trae audio.")
            continue
        pcm, hz = wav_de_respuesta(base64.b64decode(parte["data"]), parte.get("mimeType", ""))
        with wave.open(str(salida), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(hz); w.writeframes(pcm)
        (R / "audio").mkdir(parents=True, exist_ok=True)
        (R / "audio/modelo.txt").write_text(modelo + "\n")
        return modelo, round(len(pcm) / 2 / hz, 2)
    return None, 0.0



def tts_openrouter(texto, salida, R):
    """El mismo gemini-3.8-flash-lite-tts (voz VOZ) por OpenRouter /audio/speech: UN pedido, sin reintentos.
    La llave sale de ~/Downloads/OpenMontage/.env (OPENROUTER_API_KEY) y nunca se imprime."""
    clave = None
    for l in Path.home().joinpath("Downloads/OpenMontage/.env").read_text().splitlines():
        if l.startswith("OPENROUTER_API_KEY="):
            clave = l.split("=", 1)[1].strip().strip("\"'")
    if not clave:
        sys.exit("Falta OPENROUTER_API_KEY en ~/Downloads/OpenMontage/.env")
    cab = {"Authorization": "Bearer " + clave, "Content-Type": "application/json", "X-Title": "JMD resumenes"}

    def credito():
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request("https://openrouter.ai/api/v1/credits", headers=cab), timeout=30))["data"]
            return round(d["total_credits"] - d["total_usage"], 6)
        except Exception as e:
            return None
    antes = credito()
    cuerpo = {"model": "google/" + LITE, "input": texto, "voice": VOZ, "response_format": "pcm"}
    req = urllib.request.Request("https://openrouter.ai/api/v1/audio/speech", data=json.dumps(cuerpo).encode(), headers=cab)
    anotar("openrouter:" + LITE, "pedido")
    try:
        r = urllib.request.urlopen(req, timeout=900)
        data, mime = r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        sys.exit(f"falta voz: OpenRouter HTTP {e.code}: {re.sub(r'sk-[0-9A-Za-z_-]+', '***', e.read().decode()[:300])}")
    pcm, hz = wav_de_respuesta(data, mime)
    with wave.open(str(salida), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(hz); w.writeframes(pcm)
    (R / "audio").mkdir(parents=True, exist_ok=True)
    (R / "audio/modelo.txt").write_text(LITE + "\n")
    despues = credito()
    costo = round(antes - despues, 6) if antes is not None and despues is not None else None
    (R / "audio/openrouter.json").write_text(json.dumps({"mime": mime, "hz": hz, "seg": round(len(pcm) / 2 / hz, 2),
                                                        "credito_antes": antes, "credito_despues": despues, "costo_usd": costo}))
    print(f"  OpenRouter {LITE} ({VOZ}): {round(len(pcm) / 2 / hz, 1)} s, {mime}, costo ≈ {costo} USD", flush=True)
    return LITE, round(len(pcm) / 2 / hz, 2)

NUM = {"uno": "1", "dos": "2", "tres": "3", "cuatro": "4", "cinco": "5", "seis": "6", "siete": "7", "ocho": "8",
       "nueve": "9", "diez": "10"}


NUMERALES = set("1 2 3 4 5 6 7 8 9 10 once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno "
                "veintidos veintitres veinticuatro veinticinco treinta cuarenta cincuenta sesenta setenta ochenta noventa cien "
                "ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos mil "
                "millon millones y".split())


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))
    return NUM.get(s, s)


def whisper(wav, ml1=True):
    js = Path(str(wav)[:-4] + ".json")
    args = [WH, "-m", MOD, "-l", "es", "-oj", "-of", str(wav)[:-4], "-np", "-f", str(wav)]
    if ml1:
        args[5:5] = ["-ml", "1", "-sow"]
    subprocess.run(args, check=True, capture_output=True)
    d = json.loads(js.read_text(encoding="utf-8"))
    return [{"w": x["text"].strip(), "t0": x["offsets"]["from"] / 1000, "t1": x["offsets"]["to"] / 1000}
            for x in d["transcription"] if x["text"].strip()]


def parecido(a, b):
    a, b = a.replace("v", "b"), b.replace("v", "b")
    return bool(a) and bool(b) and (a.startswith(b[:4]) or b.startswith(a[:4]))


def cortar(segs, wav, pal):
    """Inicio de cada frase: 2 de sus 3 primeras palabras; lo anterior a «Texto» (la instrucción leída) se descarta."""
    P = [norm(w["w"]) for w in pal]
    pegado = [p.startswith("texto") and len(p) > 5 for p in P]
    P = [p[5:] if g else p for p, g in zip(P, pegado)]
    j = 0
    c0 = [norm(w) for w in segs[0].get("dicho", segs[0].get("voz", segs[0]["texto"])).split()][:2]
    for i, p in enumerate(P[:120]):   # solo el «Texto:» de la instrucción, seguido del inicio de la primera frase
        if p == "texto" and i + 2 < len(P) and parecido(P[i + 1], c0[0]) and parecido(P[i + 2], c0[1]):
            j = i + 1
    cortes = []
    for k, s in enumerate(segs):
        clave = [norm(w) for w in s.get("dicho", s.get("voz", s["texto"])).split()][:3]
        hallado = None
        n = len(clave)
        for estricto in (True, False):   # primero: las dos primeras palabras sí o sí; si no, 2 de 3
            for i in range(j, len(P) - n + 1):
                pts = sum(parecido(P[i + q], clave[q]) for q in range(n))
                if n < 3:   # frase de una o dos palabras: todas deben coincidir
                    ok = pts == n
                else:
                    ok = (parecido(P[i], clave[0]) and parecido(P[i + 1], clave[1])) if estricto else \
                         (pts == 3 or (pts == 2 and (parecido(P[i], clave[0]) or parecido(P[i + 1], clave[1]))))
                if ok:
                    hallado = i; break
            if hallado is not None:
                break
        if hallado is None:
            sys.exit(f"No encuentro el inicio de {s['id']} ({' '.join(clave)}) en {wav.name}")
        w = pal[hallado]
        if pegado[hallado]:
            t = w["t0"] + (w["t1"] - w["t0"]) * 5 / max(6, len(norm(w["w"])))
        elif hallado == 0:
            t = 0.0
        else:
            t = (pal[hallado - 1]["t1"] + w["t0"]) / 2
        cortes.append(round(t, 3))
        # whisper escribe los números con cifras («dos millones cuatrocientos…» → «2.456.000»): no cuentan
        letras = [w for w in s.get("dicho", s.get("voz", s["texto"])).split() if norm(w) not in NUMERALES]
        j = hallado + max(1, int(0.7 * len(letras)))
    total = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                                 capture_output=True, text=True).stdout)
    return list(zip(cortes, cortes[1:] + [total]))


def silencio_cerca(wav, t, ancho=0.7, umbral=-45):
    """Tramo silencioso más largo (ventanas de 10 ms bajo −45 dB) alrededor del segundo t: (inicio, fin)."""
    a, sr = cargar(str(wav))
    n = sr // 100
    k0, k1 = max(0, int((t - ancho) * 100)), min(len(a) // n, int((t + ancho) * 100))
    db = []
    for k in range(k0, k1):
        b = a[k * n:(k + 1) * n]
        db.append(10 * math.log10(sum(x * x for x in b) / max(1, len(b)) / 32768 ** 2 + 1e-12))
    mejor, ini = (0, 0), None
    for k, d in enumerate(db + [0]):
        if d < umbral and ini is None:
            ini = k
        elif d >= umbral and ini is not None:
            if k - ini > mejor[0]:
                mejor = (k - ini, ini)
            ini = None
    return (k0 + mejor[1]) / 100, (k0 + mejor[1] + mejor[0]) / 100


def quitar(wav, objetivos):
    """Corta del audio una frase de palabras sueltas (p. ej. «y realista»), de silencio a silencio medidos por energía."""
    for obj in objetivos:
        pal = whisper(wav)
        def buscar(ws, desde=0):
            return next((i for i in range(desde, len(pal) - len(ws) + 1)
                         if all(norm(pal[i + q]["w"]).startswith(ws[q]) for q in range(len(ws)))), None)
        if "…" in obj:   # «inicio … final»: se quita todo lo que va entre esas palabras (inclusive)
            ini, fin = [[norm(x) for x in parte.split()] for parte in obj.split("…")]
            k = buscar(ini)
            m = buscar(fin, k) if k is not None else None
            ultimo = m + len(fin) - 1 if m is not None else None
        else:
            ow = [norm(x) for x in obj.split()]
            k = buscar(ow)
            ultimo = k + len(ow) - 1 if k is not None else None
        if k is None or ultimo is None:
            print(f"  ⚠ no encuentro «{obj}» para quitar"); continue
        total = len(cargar(str(wav))[0]) / 24000
        if k == 0:                                # lo quitado abre la frase: se corta desde el inicio
            a = 0.0
        else:
            s0, s1 = silencio_cerca(wav, pal[k - 1]["t1"])
            a = s0 + min(0.1, (s1 - s0) / 2)      # deja un respiro tras la palabra anterior
        if ultimo == len(pal) - 1:                # lo quitado cierra la frase: se corta hasta el final
            b = total
        else:
            e0, e1 = silencio_cerca(wav, pal[ultimo]["t1"])
            b = max(e0, e1 - 0.35) if k else e1 - 0.05   # pausa de punto; al inicio, casi nada
        tmp = str(wav) + ".tmp.wav"
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav), "-af",
                        f"aselect='not(between(t,{a:.3f},{b:.3f}))',asetpts=N/SR/TB",
                        "-ar", "24000", tmp], check=True)
        os.replace(tmp, wav)
        print(f"  quitado «{obj}» ({a:.2f}–{b:.2f} s)")


def palabras_norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9ñ]+", t)


def segmentos_de(g):
    segs = g.get("segmentos") or [s for v in g["videos"].values() for s in v["segmentos"] if s.get("texto")]
    ids = [s["id"] for s in segs]
    if len(ids) != len(set(ids)):
        sys.exit("Hay ids de segmento repetidos entre corto y largo: usa c01… para el corto y l01… para el largo.")
    return segs


def main():
    vid = sys.argv[1]
    R = BASE / vid
    gp = R / "guion.json"
    g = json.loads((gp if gp.exists() else R / "audio/guion.json").read_text(encoding="utf-8"))
    segs = segmentos_de(g)
    if "--kokoro" in sys.argv:
        if SOLO_LITE:
            sys.exit("Kokoro no está permitido: solo gemini-3.8-flash-lite-tts")
        limpiar_sesion(R)
        sys.exit(subprocess.run(["node", str(BASE / "tools/voz_kokoro.mjs"), vid]).returncode)
    if "--rehacer" in sys.argv:
        limpiar_sesion(R)
    for d in ("google", "v", "proc", "limpia"):
        (R / "audio" / d).mkdir(parents=True, exist_ok=True)
    pedido = sys.argv[sys.argv.index("--lote") + 1] if "--lote" in sys.argv else None
    # Cada frase va en el lote "_lote" salvo que diga otro ("lote": "_extra-v10"): así una frase corregida se pide sola.
    grupos = {}
    for s in segs:
        grupos.setdefault(s.get("lote", "_lote"), []).append(s)
    for nombre, grupo in grupos.items():
        if pedido and nombre != pedido:
            continue
        procesar(g, R, vid, nombre, segs if nombre == "_lote" else grupo, {s["id"] for s in grupo})


def limpiar_sesion(R):
    for d in ("google", "v", "proc", "limpia"):
        shutil.rmtree(R / "audio" / d, ignore_errors=True)
    (R / "audio/modelo.txt").unlink(missing_ok=True)


def procesar(g, R, vid, nombre, segs, salen):
    lote = R / "audio/google" / f"{nombre}.wav"
    if "--rehacer" in sys.argv and nombre == "_lote" and lote.exists():
        lote.unlink(); Path(str(lote)[:-4] + ".json").unlink(missing_ok=True)
    if not lote.exists():
        texto = estilo(g) + "\n\n".join(s.get("voz", s["texto"]) for s in segs if s["id"] in salen)
        modelo, dur = tts(texto, lote, R)
        if modelo is None and SOLO_LITE:
            sys.exit("falta voz: Flash Lite no devolvió audio (sin respaldo)")
        if modelo is None:
            print("Ningún modelo de Gemini aceptó el pedido: sigo con Kokoro local.", flush=True)
            limpiar_sesion(R)
            sys.exit(subprocess.run(["node", str(BASE / "tools/voz_kokoro.mjs"), vid]).returncode)
        print(f"{vid} {nombre}: {len(segs)} frases · {dur} s · {modelo}", flush=True)
        if dur > 600:
            print(f"  ⚠ el lote dura {dur} s: está cerca del tope de salida (~655 s). Si se cortó, separa el largo con \"lote\": \"_largo\".")
    pal = whisper(lote)
    for s, (a, b) in zip(segs, cortar(segs, lote, pal)):
        if s["id"] not in salen:
            continue
        crudo = R / "audio/v" / f"{s['id']}.wav"
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(lote), "-af",
                        f"atrim={a}:{b},asetpts=PTS-STARTPTS", "-ac", "1", "-ar", "24000", str(crudo)], check=True)
        proc = R / "audio/proc" / f"{s['id']}.wav"
        af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,"
              "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse")
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(crudo), "-af", af, "-ar", "24000",
                        str(proc)], check=True)
        if s.get("quitar"):   # palabras que la voz dijo y sobran (p. ej. «y realista», que suena «irrealista»)
            quitar(proc, s["quitar"])
        a16, sr = cargar(str(proc))
        b16, corre, mudo = limpiar(a16, sr)
        limpio = R / "audio/limpia" / f"{s['id']}.wav"
        guardar(str(limpio), b16, sr)
        pw = whisper(limpio)
        json.dump({"id": s["id"], "dur": round(len(b16) / sr, 3), "palabras": pw},
                  open(str(limpio)[:-4] + ".palabras.json", "w", encoding="utf-8"), ensure_ascii=False)
        oido = " ".join(p["w"] for p in pw)
        if any(norm(p["w"]).startswith(("peru", "calida", "profesora")) for p in pw[:3]) or (pw and norm(pw[0]["w"]).startswith("texto")):
            print(f"  ⚠ {s['id']}: parece que quedó el prefijo de estilo leído al inicio ({oido[:60]!r}): revisa el corte")
        ga, gb = palabras_norm(s["texto"]), palabras_norm(oido)
        sm = difflib.SequenceMatcher(None, ga, gb)
        difs = [f"{' '.join(ga[i1:i2])!r}→{' '.join(gb[j1:j2])!r}" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
        print(f"  {s['id']}: {len(b16) / sr:5.2f} s · {sm.ratio():.2f} · respiración {mudo:.2f} s · {'; '.join(difs)[:200]}")


if __name__ == "__main__":
    main()
