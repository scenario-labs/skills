// probe.js: what a readability or an overdraw check needs from the page. Test build only.
import * as T from 'three/webgpu';
import { fxCount } from './core.js';

// effects: every mesh, group or extra scene that belongs to effects. quiet(): zero what is not a mesh (effect lights, flash, shockwaves), called before the draw
export function createProbe({ renderer, scene, camera, target, effects, quiet = () => {} }) {
  const white = new T.MeshBasicNodeMaterial({ color: 0xffffff }),
    black = new T.MeshBasicNodeMaterial({ color: 0 }),
    was = new Map();
  let on = true,
    clear = [new T.Color(), 1];
  const keep = () => {
      renderer.getClearColor(clear[0]);
      clear[1] = renderer.getClearAlpha();
    },
    giveBack = () => renderer.setClearColor(clear[0], clear[1]);
  const hide = () => {
      for (const o of effects) {
        was.set(o, o.visible);
        o.visible = false;
      }
    },
    back = () => {
      for (const [o, v] of was) o.visible = v;
      was.clear();
    };
  // the target in white, everything else in black at its own depth: what the set already hides is not counted against the effect
  function mask() {
    const kept = [],
      bg = scene.background,
      tone = renderer.toneMapping,
      inside = new Set();
    target.traverse((o) => inside.add(o));
    hide();
    scene.traverse((o) => {
      if (!o.isMesh || !o.visible) return;
      if (o.material.transparent && !inside.has(o)) {
        kept.push([o, o.material, true]);
        o.visible = false;
        return;
      }
      kept.push([o, o.material]);
      o.material = inside.has(o) ? white : black;
    });
    keep();
    scene.background = null;
    renderer.toneMapping = T.NoToneMapping;
    renderer.setClearColor(0, 1);
    renderer.render(scene, camera);
    for (const [o, m, gone] of kept) {
      o.material = m;
      if (gone) o.visible = true;
    }
    scene.background = bg;
    renderer.toneMapping = tone;
    giveBack();
    back();
  }
  // layers of effect per pixel, read back from a float target: mean over the screen, worst pixel, share of the screen over 8 layers
  async function overdraw(w = 480, h = Math.round(w / camera.aspect)) {
    const rt = new T.RenderTarget(w, h, { type: T.HalfFloatType, samples: 4 }),
      seen = new Map(),
      bg = scene.background,
      inFx = new Set();
    effects.forEach((e) => e.traverse((o) => inFx.add(o)));
    scene.traverse((o) => {
      if (o.isMesh && (!inFx.has(o) || !o.material.transparent)) /* solid chips are not layers */ {
        seen.set(o, o.visible);
        o.visible = false;
      }
    });
    const auto = renderer.autoClear,
      tone = renderer.toneMapping;
    keep();
    fxCount.value = 1;
    scene.background = null;
    renderer.toneMapping = T.NoToneMapping;
    renderer.setClearColor(0, 0);
    renderer.setRenderTarget(rt);
    renderer.clear();
    renderer.autoClear = false;
    renderer.render(scene, camera);
    for (const e of effects) if (e.isScene) renderer.render(e, camera);
    renderer.setRenderTarget(null);
    renderer.autoClear = auto;
    renderer.toneMapping = tone;
    fxCount.value = 0;
    giveBack();
    scene.background = bg;
    for (const [o, v] of seen) o.visible = v;
    const d = await renderer.readRenderTargetPixelsAsync(rt, 0, 0, w, h),
      half = (x) => {
        const e = (x >> 10) & 31,
          f = x & 1023;
        return e ? 2 ** (e - 15) * (1 + f / 1024) : f * 2 ** -24;
      };
    let sum = 0,
      max = 0,
      over = 0,
      n = 0;
    for (let i = 0; i < d.length; i += 4) {
      const v = (d instanceof Uint16Array ? half(d[i]) : d[i]) * 64;
      sum += v;
      n++;
      if (v > max) max = v;
      if (v > 8) over++;
    }
    rt.dispose();
    return { mean: +(sum / n).toFixed(2), max: Math.round(max), over8: +(over / n).toFixed(3) };
  }
  return {
    show(v) {
      on = v;
    },
    before() {
      if (!on) {
        hide();
        quiet();
      }
    },
    after() {
      if (!on) back();
    },
    mask,
    overdraw,
  }; // before() and after() surround the draw of seek()
}
