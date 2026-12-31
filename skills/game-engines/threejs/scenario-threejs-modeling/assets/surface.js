// surface.js: one material for a whole machine, no image file. Paint that cracks and flakes down to primer and steel, rust, tarnish, grime in hollows, grain.
// It reads what the geometry knows (dress() writes it): where the edges are, what each part is made of, how much hands and weather touched it.
// material.userData.shade.value: 1 uses the baked occlusion, 0 ignores it. Lower it as an exploded view opens, or parts keep the shadow of a neighbor that has left.
// surfaceNodes() for WebGPURenderer and its WebGL 2 fallback, surfaceGLSL() for WebGLRenderer. Same formulas.
import * as THREE from 'three';

// what: 0 plain (rubber, enamel, plastic), 1 painted iron, 2 bare iron or steel, 3 brass or bronze, 4 wood with its grain along gp.z
export const KINDS = {
  paint: { color: 0xe2c896, metal: 0, rough: 0.5, what: 1 }, enamel: { color: 0x9b1f16, metal: 0, rough: 0.34, what: 1 }, machine: { color: 0x3f5a52, metal: 0, rough: 0.42, what: 1 },
  steel: { color: 0xb4b0a8, metal: 1, rough: 0.34, what: 2 }, iron: { color: 0x56504a, metal: 0.8, rough: 0.56, what: 2 }, brass: { color: 0xc79a4a, metal: 1, rough: 0.27, what: 3 }, copper: { color: 0xb8704a, metal: 1, rough: 0.3, what: 3 },
  wood: { color: 0x57431f, metal: 0, rough: 0.78, what: 4 }, rubber: { color: 0x1b1c1e, metal: 0, rough: 0.62, what: 0 }, black: { color: 0x141210, metal: 0, rough: 0.7, what: 0 }, dial: { color: 0xe2d5b4, metal: 0, rough: 0.55, what: 0 }, rope: { color: 0xa58a5c, metal: 0, rough: 0.9, what: 0 }, cloth: { color: 0x8d8474, metal: 0, rough: 0.95, what: 0 },
};

// Writes gp (position the pattern is keyed on, meters), base (color, occlusion), surf (metalness, roughness, what, wear). One geometry per part: dressed twice, the last seed wins.
// Assembly.build() moves gp to the place of each copy. Without an Assembly, call dress() on geometry already in its place.
// wear: -1 protected, 0 normal, 1 handled or exposed. On paint it flakes more, on bare metal it polishes. shade: small per part change, so plates cut from other sheets differ.
export function dress(g, kind, { wear = 0, seed = 0, shade = 0.06, grain = null, color = null } = {}) {
  const k = typeof kind === 'string' ? KINDS[kind] : kind, P = g.attributes.position, n = P.count, gp = new Float32Array(n * 3), base = new Float32Array(n * 4), surf = new Float32Array(n * 4), old = g.attributes.base;
  const r = Math.sin(seed * 127.1 + 11.7) * 43758.5453, f = 1 + ((r - Math.floor(r)) * 2 - 1) * shade, c = new THREE.Color(color ?? k.color), ax = grain ? { x: [1, 2, 0], y: [2, 0, 1], z: [0, 1, 2] }[grain] : [0, 1, 2], off = grain ? seed * 0.37 : 0;
  for (let i = 0; i < n; i++) {
    const p = [P.getX(i), P.getY(i), P.getZ(i)]; for (let j = 0; j < 3; j++) gp[i * 3 + j] = p[ax[j]] + off * (j + 1);
    base.set([c.r * f, c.g * f, c.b * f, old ? old.getW(i) : 1], i * 4); surf.set([k.metal, k.rough, k.what, wear], i * 4);
  }
  g.setAttribute('gp', new THREE.BufferAttribute(gp, 3)); g.setAttribute('base', new THREE.BufferAttribute(base, 4)); g.setAttribute('surf', new THREE.BufferAttribute(surf, 4));
  if (grain) g.userData.grain = grain; else delete g.userData.grain; if (!g.attributes.edge) g.setAttribute('edge', new THREE.BufferAttribute(new Float32Array(n), 1)); g.deleteAttribute('uv'); return g; // nothing here needs uv, and WebGPU allows 8 vertex buffers
}

