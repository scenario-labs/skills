// people_stage.js: the picture around a realistic person. Light that spreads under the skin, contact shade, soft distance, film curve. WebGPURenderer and its WebGL 2 fallback. Meters.
// It owns the tone mapping and the output: put nothing after it. Skin comes from skin.js, eyes from eyes.js, hair from hair.js.
import * as THREE from 'three/webgpu';
import * as T from 'three/tsl';
import { focus } from './skin.js';

const { Fn, Loop, vec2, vec3, vec4, float, uniform, mix, smoothstep, screenUV, screenSize, mrt, output, pass, positionView, max, min, abs, exp, dot, step } = T;
const half = { type: THREE.HalfFloatType },
  target = (node) => T.rtt(node, null, null, half),
  noise = (shift = 0) => T.interleavedGradientNoise(T.screenCoordinate.xy.add(shift)),
  LUMA = vec3(0.2126, 0.7152, 0.0722);

// A studio drawn in code: it lights the whole person, and it is what the eyes and the lips reflect. panels: [{ at, size: [w, h], power, color }]
export function studio(renderer, panels, wall = 0.05) {
  const scene = new THREE.Scene(),
    room = new THREE.MeshBasicMaterial({ color: new THREE.Color(wall, wall, wall * 1.05), side: THREE.BackSide });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), room));
  for (const p of panels) {
    const panel = new THREE.Mesh(new THREE.BoxGeometry(p.size[0], p.size[1], 0.05), new THREE.MeshBasicMaterial());
    panel.material.color.setRGB(...(p.color || [1, 1, 1])).multiplyScalar(p.power);
    panel.position.fromArray(p.at);
    panel.lookAt(0, 0, 0);
    scene.add(panel);
  }
  return new THREE.PMREMGenerator(renderer).fromScene(scene, 0.01).texture;
}

// Two soft boxes and a top light, even on both sides of the face: the light of a casting photo. Judge a face here first
export const CASTING = [
  { at: [-2.2, 1.6, 3.2], size: [3, 3], power: 3.4, color: [1, 0.985, 0.96] },
  { at: [2.4, 1.3, 3], size: [3, 3], power: 2.4, color: [1, 0.99, 0.97] },
  { at: [0, 3.6, 0.8], size: [4, 3], power: 1.6 },
];

// Points of a disc, evenly spread
const disc = (n) =>
  T.uniformArray(
    Array.from({ length: n }, (_, i) => {
      const r = Math.sqrt((i + 0.5) / n);
      return new THREE.Vector2(r * Math.cos(i * 2.39996), r * Math.sin(i * 2.39996));
    }),
  );

// Soft distance behind a sharp person. DepthOfFieldNode (r188) gathers each neighbor, in front or behind: a red coat leaves a red glow on the background around it.
// Here a sample counts only as much as it is itself out of focus. Nothing in front of the person is blurred.
function softDistance(picture, depthAt, { keep, depth, size }) {
  const blurAt = (at) => smoothstep(0, depth, depthAt(at).sub(focus).sub(keep)),
    pixel = vec2(screenSize.y.div(screenSize.x), 1).div(1080),
    gather = (source, points, n, scale, glint) =>
      Fn(() => {
        const own = blurAt(screenUV).toVar(),
          radius = pixel.mul(size).mul(own).mul(scale),
          sum = vec3(0).toVar(),
          brightest = vec3(0).toVar(),
          weight = float(1e-4).toVar();
        Loop(n, ({ i }) => {
          const at = screenUV.add(radius.mul(points.element(i))),
            share = blurAt(at).toVar(),
            color = source.sample(at).rgb.mul(share).toVar();
          sum.addAssign(color);
          weight.addAssign(share);
          brightest.assign(max(brightest, color));
        });
        const mean = sum.div(weight);
        return vec4(mix(mean, max(mean, brightest), glint), own);
      })(),
    wide = target(gather(picture, disc(48), 48, 1, 0)),
    smooth = target(gather(wide, disc(16), 16, 0.32, 0.35)),
    // the outline of the person mixes their depth with that of the sky: read the sharpest neighbor, or the blur eats the smoothed edge and leaves steps
    x = vec2(float(1).div(screenSize.x), 0),
    y = vec2(0, float(1).div(screenSize.y)),
    edge = [x, x.negate(), y, y.negate()].reduce((least, d) => min(least, blurAt(screenUV.add(d))), blurAt(screenUV));
  return Fn(() => vec4(mix(picture.sample(screenUV).rgb, smooth.sample(screenUV).rgb, smoothstep(0.02, 0.3, edge)), 1))();
}

