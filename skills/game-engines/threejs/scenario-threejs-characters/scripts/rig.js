// rig.js: one name for each bone whatever the file calls it, the rest pose, and the few world-space helpers everything else needs. three r188, any renderer.
import * as THREE from 'three';

export const UP = new THREE.Vector3(0, 1, 0);
export const worldPos = (o, v = new THREE.Vector3()) => v.setFromMatrixPosition(o.matrixWorld);
export const worldQuat = (o, q = new THREE.Quaternion()) => {
  o.matrixWorld.decompose(_p, q, _s);
  return q;
};
const _p = new THREE.Vector3(),
  _s = new THREE.Vector3(),
  _q = new THREE.Quaternion();
export function setWorldQuat(bone, q) {
  bone.quaternion.copy(worldQuat(bone.parent, _q).invert().multiply(q));
  bone.updateWorldMatrix(false, true);
}
export function setWorldPos(bone, p) {
  bone.position.copy(bone.parent.worldToLocal(_p.copy(p)));
  bone.updateWorldMatrix(false, true);
}
export const LIMB = {
  lArm: 'lFore',
  lFore: 'lHand',
  rArm: 'rFore',
  rFore: 'rHand',
  lThigh: 'lShin',
  lShin: 'lFoot',
  rThigh: 'rShin',
  rShin: 'rFoot',
  lFoot: 'lToe',
  rFoot: 'rToe',
};
export const FINGERS = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky'];

// "mixamorig:LeftUpLeg", "upperarm_l", "J_Bip_L_UpperArm", "lShldr", "LeftHandIndex2", "Bip01 L Thigh" to { side, core }
function parse(name) {
  let n = name
      .replace(/^.*:/, '')
      .replace(/^mixamorig\d*/i, '')
      .replace(/^(CC_Base_|J_Bip_|Bip0?\d+[ _]?|DEF-|ORG-)/, ''),
    side = '';
  const m =
    /(^|[_.\- ])(left|right|l|r)(?=$|[_.\- ])/i.exec(n) ||
    /(Left|Right)/.exec(n) ||
    /^(l|r)(?=[A-Z])/.exec(n) ||
    /(?<=[a-z0-9])(L|R)$/.exec(n);
  if (m) {
    side = (m[2] || m[1]).replace(/[^a-z]/gi, '')[0].toLowerCase();
    n = n.slice(0, m.index) + n.slice(m.index + m[0].length);
  }
  return {
    side,
    core: n
      .replace(/^C_/i, '')
      .replace(/[^a-z0-9]/gi, '')
      .toLowerCase(),
  };
}
const SLOT = {
  Clav: /^(shoulder|clavicle|collar)\d*$/,
  Arm: /^(upperarm|uparm|arm|shldr)\d*$/,
  Fore: /^(forearm|lowerarm|lowarm)\d*$/,
  Hand: /^(hand|wrist|palm1?)$/,
  Foot: /^(foot|ankle)$/,
  Toe: /^(toebase|toes?|ball)$/,
};

