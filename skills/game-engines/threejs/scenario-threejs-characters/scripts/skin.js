// skin.js: skin that lets light in, for WebGPURenderer and its WebGL 2 fallback. It needs PeopleStage (people_stage.js), which blurs the light that entered. Meters.
// Methods: separable subsurface scattering (Jimenez and others, public papers); the split of light and color was read in Human Lab (ndr3svt, Apache 2.0) and written again here.
import * as THREE from 'three/webgpu';
import * as T from 'three/tsl';

const { float, vec2, vec3, vec4, mix, dot, texture, uv, uniform, property, mrt, output, normalView, positionView, dFdx, dFdy, max } = T;

// Distance from the camera to the face. Depth is stored relative to it: a half float moves in steps of 1 mm at 1 m, seen as rings in the shade
// The render group matters: in a group of its own, a mesh that does not move keeps the old value when the camera does, and turns black or flickers
export const focus = uniform(1).setGroup(T.renderGroup);

const skinLight = property('vec4', 'skinLightOut'),
  skinColor = property('vec4', 'skinColorOut');

// See-through layers (lashes, fine hair, tears) must hide the light of the skin behind them in proportion to their opacity
export const veil = (material) => {
  material.mrtNode = mrt({ skinAlbedo: vec4(0, 0, 0, output.a), skinLight: vec4(0) });
  return material;
};

class SkinLighting extends THREE.PhysicalLightingModel {
  constructor(skin) {
    super();
    this.skin = skin;
  }
  direct({ lightDirection, lightColor, reflectedLight }) {
    const received = dot(normalView, lightDirection).clamp().mul(lightColor).toVar(); // the shadow is already in lightColor
    reflectedLight.directDiffuse.addAssign(received.mul(T.diffuseColor.rgb).mul(1 / Math.PI));
    // two shines, a broad one and a tight one: one alone looks like plastic or like powder
    const lobe = (k) => T.BRDF_GGX({ lightDirection, f0: vec3(0.028), f90: float(1), roughness: T.roughness.mul(k).clamp(0.16, 1) });
    reflectedLight.directSpecular.addAssign(received.mul(mix(lobe(1.12), lobe(0.66), 0.32)).mul(this.skin.shine));
  }
  finish({ context }) {
    const { reflectedLight: light, outgoingLight } = context,
      halfColor = T.diffuseColor.rgb.max(0.002).sqrt();
    let inside = light.directDiffuse.add(light.indirectDiffuse);
    if (this.skin.glow) inside = inside.add(this.skin.glow.mul(halfColor)); // dark skin lets less through
    // half of the color before the blur, half after: pores and freckles stay sharp while the light spreads
    skinLight.assign(vec4(inside.div(halfColor).clamp(0, 8), positionView.z.negate().sub(focus)));
    skinColor.assign(vec4(halfColor, 1));
    outgoingLight.assign(light.directSpecular.add(light.indirectSpecular.mul(this.skin.cavity).mul(0.8)).clamp(0, 8));
  }
}

export class SkinMaterial extends THREE.MeshPhysicalNodeMaterial {
  constructor(skin) {
    super();
    this.skin = skin;
    this.specularIntensity = 0.7;
    this.mrtNode = mrt({ skinLight, skinAlbedo: skinColor });
  }
  setupLightingModel() {
    return new SkinLighting(this.skin);
  }
}

// Pores and fine creases as a tiling relief, drawn once: a pit in each cell, a crease along each border. rg: normal, b: how open
export function poreMap(size = 512, cells = 34, seed = 7) {
  let s = seed;
  const random = () => (s = (s * 16807) % 2147483647) / 2147483647,
    points = Array.from({ length: cells * cells }, () => [random(), random(), 0.55 + random() * 0.45]),
    height = new Float32Array(size * size);
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const u = (x / size) * cells,
        v = (y / size) * cells,
        i = Math.floor(u),
        j = Math.floor(v);
      let nearest = 9,
        second = 9,
        depth = 1;
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) {
          const p = points[((j + dy + cells) % cells) * cells + ((i + dx + cells) % cells)],
            d = Math.hypot(i + dx + p[0] - u, j + dy + p[1] - v);
          if (d < nearest) {
            second = nearest;
            nearest = d;
            depth = p[2];
          } else if (d < second) second = d;
        }
      height[y * size + x] = -Math.exp(-nearest * nearest * 26) * depth * 0.9 - Math.exp(-((second - nearest) ** 2) * 60) * 0.45;
    }
  const data = new Uint8Array(size * size * 4),
    at = (x, y) => height[((y + size) % size) * size + ((x + size) % size)];
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const k = (y * size + x) * 4,
        gx = (at(x - 1, y) - at(x + 1, y)) * 1.6,
        gy = (at(x, y - 1) - at(x, y + 1)) * 1.6,
        l = Math.hypot(gx, gy, 1);
      data[k] = ((gx / l) * 0.5 + 0.5) * 255;
      data[k + 1] = ((gy / l) * 0.5 + 0.5) * 255;
      data[k + 2] = Math.max(0, Math.min(255, 255 + at(x, y) * 160));
      data[k + 3] = 255;
    }
  const map = new THREE.DataTexture(data, size, size);
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.generateMipmaps = true;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.magFilter = THREE.LinearFilter;
  map.anisotropy = 8;
  map.needsUpdate = true;
  return map;
}

