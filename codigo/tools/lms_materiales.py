#!/usr/bin/env python3
"""Pone los dos materiales de resumen AL PRINCIPIO de `materials:` de una lección del LMS (o crea la clave si falta).

  python3 tools/lms_materiales.py <lección.md> <leccion> [--dry] [--tag semana-2026-11-30] [--repo davrv93/jmd-resumenes]

  {id: <leccion>-resumen-1min, title: "Resumen en 1 minuto",   kind: video, url: …/releases/download/<tag>/<leccion>-resumen-1min.mp4}
  {id: <leccion>-resumen-5min, title: "Resumen en 5 minutos",  kind: video, url: …/releases/download/<tag>/<leccion>-resumen-5min.mp4}

Respeta el estilo de la lección (bloque «- id: …» o flujo «- {id: …}»), es idempotente (si los dos ids ya están, no toca nada) y no
modifica lo que ya existe. Valida el front matter con la librería `yaml` de Node (no hay PyYAML en esta Mac): que se pueda leer, que
los dos materiales sean los PRIMEROS y que los materiales anteriores sigan iguales. --dry muestra el resultado sin escribir.
NO publica: eso es `lms.sh publicar` y solo cuando git status del curso muestra únicamente la lección propia.
"""
import json
import os
import re
import subprocess
import sys

NODE = os.path.expanduser("~/.nvm/versions/node/v22.23.1/bin/node")
YAML_JS = os.path.expanduser("~/Documents/jmd/cursos-web/sitio/node_modules/yaml")


def front_matter(texto):
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        sys.exit("la lección no empieza con un front matter ---")
    return m


def leer_yaml(fm):
    """Front matter → objeto, con el paquete yaml de Node."""
    js = f"const Y=require({json.dumps(YAML_JS)});let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(JSON.stringify(Y.parse(s))))"
    p = subprocess.run([NODE, "-e", js], input=fm, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("YAML inválido: " + p.stderr.strip().splitlines()[-1][:200])
    return json.loads(p.stdout)


TIPOS_PEDIDOS = ["1min", "5min"]
YA = set()


def entradas(leccion, tag, repo, estilo):
    base = f"https://github.com/{repo}/releases/download/{tag}/{leccion}-resumen-"
    raiz = f"https://github.com/{repo}/releases/download/{tag}/{leccion}-"
    todos = {"1min": (f"{leccion}-resumen-1min", "Resumen en 1 minuto", base + "1min.mp4"),
             "5min": (f"{leccion}-resumen-5min", "Resumen en 5 minutos", base + "5min.mp4"),
             "paso": (f"{leccion}-pasoapaso", "Paso a paso de la clase", raiz + "pasoapaso.mp4")}
    datos = [todos[t] for t in TIPOS_PEDIDOS if todos[t][0] not in YA]
    out = []
    for i, t, u in datos:
        if estilo == "flujo":
            out.append(f'  - {{id: {i}, title: "{t}", kind: video, url: {u}}}')
        else:
            out.append(f'  - id: {i}\n    title: "{t}"\n    kind: video\n    url: {u}')
    return out


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    opt = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
    if len(a) < 2:
        sys.exit(__doc__)
    ruta, leccion = os.path.expanduser(a[0]), a[1]
    tag, repo = opt("--tag", "semana-2026-11-30"), opt("--repo", "davrv93/jmd-resumenes")
    texto = open(ruta, encoding="utf-8").read()
    m = front_matter(texto)
    fm = m.group(1)
    antes = leer_yaml(fm)
    if antes.get("id") != leccion:
        sys.exit(f"el id de la lección es {antes.get('id')!r}, no {leccion!r}")
    previos = antes.get("materials") or []
    ids = [x.get("id") for x in previos]
    global TIPOS_PEDIDOS
    TIPOS_PEDIDOS = [t for t in opt("--tipos", "1min,5min").split(",") if t]
    YA.update(ids)
    nombre = {"1min": f"{leccion}-resumen-1min", "5min": f"{leccion}-resumen-5min", "paso": f"{leccion}-pasoapaso"}
    nuevos_ids = [nombre[t] for t in TIPOS_PEDIDOS if nombre[t] not in YA]
    if not nuevos_ids:
        print(f"{leccion}: ya tiene esos materiales, no cambio nada")
        return
    lineas = fm.split("\n")
    # ¿hay clave materials en la raíz? (línea que empieza en columna 0)
    k = next((i for i, l in enumerate(lineas) if re.match(r"^materials:\s*(\[\])?\s*$", l)), None)
    if k is not None and "[]" in lineas[k]:
        lineas[k] = "materials:"
    if k is None:
        # estilo por defecto: bloque. Se crea la clave antes de `cycle:` si existe, si no al final del front matter.
        nuevo = ["materials:"] + entradas(leccion, tag, repo, "bloque")
        destino = next((i for i, l in enumerate(lineas) if re.match(r"^(cycle|objectives|recording):", l)), None)
        # después de objectives/recording (no antes): lo más cercano al final que no rompa bloques → al final del front matter
        lineas += nuevo
    else:
        siguiente = k + 1
        while siguiente < len(lineas) and (lineas[siguiente].startswith((" ", "\t", "-")) or not lineas[siguiente].strip()):
            siguiente += 1
        primero = next((l for l in lineas[k + 1:siguiente] if l.strip()), "")
        estilo = "flujo" if re.match(r"^\s*-\s*\{", primero) else "bloque"
        if previos and not primero.strip().startswith("-"):
            sys.exit("estilo de materials no reconocido")
        lineas[k + 1:k + 1] = entradas(leccion, tag, repo, estilo)
    nuevo_fm = "\n".join(lineas)
    despues = leer_yaml(nuevo_fm)
    mats = despues.get("materials") or []
    esperado = nuevos_ids + ids
    if [x.get("id") for x in mats] != esperado:
        sys.exit("validación fallida: el orden de materials no es el esperado: " + str([x.get("id") for x in mats]))
    if mats[len(nuevos_ids):] != previos:
        sys.exit("validación fallida: los materiales existentes cambiaron")
    otras = {k_: v for k_, v in despues.items() if k_ != "materials"}
    if otras != {k_: v for k_, v in antes.items() if k_ != "materials"}:
        sys.exit("validación fallida: cambió algo más que materials")
    nuevo_texto = "---\n" + nuevo_fm + "\n---\n" + texto[m.end():]
    if "--dry" in sys.argv:
        print(nuevo_texto[:m.end() + 700 if False else len(nuevo_fm) + 20])
    else:
        open(ruta, "w", encoding="utf-8").write(nuevo_texto)
    print(f"{leccion}: +{len(nuevos_ids)} materiales al principio ({'bloque' if k is None else estilo}); yaml válido; {len(previos)} materiales anteriores intactos"
          + (" [dry: no escribí]" if "--dry" in sys.argv else ""))


if __name__ == "__main__":
    main()
