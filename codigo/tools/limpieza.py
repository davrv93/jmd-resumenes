"""Quita las respiraciones (el «ahhh» de Gemini TTS) y los chasquidos de unión, por energía en ventanas de 10 ms.

Medido en las frases de Gemini: el habla está entre −20 y −9 dBFS, el silencio bajo −55 y la inhalación es un soplido
de −45 a −32 dBFS que dura 100 a 300 ms, casi siempre entre dos silencios (o pegado al borde del archivo).
Regla: un tramo «medio» (−50 < dB ≤ −27) es respiración si no toca habla por ningún lado (silencio o borde a ambos
lados) y dura ≥ 50 ms, o si dura ≥ 150 ms con media < −33 dB al inicio o al final del archivo aunque toque habla.
Esos tramos se silencian con rampas de 10 ms; luego se recorta el silencio de los bordes y se pone un fundido de 8 ms.

Uso: python3 tools/limpiar.py           (voz: audio/proc → audio/limpia, con palabras corridas; audios de la clase: audio/snip → audio/snip_limpio)
"""
import array, json, math, os, sys, wave

R = None
HABLA, SILENCIO = -27, -50


def cargar(p):
    with wave.open(p) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2
        return array.array("h", w.readframes(w.getnframes())), w.getframerate()


def guardar(p, a, sr):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())


def sin_rafaga(a, sr):
    """Gemini TTS cierra cada audio con ~150 ms de ruido a −3/−6 dBFS tras un silencio: se corta en ese silencio."""
    n = sr // 100
    F = len(a) // n
    db = [10 * math.log10(sum(x * x for x in a[k * n:(k + 1) * n]) / n / 32768 ** 2 + 1e-12) for k in range(F)]
    k = F - 1
    while k >= 0 and db[k] < -50:          # silencio del final
        k -= 1
    fin_isla, ini_isla = k, k
    while k >= 0:                          # la última isla de sonido (huecos de < 60 ms no la parten)
        if db[k] >= -50:
            ini_isla = k; k -= 1; continue
        j = k
        while j >= 0 and db[j] < -45:
            j -= 1
        if k - j < 6:
            k = j; continue
        break
    else:
        j = -1
    silencio = k - j                       # largo del silencio que la separa de la voz
    isla = fin_isla - ini_isla + 1
    if 0 < isla <= 60 and max(db[ini_isla:fin_isla + 1]) > -9 and silencio >= 8:
        corte = min(len(a), (j + 1 + 12) * n)   # deja 120 ms de silencio tras la última palabra
        return a[:corte], True
    return a, False

def limpiar(a, sr):
    a, _ = sin_rafaga(a, sr)
    n = sr // 100
    db = []
    for i in range(0, len(a), n):
        b = a[i:i + n]
        s = sum(x * x for x in b) / max(1, len(b))
        db.append(10 * math.log10(s / 32768 ** 2 + 1e-12))
    clase = ["S" if d > HABLA else ("Q" if d < SILENCIO else "M") for d in db]
    F = len(clase)
    mudo = [False] * F
    i = 0
    while i < F:
        if clase[i] != "M":
            i += 1; continue
        j = i
        while j < F and clase[j] == "M":
            j += 1
        izq = clase[i - 1] if i > 0 else "B"
        der = clase[j] if j < F else "B"
        largo, media = j - i, sum(db[i:j]) / (j - i)
        pico = max(db[i:j])
        aislado = izq in "QB" and der in "QB" and media < -35 and pico <= -31   # una sílaba final suave («ta») queda por encima
        # una sílaba final suave («-los», «-fe») pegada al habla NO es respiración: al final solo cuenta si hay silencio antes
        fin_pegado = izq == "S" and (der == "B" or j > F - 40)
        borde = (izq == "B" or der == "B" or i < 40 or j > F - 40) and largo >= 15 and media < -33 and not fin_pegado
        if (aislado and largo >= 5) or borde:
            a0, a1 = i, j
            if borde and not aislado:          # deja 40 ms pegados al habla (consonante suave)
                if izq == "S": a0 = i + 4
                if der == "S": a1 = j - 4
            for k in range(a0, a1):
                mudo[k] = True
        i = j
    # ganancia por muestra con rampas de 10 ms
    g = [0.0 if m else 1.0 for m in mudo]
    out = array.array("h", a)
    for k in range(F):
        for s in range(n):
            idx = k * n + s
            if idx >= len(out):
                break
            t = s / n
            ant = g[k - 1] if k > 0 else g[k]
            ganancia = ant + (g[k] - ant) * t if ant != g[k] else g[k]
            out[idx] = int(out[idx] * ganancia)
    # recorte de bordes: desde 30 ms antes del primer tramo audible hasta 60 ms después del último
    audibles = [k for k in range(F) if clase[k] != "Q" and not mudo[k]]
    if not audibles:
        return out, 0.0, 0.0
    k0, k1 = max(0, audibles[0] - 3), min(F, audibles[-1] + 7)
    out = out[k0 * n:k1 * n]
    fade = int(sr * 0.008)
    for s in range(min(fade, len(out))):
        out[s] = int(out[s] * s / fade)
        out[-1 - s] = int(out[-1 - s] * s / fade)
    silenciado = sum(mudo) / 100
    return out, k0 * n / sr, silenciado