// ---------------------------------------------------------------- WebGLRenderer
export const SURFACE_GLSL = /* glsl */`
float sHash(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
vec3 sHash3(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
float sNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(sHash(i), sHash(i + vec3(1, 0, 0)), f.x), mix(sHash(i + vec3(0, 1, 0)), sHash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(sHash(i + vec3(0, 0, 1)), sHash(i + vec3(1, 0, 1)), f.x), mix(sHash(i + vec3(0, 1, 1)), sHash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
float sFbm(vec3 p) { return sNoise(p) * .55 + sNoise(p * 2.03 + 17.) * .28 + sNoise(p * 4.1 + 5.) * .17; }
// Cells: distance to the border in x, one random value per cell in y, noise read at the cell center in z. A patch of whole cells has the angular outline of a flake.
vec3 sCells(vec3 x, float field) { vec3 i = floor(x), f = fract(x), c = vec3(0.); float a = 9., b = 9.;
  for (int q = 0; q < 27; q++) { vec3 g = vec3(float(q % 3), float((q / 3) % 3), float(q / 9)) - 1., o = g + sHash3(i + g) - f; float d = dot(o, o); if (d < a) { b = a; a = d; c = x + o; } else if (d < b) b = d; }
  return vec3(sqrt(b) - sqrt(a), sHash(floor(c * 7.)), sNoise(c * field) * .62 + sNoise(c * field * 2.7 + 9.) * .38); }
struct Surface { vec3 color; float metal, rough, height; };
Surface surfaceAt(vec3 p, vec4 base, vec4 k, float edge, float px) {
  float fine = 1. - smoothstep(.0012, .004, px), big = sFbm(p * 6.), n1 = sFbm(p * 48.), n2 = mix(.5, sFbm(p * 230.), fine), what = k.z, wear = k.w, hollow = (1. - base.w) * (.35 + .65 * uShade);
  float e = smoothstep(0., 1., edge), grime = clamp(hollow * 1.5 + (big - .5) * .5 + (n1 - .5) * .3 - .22 - max(wear, 0.) * .25, 0., 1.); Surface s;
  if (what > .5 && what < 1.5) {
    vec3 w = p + (vec3(n1, n2, big) - .5) * .012; vec3 c = sCells(w * vec3(78., 58., 78.), .24), m = sCells(w * 150. + 7., .1);
    float field = c.z + wear * .16 + e * .17 + (m.y - .5) * .05 + (big - .5) * .42 + (n1 - .5) * .1, flake = smoothstep(.84, .852, field), deep = smoothstep(.95, .965, field + (n1 - .5) * .12);
    float speck = smoothstep(.75, .78, m.z + (big - .5) * .42 + wear * .1 + e * .08), halo = smoothstep(-.16, .0, field - .84) * .8 + smoothstep(.66, .77, m.z + (big - .5) * .42 + wear * .1) * .35; flake = max(flake, speck);
    float chip = smoothstep(.62, .66, e * .5 + m.z * .62 + wear * .1 + (n2 - .5) * .22) * smoothstep(.05, .3, e + flake * .4);
    float open = smoothstep(.36, .6, c.z + wear * .12 + (n1 - .5) * .6), line = (1. - smoothstep(.0, .028 + px * 14., c.x)) * open * (1. - .5 * smoothstep(.0008, .003, px)), fineLine = (1. - smoothstep(.0, .05, m.x)) * smoothstep(.62, .8, n1 + wear * .1) * fine; float crack = clamp(line * .9 + fineLine * .5, 0., 1.) * (1. - flake);
    float bare = clamp(max(chip, deep), 0., 1.), prim = clamp(flake, 0., 1.) * (1. - bare), run = sFbm(vec3(p.x * 34., p.y * 2.6, p.z * 34.)); float stain = smoothstep(.52, .8, run + (big - .5) * .4 + wear * .06);
    vec3 coat = base.rgb * (.9 + .24 * (big - .3) + .1 * (n1 - .5)); coat = mix(coat, coat * vec3(.82, .58, .36), clamp(stain * .55 + halo * (.35 + .5 * n1), 0., 1.)); coat = mix(coat, vec3(.10, .055, .03), crack * .82);
    vec3 red = vec3(.155, .047, .017) * (.65 + .7 * n1), iron = mix(vec3(.15, .132, .118), vec3(.17, .07, .032), smoothstep(.42, .6, n1 + (n2 - .5) * .5)) * (.7 + .6 * n2);
    s.color = mix(mix(coat, red, prim), iron, bare); s.metal = bare * .55; s.rough = mix(k.y + (n1 - .5) * .22 + stain * .16 + crack * .2, .74, max(prim, bare)); s.height = -(prim * 4.2e-4 + bare * 5.6e-4 + crack * 2.6e-4) + (n1 - .5) * 1.6e-4 + (n2 - .5) * 3e-5;
  } else if (what > 1.5 && what < 2.5) {
    float rust = smoothstep(.46, .86, sFbm(p * 26. + 40.) + hollow * .35 - wear * .3 - e * .12 + (n2 - .5) * .3 + (k.y - .4) * .5), scr = sNoise(vec3(dot(p, vec3(.8, .4, .42)) * 700., p.y * 12., p.z * 14.)) * fine;
    s.color = mix(base.rgb * (.62 + .5 * n1 + e * .35 + wear * .15), vec3(.1, .05, .028) * (.5 + .9 * n2), rust * .86); s.metal = k.x * (1. - rust * .85); s.rough = clamp(mix(k.y + (n1 - .5) * .3 - e * .1 - wear * .08 + scr * .1, .86, rust), .1, 1.); s.height = rust * (n2 - .3) * 2.6e-4 + (n1 - .5) * 1.8e-4 * k.y - scr * 1.2e-5;
  } else if (what > 2.5 && what < 3.5) {
    float tar = clamp(smoothstep(.42, .92, sFbm(p * 19. + 3.) + hollow * .7 - e * .34 - wear * .3 + (n2 - .5) * .25), 0., 1.), green = smoothstep(.62, .86, hollow * .9 + n1 * .5) * .5;
    s.color = mix(base.rgb * (.86 + .28 * n1 + e * .12), vec3(.26, .15, .05) * (.6 + .8 * n1), tar * .7); s.color = mix(s.color, vec3(.09, .17, .12), green * tar); s.metal = k.x * (1. - tar * .35 - green * .4); s.rough = clamp(k.y + tar * .24 + (n1 - .5) * .2 + (n2 - .5) * .1 - wear * .06, .08, 1.); s.height = (n1 - .5) * 5e-5 - tar * (n2 - .5) * 6e-5;
  } else if (what > 3.5) {
    float ring = sNoise(vec3(p.x * 90. + n1 * 3., p.y * 90. + big * 6., p.z * 3.2)), fib = mix(.5, sNoise(vec3(p.x * 620., p.y * 620., p.z * 16.)), fine), split = smoothstep(.7, .8, sNoise(vec3(p.x * 46. + 5., p.y * 46., p.z * 1.7)) + (n1 - .5) * .16);
    vec3 fn = normalize(cross(dFdx(p), dFdy(p)) + 1e-12); float end = smoothstep(.7, .8, abs(fn.z)), rad = length(p.xy + vec2(.031, .047) + (big - .5) * .03), ang = atan(p.y + .047, p.x + .031); ring = mix(ring, .3 + .4 * (.5 + .5 * sin(rad * 620. + n1 * 5.)) * (.6 + .8 * n1), end); split = mix(split, smoothstep(.7, .82, sNoise(vec3(ang * 5., rad * 9., 3.)) + (n1 - .5) * .2) * smoothstep(.02, .05, rad), end); fib = mix(fib, n2, end);
    s.color = base.rgb * (.26 + 1.05 * ring + .5 * (fib - .5) + .5 * (big - .5) + e * .3) * (1. - split * .78); s.color = mix(s.color, vec3(dot(s.color, vec3(.33))) * 1.15, .16 + wear * .3); s.metal = 0.; s.rough = clamp(k.y + (fib - .5) * .2, .3, 1.); s.height = (ring - .5) * 5e-4 + (fib - .5) * 1.2e-4 - split * 1.6e-3;
  } else { s.color = base.rgb * (.86 + .28 * n1 + e * .25); s.metal = k.x; s.rough = clamp(k.y + (n1 - .5) * .24 - wear * .1, .05, 1.); s.height = (n2 - .5) * 5e-5; }
  s.color = mix(s.color, vec3(.052, .040, .028) * (.7 + .6 * n1), grime * .8); s.metal *= 1. - grime * .75; s.rough = mix(s.rough, .9, grime); return s; }`;

