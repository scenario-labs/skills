// eyes.js: an eye with depth, on one eyeball mesh. The view ray bends at the cornea and lands on an iris that lies behind it. WebGPURenderer, both backends.
import * as THREE from 'three/webgpu';
import * as T from 'three/tsl';

const { Fn, vec2, vec3, vec4, float, uniform, texture, mix, smoothstep, dot, normalize, positionGeometry, normalGeometry } = T;

// The iris, unrolled: x is the angle, y goes from the pupil (0) to the rim (1). r: fibers, g: patches of pigment around the pupil
export function irisMap(seed = 3, width = 1024, height = 128) {
  let s = seed;
  const random = () => (s = (s * 16807) % 2147483647) / 2147483647,
    clamp = (x) => Math.max(0, Math.min(1, x)),
    apart = (d) => Math.abs(((((d + width / 2) % width) + width) % width) - width / 2),
    data = new Uint8Array(width * height * 4),
    fibers = Array.from({ length: 450 }, () => ({
      at: random() * width,
      wide: 1.1 + random() * 3.2,
      bright: 0.25 + random() * 0.75,
      long: 0.35 + random() * 0.65,
      lean: (random() - 0.5) * 26,
      wave: random() * 6.28,
      from: random() * 0.25,
    })),
    hollows = Array.from({ length: 22 }, () => ({ at: random() * width, y: 0.25 + random() * 0.35, wide: 9 + random() * 20, high: 0.07 + random() * 0.1 }));
  for (let y = 0; y < height; y++) {
    const v = y / (height - 1),
      tones = new Float32Array(width).fill(0.22);
    for (const f of fibers) {
      // only the few pixels that the fiber covers
      const middle = f.at + f.lean * v + Math.sin(v * 9 + f.wave) * 2.2,
        bright = f.bright * 0.55 * clamp((v - f.from) * 9) * clamp((f.long + 0.35 - v) * 5);
      for (let x = Math.ceil(middle - f.wide * 3); x < middle + f.wide * 3; x++) tones[((x % width) + width) % width] += Math.exp(-((x - middle) ** 2) / (f.wide * f.wide)) * bright;
    }
    for (let x = 0; x < width; x++) {
      let tone = tones[x];
      for (const h of hollows) {
        const q = (apart(x - h.at) / h.wide) ** 2 + ((v - h.y) / h.high) ** 2;
        if (q < 3) tone *= 1 - 0.5 * Math.exp(-q * 1.6);
      }
      const collar = Math.exp(-((v - 0.3 - Math.sin((x / width) * 6.283 * 9) * 0.025) ** 2) / 0.004),
        k = (y * width + x) * 4;
      data[k] = data[k + 2] = Math.min(255, (tone * (0.72 + 0.28 * v) + collar * 0.22) * 205);
      data[k + 1] = Math.min(255, (Math.exp(-((v - 0.22) ** 2) / 0.03) * 0.8 + collar * 0.2) * 255);
      data[k + 3] = 255;
    }
  }
  const map = new THREE.DataTexture(data, width, height);
  map.wrapS = THREE.RepeatWrapping;
  map.generateMipmaps = true;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.magFilter = THREE.LinearFilter;
  map.anisotropy = 8;
  map.needsUpdate = true;
  return map;
}

// Center, radius and axis of an eyeball, read from its mesh in its bind pose: the cornea is what stands out of the sphere. front: roughly where the eye looks
export function eyeFrame(geometry, front = new THREE.Vector3(0, 0, 1)) {
  const position = geometry.attributes.position,
    used = geometry.index ? [...new Set(geometry.index.array)] : Array.from({ length: position.count }, (_, i) => i),
    points = used.map((i) => new THREE.Vector3().fromBufferAttribute(position, i)),
    middle = new THREE.Box3().setFromPoints(points).getCenter(new THREE.Vector3()),
    rows = Array.from({ length: 4 }, () => new Float64Array(5));
  // least squares sphere on the back half, where there is no cornea
  for (const p of points) {
    const d = p.clone().sub(middle);
    if (d.dot(front) >= 0) continue;
    const row = [d.x, d.y, d.z, 1];
    for (let i = 0; i < 4; i++) {
      for (let j = 0; j < 4; j++) rows[i][j] += row[i] * row[j];
      rows[i][4] += row[i] * d.lengthSq();
    }
  }
  for (let i = 0; i < 4; i++) {
    let pivot = i;
    for (let k = i + 1; k < 4; k++) if (Math.abs(rows[k][i]) > Math.abs(rows[pivot][i])) pivot = k;
    [rows[i], rows[pivot]] = [rows[pivot], rows[i]];
    for (let k = 0; k < 4; k++) {
      if (k === i) continue;
      const f = rows[k][i] / rows[i][i];
      for (let j = i; j < 5; j++) rows[k][j] -= f * rows[i][j];
    }
  }
  const x = rows.map((r, i) => r[4] / r[i]),
    center = new THREE.Vector3(x[0] / 2, x[1] / 2, x[2] / 2),
    radius = Math.sqrt(x[3] + center.lengthSq()),
    axis = new THREE.Vector3();
  center.add(middle);
  let peak = 0;
  for (const p of points) {
    const d = p.clone().sub(center),
      out = d.length() - radius;
    if (out > radius * 0.02) axis.addScaledVector(d.normalize(), out);
    peak = Math.max(peak, out);
  }
  return { center, radius, axis: axis.lengthSq() ? axis.normalize() : front.clone(), bulge: peak / radius }; // bulge 0: no cornea on this mesh, the eye stays flat
}

