#!/usr/bin/env python3
"""Verifica un resumen terminado (renders/<leccion>-resumen-<1min|5min>[-sinvoz].mp4) y anota OK o FALLA en BASE/estado.json.

  python3 tools/verificar.py renders/tw2-01-resumen-1min.mp4 [--vtt renders/tw2-01-resumen-1min.vtt] [--voz tw2-01/video-corto/assets/audio/voz.wav]
                             [--sin-privacidad] [--id tw2-01]

Comprueba:
  · duración 55–65 s (1min) o 270–330 s (5min) · tamaño ≤ 6 MB / 25 MB
  · 1280×720, H.264 High yuv420p 30 fps, AAC 48 kHz, «moov» antes de «mdat» (faststart)
  · loudness con ebur128: −14 LUFS ±1 con voz, −20 ±1 sin voz; pico real ≤ −1,0 dBTP (−1,5 en el filtro; el AAC puede pasarse unas décimas)
  · cola final sin ráfaga: el último 1,5 s por debajo de −50 dBFS (RMS) y sin picos por encima de −30 dBFS
  · ninguna ventana de 10 ms de silencio digital mientras hay voz (en la pista --voz si la das, y en el mp4)
  · VTT válido (con voz): WEBVTT, tiempos crecientes sin pisarse, ≤ 2 líneas de ≤ 42 caracteres
  · privacidad.py --final (OCR a 1 cuadro por segundo: correos, llaves, teléfonos, nombres…)
Escribe una línea JSON por verificación (JSONL) en BASE/estado.json: {"archivo","estado":"OK|FALLA","fallas":[…],"avisos":[…],"metricas":{…}}.
Código de salida 0 si OK, 1 si FALLA.
"""
import array
import fcntl
import json
import os
import re
import subprocess
import sys
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF, FP = "/opt/homebrew/bin/ffmpeg", "/opt/homebrew/bin/ffprobe"


def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, **kw)


def atomos(ruta):
    """Átomos de primer nivel de un mp4 en orden: [(tipo, offset)]."""
    out = []
    with open(ruta, "rb") as f:
        pos, tam = 0, os.path.getsize(ruta)
        while pos + 8 <= tam:
            f.seek(pos)
            h = f.read(8)
            n, tipo = int.from_bytes(h[:4], "big"), h[4:8].decode("latin1")
            if n == 1:
                n = int.from_bytes(f.read(8), "big")
            elif n == 0:
                n = tam - pos
            out.append((tipo, pos))
            if n < 8:
                break
            pos += n
    return out


