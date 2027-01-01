import { BufferAttribute, BufferGeometry, CylinderGeometry, Group } from 'three';
import { solid } from '../shapes.js';

// The folded paper boat: a list of flat triangles, each with its own corners, so every fold stays sharp.
function folded() {
  const bow = [0.062, 0.030, 0], stern = [-0.062, 0.030, 0], k1 = [0.034, 0, 0], k2 = [-0.034, 0, 0], left = [0, 0.017, 0.021], right = [0, 0.017, -0.021];
  const top = [0, 0.069, 0], a = [-0.033, 0.020, 0], b = [0.033, 0.020, 0], front = [0, 0.017, 0.009], back = [0, 0.017, -0.009];
  const faces = [[k1, bow, left], [k2, k1, left], [stern, k2, left], [bow, k1, right], [k1, k2, right], [k2, stern, right], [a, front, top], [front, b, top], [b, back, top], [back, a, top]];
  const geometry = new BufferGeometry().setAttribute('position', new BufferAttribute(new Float32Array(faces.flat(2)), 3));
  geometry.setAttribute('uv', new BufferAttribute(new Float32Array(faces.flat().flatMap(([x, y]) => [x * 6, y * 6])), 2));
  geometry.computeVertexNormals();
  return geometry;
}

export function createBoat({ root, materials }) {
  const boat = new Group();
  boat.add(solid(folded(), materials.paper('#f6ead0')), solid(new CylinderGeometry(0.002, 0.002, 0.12, 12), materials.brass, [0, -0.056, 0]));
  boat.scale.setScalar(1.35);
  root.add(boat);
  return {
    update({ angle }) {
      boat.position.set(-0.05 + Math.sin(angle * 0.25) * 0.02, 0.196 + Math.cos(angle * 0.5 + 2) * 0.007, 0);
      boat.rotation.set(Math.sin(angle * 0.25 + 1) * 0.05, 0, Math.sin(angle * 0.5 + 2.6) * 0.11);
    },
  };
}
