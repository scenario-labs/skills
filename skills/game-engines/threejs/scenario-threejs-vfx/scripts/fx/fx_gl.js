// fx_gl.js: the same effects for WebGLRenderer and GLSL. Sheets, projectile, half-size pass with its join, shockwaves.
import * as THREE from 'three';

export const clock = { value: 0 }; // one shared uniform object: set clock.value once per frame
// On ShaderMaterial with WebGLRenderer, premultipliedAlpha: true does give ONE, ONE_MINUS_SRC_ALPHA. On node materials it does not: use CustomBlending there
const fx = (o) =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    depthTest: false,
    side: THREE.DoubleSide,
    premultipliedAlpha: true,
    blending: THREE.NormalBlending,
    ...o,
  });
const NOISE = `uniform sampler2D noise;`,
  FIRE = `
vec3 fire(float h) { vec3 c = mix(vec3(0.), vec3(.10, .008, .001), smoothstep(0., .18, h)); c = mix(c, vec3(.95, .11, .008), smoothstep(.14, .40, h)); c = mix(c, vec3(2.9, .80, .06), smoothstep(.36, .64, h)); c = mix(c, vec3(5.2, 2.7, .5), smoothstep(.62, .88, h)); return mix(c, vec3(9., 7., 4.), smoothstep(.88, 1.15, h)); }`,
  SOFT = `uniform sampler2D depth; uniform vec2 nearFar; varying float vZ;
float viewZ(vec2 uv) { float d = texture2D(depth, uv).r; return nearFar.x * nearFar.y / ((nearFar.y - nearFar.x) * d - nearFar.y); }
float soft(float meters, vec2 uv) { return smoothstep(0., meters, vZ - viewZ(uv)); }`;
const quad = () => {
  const g = new THREE.InstancedBufferGeometry(),
    p = new THREE.PlaneGeometry(2, 2);
  g.index = p.index;
  g.setAttribute('position', p.attributes.position);
  return g;
};
function slots(g, names, max) {
  const stride = names.length * 4,
    data = new Float32Array(max * stride).fill(-1e6),
    b = new THREE.InstancedInterleavedBuffer(data, stride);
  b.setUsage(THREE.DynamicDrawUsage);
  names.forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(b, 4, i * 4)));
  g.instanceCount = max;
  let head = 0;
  return (...v) => {
    data.set(v, head * stride);
    b.addUpdateRange(head * stride, stride);
    b.needsUpdate = true;
    head = (head + 1) % max;
  };
}

