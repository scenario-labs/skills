// Shapes that several systems use.
import { BoxGeometry, ExtrudeGeometry, Mesh, Shape } from 'three';

export function solid(geometry, material, position = [0, 0, 0]) {
  const mesh = new Mesh(geometry, material);
  mesh.position.set(...position);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// texture coordinates in meters, so that the grain has one size on every board. along: the axis that the grain follows
export function grain(geometry, repeats = 3, along = 'x') {
  const { position: p, normal: n, uv } = geometry.attributes;
  for (let i = 0; i < p.count; i++) {
    const [ax, ay, az] = [n.getX(i), n.getY(i), n.getZ(i)].map(Math.abs);
    const [u, v] = ax > ay && ax > az ? [p.getZ(i), p.getY(i)] : ay > az ? [p.getX(i), p.getZ(i)] : [p.getX(i), p.getY(i)];
    if (along === 'x') uv.setXY(i, u * repeats, v * repeats); else uv.setXY(i, v * repeats, u * repeats);
  }
  return geometry;
}

export const board = (w, h, d, along) => grain(new BoxGeometry(w, h, d), 3, along);

export function plate(shape, depth, bevel = 0.0012, repeats = 5, along) {
  return grain(new ExtrudeGeometry(shape, { depth, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 24 }), repeats, along);
}

export function roundedRect(w, h, r, at = new Shape()) {
  const x = w / 2, y = h / 2;
  at.moveTo(-x + r, -y).lineTo(x - r, -y).absarc(x - r, -y + r, r, -Math.PI / 2, 0).lineTo(x, y - r).absarc(x - r, y - r, r, 0, Math.PI / 2);
  at.lineTo(-x + r, y).absarc(-x + r, y - r, r, Math.PI / 2, Math.PI).lineTo(-x, -y + r).absarc(-x + r, -y + r, r, Math.PI, Math.PI * 1.5);
  return at;
}
