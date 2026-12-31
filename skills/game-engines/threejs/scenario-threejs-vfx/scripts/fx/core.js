// core.js: what every effect shares. One clock, one depth node, one blend state, one fire ramp.
import * as T from 'three/webgpu';
import {
  Fn, uniform, vec3, vec4, mix, smoothstep, max, screenUV, positionView, cameraNear, cameraFar, perspectiveDepthToViewZ, viewportDepthTexture,
  renderGroup,
} from 'three/tsl';
export { fxNoise } from './noise.js';

export const fxTime = uniform(0).setGroup(renderGroup); // seconds. renderGroup: written once per pass, not once per mesh. Everything is a function of it: any moment can be redrawn
export const fxCount = uniform(0).setGroup(renderGroup); // 1 = every layer writes 1/64 of red instead of its picture (see probe.js)
export const fxSun = uniform(new T.Color(1, 1, 1)).setGroup(renderGroup),
  fxSky = uniform(new T.Color(0.3, 0.35, 0.45)).setGroup(renderGroup); // light on smoke and dust
export const sceneDepth = viewportDepthTexture(); // the only one of the project: each extra node copies the depth buffer again

// scene.fog also reaches a fragmentNode, and adds its color where alpha is 0: every quad shows as a rectangle. So fxMaterial turns it off and mixes it times alpha.
// Give the fog of the level: fxFog( scene.fog ). It serves the main scene and the half-size pass, which has no fog of its own. A scene.fogNode is not read
const fogColor = uniform(new T.Color()).setGroup(renderGroup),
  fogRange = uniform(new T.Vector3(1e6, 2e6, 0)).setGroup(renderGroup); // near, far, density
export const fxFog = (fog) => {
  if (fog) fogColor.value.copy(fog.color);
  fogRange.value.set(fog?.near ?? 1e6, fog?.far ?? 2e6, fog?.density ?? 0);
};

// Output color ALREADY multiplied by opacity: vec4(color * a, a) covers, vec4(color * a, 0) adds, anything between is allowed.
export function fxMaterial(node, options = {}) {
  const m = new T.MeshBasicNodeMaterial({
    transparent: true,
    fog: false,
    depthWrite: false,
    side: T.DoubleSide,
    forceSinglePass: true,
    blending: T.CustomBlending,
    blendSrc: T.OneFactor,
    blendDst: T.OneMinusSrcAlphaFactor,
    ...options,
  });
  m.fragmentNode = Fn(() => {
    const c = vec4(node).toVar(),
      z = positionView.z.negate(),
      thick = fogRange.z.mul(z);
    c.rgb.assign(mix(c.rgb, fogColor.mul(c.a), max(smoothstep(fogRange.x, fogRange.y, z), thick.mul(thick).negate().exp().oneMinus())));
    return mix(c, vec4(1 / 64, 0, 0, 0), fxCount);
  })();
  return m;
}
// Meters between this fragment and what stands behind it. In a separate effects pass, give the depth of the main pass.
export const gapBehind = (depth = sceneDepth) => positionView.z.sub(perspectiveDepthToViewZ(depth.sample(screenUV).r, cameraNear, cameraFar));
export const soft = (meters, depth) => smoothstep(0, meters, gapBehind(depth));

// Heat to light: soot, deep red, orange, yellow, white. White is kept for the hottest tenth.
export const fireColor = Fn(([h]) => {
  const c = mix(vec3(0), vec3(0.1, 0.008, 0.001), smoothstep(0, 0.18, h)).toVar();
  c.assign(mix(c, vec3(0.95, 0.11, 0.008), smoothstep(0.14, 0.4, h)));
  c.assign(mix(c, vec3(2.9, 0.8, 0.06), smoothstep(0.36, 0.64, h)));
  c.assign(mix(c, vec3(5.2, 2.7, 0.5), smoothstep(0.62, 0.88, h)));
  c.assign(mix(c, vec3(9, 7, 4), smoothstep(0.88, 1.15, h)));
  return c;
});

// A ring of instance slots in ONE interleaved buffer: any number of attributes, one vertex buffer, only the new slots are uploaded.
// No DynamicDrawUsage: with it WebGPURenderer sends the whole buffer at every render, even when nothing is born
export function slots(geometry, names, max) {
  const stride = names.length * 4,
    data = new Float32Array(max * stride).fill(-1e6),
    buffer = new T.InstancedInterleavedBuffer(data, stride);
  names.forEach((n, i) => geometry.setAttribute(n, new T.InterleavedBufferAttribute(buffer, 4, i * 4)));
  geometry.instanceCount = max;
  let head = 0;
  return {
    write(...values) {
      data.set(values, head * stride);
      buffer.addUpdateRange(head * stride, stride);
      buffer.needsUpdate = true;
      head = (head + 1) % max;
    },
    clear() {
      data.fill(-1e6);
      buffer.clearUpdateRanges();
      buffer.addUpdateRange(0, data.length); // all of it: a slot written in the same frame would else be the only one sent
      buffer.needsUpdate = true;
      head = 0;
    },
  };
}
export const quad = () => {
  const g = new T.InstancedBufferGeometry(),
    p = new T.PlaneGeometry(2, 2);
  g.index = p.index;
  g.setAttribute('position', p.attributes.position);
  g.setAttribute('uv', p.attributes.uv);
  return g;
};