let iris;
// frame: eyeFrame(). iris and plane are shares of the radius of the eyeball, pupil a share of the iris. white under 1: the white of an eye is never white
export function eyeMaterial(frame, { iris: size = 0.41, plane = 0.87, pupil = 0.27, white = 0.78, color = 0x46290f, inner = 0x8a5a2b } = {}) {
  iris ??= irisMap();
  const m = new THREE.MeshPhysicalNodeMaterial(),
    sideways = new THREE.Vector3(0, 1, 0).cross(frame.axis).normalize(),
    center = uniform(frame.center),
    axis = uniform(frame.axis),
    right = uniform(sideways),
    up = uniform(frame.axis.clone().cross(sideways)),
    rim = frame.radius * size,
    depth = frame.radius * plane,
    eye = (m.eye = {
      camera: uniform(new THREE.Vector3()),
      pupil: uniform(pupil),
      white: uniform(white),
      color: uniform(new THREE.Color(color)),
      inner: uniform(new THREE.Color(inner)),
    });
  m.colorNode = vec4(
    Fn(() => {
      const p = positionGeometry.sub(center).toVar(),
        view = normalize(positionGeometry.sub(eye.camera)).toVar(),
        bent = T.refract(view, normalize(normalGeometry), float(1 / 1.35)).toVar(),
        travel = dot(p, axis).sub(depth).div(dot(bent, axis).negate().max(0.15)).max(0).toVar(),
        onIris = p.add(bent.mul(travel)).toVar(),
        flat = vec2(dot(onIris, right), dot(onIris, up)).toVar(),
        d = flat.length().div(rim).toVar(),
        edge = vec2(dot(p, right), dot(p, up)).length().div(rim).toVar(),
        angle = T.atan(flat.y, flat.x).div(6.28318).add(0.5),
        from = d.sub(eye.pupil).div(eye.pupil.oneMinus()).clamp(0, 1),
        // the angle jumps from 1 to 0: the size of a pixel is given by hand, or a line appears there
        fiber = texture(iris, vec2(angle, from))
          .grad(T.dFdx(flat).mul(vec2(9, 30)), T.dFdy(flat).mul(vec2(9, 30)))
          .toVar(),
        tone = mix(eye.color, eye.inner, fiber.g).mul(fiber.r.mul(1.7).add(0.1)).toVar();
      tone.mulAssign(mix(float(1), float(0.16), smoothstep(0.78, 1.02, d))); // dark ring around the iris
      tone.assign(mix(vec3(0.004), tone, smoothstep(eye.pupil.sub(0.035), eye.pupil.add(0.035), d)));
      // warm, pinker toward the corners, with faint vessels
      const corner = smoothstep(1, 2, edge),
        vessels = T.mx_fractal_noise_float(positionGeometry.mul(7.75 / frame.radius).mul(vec3(1, 3.2, 1)), 3, 2.2, 0.55)
          .abs()
          .oneMinus()
          .pow(14)
          .mul(corner)
          .mul(0.5),
        ball = vec3(0.6, 0.55, 0.515).mul(eye.white).toVar();
      ball.assign(mix(ball, vec3(0.62, 0.4, 0.35), corner.mul(0.42)));
      ball.assign(mix(ball, vec3(0.5, 0.12, 0.09), vessels));
      return mix(tone, ball, smoothstep(0.97, 1.13, edge));
    })(),
    1,
  );
  m.roughness = 0.5;
  m.specularIntensity = 0;
  m.clearcoat = 1; // the wet surface: it carries the reflection that makes an eye alive
  m.clearcoatRoughness = 0.04;
  return m;
}

const inverse = new THREE.Matrix4(),
  point = new THREE.Vector3();
// Before each render: the camera, seen from the bind pose of the eyeball. bone: the eye bone of a skinned eye
export function aimEye(mesh, camera, bone) {
  inverse.copy(mesh.matrixWorld);
  if (bone) {
    const i = mesh.skeleton.bones.indexOf(bone);
    inverse.multiplyMatrices(bone.matrixWorld, mesh.skeleton.boneInverses[i]).multiply(mesh.bindMatrix);
  }
  mesh.material.eye.camera.value.copy(point.setFromMatrixPosition(camera.matrixWorld).applyMatrix4(inverse.invert()));
}
