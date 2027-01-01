import { CylinderGeometry, Group, MeshStandardMaterial, Shape } from 'three';
import { rng } from '../core/math.js';
import { plate, solid } from '../shapes.js';

function star(points, outer, inner) {
  const shape = new Shape();
  for (let i = 0; i < points * 2; i++) {
    const a = (i / points) * Math.PI + Math.PI / 2, r = i % 2 ? inner : outer;
    shape[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r);
  }
  return shape.closePath();
}

// A moon and paper stars on threads. They swing a little while the machine runs.
export function createSky({ root, params, materials }) {
  const random = rng(11), swings = [];
  const lit = (color) => Object.assign(materials.paper(color).clone(), { emissive: materials.paper(color).color });
  const stars = lit('#ffe2a0'), glow = lit('#fff0cc');
  const thread = new CylinderGeometry(0.0004, 0.0004, 1, 5).translate(0, 0.5, 0), small = plate(star(5, 0.0085, 0.0038), 0.0014, 0.0005);

  function hang(mesh, x, y, z, amount) {
    const top = 0.404, line = solid(thread, materials.thread), group = new Group();
    line.scale.y = top - y;
    line.position.y = y - top;
    mesh.position.y = y - top;
    group.add(line, mesh);
    group.position.set(x, top, z);
    root.add(group);
    swings.push({ group, amount, phase: random() * 6 });
  }

  const moon = new Shape().absarc(0, 0, 0.034, 0.5, Math.PI * 2 - 0.5).absarc(0.021, 0, 0.0185, -1.08, 1.08, true);
  const disc = solid(plate(moon, 0.003), glow);
  disc.rotation.z = 0.35;
  hang(disc, 0.135, 0.312, -0.075, 0.03);
  for (let i = 0; i < 15; i++) {
    const x = -0.26 + i * 0.037 + (random() - 0.5) * 0.016, y = 0.28 + random() * 0.085, z = -0.095 + random() * 0.05;
    if (Math.abs(x - 0.135) > 0.058) hang(solid(small, stars), x, y, z, 0.09); // not through the moon
  }

  return {
    update({ angle }) {
      stars.emissiveIntensity = params.glow.stars;
      glow.emissiveIntensity = params.glow.moon;
      for (const { group, amount, phase } of swings) group.rotation.z = Math.sin(angle * 0.7 + phase) * amount;
    },
  };
}