def pcm(ruta, ar=48000):
    p = subprocess.run([FF, "-v", "error", "-i", ruta, "-vn", "-ac", "1", "-ar", str(ar), "-f", "s16le", "-"], capture_output=True)
    a = array.array("h")
    a.frombytes(p.stdout[: len(p.stdout) // 2 * 2])
    return a


def db(v):
    import math
    return 20 * math.log10(max(v, 1e-9) / 32768)


def rms_db(a):
    import math
    if not len(a):
        return -120.0
    return 10 * math.log10(sum(x * x for x in a) / len(a) / 32768 ** 2 + 1e-12)


def ventanas_cero(a, sr, desde, hasta, ms=10):
    n = sr * ms // 1000
    malas = []
    for i in range(int(desde * sr), int(hasta * sr) - n, n):
        w = a[i:i + n]
        if max(w) == 0 and min(w) == 0:
            malas.append(round(i / sr, 2))
    return malas


def tramo_con_voz(a, sr):
    """(inicio, fin) en segundos del habla de una pista de solo voz: ventanas de 100 ms por encima de −40 dBFS."""
    n = sr // 10
    idx = [k for k in range(len(a) // n) if rms_db(a[k * n:(k + 1) * n]) > -40]
    return (idx[0] / 10, (idx[-1] + 1) / 10) if idx else (0.0, 0.0)


def vtt_valido(ruta):
    fallas = []
    txt = open(ruta, encoding="utf-8").read()
    if not txt.startswith("WEBVTT"):
        return ["el VTT no empieza con WEBVTT"]
    ultimo = -1.0
    bloques = [b for b in re.split(r"\n\s*\n", txt.strip())[1:] if b.strip()]
    for b in bloques:
        ls = b.strip().split("\n")
        m = re.match(r"(\d+):(\d\d):(\d\d\.\d{3}) --> (\d+):(\d\d):(\d\d\.\d{3})$", ls[0])
        if not m:
            fallas.append(f"VTT: cabecera de bloque mal formada {ls[0][:40]!r}")
            continue
        a = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
        z = int(m[4]) * 3600 + int(m[5]) * 60 + float(m[6])
        if z <= a:
            fallas.append(f"VTT: el bloque de {a:.1f} s termina antes de empezar")
        if a < ultimo - 0.001:
            fallas.append(f"VTT: el bloque de {a:.1f} s se pisa con el anterior")
        ultimo = z
        cuerpo = ls[1:]
        if not cuerpo or len(cuerpo) > 2 or any(len(x) > 42 for x in cuerpo):
            fallas.append(f"VTT: el bloque de {a:.1f} s no cumple ≤2 líneas de ≤42 caracteres")
    if not bloques:
        fallas.append("VTT sin bloques")
    return fallas


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    mp4 = os.path.abspath(args[0])
    opt = lambda n: args[args.index(n) + 1] if n in args else None
    nombre = os.path.basename(mp4)
    m = re.match(r"(.+)-(?:resumen-(1min|5min)|(pasoapaso))(-sinvoz)?\.mp4$", nombre)   # PASOAPASO
    if not m:
        sys.exit("el nombre debe ser <leccion>-resumen-<1min|5min>[-sinvoz].mp4 o <leccion>-pasoapaso[-sinvoz].mp4")
    leccion, dur_t, sv = m[1], m[2] or "pasoapaso", bool(m[4])
    fallas, avisos, met = [], [], {}

    # duración, tamaño, formato
    info = json.loads(sh([FP, "-v", "error", "-show_entries", "stream=codec_name,codec_type,profile,width,height,pix_fmt,r_frame_rate,sample_rate,channels:format=duration,size",
                          "-of", "json", mp4]).stdout)
    dur = float(info["format"]["duration"])
    mb = os.path.getsize(mp4) / 1048576
    met.update(duracion=round(dur, 1), mb=round(mb, 2))
    lo, hi, tope = (55, 65, 6) if dur_t == "1min" else (180, 360, 25) if dur_t == "pasoapaso" else (270, 330, 25)
    if not lo <= dur <= hi:
        fallas.append(f"duración {dur:.1f} s fuera de {lo}–{hi} s")
    if mb > tope:
        fallas.append(f"pesa {mb:.2f} MB (tope {tope})")
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    if (v.get("width"), v.get("height")) != (1280, 720):
        fallas.append(f"tamaño {v.get('width')}×{v.get('height')} (debe ser 1280×720)")
    if v.get("codec_name") != "h264" or v.get("profile") != "High" or v.get("pix_fmt") != "yuv420p":
        fallas.append(f"video {v.get('codec_name')} {v.get('profile')} {v.get('pix_fmt')} (debe ser h264 High yuv420p)")
    if v.get("r_frame_rate") not in ("30/1", "30000/1001"):
        fallas.append(f"{v.get('r_frame_rate')} fps (deben ser 30)")
    if a.get("codec_name") != "aac" or a.get("sample_rate") != "48000":
        fallas.append(f"audio {a.get('codec_name')} {a.get('sample_rate')} Hz (debe ser AAC 48 kHz)")
    at = [t for t, _ in atomos(mp4)]
    if "moov" not in at or "mdat" not in at or at.index("moov") > at.index("mdat"):
        fallas.append("moov va después de mdat (falta +faststart)")

    # loudness
    p = sh([FF, "-hide_banner", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    resumen = p[p.rfind("Summary:"):] if "Summary:" in p else p
    li = re.search(r"\bI:\s+(-?[\d.]+) LUFS", resumen)
    tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", resumen)
    objetivo = -20.0 if sv else -14.0
    if li:
        met["lufs"] = float(li[1])
        if abs(float(li[1]) - objetivo) > 1.0:
            fallas.append(f"loudness {li[1]} LUFS (objetivo {objetivo:.0f} ±1)")
    else:
        fallas.append("no pude medir el loudness")
    if tp:
        met["tp_dbtp"] = float(tp[1])
        if float(tp[1]) > -1.0:
            fallas.append(f"pico real {tp[1]} dBTP (tope −1,5; con AAC se admite hasta −1,0)")
        elif float(tp[1]) > -1.5:
            avisos.append(f"pico real {tp[1]} dBTP: pasa de −1,5 por décimas (redondeo del AAC)")

    # cola final y silencio digital
    aud = pcm(mp4)
    sr = 48000
    cola = aud[-int(1.5 * sr):]
    met["cola_rms_db"] = round(rms_db(cola), 1)
    met["cola_pico_db"] = round(db(max(max(cola), -min(cola))), 1)
    if rms_db(cola) > -50 or db(max(max(cola), -min(cola))) > -30:
        fallas.append(f"ráfaga o ruido en el último 1,5 s (RMS {rms_db(cola):.1f} dBFS, pico {met['cola_pico_db']} dBFS; debe ser < −50 y < −30)")
    vozwav = opt("--voz")
    if vozwav and not sv:
        import wave
        with wave.open(os.path.abspath(vozwav)) as w:
            vs = array.array("h", w.readframes(w.getnframes()))
            vsr = w.getframerate()
        i0, i1 = tramo_con_voz(vs, vsr)
        z1 = ventanas_cero(vs, vsr, i0, i1)
        z2 = ventanas_cero(aud, sr, i0, i1)
        met["voz_de_a"] = [round(i0, 1), round(i1, 1)]
        if z1 or z2:
            fallas.append(f"silencio digital de 10 ms con voz: pista de voz {z1[:3]}, mp4 {z2[:3]} (s)")
    else:
        z = ventanas_cero(aud, sr, 0.3, max(0.3, dur - 1.7))
        if z:
            fallas.append(f"silencio digital de 10 ms en {z[:3]} s")

    # VTT
    vtt = opt("--vtt") or (os.path.join(os.path.dirname(mp4), f"{leccion}-pasoapaso.vtt" if dur_t == "pasoapaso" else f"{leccion}-resumen-{dur_t}.vtt") if not sv else None)
    if vtt:
        if os.path.exists(vtt):
            fallas += vtt_valido(vtt)
        else:
            fallas.append(f"falta el VTT {os.path.basename(vtt)}")

    # cuadros negros largos
    bl = sh([FF, "-hide_banner", "-i", mp4, "-vf", "blackdetect=d=1.5:pix_th=0.05", "-an", "-f", "null", "-"]).stderr
    if "black_start" in bl:
        avisos.append("hay cuadros negros de más de 1,5 s: " + ", ".join(re.findall(r"black_start:([\d.]+)", bl)[:4]) + " s")

    # privacidad
    if "--sin-privacidad" not in args:
        ident = opt("--id") or leccion
        cmd = [sys.executable, os.path.join(BASE, "tools/privacidad.py"), "--final", mp4]
        nom = os.path.join(BASE, "zoom", ident + ".nombres.txt")
        if os.path.exists(nom):
            cmd += ["--nombres", nom]
        else:
            avisos.append(f"no hay zoom/{ident}.nombres.txt: la revisión de nombres no corrió")
        cmd += ["--salida", os.path.join(BASE, "privacidad", f"final-{nombre[:-4]}.tsv")]
        r = sh(cmd)
        met["privacidad"] = (r.stdout.strip().splitlines() or ["?"])[0][:160]
        if r.returncode != 0:
            fallas.append("privacidad.py --final dejó hallazgos sin resolver (ver privacidad/final-%s.tsv)" % nombre[:-4])
            print(r.stdout[:1500])

    estado = "FALLA" if fallas else "OK"
    linea = {"archivo": nombre, "estado": estado, "fallas": fallas, "avisos": avisos, "metricas": met,
             "cuando": datetime.now().astimezone().isoformat(timespec="seconds")}
    with open(os.path.join(BASE, "estado.json"), "a", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(linea, ensure_ascii=False) + "\n")
    print(f"{estado} · {nombre} · {dur:.1f} s · {mb:.2f} MB · {met.get('lufs')} LUFS · pico {met.get('tp_dbtp')} dBTP · cola {met['cola_rms_db']} dBFS")
    for f_ in fallas:
        print("  ✗ " + f_)
    for a_ in avisos:
        print("  ⚠ " + a_)
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