// options: { webgl, exposure, saturation, contrast, spread: 1 is real skin, lens: false or { keep, depth, size } }
// A sun that goes with a person who walks: a small shadow box stays sharp, but one that slides freely makes every shadow edge crawl. This one moves by whole texels.
// direction: unit vector toward the sun. half: half the width of the box in meters (1.6 for a face, 3 for a body, 14 for a place)
const _m = new THREE.Matrix4(),
  _at = new THREE.Vector3();
export function followSun(sun, direction, target, half = 3, distance = 30) {
  const cam = sun.shadow.camera,
    texel = (2 * half) / sun.shadow.mapSize.x;
  if (cam.right !== half || cam.far !== distance * 2) {
    Object.assign(cam, { left: -half, right: half, top: half, bottom: -half, near: 0.5, far: distance * 2 });
    cam.updateProjectionMatrix();
  }
  _m.lookAt(direction, _at.set(0, 0, 0), THREE.Object3D.DEFAULT_UP);
  _at.copy(target).applyMatrix4(_m.clone().transpose());
  _at.x = Math.round(_at.x / texel) * texel;
  _at.y = Math.round(_at.y / texel) * texel;
  sun.target.position.copy(_at.applyMatrix4(_m));
  sun.position.copy(sun.target.position).addScaledVector(direction, distance);
  sun.target.updateMatrixWorld();
  sun.updateMatrixWorld();
}

export class PeopleStage {
  constructor({ webgl = false, exposure = 1, saturation = 1, contrast = 1, spread = 1, lens = {} } = {}) {
    this.renderer = new THREE.WebGPURenderer({ antialias: true, forceWebGL: webgl });
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(22, 1, 0.05, 60);
    this.look = null; // Vector3: what stays sharp, usually the face. Set it for each shot
    this.exposure = uniform(exposure);
    this.saturation = uniform(saturation);
    this.contrast = uniform(contrast);
    this.spread = uniform(spread);
    this.contact = { reach: uniform(0.016), strength: uniform(1) }; // reach in meters: 0.016 for a face, 0.04 for a whole body
    // keep: meters behind the face that stay sharp. depth: meters from there to fully soft. size: radius in pixels on a picture of 1080 lines
    this.lens = lens && { keep: uniform(lens.keep ?? 0.45), depth: uniform(lens.depth ?? 5), size: uniform(lens.size ?? 12) };
    this.zoom = uniform(1);
    this.aspect = uniform(1);
  }

  async init() {
    await this.renderer.init();
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap; // PCFSoftShadowMap is gone in r188
    this.renderer.toneMapping = THREE.NoToneMapping; // the curve is in build()
    return this;
  }