let pores;
// source: the MeshStandardMaterial of the loaded file. options: { pores: repeats over the UV square, pore: strength, relief: of the file's normal map, floor and rougher: roughness, shine, tint: Color, glow: glowOf() }
export function skinFrom(source, { pores: repeats = 30, pore = 0.16, relief = 1, floor = 0.42, rougher = 0.04, shine = 1, tint, glow } = {}) {
  pores ??= poreMap();
  const strength = uniform(pore),
    place = uv().mul(repeats),
    coarse = texture(pores, place),
    fine = texture(pores, place.mul(2.7).add(0.37)),
    open = coarse.z.mul(0.6).add(0.4),
    m = new SkinMaterial({ shine: uniform(shine), cavity: mix(float(1), open, strength.min(1)), glow });
  m.name = source.name + ' skin';
  m.map = source.map;
  m.color.copy(source.color);
  m.metalness = 0;
  m.side = source.side;
  m.normalScale.copy(source.normalScale);
  const signed = (t) => t.xy.mul(2).sub(1),
    large = source.normalMap ? signed(texture(source.normalMap, uv(source.normalMap.channel || 0))) : vec2(0),
    small = signed(coarse).mul(0.65).add(signed(fine).mul(0.35)).mul(strength),
    slope = large.mul(relief).add(small);
  m.normalNode = T.normalMap(vec3(slope.mul(0.5).add(0.5), float(1).sub(dot(slope, slope).min(0.9)).sqrt().mul(0.5).add(0.5)));
  // relief finer than a pixel becomes roughness, so the shine does not sparkle when she moves
  const turnX = dFdx(normalView),
    turnY = dFdy(normalView),
    lost = turnX.dot(turnX).add(turnY.dot(turnY)).mul(0.22).min(0.16),
    base = source.roughnessMap ? texture(source.roughnessMap, uv()).g.mul(source.roughness) : float(source.roughness),
    rough = max(base.add(rougher), floor).add(coarse.z.oneMinus().mul(0.12).mul(strength));
  m.roughnessNode = rough.pow(4).add(lost).pow(0.25).clamp(0.2, 1);
  if (tint) m.colorNode = vec4(uniform(source.color).mul(uniform(tint)), source.opacity).mul(source.map ? texture(source.map, uv()) : 1);
  return m;
}

// Light that crosses thin parts (ears, nostrils, fingers), red furthest. Needs thickness() on the geometry. It ignores the shadow map on purpose: a shaded ear is the one that glows
export function glowOf(lights, strength = 0.5) {
  const centimeters = T.attribute('depthUnder', 'float').mul(100),
    place = (o) => uniform(new THREE.Vector3()).onRenderUpdate((_, self) => void o.getWorldPosition(self.value));
  let sum = vec3(0);
  for (const light of lights) {
    const color = uniform(new THREE.Color()).onRenderUpdate((_, self) => void self.value.copy(light.color).multiplyScalar(light.intensity)),
      far = light.isDirectionalLight,
      toLight = far ? place(light).sub(place(light.target)) : place(light).sub(T.positionWorld),
      received = far ? color : color.div(dot(toLight, toLight));
    sum = sum.add(received.mul(dot(T.normalWorld, toLight.normalize()).negate().mul(0.7).add(0.3).clamp()));
  }
  return sum
    .mul(T.exp(centimeters.mul(vec3(-1.5, -5.2, -8.5))))
    .mul(vec3(1, 0.55, 0.4))
    .mul(strength / Math.PI);
}

