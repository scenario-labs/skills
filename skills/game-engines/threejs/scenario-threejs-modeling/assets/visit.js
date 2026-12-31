// visit.js: a visitor who walks through a house. Capsule against the real meshes, stairs, doors, mouse, keyboard, touch, and a walk by code without a screen.
// Needs three-mesh-bvh, no physics engine: 0.10.1 and 0.9.18 (the one the light mapper of r188 wants) both ran.
// Meters. World: x, height, -y of the plan. Yaw 0 looks along -Z. createVisit() never touches the page, so it runs in Node.
//
//   const visit = createVisit( house, { camera, doors: [ { leaf, open: 95 } ] } );  visit.place( [ 1, 0, -2 ], 0 );
//   visitControls( visit, renderer.domElement );  renderer.setAnimationLoop( () => { timer.update(); visit.frame( timer.getDelta() ); renderer.render( scene, camera ); } );
//   visit.walk( [ [ 1, 0, -2 ], [ 4, 0, -2 ] ] )  ->  [ { reached: true, seconds: 2.6, ... } ]
import { Box3, BufferAttribute, BufferGeometry, DoubleSide, Line3, MathUtils, Matrix4, Quaternion, Ray, Triangle, Vector3 } from 'three';
import { MeshBVH } from 'three-mesh-bvh';

export const WALK = {
  speed: 1.4, fast: 2.8, // m/s, a person indoors, and with Shift
  stairs: 0.6, // share of the speed kept on a flight of stairs
  start: 8, stop: 12, // how fast the speed answers, per second
  eye: 1.6, height: 1.74, radius: 0.22,
  step: 0.24, // highest step taken. The body starts above it, so thresholds, rugs and stairs never push it
  foot: 0.155, // the floor is averaged over a disc of this radius: a staircase of 0.22 to 0.30 m going becomes a ramp
  settle: 18, // how fast the eye follows the floor, per second: a damped spring, no overshoot
  gravity: 9.8, reach: 2.2, // reach: from the eye to a door that is clicked
};
const DT = 1 / 60, MAX_STEPS = 6, RAD = Math.PI / 180, DOWN = new Vector3(0, -1, 0), Y = new Vector3(0, 1, 0), { clamp } = MathUtils;
const ease = (t) => t * t * (3 - 2 * t);
const DISC = Array.from({ length: 18 }, (_, i) => { const r = Math.sqrt((i + 0.5) / 18), a = i * 2.399963; return [r * Math.cos(a), r * Math.sin(a)]; }); // even over the disc, no two in line

// One tree from every mesh under root, in the frame `into` (default: the world). Instances are copied. Names are kept, so a report can say what stopped the visitor.
function treeOf(root, { skip = () => false, into = null } = {}) {
  const P = [], names = [], ends = [], ignored = [], v = new Vector3(), m = new Matrix4(), inst = new Matrix4(), base = into ? into.clone().invert() : new Matrix4(); let triangles = 0;
  root.updateWorldMatrix(true, true);
  const visitNode = (o) => {
    if (skip(o)) return; // the branch below it is skipped too
    if (o.isMesh) {
      if (o.isSkinnedMesh || !o.geometry?.attributes.position) ignored.push(o.name || o.type);
      else if (o.isBatchedMesh) {
        const p = o.geometry.attributes.position, idx = o.geometry.index, range = {};
        for (let i = 0, k = 0; k < o.instanceCount && i < o.maxInstanceCount; i++) { // a deleted instance throws, a hidden one is not there
          let g; try { g = o.getGeometryIdAt(i); } catch { continue; } k++; if (!o.getVisibleAt(i)) continue; o.getGeometryRangeAt(g, range); m.multiplyMatrices(base, o.matrixWorld); o.getMatrixAt(i, inst); m.multiply(inst);
          for (let j = range.start; j < range.start + range.count; j++) { v.fromBufferAttribute(p, idx ? idx.getX(j) : j).applyMatrix4(m); P.push(v.x, v.y, v.z); } triangles += range.count / 3;
        } names.push(o.name || o.type); ends.push(triangles);
      } else {
        const g = o.geometry, p = g.attributes.position, idx = g.index, n = idx ? idx.count : p.count;
        for (let k = 0; k < (o.isInstancedMesh ? o.count : 1); k++) {
          m.multiplyMatrices(base, o.matrixWorld); if (o.isInstancedMesh) { o.getMatrixAt(k, inst); m.multiply(inst); }
          for (let i = 0; i < n; i++) { v.fromBufferAttribute(p, idx ? idx.getX(i) : i).applyMatrix4(m); P.push(v.x, v.y, v.z); }
          triangles += n / 3;
        }
        names.push(o.name || o.parent?.name || o.type); ends.push(triangles);
      }
    }
    for (const c of o.children) visitNode(c);
  };
  visitNode(root); if (!triangles) return null;
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(P), 3)); g.setIndex(new BufferAttribute(Uint32Array.from({ length: triangles * 3 }, (_, i) => i), 1));
  const bvh = new MeshBVH(g, { indirect: true }), nameOf = (t) => { let a = 0, b = ends.length - 1; while (a < b) { const c = (a + b) >> 1; if (t < ends[c]) b = c; else a = c + 1; } return names[a]; }; g.boundsTree = bvh; // indirect: triangle numbers stay in mesh order
  return { bvh, geometry: g, nameOf, triangles, meshes: names.length, ignored };
}

