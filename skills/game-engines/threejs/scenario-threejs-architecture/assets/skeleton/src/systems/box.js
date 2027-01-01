import { Path, SphereGeometry, InstancedMesh, Matrix4 } from 'three';
import { board, plate, roundedRect, solid } from '../shapes.js';

const W = 0.62, H = 0.42, D = 0.24, T = 0.016;

// The walnut box: four boards, a painted back, a front with a window, a row of brass beads around it.
export function createBox({ root, materials }) {
  const { walnut, brass, paper } = materials;
  root.add(
    solid(board(W, T, D), walnut, [0, T / 2, 0]),
    solid(board(W, T, D), walnut, [0, H - T / 2, 0]),
    solid(board(T, H - 2 * T, D, 'y'), walnut, [-W / 2 + T / 2, H / 2, 0]),
    solid(board(T, H - 2 * T, D, 'y'), walnut, [W / 2 - T / 2, H / 2, 0]),
    solid(board(W - 2 * T, H - 2 * T, 0.008), walnut, [0, H / 2, -D / 2 + 0.006]),
    solid(board(W - 2 * T, H - 2 * T, 0.002), paper('#2c5f8f'), [0, H / 2, -D / 2 + 0.012]),
    solid(board(W + 0.05, 0.02, D + 0.07), walnut, [0, 0.01, 0.005]),
    solid(board(W + 0.04, 0.014, D + 0.06), walnut, [0, H + 0.007, 0.005]),
  );
  const front = roundedRect(W, H, 0.004);
  front.holes.push(roundedRect(W - 0.09, H - 0.11, 0.07, new Path()));
  root.add(solid(plate(front, 0.014, 0.0015, 3), walnut, [0, H / 2, D / 2]));

  const line = roundedRect(W - 0.078, H - 0.098, 0.076), points = line.getSpacedPoints(150).slice(1);
  const beads = new InstancedMesh(new SphereGeometry(0.0042, 14, 10), brass, points.length), place = new Matrix4();
  points.forEach((p, i) => beads.setMatrixAt(i, place.makeTranslation(p.x, p.y + H / 2, D / 2 + 0.0165)));
  beads.castShadow = beads.receiveShadow = true;
  root.add(beads);
}