// How deep the body is under each vertex, along the inward normal. Once for each mesh, on the processor: 0.1 to 0.5 s for a head. deepest: meters. scale: world scale of the mesh, for a file in centimeters. Writes the attribute depthUnder
export function thickness(geometry, deepest = 0.03, scale = 1) {
  const max = deepest / scale,
    position = geometry.attributes.position,
    normal = geometry.attributes.normal,
    count = position.count,
    index = geometry.index ? geometry.index.array : Uint32Array.from({ length: count }, (_, i) => i), // a file may come without an index
    cell = max / 5,
    box = new THREE.Box3().setFromBufferAttribute(position),
    low = box.min,
    grid = new Map(),
    key = (x, y, z) => x + 4096 * (y + 4096 * z),
    slot = (value, axis) => Math.floor((value - low.getComponent(axis)) / cell) + 1,
    corners = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()],
    corner = (f) => corners.forEach((c, i) => c.fromBufferAttribute(position, index[f * 3 + i]));
  for (let f = 0; f < index.length / 3; f++) {
    corner(f);
    const from = [0, 1, 2].map((a) => slot(Math.min(...corners.map((c) => c.getComponent(a))), a)),
      to = [0, 1, 2].map((a) => slot(Math.max(...corners.map((c) => c.getComponent(a))), a));
    for (let x = from[0]; x <= to[0]; x++)
      for (let y = from[1]; y <= to[1]; y++)
        for (let z = from[2]; z <= to[2]; z++) {
          const k = key(x, y, z);
          if (!grid.has(k)) grid.set(k, []);
          grid.get(k).push(f);
        }
  }
  const ray = new THREE.Ray(),
    at = new THREE.Vector3(),
    hit = new THREE.Vector3();
  // nearest surface along the ray, between near and far
  const reach = (near, far, step, any) => {
    let best = far,
      last = -1;
    for (let d = near; d < best; d += step) {
      ray.at(d, at);
      const k = key(slot(at.x, 0), slot(at.y, 1), slot(at.z, 2));
      if (k === last) continue;
      last = k;
      for (const f of grid.get(k) || []) {
        corner(f);
        if (!ray.intersectTriangle(...corners, false, hit)) continue;
        if (any) return 0;
        const d2 = hit.distanceTo(ray.origin);
        if (d2 < best && d2 > max * 0.008) best = d2;
      }
    }
    return best;
  };
  const around = Array.from({ length: 14 }, (_, i) => {
      const y = 1 - (i + 0.5) / 7,
        r = Math.sqrt(1 - y * y);
      return new THREE.Vector3(Math.cos(i * 2.4) * r, y, Math.sin(i * 2.4) * r);
    }),
    inward = new THREE.Vector3(),
    exit = new THREE.Vector3();
  let depth = new Float32Array(count);
  for (let i = 0; i < count; i++) {
    inward.fromBufferAttribute(normal, i).normalize().negate();
    ray.direction.copy(inward);
    ray.origin.fromBufferAttribute(position, i).addScaledVector(inward, max * 0.01);
    let d = reach(0, max, cell * 0.5, false);
    if (d < max * 0.6) {
      // the inside of the mouth is behind a thin cheek too, but no light comes from there: the far side must see the outside
      ray.at(d + max * 0.03, exit);
      let free = 0,
        all = 0;
      for (const way of around) {
        if (way.dot(inward) < 0.1) continue;
        all++;
        ray.origin.copy(exit);
        ray.direction.copy(way);
        if (reach(cell * 0.6, 0.16 / scale, cell * 0.7, true)) free++;
      }
      if (free < all * 0.4) d = max;
    }
    depth[i] = d * scale;
  }
  for (let round = 0; round < 2; round++) {
    // smoothed over neighbors
    const sum = new Float32Array(count),
      n = new Float32Array(count);
    for (let f = 0; f < index.length; f += 3) {
      const mean = (depth[index[f]] + depth[index[f + 1]] + depth[index[f + 2]]) / 3;
      for (let c = 0; c < 3; c++) {
        sum[index[f + c]] += mean;
        n[index[f + c]]++;
      }
    }
    depth = depth.map((d, i) => (n[i] ? d * 0.4 + (sum[i] / n[i]) * 0.6 : d));
  }
  geometry.setAttribute('depthUnder', new THREE.BufferAttribute(depth, 1));
  return depth;
}
