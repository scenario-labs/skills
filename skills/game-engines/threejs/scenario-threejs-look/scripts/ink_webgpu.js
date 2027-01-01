// ink_webgpu.js: outline and crosshatching over flat color, for WebGPURenderer and its WebGL 2 fallback. Copy it into the project.
// const draw = ink(renderer, scene, camera); renderer.setAnimationLoop(draw);
// Give the scene one directional light with a shadow and one HemisphereLight. No environment, no tone curve.
import * as THREE from 'three/webgpu';
import { pass, mrt, output, normalView, property, diffuseColor, vec2, vec3, vec4, float, screenUV, screenCoordinate, screenSize, smoothstep, length, mix, Fn, sin, fract, step, luminance, max, abs } from 'three/tsl';

// levels: light on the surface (1 = fully lit white paper) under which each hatch layer starts. spacing and width in pixels.
export function ink(renderer, scene, camera, { levels = [0.62, 0.36, 0.2], spacing = 8, width = 1.15, line = 1, wobble = 0.45, fade = [60, 120], paper = [0.93, 0.89, 0.8], color = [0.075, 0.07, 0.11] } = {}) {
  scene.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) if ('metalness' in m) m.metalness = 0; }); // metal has no diffuse light: it would be hatched all over
  renderer.toneMapping = THREE.NoToneMapping;
  const p = pass(scene, camera, { samples: 4 });
  // light divided by base color: a dark roof in the sun is not hatched for being dark
  p.setMRT(mrt({ output, normal: normalView, base: vec4(diffuseColor.rgb, 1), light: vec4(property('vec3', 'totalDiffuse').div(max(diffuseColor.rgb, vec3(0.02))), 1) }));
  const pixel = vec2(1).div(screenSize), at = screenCoordinate;
  const hand = vec2(sin(at.y.mul(0.11)).add(sin(at.y.mul(0.043).add(1.7))), sin(at.x.mul(0.09)).add(sin(at.x.mul(0.037).add(0.6)))).mul(wobble);
  // whole pixels: a depth texture is read without filtering, half steps draw false lines
  const uv = at.add(hand).floor().add(0.5).mul(pixel);
  // 1/z is linear across any flat surface on screen: its second difference is zero on a floor seen at a low angle, and large at a real edge. With an orthographic camera, z itself is
  const normals = p.getTextureNode('normal'), depth = p.getTextureNode('depth');
  const ortho = camera.isOrthographicCamera, inverse = (q) => (ortho ? depth.sample(q).x.mul(camera.far - camera.near).add(camera.near) : float(1 / camera.near).sub(depth.sample(q).x.mul(1 / camera.near - 1 / camera.far)));
  const away = ortho ? inverse(screenUV) : float(1).div(inverse(screenUV)); // meters from the camera
  const outline = Fn(() => {
    const o = pixel.mul(Math.max(1, Math.round(line))), a = uv.add(o), b = uv.sub(o), c = uv.add(vec2(o.x, o.y.negate())), d = uv.sub(vec2(o.x, o.y.negate())), z = inverse(uv);
    const bend = abs(inverse(a).add(inverse(b)).sub(z.mul(2))).add(abs(inverse(c).add(inverse(d)).sub(z.mul(2)))).div(z);
    const turn = length(normals.sample(a).xyz.sub(normals.sample(b).xyz)).add(length(normals.sample(c).xyz.sub(normals.sample(d).xyz)));
    return max(smoothstep(0.006, 0.02, bend), smoothstep(0.7, 1.3, turn).mul(0.85));
  });
  const L = luminance(p.getTextureNode('light').rgb), near = smoothstep(fade[1], fade[0], away);
  const hatch = (x, y, shift) => smoothstep(width, width * 0.3, fract(at.x.add(hand.x.mul(1.5)).mul(x).add(at.y.add(hand.y.mul(1.5)).mul(y)).div(spacing).add(shift)).sub(0.5).abs().mul(spacing));
  const strokes = max(hatch(0.7071, 0.7071, 0).mul(step(L, float(levels[0]))), max(hatch(0.7071, -0.7071, 0).mul(step(L, float(levels[1]))), hatch(1, 0, 0.25).mul(step(L, float(levels[2]))))).mul(near);
  const flat = vec3(...paper).mul(mix(vec3(1), p.getTextureNode('base').rgb.pow(0.75), near.mul(0.9))).mul(mix(float(0.86), float(1), smoothstep(levels[0] - 0.03, levels[0] + 0.03, L)));
  const pipeline = new THREE.RenderPipeline(renderer); pipeline.outputNode = vec4(mix(flat, vec3(...color), max(outline(), strokes.mul(0.8))), 1);
  return () => pipeline.render();
}