  // Once, after the scene is filled
  build() {
    const scenePass = pass(this.scene, this.camera, { samples: 4 }),
      // highlights are squeezed before the samples of a pixel are averaged, and opened again after: bright edges stay smooth
      peak = (c) => max(c.r, max(c.g, c.b)),
      squeeze = (c) => c.div(peak(c).add(1)),
      open = (c) => c.div(peak(c).oneMinus().max(0.02)),
      buffers = mrt({
        output: vec4(squeeze(output.rgb.clamp(0, 24)), output.a),
        skinLight: vec4(0, 0, 0, positionView.z.negate().sub(focus)),
        skinAlbedo: vec4(0),
      });
    // any other blend mode given here also applies to opaque materials and empties the buffer
    for (const name of ['output', 'skinLight', 'skinAlbedo']) buffers.setBlendMode(name, new THREE.BlendMode(THREE.MaterialBlending));
    scenePass.setMRT(buffers);
    const picture = scenePass.getTextureNode('output'),
      light = scenePass.getTextureNode('skinLight'),
      albedo = scenePass.getTextureNode('skinAlbedo'),
      depthAt = (at) => light.sample(at).a.add(focus),
      inside = this.spreadLight(light, albedo, depthAt),
      shade = this.contactShade(depthAt);

    const lit = Fn(() => {
      const skin = albedo.sample(screenUV),
        color = open(picture.sample(screenUV).rgb).add(inside.sample(screenUV).rgb.mul(skin.rgb)).mul(this.exposure),
        near = smoothstep(6, 12, depthAt(screenUV)).oneMinus(),
        s = mix(float(1), shade.sample(screenUV).x, this.contact.strength.mul(near)).toVar();
      // where skin shades skin, the shade is warm
      return vec4(color.mul(mix(vec3(s), vec3(s.pow(0.7), s, s.pow(1.08)), skin.a)), 1);
    })();
    const seen = this.lens ? softDistance(target(lit), depthAt, this.lens) : lit;

    // film curve: a toe that keeps some light in the shadows, a long shoulder, colors that pale as they brighten
    const curve = (x) => x.mul(x.mul(1.72).add(0.115)).div(x.mul(x.mul(1.66).add(0.7)).add(0.155)),
      finish = Fn(() => {
        const c = seen.rgb.div(0.18).max(1e-5).pow(vec3(this.contrast)).mul(0.18).toVar();
        c.assign(mix(vec3(dot(c, LUMA)), c, this.saturation).max(0));
        const l = dot(c, LUMA).toVar(),
          m = mix(c.mul(curve(l).div(l.max(1e-4))), curve(c), 0.72).toVar(),
          bright = dot(m, LUMA);
        m.assign(mix(m, vec3(bright), smoothstep(0.72, 1.1, bright).mul(0.35)).clamp(0, 1));
        return vec4(m.add(noise().sub(0.5).div(255)), 1);
      })();
    this.pipeline = new THREE.RenderPipeline(this.renderer);
    this.pipeline.outputNode = finish;
    return this;
  }

  // Light that enters skin comes out a little further on, red furthest: for each channel a narrow and a wide Gaussian, across then down. Centimeters
  spreadLight(light, albedo, depthAt) {
    const STEPS = 9,
      REACH = 0.62,
      WIDTH = [0.165, 0.092, 0.06], // red, green, blue
      ring = (i) => REACH * (i / STEPS) ** 1.7,
      blur = (source, direction, first) =>
        Fn(() => {
          const isSkin = albedo.sample(screenUV).a.toVar(),
            here = source.sample(screenUV).toVar(),
            z = depthAt(screenUV).toVar(),
            sum = (first ? here.rgb.div(isSkin.max(0.02)) : here.rgb).toVar(),
            weight = vec3(1).toVar(),
            jitter = noise(first ? 0 : 31).sub(0.5).toVar(),
            centimeter = direction.mul(this.zoom.div(z.max(0.05)).mul(this.spread).mul(0.01)).toVar();
          for (let i = 1; i <= STEPS; i++)
            for (const side of [-1, 1]) {
              const t = ring(i) * side,
                gap = ring(i) - ring(i - 1),
                at = screenUV.add(centimeter.mul(jitter.mul(0.9 * gap).add(t))),
                there = source.sample(at).toVar(),
                skin = albedo.sample(at).a.toVar(),
                fall = WIDTH.map((w) => ((0.72 * Math.exp((-t * t) / (2 * w * w)) + 0.28 * Math.exp((-t * t) / (2 * (w * 0.33) ** 2))) * gap) / ring(1)),
                share = vec3(...fall)
                  .mul(skin)
                  .mul(exp(abs(depthAt(at).sub(z)).mul(-160))); // never across a jump in depth, never from cloth
              sum.addAssign((first ? there.rgb.div(skin.max(0.02)) : there.rgb).mul(share));
              weight.addAssign(share);
            }
          return vec4(sum.div(weight).mul(step(0.004, isSkin)), 1);
        })(),
      across = target(blur(light, vec2(float(1).div(this.aspect), 0), true));
    return target(blur(across, vec2(0, 1), false));
  }

