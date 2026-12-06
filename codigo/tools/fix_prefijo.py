#!/usr/bin/env python3
"""fix_prefijo <id> <seg>…: quita de la frase la palabra «Texto» (instrucción leída) que quedó al inicio:
corta en la mitad del primer silencio largo (≥0,25 s bajo −45 dB) de audio/v/<seg>.wav y rehace proc → limpia → palabras."""
import json, math, subprocess, sys, array, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import voz
from limpieza import limpiar, cargar, guardar
R = voz.BASE / sys.argv[1]
for sid in sys.argv[2:]:
    crudo = R / "audio/v" / f"{sid}.wav"
    w = wave.open(str(crudo)); sr = w.getframerate(); a = array.array("h", w.readframes(w.getnframes())); w.close()
    n = sr // 100
    db = [10 * math.log10(sum(x * x for x in a[k * n:(k + 1) * n]) / n / 32768 ** 2 + 1e-12) for k in range(min(len(a) // n, 400))]
    k = 0
    while k < len(db) and db[k] < -45: k += 1          # saltar silencio inicial
    while k < len(db) and db[k] >= -45 or (k < len(db) and sum(1 for d in db[k:k + 5] if d < -45) < 5 and k < len(db) - 5):
        k += 1                                          # recorrer la palabra «Texto» hasta un silencio de ≥50 ms
    ini = k
    while k < len(db) and db[k] < -45: k += 1
    fin = k
    if (fin - ini) < 25:
        sys.exit(f"{sid}: no hay un silencio de 0,25 s tras la primera palabra ({(fin-ini)/100:.2f} s)")
    t = (ini + fin) / 200
    print(f"{sid}: silencio {ini/100:.2f}–{fin/100:.2f} s, corto en {t:.2f} s")
    nuevo = R / "audio/v" / f"{sid}.sin.wav"
    subprocess.run([voz.FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(crudo), "-af", f"atrim={t},asetpts=PTS-STARTPTS",
                    "-ac", "1", "-ar", "24000", str(nuevo)], check=True)
    nuevo.replace(crudo)
    proc = R / "audio/proc" / f"{sid}.wav"
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse")
    subprocess.run([voz.FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(crudo), "-af", af, "-ar", "24000", str(proc)], check=True)
    a16, sr = cargar(str(proc))
    b16, corre, mudo = limpiar(a16, sr)
    limpio = R / "audio/limpia" / f"{sid}.wav"
    guardar(str(limpio), b16, sr)
    pw = voz.whisper(limpio)
    json.dump({"id": sid, "dur": round(len(b16) / sr, 3), "palabras": pw}, open(str(limpio)[:-4] + ".palabras.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("  ahora:", " ".join(p["w"] for p in pw)[:90], "·", round(len(b16) / sr, 2), "s")