// three's shader text changes between releases. A replacement that finds nothing would drop the wear without a word, so it throws.
const swap = (text, list) => list.reduce((t, [from, to]) => { if (!t.includes(from)) throw new Error(`surfaceGLSL: "${from}" is not in the shader of three r${THREE.REVISION}`); return t.replace(from, () => to); }, text);

export function surfaceGLSL({ relief = 1, material = new THREE.MeshPhysicalMaterial() } = {}) {
  const shade = (material.userData.shade = { value: 1 });
  material.onBeforeCompile = (s) => {
    s.uniforms.uShade = shade;
    s.vertexShader = swap(s.vertexShader, [
      ['#include <common>', '#include <common>\nattribute vec3 gp; attribute vec4 base, surf; attribute float edge; varying vec3 vGp; varying vec4 vBase, vSurf; varying float vEdge;'],
      ['#include <begin_vertex>', '#include <begin_vertex>\nvGp = gp; vBase = base; vSurf = surf; vEdge = edge;'],
    ]);
    s.fragmentShader = swap(s.fragmentShader, [
      ['#include <common>', `#include <common>\nuniform float uShade; varying vec3 vGp; varying vec4 vBase, vSurf; varying float vEdge;${SURFACE_GLSL}`],
      ['#include <color_fragment>', 'Surface sf = surfaceAt(vGp, vBase, vSurf, vEdge, length(fwidth(vGp))); diffuseColor.rgb = sf.color;'],
      ['#include <roughnessmap_fragment>', 'float roughnessFactor = sf.rough;'],
      ['#include <metalnessmap_fragment>', 'float metalnessFactor = sf.metal;'],
      ['#include <normal_fragment_maps>', `{ vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition), a = cross(dy, normal), b = cross(normal, dx); float d = dot(dx, a), h = sf.height * ${relief.toFixed(3)}; normal = normalize(abs(d) * normal - sign(d) * (dFdx(h) * a + dFdy(h) * b)); }`],
      ['#include <aomap_fragment>', 'float sAo = mix(1., vBase.w, uShade); reflectedLight.indirectDiffuse *= sAo; reflectedLight.indirectSpecular *= mix(1., clamp(pow(saturate(dot(normal, geometryViewDir)) + sAo, exp2(-16. * material.roughness - 1.)) - 1. + sAo, 0., 1.), .9);'],
    ]);
  };
  material.customProgramCacheKey = () => `surface-${relief}`; return material;
}

