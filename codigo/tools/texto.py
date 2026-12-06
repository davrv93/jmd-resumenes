#!/usr/bin/env python3
"""VTT de Zoom → texto por minuto «[mm] Hablante: …» para leer la clase y elegir tomas.
Uso: python3 tools/texto.py zoom/<id>.vtt > textos/<id>.txt
"""
import re
import sys

bloques, act = [], None
for linea in open(sys.argv[1], encoding="utf-8"):
    linea = linea.strip()
    m = re.match(r"(\d+):(\d+):(\d+)\.\d+ -->", linea)
    if m:
        act = int(m.group(1)) * 60 + int(m.group(2))
        continue
    if act is None or not linea or linea.isdigit() or linea == "WEBVTT":
        continue
    hab, _, txt = linea.partition(": ")
    if not txt:
        hab, txt = "", linea
    bloques.append((act, hab, txt))
cur, prev_h, buf = None, None, []
for mnt, hab, txt in bloques:
    if mnt != cur or hab != prev_h:
        if buf:
            print(f"[{cur:03d}] {prev_h}: {' '.join(buf)}")
        cur, prev_h, buf = mnt, hab, []
    buf.append(txt)
if buf:
    print(f"[{cur:03d}] {prev_h}: {' '.join(buf)}")