// root: the house, furniture included. skip( object ): true for what a body passes through (curtains, lamps' light cones). The door leaves are taken out by themselves.
// doors: [ { leaf, open, axis, seconds, auto, locked, name } ]. See addDoor below.
export function createVisit(root, { camera = null, doors = [], skip = (o) => o.userData.ghost === true, walk = {} } = {}) {
  const W = { ...WALK, ...walk }, leaves = new Set(doors.map((d) => d.leaf)), D = [];
  let house = null;
  const s = { p: new Vector3(), q: new Vector3(), eye: 0, eyeWas: 0, ve: 0, vx: 0, vz: 0, vy: 0, grounded: true, slope: 0, touch: null }; // p: feet now, q: feet one tick ago
  const input = { x: 0, z: 0, fast: false }; // x: to the right, z: forward, -1 to 1, seen from the visitor
  const visit = { state: s, input, camera, doors: D, yaw: 0, pitch: 0, paused: false, ticks: 0, held: 0, moving: false, onDoor: null };

  // ---------------------------------------------------------------- body
  const seg = new Line3(), segL = new Line3(), box = new Box3(), onTri = new Vector3(), onSeg = new Vector3(), n = new Vector3(), inv = new Matrix4(), hit = { depth: 0, x: 0, z: 0, go: 0, name: null, head: false }, from = new Vector3();
  // Deepest contact of the capsule with one tree. The deepest first: on a flat wall it is the true perpendicular, so edges between triangles never brake a slide
  function deepest(tree, matrix, radius, best) {
    segL.copy(seg); if (matrix) { inv.copy(matrix).invert(); segL.applyMatrix4(inv); }
    box.makeEmpty().expandByPoint(segL.start).expandByPoint(segL.end).expandByScalar(radius);
    tree.bvh.shapecast({
      intersectsBounds: (b) => b.intersectsBox(box),
      intersectsTriangle: (t, i) => {
        const d = t.closestPointToSegment(segL, onTri, onSeg); if (d >= radius || radius - d <= best.depth) return false;
        if (d > 1e-7) n.subVectors(onSeg, onTri).divideScalar(d); else { t.getNormal(n); if (n.dot(from.subVectors(segL.start, onTri)) < 0) n.negate(); }
        if (matrix) n.transformDirection(matrix);
        const h = Math.hypot(n.x, n.z); best.depth = radius - d; best.head = h < 0.15; best.x = h ? n.x / h : 0; best.z = h ? n.z / h : 0; best.go = best.head ? 0 : Math.min((radius - d) / h, radius); best.name = tree.nameOf(i); return false;
      },
    });
  }
  const body = (p) => { seg.start.set(p.x, p.y + W.step + W.radius, p.z); seg.end.set(p.x, p.y + W.height - W.radius, p.z); };
  const contact = (p, radius = W.radius, only = null) => { hit.depth = 0; hit.name = null; hit.head = false; body(p); if (!only && house) deepest(house, null, radius, hit); for (const d of only ? [only] : D) if (Math.abs(d.center.y - 1 - p.y) < 2.4) deepest(d.tree, d.world, radius, hit); return hit.depth > 0; };
  // Out of everything it touches, sideways only: the height belongs to the floor. False when it cannot get free.
  function pushOut(p) {
    for (let i = 0; i < 10; i++) {
      if (!contact(p) || hit.depth < 1e-4) return true; if (hit.head) return false;
      s.touch = hit.name; p.x += hit.x * (hit.go + 2e-5); p.z += hit.z * (hit.go + 2e-5);
      const into = s.vx * hit.x + s.vz * hit.z; if (into < 0) { s.vx -= hit.x * into; s.vz -= hit.z * into; } // keeps the speed along the wall
    } return !contact(p) || hit.depth < 1e-3;
  }
  // Mean height of the floor under the feet, and its slope along the way walked. null: nothing to stand on
  const ray = new Ray(new Vector3(), DOWN.clone());
  function floor(p, down, dirX = 0, dirZ = 0) {
    let sum = 0, count = 0, sx = 0, sxy = 0, sxx = 0; const top = p.y + W.step + 0.01;
    for (const [a, b] of DISC) {
      ray.origin.set(p.x + a * W.foot, top, p.z + b * W.foot); const h = house?.bvh.raycastFirst(ray, DoubleSide, 0, W.step + 0.01 + down); if (!h) continue;
      const y = h.point.y, t = (a * dirX + b * dirZ) * W.foot; sum += y; count++; sx += t; sxy += t * y; sxx += t * t;
    }
    if (!count) return null; const mean = sum / count, spread = sxx - (sx * sx) / count; s.slope = spread > 1e-6 ? (sxy - sx * mean) / spread : 0; return mean;
  }

  // ---------------------------------------------------------------- doors
  // leaf: an object modeled CLOSED, 5 to 8 mm above the floor, its handles as children. open: degrees, the sign gives the side: toward the room where it has space. axis: [ x, z ] of the hinge pin in the frame of the leaf;
  // by default on the edge nearest to its origin, on the face of the side it opens to, as real hinges are. A pin in the middle of the leaf drives its corner into the frame.
  // auto: opens in front of a visitor who walks through it, closes when he is gone. locked: never moves. outside: leads out of the house, tryToLeave keeps it shut. limit: the angle really reached before it meets a wall or a cupboard.
  function addDoor({ leaf, open = 95, axis = null, seconds = 0.9, auto = true, locked = false, outside = false, name = leaf.name || 'door' }) {
    leaf.updateWorldMatrix(true, true); const frame = leaf.matrixWorld.clone(), tree = treeOf(leaf, { into: frame }), own = leaf.isMesh ? leaf.geometry : tree.geometry; own.computeBoundingBox(); // the panel alone, without its handles
    const b = own.boundingBox, left = Math.abs(b.min.x) <= Math.abs(b.max.x), size = b.getSize(new Vector3());
    const side = (open < 0 ? 1 : -1) * (left ? 1 : -1), pin = axis || [left ? b.min.x : b.max.x, side > 0 ? b.max.z : b.min.z], across = new Vector3(1, 0, 0).transformDirection(frame), through = new Vector3(0, 0, 1).transformDirection(frame);
    const d = { name, leaf, tree, frame, pin: new Vector3(pin[0], 0, pin[1]), open, limit: Math.abs(open), seconds, auto, locked, outside, t: 0, was: 0, goal: 0, idle: 0, wait: 0, side, width: size.x, across, through, center: b.getCenter(new Vector3()).applyMatrix4(frame), world: frame.clone(), old: frame.clone(), rest: { p: leaf.position.clone(), q: leaf.quaternion.clone() }, meets: null, given: !!axis, box: b.clone() };
    d.pose = (t, out) => out.copy(frame).multiply(M1.makeTranslation(d.pin.x, 0, d.pin.z)).multiply(M2.makeRotationY(Math.sign(open) * d.limit * RAD * ease(t))).multiply(M3.makeTranslation(-d.pin.x, 0, -d.pin.z));
    D.push(d); return d;
  }
  const M1 = new Matrix4(), M2 = new Matrix4(), M3 = new Matrix4(), trial = new Matrix4(), turn = new Quaternion(), arm = new Vector3();
  // How far each leaf turns before it meets the house: 2 degrees at a time, stops 2 degrees early. against: the mesh it meets
  function measureDoors() {
    const swing = (d, open, pin) => { // { limit, meets, against, rubs } for one direction
      const full = Math.abs(open), pose = (a) => trial.copy(d.frame).multiply(M1.makeTranslation(pin.x, 0, pin.z)).multiply(M2.makeRotationY(Math.sign(open) * a * RAD)).multiply(M3.makeTranslation(-pin.x, 0, -pin.z)), meets = (a) => house.bvh.intersectsGeometry(d.tree.geometry, pose(a)), what = (a) => { let n = null; const g = d.tree.geometry.clone().applyMatrix4(pose(a)), P = g.attributes.position, T = []; g.computeBoundingBox(); for (let i = 0; i < P.count; i += 3) T.push(new Triangle(new Vector3().fromBufferAttribute(P, i), new Vector3().fromBufferAttribute(P, i + 1), new Vector3().fromBufferAttribute(P, i + 2))); house.bvh.shapecast({ intersectsBounds: (b) => b.intersectsBox(g.boundingBox), intersectsTriangle: (t, k) => { if (!T.some((q) => t.intersectsTriangle(q))) return false; n = house.nameOf(k); return true; } }); return n; }; // shapecast, not bvhcast: its triangle number is raw in 0.9.18 and resolved in 0.10.1
      const out = { limit: full, meets: null, against: null, rubs: meets(0) }; if (out.rubs) out.against = what(0); let free = !out.rubs;
      for (let a = 2; a <= full; a += 2) { const m = meets(a); if (!m) free = true; else if (free) return { ...out, limit: Math.max(0, a - 2), meets: a, against: what(a) }; else if (a > 20) return { ...out, limit: 0, meets: 0 }; } return out;
    };
    for (const d of D) {
      Object.assign(d, { limit: Math.abs(d.open), meets: null, against: null, rubs: false, problem: null }); if (!house) { d.pose(d.t, d.world); continue; } Object.assign(d, swing(d, d.open, d.pin)); const want = Math.abs(d.open);
      if (d.rubs) d.problem = `closed, it already touches ${d.against}. Model the leaf closed, 5 to 8 mm above the floor and 2 to 3 mm from its frame`;
      else if (!d.locked && d.limit < want * 0.6) { const pin = d.given ? d.pin : new Vector3(d.pin.x, 0, d.side > 0 ? d.box.min.z : d.box.max.z), other = swing(d, -d.open, pin); d.problem = `stops at ${d.limit} of ${want} degrees against ${d.against}${other.limit > d.limit + 20 ? `. The other way it turns ${other.limit}: write open: ${-d.open}` : ''}`; }
      d.pose(d.t, d.world);
    }
  }
  function moveDoors(dt, wishX, wishZ) {
    visit.moving = false; const wish = Math.hypot(wishX, wishZ);
    for (const d of D) {
      d.was = d.t; if (d.locked) continue;
      const dx = d.center.x - s.p.x, dz = d.center.z - s.p.z, far = Math.hypot(dx, dz), level = Math.abs(d.center.y - 1 - s.p.y) < 1.3;
      if (d.auto && level && wish > 0.1 && far < 1.7) { // does this way go through the doorway? Walking past a door does not open it
        const out = dx * d.through.x + dz * d.through.z, v = (wishX * d.through.x + wishZ * d.through.z) / wish; if (v * out > 0 && Math.abs(v) > 0.35) { const k = out / v, l = Math.abs((dx - (wishX / wish) * k) * d.across.x + (dz - (wishZ / wish) * k) * d.across.z); if (l < d.width / 2 + 0.3) set(d, 1); }
      }
      d.idle = far > 2.3 || !level ? d.idle + dt : 0; if (d.auto && d.goal === 1 && d.idle > 1) set(d, 0);
      if (d.t === d.goal) { d.wait = 0; continue; }
      const opening = d.goal > d.t, t = clamp(d.t + ((opening ? 1 : -1) * dt) / d.seconds, 0, 1), x = s.p.x, z = s.p.z; d.old.copy(d.world); d.pose(t, d.world); let free = true;
      if (level && contact(s.p, opening ? W.radius : W.radius + 0.05, d)) {
        if (!opening) { free = false; set(d, 1, 'blocked'); } // it never closes on someone: it opens again
        else if (!pushOut(s.p)) { free = false; s.p.x = x; s.p.z = z; } // it moves the visitor aside, or waits when he stands against a wall
      }
      if (free) { d.t = t; d.wait = 0; visit.moving = true; } else { d.wait += dt; d.world.copy(d.old); }
    }
  }
  // A leaf that opens toward him: he stops at the edge of its swing, or takes a step back, as anyone does. Without this he ends up behind it. Given up after one second when there is no room
  function stepBack() {
    for (const d of D) {
      if (d.locked || d.goal !== 1 || d.t > 0.7 || d.wait > 1 || Math.abs(d.center.y - 1 - s.p.y) > 1.3) continue;
      const out = ((s.p.x - d.center.x) * d.through.x + (s.p.z - d.center.z) * d.through.z) * d.side, along = Math.abs((s.p.x - d.center.x) * d.across.x + (s.p.z - d.center.z) * d.across.z), edge = d.width + W.radius + 0.04 - out; if (out < 0 || along > d.width / 2 + W.radius || edge < -0.15) continue;
      const nx = d.through.x * d.side, nz = d.through.z * d.side, v = s.vx * nx + s.vz * nz, want = clamp(edge * 8, 0, 1.3); if (v < want) { const k = edge > 0 ? 0.35 : 1; s.vx += nx * (want - v) * k; s.vz += nz * (want - v) * k; } return true;
    } return false;
  }
  const set = (d, goal, why = null) => { if (d.goal === goal) return; d.goal = goal; d.idle = 0; visit.onDoor?.(d, why || (goal ? 'open' : 'close')); };
  const drawDoors = (a) => { for (const d of D) if (d.drawn !== d.was + (d.t - d.was) * a) { const t = (d.drawn = d.was + (d.t - d.was) * a); turn.setFromAxisAngle(Y, Math.sign(d.open) * d.limit * RAD * ease(t)); arm.copy(d.pin).applyQuaternion(turn); d.leaf.position.copy(d.rest.p).add(arm.subVectors(d.pin, arm).multiply(d.leaf.scale).applyQuaternion(d.rest.q)); d.leaf.quaternion.copy(d.rest.q).multiply(turn); d.leaf.updateMatrix(); } };
  // A click or a tap: the first door on the ray, within reach and not behind a wall. Without a ray, the door in front of the visitor. Returns the door, or null
  const eyeRay = new Ray(), localRay = new Ray();
  visit.use = (r = null, openOnly = false) => {
    if (!r) { eyeRay.origin.set(s.p.x, s.eye, s.p.z); eyeRay.direction.set(-Math.sin(visit.yaw) * Math.cos(visit.pitch), Math.sin(visit.pitch), -Math.cos(visit.yaw) * Math.cos(visit.pitch)); r = eyeRay; }
    let best = W.reach, found = null; const wall = house?.bvh.raycastFirst(r, DoubleSide); if (wall) best = Math.min(best, wall.distance + 0.02);
    for (const d of D) { localRay.copy(r).applyMatrix4(inv.copy(d.world).invert()); const h = d.tree.bvh.raycastFirst(localRay, DoubleSide); if (h && h.distance < best) { best = h.distance; found = d; } }
    if (found && !found.locked) set(found, found.goal && !openOnly ? 0 : 1); else if (found) visit.onDoor?.(found, 'locked'); return found;
  };

  // ---------------------------------------------------------------- one tick of 1/60 s
  function tick(dt = DT) {
    visit.ticks++; s.q.copy(s.p); s.eyeWas = s.eye; s.touch = null;
    const l = Math.max(1, Math.hypot(input.x, input.z)), sn = Math.sin(visit.yaw), cs = Math.cos(visit.yaw), ix = input.x / l, iz = input.z / l, wx = ix * cs - iz * sn, wz = -ix * sn - iz * cs;
    const steep = clamp((Math.abs(s.slope) - 0.15) / 0.35, 0, 1), top = (input.fast ? W.fast : W.speed) * (1 - (1 - W.stairs) * steep), k = 1 - Math.exp(-(wx || wz ? W.start : W.stop) * dt);
    moveDoors(dt, wx, wz);
    s.vx += (wx * top - s.vx) * k; s.vz += (wz * top - s.vz) * k; if (!wx && !wz && Math.hypot(s.vx, s.vz) < 0.01) s.vx = s.vz = 0;
    stepBack();
    const steps = Math.max(1, Math.ceil((Math.hypot(s.vx, s.vz) * dt) / (W.radius * 0.4))); // no step is long enough to pass a leaf of 40 mm
    for (let i = 0; i < steps; i++) { const x = s.p.x, z = s.p.z; s.p.x += (s.vx * dt) / steps; s.p.z += (s.vz * dt) / steps; if (!pushOut(s.p)) { s.p.x = x; s.p.z = z; s.vx = s.vz = 0; visit.held++; break; } }
    const v = Math.hypot(s.vx, s.vz), y = floor(s.p, s.grounded ? W.step : 0.02, v ? s.vx / v : -sn, v ? s.vz / v : -cs);
    if (y !== null && s.vy <= 0) { const old = s.p.y; s.p.y = y; if (y > old && contact(s.p) && hit.head) { s.p.set(s.q.x, old, s.q.z); s.vx = s.vz = 0; } s.grounded = true; s.vy = 0; } // a ceiling too low for the next step: stay
    else { s.grounded = false; s.slope = 0; s.vy -= W.gravity * dt; s.p.y += s.vy * dt; }
    s.ve += (W.settle * W.settle * (s.p.y + W.eye - s.eye) - 2 * W.settle * s.ve) * dt; s.eye += s.ve * dt; return s;
  }
  visit.tick = tick;
  // Once per drawn frame. delta: seconds since the last one. The body moves in ticks, the picture lies between the last two, the look follows the hand at once
  let acc = 0;
  visit.frame = (delta) => {
    if (!visit.paused) { acc = Math.min(acc + Math.max(0, delta), MAX_STEPS * DT); while (acc >= DT - 1e-9) { tick(DT); acc -= DT; } }
    const a = clamp(acc / DT, 0, 1); drawDoors(a);
    if (camera) { camera.position.set(s.q.x + (s.p.x - s.q.x) * a, s.eyeWas + (s.eye - s.eyeWas) * a, s.q.z + (s.p.z - s.q.z) * a); camera.rotation.set(visit.pitch, visit.yaw, 0, 'YXZ'); }
    return a;
  };
  visit.look = (yaw, pitch) => { visit.yaw += yaw; visit.pitch = clamp(visit.pitch + pitch, -1.45, 1.45); };
  // Feet on [ x, y, z ]. y may be up to 0.24 m off. Returns false when the visitor would stand in a wall or in the air
  visit.place = ([x, y, z], yaw = visit.yaw) => {
    s.p.set(x, y, z); s.vx = s.vz = s.vy = s.ve = s.slope = 0; const f = floor(s.p, W.step), ok = f !== null && ((s.p.y = f), !contact(s.p) || hit.depth < 1e-3);
    s.touch = ok ? null : f === null ? 'no floor' : hit.name; s.q.copy(s.p); s.eye = s.eyeWas = s.p.y + W.eye; s.grounded = true; visit.yaw = yaw; acc = 0; return ok;
  };
  visit.rebuild = () => { house = treeOf(root, { skip: (o) => leaves.has(o) || skip(o) }); measureDoors(); visit.report = { meshes: house?.meshes ?? 0, triangles: house?.triangles ?? 0, ignored: house?.ignored ?? [], doors: D.map((d) => ({ name: d.name, limit: d.limit, meets: d.meets, against: d.against, rubs: d.rubs, problem: d.problem })) }; const bad = D.filter((d) => d.problem); if (bad.length) console.warn(`visit: ${bad.map((d) => `${d.name}: ${d.problem}`).join('. ')}`); return visit.report; }; // call it again after furniture has come or moved
  visit.closeDoors = () => { for (const d of D) { d.t = d.was = d.goal = d.idle = 0; d.pose(0, d.world); } drawDoors(1); };

  // ---------------------------------------------------------------- without a screen
  // Walks straight from each point to the next, as fast as the processor allows. points: [ x, y, z ] or { name, at }. The first one is where the visit starts.
  // A leg that fails is reported with what stopped it, and the walk goes on from the point that was missed.
  visit.walk = (points, { within = 0.12, fast = false, patience = 5, each = null } = {}) => {
    const list = points.map((p, i) => (Array.isArray(p) ? { name: `point ${i}`, at: p } : p)), out = [], keep = visit.yaw; Object.assign(input, { x: 0, z: 0, fast });
    list.forEach(({ name, at }, i) => {
      if (i === 0) { const reached = visit.place(at); out.push({ name, reached, seconds: 0, off: 0, stoppedBy: reached ? null : s.touch }); return; }
      const limit = patience + (Math.hypot(at[0] - s.p.x, at[2] - s.p.z) / W.speed) * 3; let time = 0, reached = false, last = null, off = Infinity;
      while (time < limit && !reached) {
        const dx = at[0] - s.p.x, dz = at[2] - s.p.z, d = Math.hypot(dx, dz); visit.yaw = Math.atan2(-dx, -dz); input.z = clamp(d / 0.35, 0.3, 1);
        tick(DT); each?.(s, visit); time += DT; if (s.touch) last = s.touch; if (s.touch && Math.round(time * 60) % 30 === 0) { visit.pitch = 0; const d = visit.use(null, true); if (d) last = d.name; } /* a door that wants a click gets one */ off = Math.hypot(at[0] - s.p.x, at[2] - s.p.z); reached = off < within && Math.abs(at[1] - s.p.y) < 0.12;
      }
      out.push({ name, reached, seconds: +time.toFixed(2), off: +off.toFixed(3), stoppedBy: reached ? null : last || (Math.abs(at[1] - s.p.y) >= 0.12 ? `height ${s.p.y.toFixed(2)}` : 'time') }); if (!reached) visit.place(at);
    });
    input.z = 0; input.fast = false; visit.yaw = keep; return out;
  };
  // Tries to leave. starts: free points. aims: points to run at, corners of the rooms first. inside( x, y, z ): from the plan, never from the meshes.
  // Runs in a random way, turns, runs again. left: tries that ended outside, with the nearest door. crossed: a tick whose path met a wall, a leaf or a window.
  // Doors marked `outside` stay shut meanwhile: walk() tests their passage. ok: nobody left, every start was free, and there was real walking.
  visit.tryToLeave = ({ starts, inside, aims = [], tries = 200, seconds = 5, seed = 1, fast = true }) => {
    if (inside.length === 1 || inside.length === 2) throw new Error(`tryToLeave: inside gets three numbers, ( x, height, z ), and yours takes ${inside.length}. For a plan test: inside: ( x, y, z ) => inPlan( x, - z )`);
    const shut = D.filter((d) => d.outside).map((d) => [d, d.locked]); for (const [d] of shut) { d.locked = true; d.t = d.was = d.goal = 0; d.pose(0, d.world); }
    const free = starts.filter((p) => visit.place(p)); if (!free.length) { for (const [d, l] of shut) d.locked = l; throw new Error(`tryToLeave: none of the ${starts.length} starts is free, the first one meets: ${(visit.place(starts[0]), s.touch)}. World z is minus the y of the plan`); }
    for (const p of free) if (!inside(p[0], p[1] + 0.02, p[2])) { for (const [d, l] of shut) d.locked = l; throw new Error(`tryToLeave: inside() says that the start ${p} is outside. It gets x, height, z in the world: z is minus the y of the plan`); }
    let r = seed; const rnd = () => { r = (r + 0x6d2b79f5) | 0; let t = Math.imul(r ^ (r >>> 15), 1 | r); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const left = [], crossed = [], way = new Ray(); let meters = 0, lowest = Infinity, badStarts = 0;
    for (let i = 0; i < tries; i++) {
      if (!visit.place(starts[i % starts.length], rnd() * 6.283)) { badStarts++; continue; } let heading = visit.yaw, change = 0, bad = false, aim = null;
      for (let t = 0; t < seconds * 60; t++) {
        if (t >= change) { change = t + 30 + rnd() * 60; aim = aims.length && rnd() < 0.6 ? aims[Math.floor(rnd() * aims.length)] : null; heading = rnd() * 6.283; }
        visit.yaw = aim ? Math.atan2(s.p.x - aim[0], s.p.z - aim[2]) : heading; input.z = 1; input.x = Math.sin(t * 0.11 + i) * 0.4; input.fast = fast; tick(DT);
        const dx = s.p.x - s.q.x, dz = s.p.z - s.q.z, l = Math.hypot(dx, dz); meters += l; lowest = Math.min(lowest, s.p.y);
        if (l > 1e-6 && house) for (const h of [0.5, 1.1, 1.6]) { way.origin.set(s.q.x, s.q.y + h, s.q.z); way.direction.set(dx / l, 0, dz / l); if (house.bvh.raycastFirst(way, DoubleSide, 0, l) || D.some((d) => d.locked && d.tree.bvh.raycastFirst(localRay.copy(way).applyMatrix4(inv.copy(d.world).invert()), DoubleSide, 0, l))) { bad = true; crossed.push({ try: i, at: s.p.toArray().map((q) => +q.toFixed(3)) }); break; } }
        if (!inside(s.p.x, s.p.y, s.p.z)) { const by = D.map((d) => [Math.hypot(d.center.x - s.p.x, d.center.z - s.p.z), d.name]).sort((a, b) => a[0] - b[0])[0]; left.push({ try: i, at: s.p.toArray().map((q) => +q.toFixed(3)), door: by && by[0] < 1.5 ? by[1] : null }); bad = true; } if (bad) break;
      }
    }
    Object.assign(input, { x: 0, z: 0, fast: false }); for (const [d, l] of shut) d.locked = l;
    return { ok: !left.length && !crossed.length && !badStarts && meters > tries, tries, badStarts, left, crossed, meters: Math.round(meters), lowest: +lowest.toFixed(3), shut: shut.map(([d]) => d.name) };
  };

  for (const d of doors) addDoor(d); visit.rebuild(); s.eye = s.eyeWas = W.eye; visit.size = W; return visit;
}

// ================================================================ hands: mouse, keyboard, touch
// Mouse: a click locks the pointer. Refused (a frame without permission, a click too soon after Escape): drag to look, everything else still works.
// Keys by their place, not their letter: the same block on QWERTY and AZERTY. Touch: left half walks, right half looks, a tap uses a door.
export function visitControls(visit, element, { camera = null, sensitivity = 0.0022, stick = 56, onMode = null } = {}) {
  const KEYS = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
  const down = new Set(), off = [], on = (t, e, f, o) => { t.addEventListener(e, f, o); off.push(() => t.removeEventListener(e, f, o)); }, pointers = new Map(), joy = { id: null, x: 0, y: 0, ox: 0, oy: 0 }, ring = document.createElement('div'), thumb = document.createElement('div');
  const c = { mode: 'keys', get locked() { return document.pointerLockElement === element; } }, mode = (m) => { if (c.mode !== m) { c.mode = m; onMode?.(m); } };
  ring.setAttribute('aria-hidden', 'true'); ring.style.cssText = `position:fixed;width:${stick * 2}px;height:${stick * 2}px;margin:${-stick}px;border-radius:50%;border:1.5px solid rgba(255,255,255,.55);background:rgba(0,0,0,.12);pointer-events:none;display:none;z-index:5`;
  thumb.style.cssText = `position:absolute;left:50%;top:50%;width:${stick * 0.8}px;height:${stick * 0.8}px;margin:${-stick * 0.4}px;border-radius:50%;background:rgba(255,255,255,.7)`; ring.append(thumb); document.body.append(ring);
  const was = element.style.touchAction; element.style.touchAction = 'none'; // or the browser takes the drag as a scroll and cancels the touch
  const write = () => {
    let x = joy.x, z = -joy.y; for (const k of down) if (KEYS[k]) { x += KEYS[k][0]; z += KEYS[k][1]; }
    visit.input.x = clamp(x, -1, 1); visit.input.z = clamp(z, -1, 1); visit.input.fast = down.has('ShiftLeft') || down.has('ShiftRight') || joy.far === true;
  };
  c.release = () => { down.clear(); pointers.clear(); Object.assign(joy, { id: null, x: 0, y: 0, far: false }); ring.style.display = 'none'; write(); };
  const typing = (e) => /^(INPUT|TEXTAREA|SELECT)$/.test(e.target?.tagName) || e.target?.isContentEditable;
  on(window, 'keydown', (e) => {
    if (typing(e)) return; if (e.metaKey || e.ctrlKey || e.altKey) { c.release(); return; } // a shortcut: macOS never sends the keyup of the other keys
    if (e.code === 'KeyE' && !e.repeat) visit.use(); else if (KEYS[e.code] || e.code.startsWith('Shift')) { down.add(e.code); write(); } else return; if (!e.code.startsWith('Shift')) e.preventDefault();
  });
  on(window, 'keyup', (e) => { down.delete(e.code); write(); });
  for (const [t, e] of [[window, 'blur'], [window, 'pagehide'], [element, 'contextmenu']]) on(t, e, c.release); on(document, 'visibilitychange', () => { if (document.hidden) c.release(); });
  // the ray under a finger or under the free cursor
  const cam = () => camera || visit.camera, under = (e) => { const k = cam(); if (!k) return null; const b = element.getBoundingClientRect(), p = new Vector3(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2, 0.5); k.updateMatrixWorld(); const o = new Vector3().setFromMatrixPosition(k.matrixWorld); return new Ray(o, p.unproject(k).sub(o).normalize()); };
  const refused = () => mode('drag'), lock = () => { if (!element.requestPointerLock) return refused(); try { element.requestPointerLock()?.catch?.(refused); } catch { refused(); } };
  on(document, 'pointerlockerror', refused); on(document, 'pointerlockchange', () => { if (c.locked) mode('locked'); else { c.release(); mode('keys'); } });
  on(element, 'pointerdown', (e) => {
    if (c.locked) { if (e.button === 0) visit.use(); return; }
    const p = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, time: e.timeStamp, touch: e.pointerType !== 'mouse' }; pointers.set(e.pointerId, p); try { element.setPointerCapture(e.pointerId); } catch { /* a synthetic event */ }
    if (p.touch) { mode('touch'); if (e.clientX < innerWidth / 2 && joy.id === null) { Object.assign(joy, { id: e.pointerId, ox: e.clientX, oy: e.clientY }); ring.style.left = `${e.clientX}px`; ring.style.top = `${e.clientY}px`; thumb.style.transform = ''; ring.style.display = 'block'; } }
  });
  on(element, 'pointermove', (e) => {
    if (c.locked) { visit.look(-clamp(e.movementX, -250, 250) * sensitivity, -clamp(e.movementY, -250, 250) * sensitivity); return; } // some systems send one wild jump after the lock
    const p = pointers.get(e.pointerId); if (!p) return;
    if (e.pointerId === joy.id) { const x = (e.clientX - joy.ox) / stick, y = (e.clientY - joy.oy) / stick, l = Math.hypot(x, y), k = l < 0.12 ? 0 : 1 / Math.max(1, l); joy.x = x * k; joy.y = y * k; joy.far = l > 1.6; thumb.style.transform = `translate(${joy.x * stick}px,${joy.y * stick}px)`; write(); } // pushed far out: fast
    else { const k = (((cam()?.fov || 60) * RAD) / element.clientHeight) * (p.touch ? 1.6 : 1.2); visit.look((e.clientX - p.x) * k, (e.clientY - p.y) * k); } // the room follows the hand
    p.x = e.clientX; p.y = e.clientY;
  });
  const up = (e) => {
    const p = pointers.get(e.pointerId); if (!p) return; pointers.delete(e.pointerId); if (e.pointerId === joy.id) { Object.assign(joy, { id: null, x: 0, y: 0, far: false }); ring.style.display = 'none'; write(); }
    if (e.type === 'pointerup' && Math.hypot(e.clientX - p.sx, e.clientY - p.sy) < 8 && e.timeStamp - p.time < 350) { const r = under(e), used = r && visit.use(r); if (!used && !p.touch) lock(); } // a click on a door works it, anywhere else it locks the mouse
  };
  on(element, 'pointerup', up); on(element, 'pointercancel', up);
  c.dispose = () => { c.release(); off.forEach((f) => f()); ring.remove(); element.style.touchAction = was; if (c.locked) document.exitPointerLock(); };
  return c;
}