// Returns { hips, spine0..2, neck, head, lThigh, lShin, lFoot, lToe, lClav, lArm, lFore, lHand, lIndex1..3, ... } with the node objects. Missing bones are null.
export function detectBones(root, overrides = {}) {
  const nodes = [];
  root.traverse((o) => {
    if (!o.isMesh && o.name) nodes.push({ o, ...parse(o.name) });
  });
  const hasBone = nodes.some((n) => n.o.isBone),
    list = hasBone ? nodes.filter((n) => n.o.isBone) : nodes,
    find = (side, re) => list.find((n) => n.side === side && re.test(n.core))?.o || null,
    B = {};
  for (const s of ['l', 'r']) {
    for (const k in SLOT) B[s + k] = find(s, SLOT[k]);
    B[s + 'Thigh'] = find(s, /^(upleg|thigh|upperleg)\d*$/);
    B[s + 'Shin'] = find(s, /^(shin|calf|lowerleg|lowleg)\d*$/);
    const leg = find(s, /^leg$/);
    if (leg) B[s + 'Thigh'] ? (B[s + 'Shin'] ??= leg) : (B[s + 'Thigh'] = leg); // "Leg" is the shin in one convention and the thigh in another
    for (const f of FINGERS) {
      const re = new RegExp(`^(hand)?(${f === 'Pinky' ? 'pinky|little' : f.toLowerCase()})(?!.*(metacarpal))`, 'i'),
        all = list.filter((n) => n.side === s && re.test(n.core)).map((n) => n.o),
        chain = all.filter((o) => !/end|tip|nub/i.test(o.name)).sort((a, b) => depth(a) - depth(b)),
        pick = chain.length > 3 && all.length > chain.length ? chain.slice(-3) : chain.slice(0, 3);
      pick.forEach((o, i) => {
        B[s + f + (i + 1)] = o;
      });
    }
  }
  B.hips = list.find((n) => /^(hips?|pelvis)$/.test(n.core))?.o || (B.lThigh && B.lThigh.parent);
  B.head = list.find((n) => !n.side && /^head$/.test(n.core))?.o || null;
  // the spine is whatever lies between the hips and the parent of the collar bones: names differ too much to trust
  const chest = B.lClav ? B.lClav.parent : B.lArm?.parent,
    up = [];
  for (let o = chest; o && o !== B.hips; o = o.parent) up.unshift(o);
  if (up.length) {
    B.spine0 = up[0];
    B.spine2 = up.length > 1 ? up[up.length - 1] : null;
    B.spine1 = up.length > 2 ? up[(up.length - 1) >> 1] : null;
  }
  const nk = [];
  for (let o = B.head?.parent; o && o !== chest && o !== B.hips; o = o.parent) nk.unshift(o);
  B.neck = nk[0] || null;
  for (const k in overrides)
    B[k] = typeof overrides[k] === 'string' ? root.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(overrides[k])) : overrides[k];
  return B;
}
const depth = (o) => {
  let d = 0;
  for (; o; o = o.parent) d++;
  return d;
};

