import { CylinderGeometry, Group, SphereGeometry, TorusGeometry } from 'three';
import { wind } from '../state.js';
import { solid } from '../shapes.js';

// A brass wheel and its handle on the right side. A press winds the spring again.
export function createCrank({ root, state, materials }) {
  const { brass, walnut } = materials, wheel = new Group(), across = (r, l) => new CylinderGeometry(r, r, l, 28).rotateZ(Math.PI / 2);
  wheel.add(solid(new TorusGeometry(0.052, 0.0045, 14, 64).rotateY(Math.PI / 2), brass), solid(across(0.011, 0.02), brass));
  for (let i = 0; i < 3; i++) wheel.add(solid(new CylinderGeometry(0.0028, 0.0028, 0.104, 12).rotateX((i * Math.PI) / 3), brass));
  wheel.add(solid(across(0.003, 0.05), brass, [0.024, 0.052, 0]), solid(new SphereGeometry(0.0105, 24, 16).scale(1.6, 1, 1), walnut, [0.052, 0.052, 0]));
  wheel.position.set(0.342, 0.14, 0.02);
  root.add(wheel, solid(across(0.006, 0.05), brass, [0.322, 0.14, 0.02]));
  return {
    picks: { crank: { objects: wheel.children, hint: 'press: wind it up', press: () => wind(state) } },
    update({ angle }) { wheel.rotation.x = angle; },
  };
}
