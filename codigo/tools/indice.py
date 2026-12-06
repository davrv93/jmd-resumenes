#!/usr/bin/env python3
"""Arma BASE/repo/ (la copia de trabajo de davrv93/jmd-resumenes): README.md con el índice por curso, vtt/ y .gitignore.

  python3 tools/indice.py [--tag semana-2026-11-30] [--usuario davrv93] [--repo jmd-resumenes]

Lee BASE/lecciones.json: [{"leccion":"tw2-01","curso":"Tienda web con facturación electrónica G2","titulo":"Sesión 1 · Tu tienda y tu catálogo"}, …]
(en orden de publicación) y BASE/estado.json (solo entran las lecciones cuyo mp4 tiene su última línea en OK).
Copia a repo/vtt/ los .vtt de renders/. NO copia mp4 (van al release), ni zoom/, textos/, privacidad/ ni nombres*.
Los enlaces a mp4 apuntan a los assets del release; los .vtt, a GitHub Pages (el release no manda CORS y Pages sí).
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIPOS = ("resumen-1min", "resumen-5min", "pasoapaso")   # solo salen archivos de BASE/salida/ con su última línea OK en estado.json
ETIQ = ("1 min", "5 min", "paso a paso")
opt = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
TAG, USR, REPO = opt("--tag", "semana-2026-11-30"), opt("--usuario", "davrv93"), opt("--repo", "jmd-resumenes")
REL = f"https://github.com/{USR}/{REPO}/releases/download/{TAG}/"
PAGES = f"https://{USR}.github.io/{REPO}/vtt/"


def estado_ok():
    ok = {}
    p = os.path.join(BASE, "estado.json")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                d = json.loads(l)
                ok[d["archivo"]] = d["estado"] == "OK"     # la última línea por archivo manda
    return ok


def main():
    lecciones = json.load(open(os.path.join(BASE, "lecciones.json"), encoding="utf-8"))
    ok = estado_ok()
    repo = os.path.join(BASE, "repo")
    os.makedirs(os.path.join(repo, "vtt"), exist_ok=True)
    cursos, assets = {}, []
    for l in lecciones:
        i = l["leccion"]
        celdas = []
        for suf in TIPOS:
            n = f"{i}-{suf}.mp4"
            nsv = n.replace(".mp4", "-sinvoz.mp4")
            vtt = f"{i}-{suf}.vtt"
            listos = all(ok.get(x) and os.path.exists(os.path.join(BASE, "salida", x)) for x in (n, nsv))
            if listos and os.path.exists(os.path.join(BASE, "salida", vtt)):
                celdas.append((n, nsv, vtt))
                assets += [n, nsv, vtt]
                shutil.copy(os.path.join(BASE, "salida", vtt), os.path.join(repo, "vtt", vtt))
            else:
                celdas.append(None)
        if not any(celdas):
            continue
        cursos.setdefault(l["curso"], []).append((l, celdas))
    L = ["# Resúmenes de clase · JMD Learning", "",
         "Resúmenes en video de las sesiones en vivo de [jmd-learn.online](https://jmd-learn.online): uno de **1 minuto**, uno de "
         "**5 minutos** y un **paso a paso** por sesión, con voz y subtítulos, más una versión **sin voz** para ver en silencio.", "",
         "## Modo sin voz", "",
         "Cada resumen tiene dos versiones con la misma duración y las mismas escenas: con voz (música suave y subtítulos opcionales) y "
         "**sin voz** (solo música baja y subtítulos grandes de lectura). En la lección del LMS, el botón **Sin voz** cambia de una a otra "
         "sin perder el punto en el que vas. Si prefieres bajar el archivo, el de sin voz termina en `-sinvoz.mp4`.", ""]
    for curso, filas in cursos.items():
        L += [f"## {curso}", "", "| Lección | 1 min | 5 min | Paso a paso | Sin voz | Subtítulos | En el LMS |", "|---|---|---|---|---|---|---|"]
        for l, cs in filas:
            ver = [f"[ver]({REL}{c[0]})" if c else "—" for c in cs]
            sv = " · ".join(f"[{e}]({REL}{c[1]})" for e, c in zip(ETIQ, cs) if c) or "—"
            st = " · ".join(f"[{e}]({PAGES}{c[2]})" for e, c in zip(ETIQ, cs) if c) or "—"
            L.append(f"| {l['titulo']} | {ver[0]} | {ver[1]} | {ver[2]} | {sv} | {st} | [Abrir](https://jmd-learn.online/lessons/{l['leccion']}/) |")
        L.append("")
    L += ["---", "", "Los videos se publican como archivos del [release `" + TAG + "`](https://github.com/" + f"{USR}/{REPO}/releases/tag/{TAG}).",
          "Los subtítulos (`vtt/`) se sirven desde GitHub Pages, que sí permite leerlos desde el LMS."]
    open(os.path.join(repo, "README.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    open(os.path.join(repo, ".gitignore"), "w").write("*.mp4\nnombres*\nzoom/\ntextos/\nprivacidad/\n.DS_Store\n")
    json.dump(sorted(set(assets)), open(os.path.join(BASE, "repo-assets.json"), "w"), indent=1)
    print(f"README con {sum(len(f) for f in cursos.values())} lecciones en {len(cursos)} cursos; {len(set(assets))} archivos para el release → repo-assets.json")


if __name__ == "__main__":
    main()