// ---------------------------------------------------------------- WebGPURenderer and its WebGL 2 fallback
// Value noise, three octaves of it, and cells: use them for walls and floors too. S: the module three/tsl
export function noiseNodes(S) {
  const { Fn, If, Loop, vec3, float, int, mix, fract, floor, dot, sqrt } = S;
  const hash = Fn(([q]) => { const p = fract(q.mul(0.1031)).toVar(); p.addAssign(dot(p, p.zyx.add(31.32))); return fract(p.x.add(p.y).mul(p.z)); });
  const hash3 = Fn(([q]) => { const p = fract(q.mul(vec3(0.1031, 0.103, 0.0973))).toVar(); p.addAssign(dot(p, p.yxz.add(33.33))); return fract(p.xxy.add(p.yxx).mul(p.zyx)); });
  const noise = Fn(([x]) => { const i = floor(x).toVar(), g = fract(x).toVar(), f = g.mul(g).mul(g.mul(-2).add(3)).toVar(), c = (a, b, d) => hash(i.add(vec3(a, b, d))); return mix(mix(mix(c(0, 0, 0), c(1, 0, 0), f.x), mix(c(0, 1, 0), c(1, 1, 0), f.x), f.y), mix(mix(c(0, 0, 1), c(1, 0, 1), f.x), mix(c(0, 1, 1), c(1, 1, 1), f.x), f.y), f.z); });
  const fbm = Fn(([p]) => noise(p).mul(0.55).add(noise(p.mul(2.03).add(17)).mul(0.28)).add(noise(p.mul(4.1).add(5)).mul(0.17)));
  const cells = Fn(([x, field]) => {
    const i = floor(x).toVar(), f = fract(x).toVar(), c = vec3(0).toVar(), a = float(9).toVar(), b = float(9).toVar();
    Loop({ start: int(0), end: int(27), type: 'int' }, ({ i: q }) => { const g = vec3(float(q.mod(3)), float(q.div(3).mod(3)), float(q.div(9))).sub(1).toVar(), o = g.add(hash3(i.add(g))).sub(f).toVar(), d = dot(o, o).toVar(); If(d.lessThan(a), () => { b.assign(a); a.assign(d); c.assign(x.add(o)); }).ElseIf(d.lessThan(b), () => { b.assign(d); }); });
    return vec3(sqrt(b).sub(sqrt(a)), hash(floor(c.mul(7))), noise(c.mul(field)).mul(0.62).add(noise(c.mul(field).mul(2.7).add(9)).mul(0.38)));
  });
  return { hash, hash3, noise, fbm, cells };
}
// Bump from a height in meters computed in the shader. bumpMap() gives no relief when its height is keyed on a position
export const reliefNode = (S, h) => { const { positionView, normalView } = S, dx = positionView.dFdx(), dy = positionView.dFdy(), a = dy.cross(normalView), b = normalView.cross(dx), d = dx.dot(a); return d.abs().mul(normalView).sub(d.sign().mul(h.dFdx().mul(a).add(h.dFdy().mul(b)))).normalize(); };

