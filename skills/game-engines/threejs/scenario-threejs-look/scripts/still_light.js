// still_light.js: the light of a scene where nothing moves, computed once, for WebGLRenderer. One value per vertex and one per instance, in Node or in the page.
// It gives what a live page lacks: the studio stops at the furniture, the sun bounces off the floor, and the cloth colors what stands next to it, in the color it has now.
// Meters, linear light, three.js r188, three-mesh-bvh 0.9. Order: bakeStill() once, save the bytes, then applyStill() and stillLit() in the page.
const PI = Math.PI, lum = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b;
const sphere = (n) => Array.from({ length: n }, (_, i) => { const y = 1 - 2 * (i + 0.5) / n, a = i * 2.399963, q = Math.sqrt(1 - y * y); return [q * Math.cos(a), y, q * Math.sin(a)]; });
const sizeOf = (m) => (m.isInstancedMesh ? m.count : m.geometry.attributes.position.count);

// mean of a color map, when its pixels are at hand (DataTexture). Else set mesh.userData.mean
function meanOf(t) { const d = t?.image?.data; if (!d || !(d instanceof Uint8Array || d instanceof Uint8ClampedArray)) return 1; let s = 0, n = 0; for (let i = 1; i < d.length; i += 4 * 37) { const v = d[i] / 255; s += t.colorSpace === 'srgb' ? (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4) : v; n++; } return s / n; }

// Directions toward the cards of studio.js, each with radiance x solid angle. More rays for a card that gives more light
function cardRays(THREE, cards, total) {
  const out = [], power = cards.map((c) => Math.sqrt(c.w * c.h * Math.max(c.v, 0.02))), all = power.reduce((a, b) => a + b, 0); let covered = 0;
  cards.forEach((c, k) => {
    const o = new THREE.Object3D(); o.position.set(...c.at); o.lookAt(...(c.look || [0, 0, 0])); o.updateMatrixWorld(); const n = new THREE.Vector3(0, 0, 1).transformDirection(o.matrixWorld), tint = new THREE.Color(c.tint ?? 0xffffff).toArray();
    const want = total * power[k] / all, nx = Math.max(2, Math.round(Math.sqrt(want * c.w / c.h))), ny = Math.max(2, Math.round(want / nx));
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const u = (i + 0.5) / nx * 2 - 1, v = (j + 0.5) / ny * 2 - 1, p = new THREE.Vector3(u * c.w / 2, v * c.h / 2, 0).applyMatrix4(o.matrixWorld), d = p.length(), angle = c.w * c.h / (nx * ny) * Math.abs(n.dot(p)) / d ** 3, f = c.soft ? 1 - c.soft * Math.min(1, Math.hypot(u, v) / 1.2) ** 2 : 1; covered += angle; out.push([p.x / d, p.y / d, p.z / d, ...tint.map((t) => t * angle * c.v * f)]); }
  }); return { rays: out, open: 1 - Math.min(0.95, covered / (4 * PI)) };
}

