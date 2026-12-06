#!/usr/bin/env python3
"""Baja de Zoom la grabación (mp4), la transcripción (vtt) y el chat de las sesiones de la semana 30-11 → 05-12-2026.

Uso:
  python3 tools/bajar.py                 todo (mp4 + vtt + chat) de todas las sesiones
  python3 tools/bajar.py tw2-01 rsg-03   solo esas
  python3 tools/bajar.py --solo-texto    solo vtt + chat (para leer y escribir el guion)

Credenciales: las lee zoom_grabaciones.credenciales() de ~/.zoom-jmd.env. Nunca se imprimen.
Si una lección tiene dos archivos MP4 (grabación partida), se guardan como <id>.mp4 y <id>-parte2.mp4.
"""
import datetime as dt
import os
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.expanduser("~/Documents/jmd/lms/scripts"))
import zoom_grabaciones as z  # noqa: E402

# id → inicio real de la grabación en Lima (dry run de zoom_grabaciones.py del 05-12-2026)
CLASES = {
    "tw2-01": "2026-12-01 19:29",
    "h3u-01": "2026-12-01 21:07",
    "dso-02": "2026-12-02 18:34",
    "h3u-02": "2026-12-02 21:07",
    "rsg-03": "2026-12-03 21:12",
    "dtc-02": "2026-12-04 15:02",
    "tvi-01": "2026-12-04 16:14",     # la clase real (35 min); ver PLAN.md
    "_04-12-1650": "2026-12-04 16:50",  # 59 min, se asoció a tvi-01 en el dry run: NO es la clase
    "_01-12-2232": "2026-12-01 22:32",  # 36 min, sin asignar
}
args = [a for a in sys.argv[1:] if not a.startswith("--")]
SOLO_TEXTO = "--solo-texto" in sys.argv
pedidos = args or list(CLASES)
DEST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "zoom")
os.makedirs(DEST, exist_ok=True)
c = z.credenciales()
tok, _ = z.token(c)
for cid in pedidos:
    cuando = dt.datetime.strptime(CLASES[cid], "%Y-%m-%d %H:%M")
    _, reus = z.grabaciones(tok, c.get("ZOOM_USER", ""), cuando.date(), cuando.date() + dt.timedelta(days=1))
    r = next((r for r in reus if dt.datetime.fromisoformat(r["start_time"].replace("Z", "+00:00")).astimezone(z.LIMA)
              .strftime("%Y-%m-%d %H:%M") == CLASES[cid]), None)
    if not r:
        print(cid, "SIN GRABACIÓN", flush=True)
        continue
    u = urllib.parse.quote(urllib.parse.quote(r["uuid"], safe=""), safe="")
    _, d = z.pedir(f"https://api.zoom.us/v2/meetings/{u}/recordings", {"Authorization": "Bearer " + tok})
    vistos = {}
    for f in sorted(d.get("recording_files", []), key=lambda f: f.get("recording_start", "")):
        ext = {"MP4": ".mp4", "TRANSCRIPT": ".vtt", "CHAT": ".chat.txt"}.get(f.get("file_type"))
        if not ext or (SOLO_TEXTO and ext == ".mp4"):
            continue
        n = vistos[ext] = vistos.get(ext, 0) + 1
        out = os.path.join(DEST, cid + ("" if n == 1 else f"-parte{n}") + ext)
        if os.path.exists(out) and os.path.getsize(out) > 0:
            continue
        req = urllib.request.Request(f["download_url"], headers={"Authorization": "Bearer " + tok})
        with urllib.request.urlopen(req, timeout=900) as resp, open(out + ".part", "wb") as fo:
            while True:
                b = resp.read(1 << 20)
                if not b:
                    break
                fo.write(b)
        os.rename(out + ".part", out)
        print(cid, os.path.basename(out), os.path.getsize(out) // 1024, "KB", flush=True)
print("BAJADO")
