// finish_webgpu.js: ambient occlusion and lens finish for WebGPURenderer and its WebGL 2 fallback. Copy it into the project.
// const draw = finish(renderer, scene, camera, { radius: 0.011 }); renderer.setAnimationLoop(draw);
// for WebGLRenderer, r188 ships no good AO pass: use the n8ao package or a weak overhead light with a wide shadow there (references/recipes.md, product).
import * as THREE from 'three/webgpu';
import { pass, mrt, mix, output, normalView, velocity, packNormalToRGB, unpackRGBToNormal, sample, screenUV, builtinAOContext, renderOutput, vec4, float, uniform, smoothstep, length, color as pageColor } from 'three/tsl';
import { ssao } from 'three/addons/tsl/display/SSAONode.js';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { dof } from 'three/addons/tsl/display/DepthOfFieldNode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { film } from 'three/addons/tsl/display/FilmNode.js';

// kind: 'ssao' denoises itself, so edges keep MSAA. 'gtao' needs TRAA and about 40 still frames to settle.
// radius: meters, about 1/4 of the smallest gap that must read as contact up to 1/7 of the subject. strength: 1.4 to 2.
// exact: unlit materials that must reach the screen as their hex (logo, label). toneMapped = false does nothing on this renderer: a mask keeps them out of the tone curve.
// page: '#cbc6c1' puts the picture on that exact page color, in linear light, so glass and shades mix as light does. Needs scene.background = null and a clear alpha of 0. Keep grain at 0 for the exact hex.
// polish: depth of field on `focus` (a Vector3), low bloom, vignette, grain. Order matters: lens effects in linear light, then the tone curve, then grain.
export function finish(renderer, scene, camera, { kind = 'ssao', radius = 0.1, strength = 1.6, polish = false, focus = null, depthRange = 0.07, blur = 1.1, glow = 0.03, vignette = 0.3, grain = 0.02, exact = [], page = null } = {}) {
  // AO needs depth and normals before the color pass. Glass must not write into it
  const pre = pass(scene, camera, { samples: 0 }); pre.transparent = false;
  pre.setMRT(mrt({ output: packNormalToRGB(normalView), velocity }));
  const depth = pre.getTextureNode('depth'), normal = sample((uv) => unpackRGBToNormal(pre.getTextureNode().sample(uv)));
  const color = pass(scene, camera, { samples: kind === 'gtao' ? 0 : 4 });
  if (exact.length) { color.setMRT(mrt({ output, exact: float(0) })); for (const m of exact) m.mrtNode = mrt({ exact: float(1) }); }
  let occlusion, node = color;
  if (kind === 'gtao') { occlusion = ao(depth, normal, camera); occlusion.scale.value = strength; occlusion.samples.value = 16; occlusion.useTemporalFiltering = true; }
  else { occlusion = ssao(depth, normal, camera); occlusion.intensity.value = strength; occlusion.samples.value = 24; occlusion.resolutionScale = 1; }
  occlusion.radius.value = radius;
  color.contextNode = builtinAOContext(occlusion.getTextureNode().sample(screenUV).r); // darkens ambient light only, never the key
  if (kind === 'gtao') { node = traa(color, depth, pre.getTextureNode('velocity'), camera); node.useSubpixelCorrection = false; }

  const pipeline = new THREE.RenderPipeline(renderer), tone = renderer.toneMapping, distance = uniform(1), p = new THREE.Vector3();
  pipeline.outputColorTransform = false;
  // tone curve on the subject, then the page behind it, then sRGB
  const show = (c) => page === null ? renderOutput(c, tone, THREE.SRGBColorSpace) : renderOutput(vec4(renderOutput(vec4(c.rgb, 1), tone, THREE.LinearSRGBColorSpace).rgb.add(pageColor(page).mul(color.a.oneMinus())), 1), THREE.NoToneMapping, THREE.SRGBColorSpace);
  const keep = (picture) => exact.length ? mix(picture, renderOutput(vec4(color.rgb, 1), THREE.NoToneMapping, THREE.SRGBColorSpace), color.getTextureNode('exact').r) : picture;
  if (polish) {
    const lens = focus ? dof(node, color.getViewZNode(), distance, uniform(depthRange), uniform(blur)) : node;
    const light = lens.rgb.add(bloom(lens, glow, 0.4, 1).rgb), corners = smoothstep(1.05, 0.3, length(screenUV.sub(0.5)).mul(1.2)).mul(vignette).add(1 - vignette);
    pipeline.outputNode = keep(film(show(vec4(light.mul(corners), 1)), float(grain)));
  } else pipeline.outputNode = keep(show(node));
  return () => { if (focus) distance.value = -p.copy(focus).applyMatrix4(camera.matrixWorldInverse).z; pipeline.render(); };
}