// meshes: what receives light, in place in the scene. walls: those of them that the studio shines through (its cards stand outside the room); they still stop the sun and send light back.
// blockers: what casts. Leave out a rug of 50,000 curls and give its backing. cards, room, environmentIntensity: as passed to studioEnvironment() and to the scene.
// sun: a DirectionalLight. Give the wall it shines through its real openings, as a mesh. sunSize: angular radius, 0.005 outdoors, 0.02 through a curtain.
// dyed: meshes whose color can change in the page. Their bounce is stored without color.
export async function bakeStill(THREE, MeshBVH, { meshes, walls = [], blockers = meshes.filter((m) => !m.isInstancedMesh || m.count * (m.geometry.index?.count ?? 0) < 3e6), cards, room = 0.004, environmentIntensity = 1, sun = null, sunSize = 0.01, dyed = [], rays = 130, bounceRays = 110, bounces = 2, onProgress = null }) {
  if (sun && !sun.isDirectionalLight) throw new Error(`bakeStill: sun is a ${sun.type}. Give a DirectionalLight, the same one in the page: stillLit() shades no other kind`);
  const first = new Map(), V = new THREE.Vector3(), N = new THREE.Vector3(), M = new THREE.Matrix4(), NM = new THREE.Matrix3(); let np = 0; for (const m of meshes) { m.updateWorldMatrix(true, false); first.set(m, np); np += sizeOf(m); }
  const pos = new Float32Array(np * 3), nor = new Float32Array(np * 3), near = new Float32Array(np), leaf = new Uint8Array(np), fan = new Uint8Array(np), isDyed = new Uint8Array(np), alb = new Float32Array(np * 3), E0 = new Float32Array(np * 3), A = new Float32Array(np * 3), B = new Float32Array(np), S = new Float32Array(np), coarse = [];
  for (const m of meshes) {
    const at = first.get(m), g = m.geometry, mat = Array.isArray(m.material) ? m.material[0] : m.material, mean = m.userData.mean ?? meanOf(mat.map), dye = dyed.includes(m) ? 1 : 0, n = sizeOf(m), two = m.isInstancedMesh && mat.side === THREE.DoubleSide, c = new THREE.Color(); if (!g.boundingSphere) g.computeBoundingSphere();
    for (let i = 0; i < n; i++) {
      c.copy(mat.color).multiplyScalar(mean); let r = 0.0005;
      if (m.isInstancedMesh) { m.getMatrixAt(i, M); M.premultiply(m.matrixWorld); r = g.boundingSphere.radius * M.getMaxScaleOnAxis() * 1.02; V.copy(g.boundingSphere.center).applyMatrix4(M); N.set(0, 1, 0).transformDirection(M); if (!two) { V.addScaledVector(N, r); r = 0.0005; } if (m.instanceColor) { c.r *= m.instanceColor.getX(i); c.g *= m.instanceColor.getY(i); c.b *= m.instanceColor.getZ(i); } }
      else { NM.getNormalMatrix(m.matrixWorld); V.fromBufferAttribute(g.attributes.position, i).applyMatrix4(m.matrixWorld); N.fromBufferAttribute(g.attributes.normal, i).applyMatrix3(NM).normalize(); V.addScaledVector(N, 0.0025); }
      const q = at + i; V.toArray(pos, q * 3); N.toArray(nor, q * 3); near[q] = r; leaf[q] = two ? 1 : 0; fan[q] = m.isInstancedMesh ? 2 : walls.includes(m) ? 1 : 0; isDyed[q] = dye; if (dye) alb.fill(mean, q * 3, q * 3 + 3); else c.toArray(alb, q * 3);
    }
    const wide = new THREE.Box3().setFromBufferAttribute(g.attributes.position).getSize(new THREE.Vector3()).toArray().sort((x, y) => y - x)[1]; if (!m.isInstancedMesh && g.index && wide > 0.2) { let long = 0; const I = g.index, step = 3 * Math.max(1, Math.floor(I.count / 3 / 400)); let k = 0; for (let t = 0; t + 2 < I.count; t += step) { const e = [0, 1, 2].map((v) => (at + I.getX(t + v)) * 3); long += Math.max(...[[0, 1], [1, 2], [2, 0]].map(([x, y]) => Math.hypot(pos[e[x]] - pos[e[y]], pos[e[x] + 1] - pos[e[y] + 1], pos[e[x] + 2] - pos[e[y] + 2]))); k++; } if (long / k > 0.15) coarse.push(`${m.name || 'mesh'}: ${(long / k).toFixed(2)} m between vertices`); }
  }
  const solid = (list) => {
    let nv = 0, nt = 0; for (const m of list) { const k = m.isInstancedMesh ? m.count : 1, g = m.geometry; nv += k * g.attributes.position.count; nt += k * (g.index ? g.index.count : g.attributes.position.count); } if (!nt) return null;
    const P = new Float32Array(nv * 3), I = new Uint32Array(nt), who = new Int32Array(nv), both = new Uint8Array(nv); let a = 0, b = 0;
    for (const m of list) { m.updateWorldMatrix(true, false); const g = m.geometry, p = g.attributes.position, at = first.get(m) ?? -1, side = (Array.isArray(m.material) ? m.material[0] : m.material).side === THREE.DoubleSide ? 1 : 0; for (let k = 0; k < (m.isInstancedMesh ? m.count : 1); k++) { if (m.isInstancedMesh) { m.getMatrixAt(k, M); M.premultiply(m.matrixWorld); } else M.copy(m.matrixWorld); for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i).applyMatrix4(M).toArray(P, (a + i) * 3); who[a + i] = at < 0 ? -1 : at + (m.isInstancedMesh ? k : i); both[a + i] = side; } const n = g.index ? g.index.count : p.count; for (let i = 0; i < n; i++) I[b++] = (g.index ? g.index.getX(i) : i) + a; a += p.count; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); const bvh = new MeshBVH(g, { targetLeafSize: 8 }); return { bvh, I: g.index.array, who, both }; // the tree sorts the index: read it after
  };
  const all = solid([...new Set([...blockers, ...walls])]), set = walls.length ? solid(blockers.filter((m) => !walls.includes(m))) : all, ray = new THREE.Ray(), shoot = (w, q, d) => { if (!w) return null; ray.origin.fromArray(pos, q * 3); ray.direction.set(d[0], d[1], d[2]); return w.bvh.raycastFirst(ray, THREE.DoubleSide, near[q], 60); };
  const C = cardRays(THREE, cards, rays), sky = room * C.open, fans = [bounceRays, 3 * bounceRays, bounceRays >> 1].map(sphere) /* a smooth wall shows every ray that is missing, curls and leaves hide them */, face = (q, d) => { const c = nor[q * 3] * d[0] + nor[q * 3 + 1] * d[1] + nor[q * 3 + 2] * d[2]; return leaf[q] ? Math.abs(c) / 2 : c; };
  let D = null, suns = [], power = [0, 0, 0]; if (sun) { sun.updateWorldMatrix(true, false); sun.target.updateWorldMatrix(true, false); const d = new THREE.Vector3().setFromMatrixPosition(sun.matrixWorld).sub(V.setFromMatrixPosition(sun.target.matrixWorld)).normalize(), x = new THREE.Vector3(0, 1, 0).cross(d).normalize(), y = d.clone().cross(x); D = d.toArray(); suns = Array.from({ length: 24 }, (_, i) => { const r = sunSize * Math.sqrt((i + 0.5) / 24), a = i * 2.399963; return d.clone().addScaledVector(x, r * Math.cos(a)).addScaledVector(y, r * Math.sin(a)).normalize().toArray(); }); power = sun.color.toArray().map((c) => c * sun.intensity / environmentIntensity); }
  let last = Date.now(); const pass = async (name, f) => { for (let q = 0; q < np; q++) { f(q); if (!(q & 255) && Date.now() - last > 60) { onProgress?.(name, q / np); await new Promise((r) => setTimeout(r)); last = Date.now(); } } };
  await pass('direct', (q) => { for (const r of C.rays) { const c = face(q, r); if (c > 0.001 && !shoot(set, q, r)) for (let k = 0; k < 3; k++) E0[q * 3 + k] += c * r[3 + k]; } if (D && (leaf[q] || face(q, D) > -0.25)) { let s = 0; for (const d of suns) if (!shoot(all, q, d)) s++; S[q] = s / suns.length; } });
  const sent = (j, k) => E0[j * 3 + k] + A[j * 3 + k] + (D ? S[j] * power[k] * Math.max(0, face(j, D)) : 0);
  for (let b = 0; b < bounces; b++) { const A2 = new Float32Array(np * 3), B2 = new Float32Array(np); await pass(`bounce ${b + 1}`, (q) => {
    const dirs = fans[fan[q]], w = 4 * PI / dirs.length; for (const d of dirs) { const c = face(q, d) * w; if (c <= 0) continue; const h = shoot(all, q, d); if (!h) { for (let k = 0; k < 3; k++) A2[q * 3 + k] += sky * c; continue; } const f = h.faceIndex * 3; if (!all.both[all.I[f]] && h.face.normal.x * d[0] + h.face.normal.y * d[1] + h.face.normal.z * d[2] > 0) continue; // the inside of a solid
      for (let v = 0; v < 3; v++) { const j = all.who[all.I[f + v]]; if (j < 0) continue; const t = c / 3 / PI, a = j * 3; if (isDyed[j]) B2[q] += t * alb[a] * (lum(sent(j, 0), sent(j, 1), sent(j, 2)) + 0.2 * B[j]); else { for (let k = 0; k < 3; k++) A2[q * 3 + k] += t * alb[a + k] * sent(j, k); B2[q] += t * lum(alb[a], alb[a + 1], alb[a + 2]) * B[j]; } } } }); A.set(A2); B.set(B2); }
  // 5 bytes a point: share of the open studio that arrives, bounces included (square root, up to 4 times), share of the sun, light sent by the dyed cloth
  const out = new Uint8Array(np * 5), code = (x) => Math.round(255 * Math.sqrt(Math.min(1, x / 4))); for (let q = 0; q < np; q++) { const e = [0, 1, 2].map(() => sky * PI); for (const r of C.rays) { const c = face(q, r); if (c > 0) for (let k = 0; k < 3; k++) e[k] += c * r[3 + k]; } for (let k = 0; k < 3; k++) out[q * 5 + k] = code((E0[q * 3 + k] + A[q * 3 + k]) / e[k]); out[q * 5 + 3] = Math.round(255 * S[q]); out[q * 5 + 4] = code(B[q] / lum(...e)); }
  return { bytes: out, points: np, coarse }; // coarse: meshes with too few vertices to hold a patch of sun. Subdivide them
}