  // How much of the space just in front of a surface is taken: lids on eyes, nostrils, lips, collar, roots of the hair
  contactShade(depthAt) {
    const SAMPLES = 14,
      reach = this.contact.reach,
      place = (at, z) =>
        vec3(at.x.mul(2).sub(1).mul(this.aspect), at.y.oneMinus().mul(2).sub(1), 0)
          .mul(z)
          .div(this.zoom.mul(2))
          .sub(vec3(0, 0, z)),
      raw = target(
        Fn(() => {
          const z = depthAt(screenUV).toVar(),
            here = place(screenUV, z).toVar(),
            slope = (d) => {
              const after = place(screenUV.add(d), depthAt(screenUV.add(d)))
                  .sub(here)
                  .toVar(),
                before = here.sub(place(screenUV.sub(d), depthAt(screenUV.sub(d)))).toVar();
              return T.select(after.z.abs().lessThan(before.z.abs()), after, before);
            },
            normal = T.cross(slope(vec2(float(1).div(screenSize.x), 0)), slope(vec2(0, float(1).div(screenSize.y))).negate())
              .normalize()
              .toVar(),
            turn = noise().mul(6.2832).toVar(),
            radius = reach.mul(this.zoom).div(z).toVar(),
            taken = float(0).toVar();
          for (let i = 0; i < SAMPLES; i++) {
            const angle = turn.add(i * 4.066),
              at = screenUV.add(vec2(T.cos(angle).div(this.aspect), T.sin(angle)).mul(radius).mul((i + 0.5) / SAMPLES)),
              d = place(at, depthAt(at)).sub(here).toVar(),
              far = dot(d, d).toVar(),
              fade = float(1).sub(far.div(reach.mul(reach))).max(0);
            taken.addAssign(fade.mul(fade).mul(dot(d, normal).sub(z.mul(0.0008)).max(0)).div(far.sqrt().add(0.0004)));
          }
          return vec4(float(1).sub(taken.mul(5 / SAMPLES)).clamp(0, 1), z.sub(focus), 0, 1);
        })(),
      );
    return target(
      Fn(() => {
        const here = raw.sample(screenUV).toVar(),
          sum = here.x.toVar(),
          weight = float(1).toVar();
        for (let x = -2; x <= 2; x++)
          for (let y = -2; y <= 2; y++) {
            if (!x && !y) continue;
            const there = raw.sample(screenUV.add(vec2(x, y).div(screenSize))).toVar(),
              share = exp(abs(there.y.sub(here.y)).mul(-300));
            sum.addAssign(there.x.mul(share));
            weight.addAssign(share);
          }
        return vec4(sum.div(weight), here.y, 0, 1);
      })(),
    );
  }

  // For a film or a still, ratio 2 and a picture scaled down after: outlines stay smooth
  resize(width, height, ratio = Math.min(devicePixelRatio, 2)) {
    this.renderer.setPixelRatio(ratio);
    this.renderer.setSize(width, height);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
  }

  render() {
    if (this.look) focus.value = this.camera.position.distanceTo(this.look);
    this.zoom.value = 0.5 / Math.tan((this.camera.fov * Math.PI) / 360);
    this.aspect.value = this.camera.aspect;
    this.pipeline.render();
  }
}
