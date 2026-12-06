#!/bin/bash
# Serializa los pedidos de voz entre agentes: bloqueo exclusivo (fcntl) sobre BASE/voz.lock mientras corre el comando.
# Uso: tools/lock_voz.sh <comando…>     p. ej.  tools/lock_voz.sh python3 tools/voz.py h3u-02 --lote _paso
BASE="$(cd "$(dirname "$0")/.." && pwd)"
[ $# -ge 1 ] || { sed -n 2,4p "$0"; exit 2; }
exec python3 - "$BASE/voz.lock" "$@" <<'PY'
import fcntl, os, sys, time
ruta, cmd = sys.argv[1], sys.argv[2:]
f = open(ruta, "a+")
t0 = time.time()
fcntl.flock(f, fcntl.LOCK_EX)
if time.time() - t0 > 1:
    print(f"lock_voz: esperé {time.time() - t0:.0f} s por el turno de voz", flush=True)
os.set_inheritable(f.fileno(), True)
os.environ["TTS_SOLO_LITE"] = "1"   # voz.py: solo gemini-3.8-flash-lite-tts, sin respaldo
os.execvp(cmd[0], cmd)
PY
