// crowd.js: many copies of one character. cloneCharacter: each with its own state. Pool: a few poses shared by hundreds. BoneCrowd: baked bones in a texture, one draw per mesh (WebGPURenderer and its WebGL 2 fallback).
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

// Call once on the source, after loading. Without it every new clone skins all its vertices in JavaScript the first time it is seen
export function prepare(source) {
  source.updateMatrixWorld(true);
  source.traverse((o) => {
    if (o.isSkinnedMesh) o.computeBoundingSphere();
  });
  return source;
}

// SkeletonUtils.clone makes one skeleton for each mesh. Meshes that shared one in the source share one again: one bone texture for the character instead of one for each part
export function cloneCharacter(source) {
  const copy = SkeletonUtils.clone(source),
    kept = new Map(),
    a = [],
    b = [];
  source.traverse((o) => a.push(o));
  copy.traverse((o) => b.push(o));
  b.forEach((o, i) => {
    if (!o.isSkinnedMesh) return;
    const s = a[i].skeleton;
    if (kept.has(s)) o.bind(kept.get(s), o.bindMatrix);
    else kept.set(s, o.skeleton);
    o.boundingSphere = a[i].boundingSphere?.clone() ?? null;
  });
  return copy;
}

// poses: skeletons that really play, spread over the loop. Everyone else borrows one of them
export class Pool {
  constructor(source, clip, matrices, { poses = 8, shadows = true } = {}) {
    prepare(source);
    this.group = new THREE.Group();
    this.live = [];
    for (let k = 0; k < poses; k++) {
      const c = cloneCharacter(source),
        m = new THREE.AnimationMixer(c);
      m.clipAction(clip).play().time = (k / poses) * clip.duration;
      const meshes = [];
      c.traverse((o) => {
        if (o.isSkinnedMesh) meshes.push(o);
      });
      this.live.push({ c, m, meshes });
    }
    matrices.forEach((M, i) => {
      for (const o of this.live[i % poses].meshes) {
        const c = new THREE.SkinnedMesh(o.geometry, o.material);
        c.bindMode = THREE.DetachedBindMode;
        c.bind(o.skeleton, o.bindMatrix);
        c.boundingSphere = o.boundingSphere?.clone() ?? null;
        c.applyMatrix4(new THREE.Matrix4().multiplyMatrices(M, o.bindMatrix)); // detached skinning undoes the bind matrix: put it back, an FBX file has one
        c.castShadow = c.receiveShadow = shadows;
        this.group.add(c);
      }
    });
  }
  update(dt) {
    for (const { c, m } of this.live) {
      m.update(dt);
      c.updateMatrixWorld(true);
    }
  }
}

// Bone matrices of every frame, three texels for each bone, one row for each frame
export function bakeBones(source, clip, { fps = 30 } = {}) {
  const frames = Math.max(1, Math.round(clip.duration * fps)),
    meshes = [];
  source.traverse((o) => {
    if (o.isSkinnedMesh) meshes.push(o);
  });
  const m = new THREE.AnimationMixer(source),
    M = new THREE.Matrix4();
  m.clipAction(clip).play();
  const out = meshes.map((o) => ({
    mesh: o,
    bones: o.skeleton.bones.length,
    data: new Float32Array(o.skeleton.bones.length * 12 * frames),
  }));
  for (let f = 0; f < frames; f++) {
    m.setTime(f / fps);
    source.updateWorldMatrix(true, true);
    for (const b of out)
      b.mesh.skeleton.bones.forEach((bone, i) => {
        const e = M.multiplyMatrices(bone.matrixWorld, b.mesh.skeleton.boneInverses[i]).multiply(b.mesh.bindMatrix).elements,
          at = (f * b.bones + i) * 12;
        for (let y = 0; y < 3; y++) for (let x = 0; x < 4; x++) b.data[at + y * 4 + x] = e[x * 4 + y];
      });
  }
  m.stopAllAction();
  m.uncacheRoot(source);
  return {
    frames,
    fps,
    parts: out.map((b) => {
      const t = new THREE.DataTexture(b.data, b.bones * 3, frames, THREE.RGBAFormat, THREE.FloatType);
      t.needsUpdate = true;
      return { ...b, texture: t };
    }),
    bytes: out.reduce((s, b) => s + b.data.byteLength, 0),
  };
}

export class BoneCrowd {
  // people: [{ x, y, z, yaw, scale, phase 0..1, rate }]. TSL: await import('three/tsl'). THREE must be three/webgpu
  constructor(TSL, WebGPU, baked, people, { shadows = true, tint } = {}) {
    const {
      Fn,
      attribute,
      textureLoad,
      uniform,
      vec3,
      vec4,
      ivec2,
      int,
      float,
      mix,
      dot,
      instancedBufferAttribute,
      normalLocal,
      positionGeometry,
      normalGeometry,
      sin,
      cos,
    } = TSL;
    this.group = new THREE.Group();
    this.time = uniform(0);
    this.fps = baked.fps;
    const n = people.length,
      A = new Float32Array(n * 4),
      B = new Float32Array(n * 4);
    people.forEach((p, i) => {
      A.set([p.x, p.y || 0, p.z, p.yaw || 0], i * 4);
      B.set([(p.phase || 0) * baked.frames, p.rate ?? 1, p.scale || 1, 0], i * 4);
    });
    const place = instancedBufferAttribute(new THREE.InstancedBufferAttribute(A, 4)),
      how = instancedBufferAttribute(new THREE.InstancedBufferAttribute(B, 4)),
      reach = Math.max(...people.map((p) => Math.hypot(p.x, p.y || 0, p.z))) + 3;
    for (const part of baked.parts) {
      const mat = new WebGPU.MeshStandardNodeMaterial().copy(part.mesh.material),
        g = part.mesh.geometry.clone();
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), reach);
      mat.positionNode = Fn(() => {
        const f = this.time.mul(how.y).add(how.x).mod(float(baked.frames)).toVar(),
          f0 = int(f).toVar(),
          f1 = f0.add(1).mod(int(baked.frames)).toVar(),
          k = f.fract().toVar(),
          si = attribute('skinIndex', 'uvec4'),
          sw = attribute('skinWeight', 'vec4'),
          rows = [vec4(0).toVar(), vec4(0).toVar(), vec4(0).toVar()];
        for (const c of ['x', 'y', 'z', 'w']) {
          const j = int(si[c]).mul(3).toVar();
          rows.forEach((v, y) =>
            v.addAssign(mix(textureLoad(part.texture, ivec2(j.add(y), f0)), textureLoad(part.texture, ivec2(j.add(y), f1)), k).mul(sw[c])),
          );
        }
        const p = vec3(...rows.map((v) => dot(v, vec4(positionGeometry, 1))))
            .mul(how.z)
            .toVar(),
          nn = vec3(...rows.map((v) => dot(v.xyz, normalGeometry))).toVar(),
          c = cos(place.w).toVar(),
          s = sin(place.w).toVar(),
          turn = (v) => vec3(v.x.mul(c).add(v.z.mul(s)), v.y, v.z.mul(c).sub(v.x.mul(s)));
        normalLocal.assign(turn(nn));
        return turn(p).add(place.xyz);
      })();
      if (tint) mat.colorNode = tint(part.mesh.material, how, place);
      const mesh = new THREE.Mesh(g, mat);
      mesh.count = n;
      mesh.castShadow = mesh.receiveShadow = shadows;
      this.group.add(mesh);
    }
  }
  update(dt) {
    this.time.value += dt * this.fps;
  }
}