// Same meshes, same order as the bake. false: the scene changed since, bake again
export function applyStill(THREE, meshes, bytes) {
  if (meshes.reduce((s, m) => s + sizeOf(m), 0) * 5 !== bytes.length) return false; let at = 0;
  for (const m of meshes) { const n = sizeOf(m), a = new Uint8Array(n * 4), d = new Uint8Array(n), K = m.isInstancedMesh ? THREE.InstancedBufferAttribute : THREE.BufferAttribute; for (let i = 0; i < n; i++, at += 5) { for (let k = 0; k < 4; k++) a[i * 4 + k] = bytes[at + k]; d[i] = bytes[at + 4]; } m.geometry.setAttribute('still', new K(a, 4, true)); m.geometry.setAttribute('stillDye', new K(d, 1, true)); } return true; // two meshes may not share a geometry
}

// Gives a material the baked light. dye: the cloth material whose color can change, its bounce follows. sun: false keeps the shadow map of the sun, for the crisp edge on a wall or a floor: one map, drawn once, and receiveShadow = false on everything else.
// mirror: how much reflections follow the baked light. A metal shows the room around it, so 0
export function stillLit(THREE, m, { dye = null, sun = true, mirror = m.metalness > 0.5 ? 0 : 1 } = {}) {
  const before = m.onBeforeCompile, key = `${m.customProgramCacheKey()} still ${!!dye} ${sun} ${mirror}`, swap = (s, k, from, to) => { if (!s[k].includes(from)) throw new Error(`still_light: ${from} is missing in r${THREE.REVISION}`); s[k] = s[k].replace(from, () => to); };
  m.onBeforeCompile = (s, r) => {
    before.call(m, s, r); s.uniforms.uDye = { value: dye ? dye.color : new THREE.Color(0, 0, 0) }; // the Color itself: a new dye reaches every surface around
    swap(s, 'vertexShader', '#include <common>', '#include <common>\nattribute vec4 still; attribute float stillDye; varying vec4 vStill; varying float vStillDye;'); swap(s, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\nvStill = still; vStillDye = stillDye;');
    swap(s, 'fragmentShader', '#include <common>', '#include <common>\nuniform vec3 uDye; varying vec4 vStill; varying float vStillDye;');
    const anchor = 'getDirectionalLightInfo( directionalLight, directLight );'; if (sun) { if (!THREE.ShaderChunk.lights_fragment_begin.includes(anchor)) throw new Error('still_light: the directional light moved'); swap(s, 'fragmentShader', '#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace(anchor, `${anchor}\n directLight.color *= clamp(vStill.w, 0., 1.);`)); }
    // clamped: on a bevel smaller than a pixel, multisampling reads the value outside its triangle and the bevel sparkles
    swap(s, 'fragmentShader', '#include <aomap_fragment>', /* glsl */`#include <aomap_fragment>
      vec3 stillV = clamp(vStill.rgb, 0., 1.); float stillD = clamp(vStillDye, 0., 1.); vec3 stillK = 4. * (stillV * stillV + stillD * stillD * uDye); float stillS = mix(1., min(1., dot(stillK, vec3(.333))), ${mirror.toFixed(2)});
      reflectedLight.indirectDiffuse *= stillK; reflectedLight.indirectSpecular *= stillS;
      #ifdef USE_SHEEN
        sheenSpecularIndirect *= min(vec3(1.), stillK);
      #endif
      #ifdef USE_CLEARCOAT
        clearcoatSpecularIndirect *= stillS;
      #endif`);
  };
  m.customProgramCacheKey = () => key; m.needsUpdate = true; return m;
}