export class Rig {
  // root: gltf.scene, or any object that holds the skeleton. Call it once, before any clip has played. turn: rotate the model so that it faces +Z. bones: names that detection misses, by default the map that the file carries (mhr_person.mjs writes one)
  constructor(root, { bones = root.userData.bones || {}, turn = true } = {}) {
    this.root = root;
    root.updateWorldMatrix(true, true);
    this.bone = detectBones(root, bones);
    this.meshes = [];
    root.traverse((o) => {
      if (o.isSkinnedMesh) this.meshes.push(o);
    });
    const need = [
      'hips',
      'spine0',
      'head',
      'lThigh',
      'lShin',
      'lFoot',
      'rThigh',
      'rShin',
      'rFoot',
      'lArm',
      'lFore',
      'lHand',
      'rArm',
      'rFore',
      'rHand',
    ];
    this.missing = need.filter((k) => !this.bone[k]);
    if (turn && !this.missing.length) {
      root.quaternion.premultiply(this.facing().invert());
      root.updateWorldMatrix(true, true);
    }
    this.rest = this.snapshot();
    this.restRoot = root.quaternion.clone();
    this.order = [];
    root.traverse((o) => {
      for (const k in this.bone) if (this.bone[k] === o) this.order.push(k);
    }); // parents first
  }
  // rotation from +Z to the way the character looks, from the line between its hips
  facing() {
    const x = worldPos(this.bone.lThigh).sub(worldPos(this.bone.rThigh)).setY(0).normalize();
    return new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), x);
  }
  snapshot() {
    this.root.updateWorldMatrix(true, true);
    const s = { q: {}, p: {}, all: new Map() };
    for (const k in this.bone)
      if (this.bone[k]) {
        s.q[k] = worldQuat(this.bone[k]);
        s.p[k] = worldPos(this.bone[k]);
      }
    this.root.traverse((o) => s.all.set(o, [o.position.clone(), o.quaternion.clone(), o.scale.clone()]));
    return s;
  }
  restore(s = this.rest) {
    this.kept = null;
    for (const [o, [p, q, k]] of s.all) {
      o.position.copy(p);
      o.quaternion.copy(q);
      o.scale.copy(k);
    }
    this.root.updateWorldMatrix(true, true);
    for (const m of this.meshes || []) m.updateMatrixWorld(true);
    return this;
  } // updateWorldMatrix() alone leaves bindMatrixInverse of a skinned mesh behind, and getVertexPosition() reads it
  // The mixer writes a bone only when its value changed. On a held frame, a flat track or a pause, whatever a later pass added stays, and the next frame adds to it again: hips sink, heads spin.
  // Every frame: rig.undo(); mixer.update(dt); rig.keep(); then feet, look-at, hands. Layers does it by itself
  keep() {
    const k = (this.kept ??= new Map());
    for (const n of this.order) {
      const b = this.bone[n],
        o = k.get(b);
      if (o) {
        o[0].copy(b.position);
        o[1].copy(b.quaternion);
      } else k.set(b, [b.position.clone(), b.quaternion.clone()]);
    }
    return this;
  }
  undo() {
    if (this.kept)
      for (const [b, [p, q]] of this.kept) {
        b.position.copy(p);
        b.quaternion.copy(q);
      }
    return this;
  }
  // Bind pose without skeleton.pose(), which writes world matrices into bones whose parent is scaled or turned and collapses the character
  toBind() {
    const m = this.meshes[0],
      sk = m.skeleton,
      at = new Map(sk.bones.map((b, i) => [b, i])),
      top = sk.bones.find((b) => !at.has(b.parent)),
      M = top.matrixWorld.clone().multiply(sk.boneInverses[at.get(top)]),
      W = new THREE.Matrix4(),
      I = new THREE.Matrix4();
    this.root.traverse((b) => {
      if (!at.has(b)) return;
      W.copy(M).multiply(I.copy(sk.boneInverses[at.get(b)]).invert());
      I.copy(b.parent.matrixWorld).invert().multiply(W).decompose(b.position, b.quaternion, b.scale);
      b.updateWorldMatrix(false, false);
    });
    this.root.updateWorldMatrix(true, true);
    return this;
  }
  // direction of a bone, from its joint to the next one of the limb
  dir(k, to = LIMB[k]) {
    return worldPos(this.bone[to]).sub(worldPos(this.bone[k])).normalize();
  }
  // palm normal, out of the palm: from wrist, first index joint and first little finger joint
  palm(s) {
    const w = this.bone[s + 'Hand'],
      a = this.bone[s + 'Index1'],
      b = this.bone[s + 'Pinky1'] || this.bone[s + 'Ring1'];
    if (!w || !a || !b) return null;
    const o = worldPos(w),
      n = worldPos(a).sub(o).cross(worldPos(b).sub(o)).normalize();
    return s === 'l' ? n.negate() : n;
  }
  height() {
    const y = Object.values(this.rest.p).map((p) => p.y);
    return Math.max(...y) - Math.min(...y);
  }
}
// signed angle that turns a onto b about an axis, radians
export function angleAbout(a, b, axis) {
  const u = a.clone().projectOnPlane(axis),
    v = b.clone().projectOnPlane(axis);
  return Math.atan2(u.clone().cross(v).dot(axis), u.dot(v));
}
// Plays a clip frame by frame and calls each(i, seconds) on the pose. each() may turn bones: they go back to what the mixer wrote before the next frame,
// because the mixer skips a value that did not change, and a correction on a still bone would then add up
export function sample(rig, clip, fps, each) {
  const m = new THREE.AnimationMixer(rig.root),
    written = rig.order.map((k) => [rig.bone[k], new THREE.Vector3(), new THREE.Quaternion()]);
  m.clipAction(clip).play();
  const n = Math.round(clip.duration * fps) + 1;
  for (let i = 0; i < n; i++) {
    if (i)
      for (const [b, p, q] of written) {
        b.position.copy(p);
        b.quaternion.copy(q);
      }
    m.setTime(Math.min(i / fps, clip.duration - 1e-5));
    for (const [b, p, q] of written) {
      p.copy(b.position);
      q.copy(b.quaternion);
    }
    rig.root.updateWorldMatrix(true, true);
    each(i, i / fps);
  }
  m.stopAllAction();
  m.uncacheRoot(rig.root);
  rig.restore();
  return n;
}