export function createSheetGL(
  scene,
  { map, info, noise, pipe, sun = new THREE.Color(1, 1, 1), sky = new THREE.Color(0.3, 0.35, 0.45), max = 128, order = 10, fade = 0.5 },
) {
  map.colorSpace = THREE.NoColorSpace;
  const g = quad(),
    write = slots(g, ['fxA', 'fxB', 'fxC', 'fxD', 'fxE'], max),
    stands = info.stands === 'bottom edge';
  const m = fx({
    defines: {
      COLS: info.cols + '.',
      ROWS: info.rows + '.',
      FRAMES: info.frames + '.',
      TALL: (info.frame[1] / info.frame[0]).toFixed(4),
      FADE: fade.toFixed(3),
      ...(stands && { STANDS: 1 }),
      ...(info.loop && { LOOP: 1 }),
    },
    uniforms: { map: { value: map }, noise: { value: noise }, time: clock, sun: { value: sun }, sky: { value: sky }, ...pipe.depthUniforms },
    vertexShader: `attribute vec4 fxA, fxB, fxC, fxD, fxE; uniform float time; varying vec2 vUv; varying vec4 vU, vE; varying vec2 vAge; varying float vZ;
void main() { float age = time - fxA.w, u = age / fxB.w, live = step(0., u) * step(u, .9999); vec2 p = position.xy; vUv = p * .5 + .5; vU = vec4(u, fxC.w, fxD.x, fxD.w); vE = fxE; vAge = vec2(age, fxB.w - age);
  float travel = fxD.y > .001 ? (1. - exp(-fxD.y * age)) / fxD.y : age, size = mix(fxC.x, fxC.y, log(clamp(u, 0., 1.) * 30. + 1.) / log(31.)) * live, c = cos(fxC.z), s = sin(fxC.z);
  vec3 at = fxA.xyz + fxB.xyz * travel + vec3(0., fxD.z * age, 0.), right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
  #ifdef STANDS
  up = vec3(0., 1., 0.); p.y += 1.;
  #endif
  vec2 q = vec2(p.x * c - p.y * s, p.x * s + p.y * c) * vec2(1., TALL) * size; vec4 v = viewMatrix * vec4(at + right * q.x + up * q.y, 1.); vZ = v.z; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `uniform sampler2D map; uniform float time; uniform vec3 sun, sky; uniform vec2 fxSize; varying vec2 vUv; varying vec4 vU, vE; varying vec2 vAge; ${NOISE}${FIRE}${SOFT}
vec4 cell(float f, vec2 uv) { return texture2D(map, vec2((mod(f, COLS) + clamp(uv.x, .004, .996)) / COLS, 1. - (floor(f / COLS) + clamp(1. - uv.y, .004, .996)) / ROWS)); }
void main() { float t = clamp(vU.x, 0., 1.); vec2 uv = vUv; if (fract(vU.y * 13.7) > .5) uv.x = 1. - uv.x; vec4 w = texture2D(noise, vUv * vec2(1.1, 1.1 * TALL) + vec2(vU.y * 5.3, -time * .12)); uv += (w.br - .5) * vec2(.07, -.07);
  #ifdef LOOP
  float f = mod(time * 30. + vU.y * FRAMES * 7., FRAMES); vec4 x = mix(cell(floor(f), uv), cell(mod(floor(f) + 1., FRAMES), uv), fract(f)); float life = smoothstep(0., .15, vAge.x) * smoothstep(0., .25, vAge.y), drift = .55;
  #else
  float f = t * (FRAMES - 1.); vec4 x = mix(cell(floor(f), uv), cell(min(floor(f) + 1., FRAMES - 1.), uv), fract(f)); float life = smoothstep(1., .85, t), drift = .06;
  #endif
  vec4 n = texture2D(noise, vUv * vec2(.55, .55 * TALL) + vec2(vU.y, vU.y * 3.1 - time * drift)); float grain = n.b * .6 + n.r * .4;
  float a = smoothstep(.03, .62, x.r - (1. - grain) * (1. - x.r) * .75) * (x.r * .35 + .65) * vE.w * life * soft(FADE, gl_FragCoord.xy / fxSize), heat = x.b * vU.z * (grain * 1.1 + .42);
  vec3 lit = vE.rgb * (sun * pow(max(x.g * (grain * .55 + .72), 0.), 1.2) + sky * (x.g * .5 + .5)) * smoothstep(.45, .12, heat); gl_FragColor = vec4((lit * vU.w + fire(heat)) * a, a * vU.w); }`,
  });
  const mesh = new THREE.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  return {
    mesh,
    spawn: ({
      at,
      vel = [0, 0, 0],
      now = clock.value,
      delay = 0,
      life = 1,
      size = [0.5, 1.5],
      turn = 0,
      seed = Math.random(),
      heat = 1,
      drag = 3,
      rise = 0,
      cover = 1,
      tint = [1, 1, 1],
      opacity = 1,
    }) => write(at.x, at.y, at.z, now + delay, ...vel, life, size[0], size[1], turn, seed, heat, drag, rise, cover, ...tint, opacity),
  };
}

export function createCometsGL(scene, { noise, pipe, max = 16, order = 12, cover = 0.35 }) {
  const g = quad(),
    write = slots(g, ['fxA', 'fxB', 'fxC'], max),
    m = fx({
      defines: { COVER: cover.toFixed(3) },
      uniforms: { noise: { value: noise }, time: clock, ...pipe.depthUniforms },
      vertexShader: `attribute vec4 fxA, fxB, fxC; uniform float time; varying vec4 vP; varying vec4 vR; varying float vZ; vec3 at(float t) { return (viewMatrix * vec4(fxA.xyz + fxB.xyz * t - vec3(0., .5 * fxC.z * t * t, 0.), 1.)).xyz; }
void main() { float age = time - fxA.w, fl = fxB.w, t1 = clamp(age, 0., fl), t0 = clamp(age - fxC.y, 0., fl), R = fxC.x * smoothstep(-.001, .05, age); vec3 H = at(t1), E = at(t0), M = at((t0 + t1) * .5); vec2 d = H.xy - E.xy; float L = length(d); vec2 dir = (d + vec2(1e-5, 0.)) / max(L, 1e-5), side = vec2(-dir.y, dir.x);
  float bend = dot(M.xy - (H.xy + E.xy) * .5, side), x = mix(-L - R, R * 1.15, position.x * .5 + .5), y = position.y * (R * 1.5 + abs(bend)); vP = vec4(x, y, L, bend); vR = vec4(R, fxC.w, length(fxB.xyz) * .35, 0.); vec4 v = vec4(H.xy + dir * x + side * y, mix(E.z, H.z, clamp(x / max(L, .001) + 1., 0., 1.)), 1.); v.xyz *= step(0., age) * step(age, fl + fxC.y); vZ = v.z; gl_Position = projectionMatrix * v; }`,
      fragmentShader: `uniform float time; uniform vec2 fxSize; varying vec4 vP, vR; ${NOISE}${FIRE}${SOFT}
void main() { float L = vP.z, R = vR.x, s = clamp(-vP.x / max(L, .001), 0., 1.), mid = vP.w * 4. * s * (1. - s), back = vP.x - time * vR.z; vec4 n = texture2D(noise, vec2(back * .22, vP.y * .42) + vR.y), k = texture2D(noise, vec2(back * .6, vP.y * .9) + vR.y * 2.3);
  float w = ((n.r - .5) * 1.5 + (k.b - .5) * .7) * (smoothstep(0., .35, s) * .9 + .18) * R, d = length(vec2(max(vP.x, min(vP.x + L, 0.)), vP.y - mid + w)), f = 1. - d / (R * mix(1., .16, pow(s, .55))), a = smoothstep(0., .28, f - k.g * s * .55) * soft(.12, gl_FragCoord.xy / fxSize);
  gl_FragColor = vec4(fire(smoothstep(-.1, .75, f) * mix(1.12, .42, sqrt(s)) - (1. - n.b) * s * .25) * a, a * COVER); }`,
    });
  const mesh = new THREE.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  return {
    mesh,
    spawn: ({ from, vel, flight, radius = 0.22, tail = 0.16, gravity = 0, seed = Math.random(), now = clock.value }) =>
      write(from.x, from.y, from.z, now, vel.x, vel.y, vel.z, flight, radius, tail, gravity, seed),
  };
}

// main picture with its depth, effects at half size against that depth, then one full-screen draw: waves, join, tone curve
export function createFxPipelineGL(renderer, scene, camera, { scale = 0.5, waves = 12 } = {}) {
  const size = renderer.getDrawingBufferSize(new THREE.Vector2()),
    half = size.clone().multiplyScalar(scale).floor(),
    heavy = new THREE.Scene(),
    main = new THREE.WebGLRenderTarget(size.x, size.y, {
      type: THREE.HalfFloatType,
      samples: 4,
      depthTexture: new THREE.DepthTexture(size.x, size.y),
    }),
    small = new THREE.WebGLRenderTarget(half.x, half.y, { type: THREE.HalfFloatType, depthBuffer: false });
  const nearFar = { value: new THREE.Vector2(camera.near, camera.far) },
    depthUniforms = { depth: { value: main.depthTexture }, nearFar, fxSize: { value: half } },
    data = Array.from({ length: waves * 2 }, () => new THREE.Vector4()),
    list = [],
    v = new THREE.Vector3();
  const m = new THREE.ShaderMaterial({
    depthTest: false,
    depthWrite: false,
    defines: { WAVES: waves },
    uniforms: {
      color: { value: main.texture },
      puffs: { value: small.texture },
      depth: depthUniforms.depth,
      nearFar,
      lo: { value: half },
      wave: { value: data },
      living: { value: 0 },
      inv: { value: new THREE.Matrix4() },
      aspect: { value: 1 },
    },
    vertexShader: `varying vec2 vUv; void main() { vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`,
    fragmentShader: `uniform sampler2D color, puffs, depth; uniform vec2 nearFar, lo; uniform vec4 wave[WAVES * 2]; uniform int living; uniform mat4 inv; uniform float aspect; varying vec2 vUv;
float viewZ(vec2 uv) { float d = texture2D(depth, uv).r; return nearFar.x * nearFar.y / ((nearFar.y - nearFar.x) * d - nearFar.y); }
vec4 join(vec2 at) { vec2 p = at * lo - .5, b = floor(p), f = p - b; float z0 = viewZ(at), w = 0.; vec4 s = vec4(0.); for (int i = 0; i < 4; i++) { vec2 o = vec2(i & 1, i >> 1), u = (b + o + .5) / lo; float k = (mix(1. - f.x, f.x, o.x) * mix(1. - f.y, f.y, o.y) + .001) / (abs(viewZ(u) - z0) + .02); s += texture2D(puffs, u) * k; w += k; } return s / w; }
void main() { vec3 sum = vec3(0.); if (living > 0) { vec4 r = inv * vec4(vUv * 2. - 1., 1., 1.); vec3 ray = normalize(r.xyz / r.w); float z = viewZ(vUv);
    for (int i = 0; i < living; i++) { vec4 a = wave[i * 2], b = wave[i * 2 + 1]; float along = dot(a.xyz, ray); vec3 o = ray * along - a.xyz; float d = length(o), x = (d - a.w) / b.x, ring = exp(-x * x * 4.) * b.y * smoothstep(-.4, .4, a.z - z) * step(0., along); sum += vec3(normalize(o.xy + 1e-5) * vec2(1. / aspect, 1.) * -ring, ring); } }
  vec2 at = clamp(vUv + sum.xy, .001, .999); vec3 c = texture2D(color, at).rgb; if (sum.z > .0005) { c.r = texture2D(color, clamp(vUv + sum.xy * 1.12, .001, .999)).r; c.b = texture2D(color, clamp(vUv + sum.xy * .88, .001, .999)).b; c += sum.z * (c + .25) * 9.; }
  vec4 q = join(at); gl_FragColor = vec4(c * (1. - q.a) + q.rgb, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
  });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m),
    flat = new THREE.Scene();
  screen.frustumCulled = false;
  flat.add(screen);
  const eye = new THREE.Camera(),
    clear = new THREE.Color();
  return {
    heavy,
    depthUniforms,
    fire: ({ at, radius = 2, life = 0.4, width = 0.3, strength = 0.02, now = clock.value }) => {
      list.push({ at: at.clone(), radius, life, width, strength, t: now });
      if (list.length > 64) list.shift();
    },
    resize() {
      renderer.getDrawingBufferSize(size);
      half.copy(size).multiplyScalar(scale).floor();
      main.setSize(size.x, size.y);
      small.setSize(half.x, half.y);
    }, // after renderer.setSize()
    render() {
      let n = 0;
      camera.updateWorldMatrix(true, false); // else the waves follow the camera one frame late
      nearFar.value.set(camera.near, camera.far);
      for (const w of list) {
        const u = (clock.value - w.t) / w.life;
        if (u < 0 || u > 1 || n >= waves) continue;
        v.copy(w.at).applyMatrix4(camera.matrixWorldInverse);
        data[n * 2].set(v.x, v.y, v.z, w.radius * (1 - (1 - u) ** 3));
        data[n * 2 + 1].set(w.width * (0.35 + 0.65 * u), w.strength * (1 - u) ** 1.5, 0, 0);
        n++;
      }
      m.uniforms.living.value = n;
      m.uniforms.inv.value.copy(camera.projectionMatrixInverse);
      m.uniforms.aspect.value = camera.aspect;
      renderer.setRenderTarget(main);
      renderer.render(scene, camera);
      const was = renderer.getClearAlpha();
      renderer.getClearColor(clear);
      renderer.setClearColor(0, 0);
      renderer.setRenderTarget(small);
      renderer.clear();
      renderer.render(heavy, camera);
      renderer.setClearColor(clear, was);
      renderer.setRenderTarget(null);
      renderer.render(flat, eye);
    },
  };
}
