// pipeline.js: main picture, smoke and fire at half size in their own pass, depth-aware join, shockwaves, bloom.
import * as T from 'three/webgpu';
import { Fn, pass, vec2, vec3, vec4, float, screenUV, screenSize, perspectiveDepthToViewZ, uniform, If } from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';

// heavy: a second THREE.Scene that holds only the sheets (smoke, fire, dust). They fade against the depth of the main pass
export function createFxPipeline(renderer, scene, camera, { heavyScale = 0.5, shocks, glow = 0.35, glowRadius = 0.5, glowFrom = 1.2, build } = {}) {
  const main = pass(scene, camera),
    color = main.getTextureNode(),
    depth = main.getTextureNode('depth'),
    heavy = new T.Scene();
  const small = pass(heavy, camera, { samples: 0, depthBuffer: false });
  small.setResolutionScale(heavyScale);
  const puffs = small.getTextureNode(),
    near = uniform(camera.near),
    far = uniform(camera.far);
  // each full-size pixel takes, of its 4 small neighbors, those whose depth looks like its own: no dark or bright line around a character
  const join = Fn(([at]) => {
    const lo = screenSize.mul(heavyScale).floor(),
      p = at.mul(lo).sub(0.5),
      b = p.floor(),
      f = p.sub(b),
      z = (u) => perspectiveDepthToViewZ(depth.sample(u).r, near, far),
      z0 = z(at).toVar(),
      sum = vec4(0).toVar(),
      w = float(0).toVar();
    for (const [i, j] of [
      [0, 0],
      [1, 0],
      [0, 1],
      [1, 1],
    ]) {
      const u = b.add(vec2(i, j)).add(0.5).div(lo),
        k = (i ? f.x : f.x.oneMinus())
          .mul(j ? f.y : f.y.oneMinus())
          .add(0.001)
          .div(z(u).sub(z0).abs().add(0.02))
          .toVar();
      sum.addAssign(puffs.sample(u).mul(k));
      w.addAssign(k);
    }
    return sum.div(w);
  });
  const picture = Fn(() => {
    const s = (shocks ? shocks.offset(depth) : vec3(0)).toVar(),
      at = screenUV.add(s.xy).clamp(0.001, 0.999).toVar(),
      base = color.sample(at).rgb.toVar();
    if (shocks)
      If(s.z.greaterThan(0.0005), () => {
        base.r.assign(color.sample(screenUV.add(s.xy.mul(1.12)).clamp(0.001, 0.999)).r);
        base.b.assign(color.sample(screenUV.add(s.xy.mul(0.88)).clamp(0.001, 0.999)).b);
        base.addAssign(s.z.mul(base.add(0.25)).mul(9));
      }); // color split and a thin bright front, only where a wave passes
    const q = join(at);
    return vec4(base.mul(q.a.oneMinus()).add(q.rgb), 1);
  })();
  const pipe = new T.RenderPipeline(renderer);
  let out = picture;
  if (glow) out = picture.add(bloom(picture, glow, glowRadius, glowFrom));
  pipe.outputNode = out;
  // the small pass, and only that one, clears to transparent black. With alpha 1 the empty small picture hides the main one; with a color it is added to it
  const clear = new T.Color(),
    draw = small.updateBefore;
  small.updateBefore = function (frame) {
    renderer.getClearColor(clear);
    const alpha = renderer.getClearAlpha();
    renderer.setClearColor(0, 0);
    draw.call(this, frame);
    renderer.setClearColor(clear, alpha);
  };
  const render = () => {
    near.value = camera.near;
    far.value = camera.far;
    pipe.render();
  };
  return { heavy, depth, main, small, render, pipe };
}
