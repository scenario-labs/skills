// Sound for a film rendered from code: measure a track (tempo, beats, the drop, the silence),
// find the attack and the peak of an effect, place effects on picture events, and level the mix.
// Needs ffmpeg and ffprobe on the path. Used by film.mjs, or on its own:
//   node film_sound.mjs track music.mp3 [--bpm 80]     tempo, first beat, level per half second
//   node film_sound.mjs peak hit.wav                   where the effect lands inside its file
//   node film_sound.mjs mix plan.json out.wav          place, duck, fade, two-pass loudness; "stem": "fx.wav" in the plan also writes the effects alone, for film.mjs check --fx
import { spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync, existsSync, realpathSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 48000;

export function decode(file, { mono = false } = {}) {
  const r = spawnSync('ffmpeg', ['-v', 'error', '-i', file, '-f', 'f32le', '-ar', String(RATE), '-ac', mono ? '1' : '2', '-'], { maxBuffer: 1 << 30 });
  if (r.status !== 0) throw new Error('ffmpeg could not read ' + file + ': ' + r.stderr);
  return new Float32Array(r.stdout.buffer, r.stdout.byteOffset, r.stdout.byteLength >> 2);
}

const db = (x) => 20 * Math.log10(Math.max(1e-6, x));

// Peak of an effect: the loudest 5 ms, and the start of its attack (first 5 ms above a quarter of it).
export function peak(file) {
  const a = decode(file, { mono: true }), w = RATE * 0.005 | 0, e = [];
  for (let i = 0; i + w <= a.length; i += w) { let s = 0; for (let k = 0; k < w; k++) s += a[i + k] ** 2; e.push(Math.sqrt(s / w)); }
  let at = 0; for (let i = 0; i < e.length; i++) if (e[i] > e[at]) at = i;
  let on = at; while (on > 0 && e[on - 1] > e[at] * 0.25) on--;
  return { file, seconds: a.length / RATE, peak: at * 0.005, attack: on * 0.005, level: +db(e[at]).toFixed(1) };
}

// Onset strength every 10 ms: the rise of the energy in three bands (one-pole filters).
function onsets(a) {
  const hop = RATE / 100, n = Math.floor(a.length / hop), out = new Float32Array(n), k1 = 1 - Math.exp(-2 * Math.PI * 160 / RATE), k2 = 1 - Math.exp(-2 * Math.PI * 1600 / RATE);
  let l1 = 0, l2 = 0, prev = [0, 0, 0];
  for (let i = 0; i < n; i++) {
    const s = [0, 0, 0];
    for (let j = i * hop; j < (i + 1) * hop; j++) { l1 += k1 * (a[j] - l1); l2 += k2 * (a[j] - l2); s[0] += l1 * l1; s[1] += (l2 - l1) ** 2; s[2] += (a[j] - l2) ** 2; }
    const v = s.map((x) => Math.log10(1e-7 + x / hop));
    out[i] = v.reduce((t, x, b) => t + Math.max(0, x - prev[b]), 0); prev = v;
  }
  out[0] = 0; return out;
}

// Tempo: the period and phase whose grid collects the most onset strength. bpm narrows the search to 4% around it.
export function track(file, { bpm = 0, lo = 60, hi = 180 } = {}) {
  const a = decode(file, { mono: true }), o = onsets(a), n = o.length; if (bpm) { lo = bpm * 0.96; hi = bpm * 1.04; }
  const mean = o.reduce((s, x) => s + x, 0) / n, at = (x) => { const i = Math.round(x); return i < 1 || i >= n - 1 ? 0 : Math.max(o[i - 1], o[i], o[i + 1]) - mean; };
  let best = { s: -1 };
  for (let b = lo; b <= hi; b += 0.05) {
    const p = 6000 / b;
    for (let ph = 0; ph < p; ph += 1) { let s = 0, c = 0; for (let x = ph; x < n; x += p) { s += at(x); c++; } s /= Math.sqrt(c); if (s > best.s) best = { s, bpm: b, first: ph / 100 }; }
  }
  const half = [], w = RATE / 2; for (let i = 0; i + w <= a.length; i += w) { let s = 0; for (let k = 0; k < w; k++) s += a[i + k] ** 2; half.push(+db(Math.sqrt(s / w)).toFixed(1)); }
  let drop = 1; for (let i = 2; i < half.length - 2; i++) { const g = (k) => (half[k] + half[k + 1]) / 2 - Math.max(-60, (half[k - 1] + half[k - 2]) / 2); if (g(i) > g(Math.max(2, drop))) drop = i; }
  // The exact entrance: the strongest onset within 0.6 s of the half second that jumps.
  let x = drop * 50 - 60, m = x; for (; x < drop * 50 + 60; x++) if (o[x] > o[m]) m = x;
  return { file, seconds: a.length / RATE, bpm: +best.bpm.toFixed(2), first: +best.first.toFixed(2), beat: 60 / best.bpm, drop: m / 100, level: half, onsets: o };
}

export const beats = (t) => { const out = []; for (let x = t.first; x < t.seconds; x += t.beat) out.push(+x.toFixed(3)); return out; };

// plan.json: { "duration": 34.5, "lufs": -14, "peak": -1,
//   "tracks": [ { "file": "music.mp3", "from": 1.2, "at": 0, "gain": 0, "fadeIn": 0, "fadeOut": 1.5, "to": 34.5 } ],
//   "effects": [ { "file": "hit.wav", "on": 8.25, "gain": -6, "duck": 4, "pan": -0.2, "lowpass": 900 } ] }
// "on" is the time of the CONTACT in the picture: the attack of the file, measured, lands there.
// "align": "peak" uses the loudest moment instead, for a whoosh or a riser that leads to the event. Gains are in dB.
// The stem is named by the plan, not by the caller: an existing file there is replaced only with force.
export function mix(planFile, out, { force = false } = {}) {
  const P = JSON.parse(readFileSync(planFile, 'utf8')), base = dirname(resolve(planFile)), at = (f) => resolve(base, f), N = Math.round(P.duration * RATE), bus = [new Float32Array(N), new Float32Array(N)], fx = [new Float32Array(N), new Float32Array(N)], duck = new Float32Array(N), placed = []; if (P.stem && existsSync(at(P.stem)) && !force) throw new Error(at(P.stem) + ' ("stem" in the plan) exists; add --force to replace it');
  const add = (dst, c, i0) => {
    const a = decode(at(c.file)), g = 10 ** ((c.gain ?? 0) / 20), pan = c.pan ?? 0, gl = g * Math.min(1, 1 - pan), gr = g * Math.min(1, 1 + pan), n = a.length >> 1, s0 = Math.round((c.from ?? 0) * RATE), end = c.to != null ? Math.round(c.to * RATE) : Infinity, k = c.lowpass ? 1 - Math.exp(-2 * Math.PI * c.lowpass / RATE) : 1;
    let len = Math.min(c.loop ? Infinity : n - s0, N - i0, end - i0), l = 0, r = 0;
    const fi = (c.fadeIn ?? 0.002) * RATE, fo = (c.fadeOut ?? 0.02) * RATE;
    for (let i = Math.max(0, -i0); i < len; i++) {
      const j = (s0 + i) % n, f = Math.min(1, i / Math.max(1, fi), (len - i) / Math.max(1, fo)), e = f * f * (3 - 2 * f);
      l += k * (a[j * 2] - l); r += k * (a[j * 2 + 1] - r); dst[0][i0 + i] += l * gl * e; dst[1][i0 + i] += r * gr * e;
    }
    return len / RATE;
  };
  for (const c of P.tracks ?? []) add(bus, c, Math.round((c.at ?? 0) * RATE));
  for (const c of P.effects ?? []) {
    const p = peak(at(c.file)), lands = (c.align === 'peak' ? p.peak : p.attack) - (c.from ?? 0), i0 = Math.round((c.on - lands) * RATE);
    add(fx, c, i0); placed.push({ file: c.file, on: c.on, starts: +(i0 / RATE).toFixed(3) });
    if (c.duck) { const a = Math.round((c.on - 0.05) * RATE), hold = 0.12 * RATE, rel = (c.duckFor ?? 0.6) * RATE; for (let i = Math.max(0, a); i < Math.min(N, a + hold + rel); i++) { const x = (i - a) / RATE < 0.05 ? (i - a) / (0.05 * RATE) : i < a + hold ? 1 : 1 - (i - a - hold) / rel; duck[i] = Math.max(duck[i], c.duck * x); } }
  }
  const pcm = Buffer.alloc(N * 8); for (let i = 0; i < N; i++) { const g = 10 ** (-duck[i] / 20); pcm.writeFloatLE(bus[0][i] * g + fx[0][i], i * 8); pcm.writeFloatLE(bus[1][i] * g + fx[1][i], i * 8 + 4); }
  if (P.stem) { const f = Buffer.alloc(N * 8); for (let i = 0; i < N; i++) { f.writeFloatLE(fx[0][i], i * 8); f.writeFloatLE(fx[1][i], i * 8 + 4); } const q = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'f32le', '-ar', String(RATE), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', at(P.stem)], { input: f }); if (q.status !== 0) throw new Error(String(q.stderr)); }
  const I = P.lufs ?? -14, TP = P.peak ?? -1, raw = ['-v', 'info', '-y', '-f', 'f32le', '-ar', String(RATE), '-ac', '2', '-i', '-'];
  // Two passes: measure, then one constant gain. A limiter only if the constant gain would pass the peak.
  const one = spawnSync('ffmpeg', [...raw, '-af', `loudnorm=I=${I}:TP=${TP}:LRA=20:print_format=json`, '-f', 'null', '-'], { input: pcm, maxBuffer: 1 << 28 }), J = String(one.stderr).match(/\{[^{}]*input_i[^{}]*\}/); if (!J) throw new Error('loudnorm gave no figures: ' + String(one.stderr).slice(-300)); const M = JSON.parse(J[0]);
  const gain = I - +M.input_i, over = +M.input_tp + gain - TP, lim = over > 0 ? `,aresample=192000,alimiter=limit=${(10 ** ((TP - 0.3) / 20)).toFixed(4)}:level=false:attack=2:release=60,aresample=${RATE}` : '';
  const two = spawnSync('ffmpeg', [...raw, '-af', `volume=${gain.toFixed(2)}dB${lim}`, '-c:a', 'pcm_s24le', out], { input: pcm, maxBuffer: 1 << 28 }); if (two.status !== 0) throw new Error(String(two.stderr).slice(-400));
  return { out, seconds: P.duration, before: { lufs: +M.input_i, peak: +M.input_tp }, gain: +gain.toFixed(2), limited: over > 0 ? +over.toFixed(2) : 0, after: loudness(out), placed };
}

export function loudness(file) {
  const r = spawnSync('ffmpeg', ['-v', 'info', '-i', file, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], { maxBuffer: 1 << 28 }), s = String(r.stderr), tail = s.slice(s.lastIndexOf('Summary:')), v = (re) => { const m = tail.match(re); return m ? +m[1] : null; };
  return { lufs: v(/I:\s+(-?[\d.]+) LUFS/), range: v(/LRA:\s+(-?[\d.]+) LU/), peak: v(/Peak:\s+(-?[\d.]+) dBFS/) };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === realpathSync(process.argv[1])) {
  const [cmd, file, out] = process.argv.slice(2), opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
  if (cmd === 'track' && file) { const t = track(file, { bpm: +opt('bpm', 0) }); delete t.onsets; const b = beats(t); console.log(JSON.stringify({ ...t, level: undefined, beat: +t.beat.toFixed(4), beats: b.length })); t.level.forEach((v, i) => console.log((i / 2).toFixed(1).padStart(6), String(v).padStart(6), '#'.repeat(Math.max(0, Math.round((v + 60) / 1.2))))); }
  else if (cmd === 'peak' && file) console.log(JSON.stringify(peak(file)));
  else if (cmd === 'mix' && file && out) { const force = process.argv.includes('--force'); if (existsSync(out) && !force) { console.error(out + ' exists; add --force to replace it'); process.exit(2); } try { console.log(JSON.stringify(mix(file, out, { force }), null, 1)); } catch (e) { console.error(String(e.message || e)); process.exit(2); } }
  else { console.log(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter((l) => l.startsWith('//')).slice(0, 6).join('\n')); if (cmd && !/^(-h|--help|help)$/.test(cmd)) process.exitCode = 2; }
}