export async function surfaceNodes({ relief = 1 } = {}) {
  const S = await import('three/tsl'), { MeshPhysicalNodeMaterial } = await import('three/webgpu'), { Fn, If, attribute, varying, vec3, float, mix, smoothstep, dot, max, clamp } = S, { noise, fbm, cells } = noiseNodes(S);
  const p = varying(attribute('gp', 'vec3')), base = varying(attribute('base', 'vec4')), k = varying(attribute('surf', 'vec4')), edge = varying(attribute('edge', 'float')), px = p.fwidth().length().toVar();
  const shade = S.uniform(1), lerp = (a, b, t) => mix(a, b, t), ss = (a, b, x) => smoothstep(float(a), float(b), x), off = (x) => x.sub(0.5);
  const out = Fn(() => {
    const color = vec3(0).toVar(), metal = float(0).toVar(), rough = float(0.5).toVar(), height = float(0).toVar(), fine = ss(0.0012, 0.004, px).oneMinus().toVar(), big = fbm(p.mul(6)).toVar(), n1 = fbm(p.mul(48)).toVar(), n2 = lerp(0.5, fbm(p.mul(230)), fine).toVar();
    const what = k.z, wear = k.w, hollow = base.w.oneMinus().mul(shade.mul(0.65).add(0.35)).toVar(), e = ss(0, 1, edge).toVar(), grime = clamp(hollow.mul(1.5).add(off(big).mul(0.5)).add(off(n1).mul(0.3)).sub(0.22).sub(max(wear, 0).mul(0.25)), 0, 1).toVar(), rgb = base.xyz;
    If(what.greaterThan(0.5).and(what.lessThan(1.5)), () => {
      const w = p.add(off(vec3(n1, n2, big)).mul(0.012)).toVar(), c = cells(w.mul(vec3(78, 58, 78)), float(0.24)).toVar(), m = cells(w.mul(150).add(7), float(0.1)).toVar();
      const field = c.z.add(wear.mul(0.16)).add(e.mul(0.17)).add(off(m.y).mul(0.05)).add(off(big).mul(0.42)).add(off(n1).mul(0.1)).toVar(), flake = ss(0.84, 0.852, field).toVar(), deep = ss(0.95, 0.965, field.add(off(n1).mul(0.12)));
      const spot = m.z.add(off(big).mul(0.42)).add(wear.mul(0.1)).toVar(), speck = ss(0.75, 0.78, spot.add(e.mul(0.08))), halo = ss(-0.16, 0, field.sub(0.84)).mul(0.8).add(ss(0.66, 0.77, spot).mul(0.35)); flake.assign(max(flake, speck));
      const chip = ss(0.62, 0.66, e.mul(0.5).add(m.z.mul(0.62)).add(wear.mul(0.1)).add(off(n2).mul(0.22))).mul(ss(0.05, 0.3, e.add(flake.mul(0.4)))), open = ss(0.36, 0.6, c.z.add(wear.mul(0.12)).add(off(n1).mul(0.6)));
      const line = smoothstep(float(0), px.mul(14).add(0.028), c.x).oneMinus().mul(open).mul(ss(0.0008, 0.003, px).mul(-0.5).add(1)), fineLine = ss(0, 0.05, m.x).oneMinus().mul(ss(0.62, 0.8, n1.add(wear.mul(0.1)))).mul(fine), crack = clamp(line.mul(0.9).add(fineLine.mul(0.5)), 0, 1).mul(flake.oneMinus()).toVar();
      const bare = clamp(max(chip, deep), 0, 1).toVar(), prim = flake.mul(bare.oneMinus()).toVar(), run = fbm(p.mul(vec3(34, 2.6, 34))), stain = ss(0.52, 0.8, run.add(off(big).mul(0.4)).add(wear.mul(0.06))).toVar();
      let coat = rgb.mul(big.sub(0.3).mul(0.24).add(0.9).add(off(n1).mul(0.1))); coat = mix(coat, coat.mul(vec3(0.82, 0.58, 0.36)), clamp(stain.mul(0.55).add(halo.mul(n1.mul(0.5).add(0.35))), 0, 1)); coat = mix(coat, vec3(0.1, 0.055, 0.03), crack.mul(0.82));
      const red = vec3(0.155, 0.047, 0.017).mul(n1.mul(0.7).add(0.65)), iron = mix(vec3(0.15, 0.132, 0.118), vec3(0.17, 0.07, 0.032), ss(0.42, 0.6, n1.add(off(n2).mul(0.5)))).mul(n2.mul(0.6).add(0.7));
      color.assign(mix(mix(coat, red, prim), iron, bare)); metal.assign(bare.mul(0.55)); rough.assign(mix(k.y.add(off(n1).mul(0.22)).add(stain.mul(0.16)).add(crack.mul(0.2)), 0.74, max(prim, bare)));
      height.assign(prim.mul(4.2e-4).add(bare.mul(5.6e-4)).add(crack.mul(2.6e-4)).negate().add(off(n1).mul(1.6e-4)).add(off(n2).mul(3e-5)));
    }).ElseIf(what.greaterThan(1.5).and(what.lessThan(2.5)), () => {
      const rust = ss(0.46, 0.86, fbm(p.mul(26).add(40)).add(hollow.mul(0.35)).sub(wear.mul(0.3)).sub(e.mul(0.12)).add(off(n2).mul(0.3)).add(k.y.sub(0.4).mul(0.5))).toVar(), scr = noise(vec3(dot(p, vec3(0.8, 0.4, 0.42)).mul(700), p.y.mul(12), p.z.mul(14))).mul(fine).toVar();
      color.assign(mix(rgb.mul(n1.mul(0.5).add(0.62).add(e.mul(0.35)).add(wear.mul(0.15))), vec3(0.1, 0.05, 0.028).mul(n2.mul(0.9).add(0.5)), rust.mul(0.86))); metal.assign(k.x.mul(rust.mul(-0.85).add(1)));
      rough.assign(clamp(mix(k.y.add(off(n1).mul(0.3)).sub(e.mul(0.1)).sub(wear.mul(0.08)).add(scr.mul(0.1)), 0.86, rust), 0.1, 1)); height.assign(rust.mul(n2.sub(0.3)).mul(2.6e-4).add(off(n1).mul(1.8e-4).mul(k.y)).sub(scr.mul(1.2e-5)));
    }).ElseIf(what.greaterThan(2.5).and(what.lessThan(3.5)), () => {
      const tar = ss(0.42, 0.92, fbm(p.mul(19).add(3)).add(hollow.mul(0.7)).sub(e.mul(0.34)).sub(wear.mul(0.3)).add(off(n2).mul(0.25))).toVar(), green = ss(0.62, 0.86, hollow.mul(0.9).add(n1.mul(0.5))).mul(0.5).toVar();
      color.assign(mix(mix(rgb.mul(n1.mul(0.28).add(0.86).add(e.mul(0.12))), vec3(0.26, 0.15, 0.05).mul(n1.mul(0.8).add(0.6)), tar.mul(0.7)), vec3(0.09, 0.17, 0.12), green.mul(tar)));
      metal.assign(k.x.mul(float(1).sub(tar.mul(0.35)).sub(green.mul(0.4)))); rough.assign(clamp(k.y.add(tar.mul(0.24)).add(off(n1).mul(0.2)).add(off(n2).mul(0.1)).sub(wear.mul(0.06)), 0.08, 1)); height.assign(off(n1).mul(5e-5).sub(tar.mul(off(n2)).mul(6e-5)));
    }).ElseIf(what.greaterThan(3.5), () => {
      const ring = noise(vec3(p.x.mul(90).add(n1.mul(3)), p.y.mul(90).add(big.mul(6)), p.z.mul(3.2))).toVar(), fib = lerp(0.5, noise(vec3(p.x.mul(620), p.y.mul(620), p.z.mul(16))), fine).toVar(), split = ss(0.7, 0.8, noise(vec3(p.x.mul(46).add(5), p.y.mul(46), p.z.mul(1.7))).add(off(n1).mul(0.16))).toVar();
      const fn = p.dFdx().cross(p.dFdy()).add(1e-12).normalize(), end = ss(0.7, 0.8, fn.z.abs()).toVar(), rad = S.length(p.xy.add(S.vec2(0.031, 0.047)).add(off(big).mul(0.03))).toVar(), ang = S.atan(p.y.add(0.047), p.x.add(0.031)); // end grain: growth rings and radial cracks where the face looks along the grain
      ring.assign(mix(ring, S.sin(rad.mul(620).add(n1.mul(5))).mul(0.5).add(0.5).mul(0.4).mul(n1.mul(0.8).add(0.6)).add(0.3), end)); split.assign(mix(split, ss(0.7, 0.82, noise(vec3(ang.mul(5), rad.mul(9), 3)).add(off(n1).mul(0.2))).mul(ss(0.02, 0.05, rad)), end)); fib.assign(mix(fib, n2, end));
      const c = rgb.mul(ring.mul(1.05).add(0.26).add(off(fib).mul(0.5)).add(off(big).mul(0.5)).add(e.mul(0.3))).mul(split.mul(-0.78).add(1)).toVar(); color.assign(mix(c, vec3(dot(c, vec3(0.33))).mul(1.15), wear.mul(0.3).add(0.16)));
      rough.assign(clamp(k.y.add(off(fib).mul(0.2)), 0.3, 1)); height.assign(off(ring).mul(5e-4).add(off(fib).mul(1.2e-4)).sub(split.mul(1.6e-3)));
    }).Else(() => { color.assign(rgb.mul(n1.mul(0.28).add(0.86).add(e.mul(0.25)))); metal.assign(k.x); rough.assign(clamp(k.y.add(off(n1).mul(0.24)).sub(wear.mul(0.1)), 0.05, 1)); height.assign(off(n2).mul(5e-5)); });
    color.assign(mix(color, vec3(0.052, 0.04, 0.028).mul(n1.mul(0.6).add(0.7)), grime.mul(0.8))); metal.mulAssign(grime.mul(-0.75).add(1)); rough.assign(mix(rough, 0.9, grime));
    return S.mat3(color, vec3(metal, rough, height), vec3(0));
  })().toVar();
  const c = out.element(0), q = out.element(1), h = q.z.mul(relief), m = new MeshPhysicalNodeMaterial();
  m.normalNode = reliefNode(S, h); m.colorNode = c; m.metalnessNode = q.x; m.roughnessNode = q.y; m.aoNode = mix(float(1), base.w, shade); m.userData.shade = shade; return m;
}
