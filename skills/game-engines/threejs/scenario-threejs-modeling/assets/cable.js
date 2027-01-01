// cable.js: a rope, cable or hose of constant length, updated every frame in the same buffers. Plain three.js, nothing from the kit.
//   between( a, b, { outA, outB } )  hangs between two moving points. outA, outB: directions in which it leaves its two fittings
//   wind( angle, drum )              winds on a drum and lifts what hangs from it
import * as THREE from 'three';
const { Vector3 } = THREE, DOWN = new Vector3(0, -1, 0), A = new Vector3(), B = new Vector3(), T = new Vector3(), N = new Vector3(), Q = new Vector3(), S = new Vector3(), U = new Vector3(), E = new Vector3();

export class Cable {
  // length: from end to end, in meters. r: radius. steps: rings along it. For a drum: 24 x length / ( 2 x pi x drum radius )
  constructor({ length, r, steps = 64, sides = 10 }) {
    const row = sides + 1, rings = steps + 1, count = rings * row + 2 * (row + 1), uv = [], index = [], g = (this.geometry = new THREE.BufferGeometry());
    for (let i = 0; i < rings; i++) for (let j = 0; j <= sides; j++) { uv.push((length * i) / steps, (j / sides) * 2 * Math.PI * r); if (i && j) { const a = (i - 1) * row + j - 1, b = a + row; index.push(a, a + 1, b + 1, a, b + 1, b); } }
    for (const end of [0, 1]) { const s = rings * row + end * (row + 1); for (let j = 0; j <= row; j++) uv.push(0, 0); for (let j = 1; j <= sides; j++) index.push(s, ...(end ? [s + j, s + j + 1] : [s + j + 1, s + j])); }
    for (const [k, n] of [['position', 3], ['normal', 3]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(count * n), n)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(index); g.boundingSphere = new THREE.Sphere();
    Object.assign(this, { length, r, steps, sides, line: new Float32Array(rings * 3), over: 0, bend: Infinity, side: new Vector3(1, 0, 0.01), fine: new Float32Array((steps * 2 + 1) * 4), k: new Float64Array(18) });
  }
  // One curve with six control points. q from -1 to 0 pulls the stiff ends in, q above 0 lets the middle sag. The length grows with q, so bisection finds the one curve with the right length
  // stiff: how far a fitting keeps the cable straight. After the call: over = how far the parts pull it beyond its length. Above 0, a joint limit is missing. bend = its tightest radius
  between(a, b, { outA = null, outB = null, stiff = this.length / 8 } = {}) {
    const F = this.fine, K = this.k, M = F.length / 4 - 1, L = this.length, P = this.line, far = a.distanceTo(b), f = 0.2 * Math.sqrt(Math.min(1, far / L)); this.over = Math.max(0, far - L); // f: a slack rope hangs as a U, a tight one as an arc
    const curve = (q) => {
      const h = stiff * Math.min(1, 1 + q), s = Math.max(0, q) * L; let sum = 0; if (outA) A.copy(a).addScaledVector(outA, h); else A.lerpVectors(a, b, f); if (outB) B.copy(b).addScaledVector(outB, h); else B.lerpVectors(b, a, f);
      a.toArray(K, 0); A.toArray(K, 3); (outA ? N.copy(A) : N.lerpVectors(a, b, 2 * f)).toArray(K, 6); (outB ? N.copy(B) : N.lerpVectors(b, a, 2 * f)).toArray(K, 9); B.toArray(K, 12); b.toArray(K, 15); K[7] -= s * 1.2; K[10] -= s * 1.2; if (!outA) K[4] -= s * 0.8; if (!outB) K[13] -= s * 0.8;
      for (let i = 0; i <= M; i++) { const t = i / M, u = 1 - t, u2 = u * u, t2 = t * t, c = [u2 * u2 * u, 5 * u2 * u2 * t, 10 * u2 * u * t2, 10 * u2 * t2 * t, 5 * u * t2 * t2, t2 * t2 * t], k = i * 4; for (let j = 0; j < 3; j++) F[k + j] = c[0] * K[j] + c[1] * K[3 + j] + c[2] * K[6 + j] + c[3] * K[9 + j] + c[4] * K[12 + j] + c[5] * K[15 + j]; if (i) sum += Math.hypot(F[k] - F[k - 4], F[k + 1] - F[k - 3], F[k + 2] - F[k - 2]); F[k + 3] = sum; }
      return sum;
    };
    const lay = (q) => { // the rings on that curve, at equal steps: the pattern does not slide. The length is measured on the rings: they cut the corner of a tight bend
      const all = curve(q); let sum = 0; for (let i = 0, k = 0; i <= this.steps; i++) { const s = (all * i) / this.steps; while (k < M - 1 && F[k * 4 + 7] < s) k++; const o = k * 4, t = Math.min(1, (s - F[o + 3]) / (F[o + 7] - F[o + 3] || 1)); for (let j = 0; j < 3; j++) P[i * 3 + j] = F[o + j] + (F[o + 4 + j] - F[o + j]) * t; if (i) sum += Math.hypot(P[i * 3] - P[i * 3 - 3], P[i * 3 + 1] - P[i * 3 - 2], P[i * 3 + 2] - P[i * 3 - 1]); } return sum;
    };
    let [lo, hi] = lay(0) > L ? [-1, 0] : [0, 3]; for (let i = 0; i < 26; i++) { const q = (lo + hi) / 2; if (lay(q) > L) hi = q; else lo = q; } lay(lo);
    this.bend = Infinity; for (let i = 1; i < this.steps; i++) { T.fromArray(P, i * 3); A.fromArray(P, i * 3 - 3).sub(T).negate(); B.fromArray(P, i * 3 + 3).sub(T); const f = A.angleTo(B); if (f > 1e-6) this.bend = Math.min(this.bend, L / this.steps / f); }
    this.skin(); return this;
  }
  // angle: rotation of the drum around `axis`, radians. Positive takes the rope in. center: middle of the first turn. axis: that of the drum, horizontal. dead: turns that stay on. hook: distance along the axis where the load hangs, by default under the rope
  // Returns the free end: put the hook there. The rope leaves the drum downward, on the side up x axis: +X for an axis along +Z
  wind(angle, { center, axis, radius, dead = 2, pitch = this.r * 2.1, hook = null }) {
    const R = radius + this.r, k = Math.hypot(R, pitch / (2 * Math.PI)), w = (angle + dead * 2 * Math.PI) * k, turns = w / k / (2 * Math.PI), x = turns * pitch, dx = hook === null ? 0 : hook - x, free = this.length - w, P = this.line; this.turns = turns;
    if (turns < 1) throw new Error(`cable: ${turns.toFixed(2)} turns on the drum, keep at least one. Limit the joint`); if (free <= Math.abs(dx)) throw new Error('cable: the drum takes in more than the length of the cable. Limit the joint');
    U.copy(DOWN).negate(); S.crossVectors(U, axis).normalize(); T.copy(center).addScaledVector(S, R).addScaledVector(axis, x); E.copy(T).addScaledVector(DOWN, Math.sqrt(free * free - dx * dx)).addScaledVector(axis, dx);
    for (let i = 0; i <= this.steps; i++) { const s = (this.length * i) / this.steps; if (s < w) { const f = (w - s) / k; Q.copy(center).addScaledVector(S, Math.cos(f) * R).addScaledVector(U, Math.sin(f) * R).addScaledVector(axis, (s / k / (2 * Math.PI)) * pitch); } else Q.lerpVectors(T, E, (s - w) / free); Q.toArray(P, i * 3); }
    this.skin(); return E;
  }
  skin() { // a tube around this.line. The start of each ring follows from the ring before, and from the last frame: no twist, no jump
    const { line: P, steps, sides, r, side, geometry: g } = this, p = g.attributes.position.array, n = g.attributes.normal.array, row = sides + 1, caps = (steps + 1) * row, box = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; let o = 0;
    for (let i = 0; i <= steps; i++) {
      const a = Math.max(0, i - 1) * 3, b = Math.min(steps, i + 1) * 3, c = i * 3; T.set(P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]).normalize(); N.copy(i ? N : side).addScaledVector(T, -(i ? N : side).dot(T)); if (N.lengthSq() < 1e-6) N.set(T.y, T.z, T.x).addScaledVector(T, -(T.y * T.x + T.z * T.y + T.x * T.z)); N.normalize(); if (!i) side.copy(N); B.crossVectors(T, N);
      for (let j = 0; j < 3; j++) { box[j] = Math.min(box[j], P[c + j]); box[j + 3] = Math.max(box[j + 3], P[c + j]); }
      for (let j = 0; j <= sides; j++, o += 3) { const v = ((j % sides) / sides) * 2 * Math.PI, x = Math.cos(v), y = Math.sin(v); for (let m = 0; m < 3; m++) { const q = N.getComponent(m) * x + B.getComponent(m) * y; n[o + m] = q; p[o + m] = P[c + m] + q * r; } }
      if (i === 0 || i === steps) { const s = (caps + (i ? row + 1 : 0)) * 3, d = i ? 1 : -1; for (let j = 0; j <= row; j++) for (let m = 0; m < 3; m++) { n[s + j * 3 + m] = T.getComponent(m) * d; p[s + j * 3 + m] = j ? p[o - row * 3 + (j - 1) * 3 + m] : P[c + m]; } }
    }
    g.boundingSphere.center.set((box[0] + box[3]) / 2, (box[1] + box[4]) / 2, (box[2] + box[5]) / 2); g.boundingSphere.radius = Math.hypot(box[3] - box[0], box[4] - box[1], box[5] - box[2]) / 2 + r; g.boundingBox = null; // with stale bounds, the cable vanishes or cannot be picked
    g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true;
  }
}
