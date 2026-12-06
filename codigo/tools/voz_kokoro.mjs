// Respaldo de voz.py: Kokoro-82M v1.0 (q8, CPU, voz em_alex a 1,08×) para TODA la sesión, sin gastar cuota de Gemini.
// Uso: node tools/voz_kokoro.mjs <id> [--voz em_alex] [--vel 1.08]
// Lee <id>/guion.json (videos.corto y videos.largo; cada segmento con "texto" lleva voz; "voz" es el texto que se manda a la voz si difiere del que se ve; "dicho" lo que se oye).
// Escribe <id>/audio/limpia/<seg>.wav (24 kHz mono 16 bit) y <seg>.palabras.json {"id","dur","palabras":[{"w","t0","t1"}]}:
// el mismo formato que deja voz.py y que lee armar.py. Anota el motor en <id>/audio/modelo.txt.
// Kokoro sale limpio entre frases (sin respiraciones): solo se le ponen fundidos de 12 ms a cada frase.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const EV = '/Users/david.roncal/Documents/jmd/estudio-video';
const { crearKokoro } = await import(EV + '/voz/motores/kokoro.mjs');
const { aWav, normalizarPico } = await import(EV + '/voz/motores/comun.mjs');
const modOrt = await import(EV + '/node_modules/onnxruntime-node/dist/index.js');
const ort = modOrt.default ?? modOrt;
const BASE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const id = args.find((a) => !a.startsWith('--'));
const opt = (n, d) => (args.includes(n) ? args[args.indexOf(n) + 1] : d);
const VOZ = opt('--voz', 'em_alex'), VEL = Number(opt('--vel', '1.08'));
if (!id) { console.error('Uso: node tools/voz_kokoro.mjs <id>'); process.exit(2); }
const R = path.join(BASE, id);
const gp = fs.existsSync(path.join(R, 'guion.json')) ? path.join(R, 'guion.json') : path.join(R, 'audio/guion.json');
const g = JSON.parse(fs.readFileSync(gp, 'utf8'));
const segs = g.segmentos || Object.values(g.videos).flatMap((v) => v.segmentos.filter((s) => s.texto));
const OUT = path.join(R, 'audio/limpia'); fs.mkdirSync(OUT, { recursive: true });
const leer = async (r) => new Uint8Array(fs.readFileSync(path.join(EV, 'modelos', r)));
const m = await crearKokoro({ ort, leer, cuant: 'q8', sesion: { executionProviders: ['cpu'], intraOpNumThreads: 2, interOpNumThreads: 1, graphOptimizationLevel: 'all' }, voces: [VOZ] });
const SR = 24000, F = Math.round(0.012 * SR);   // fundido de 12 ms
let total = 0;
for (const s of segs) {
  const r = await m.synthesize(s.voz || s.dicho || s.texto, { voice: VOZ, speed: VEL });
  let pcm = normalizarPico(r.pcm, 0.9);
  // recorta el silencio de los bordes (umbral −50 dBFS en ventanas de 10 ms), deja 30 ms antes y 60 ms después
  const v = SR / 100, db = (i) => { let e = 0; for (let k = i; k < Math.min(pcm.length, i + v); k++) e += pcm[k] * pcm[k]; return 10 * Math.log10(e / v + 1e-12); };
  let a = 0; while (a < pcm.length - v && db(a) < -50) a += v;
  let b = pcm.length; while (b > a + v && db(b - v) < -50) b -= v;
  const ini = Math.max(0, a - 0.03 * SR), fin = Math.min(pcm.length, b + 0.06 * SR);
  pcm = pcm.slice(ini, fin);
  for (let i = 0; i < Math.min(F, pcm.length); i++) { const f = Math.sin((i / F) * Math.PI / 2); pcm[i] *= f; pcm[pcm.length - 1 - i] *= f; }
  const dur = pcm.length / SR;
  const palabras = (r.words || []).map((w) => ({ w: w.w, t0: Math.max(0, +((w.start ?? 0) - ini / SR).toFixed(3)), t1: Math.max(0, +((w.end ?? 0) - ini / SR).toFixed(3)) }));
  fs.writeFileSync(path.join(OUT, s.id + '.wav'), Buffer.from(aWav(pcm, SR)));
  fs.writeFileSync(path.join(OUT, s.id + '.palabras.json'), JSON.stringify({ id: s.id, dur: +dur.toFixed(3), palabras }, null, 1));
  total += dur;
  console.log(`  ${s.id}: ${dur.toFixed(2)} s · ${palabras.length} palabras`);
}
fs.writeFileSync(path.join(R, 'audio/modelo.txt'), `kokoro-82m-v1.0-q8 ${VOZ} x${VEL}\n`);
console.log(`${id}: ${segs.length} frases · ${total.toFixed(1)} s · Kokoro ${VOZ}`);
await m.release();
