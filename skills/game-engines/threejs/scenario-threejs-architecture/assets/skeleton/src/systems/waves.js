import { CatmullRomCurve3, Color, Group, Shape, TubeGeometry, Vector3 } from 'three';
import { plate, solid } from '../shapes.js';

const WIDTH = 0.6;
// from the back to the front: depth, number of crests, height of a crest, color, height of the row
const ROWS = [
  [-0.055, 8, 0.028, '#17344f', 0.215],
  [-0.025, 7, 0.034, '#1c4a66', 0.198],
  [0.025, 6, 0.040, '#22647e', 0.175],
  [0.058, 5, 0.048, '#2b7690', 0.150],
  [0.092, 5, 0.052, '#3f8fa6', 0.122],
];

function crest(shape, x, w, h) {
  shape.bezierCurveTo(x + 0.22 * w, 0.02 * h, x + 0.36 * w, 0.95 * h, x + 0.62 * w, h);
  shape.bezierCurveTo(x + 0.76 * w, 1.03 * h, x + 0.92 * w, 0.94 * h, x + 0.93 * w, 0.62 * h);
  shape.bezierCurveTo(x + 0.87 * w, 0.80 * h, x + 0.74 * w, 0.84 * h, x + 0.70 * w, 0.64 * h);
  shape.bezierCurveTo(x + 0.66 * w, 0.40 * h, x + 0.80 * w, 0.05 * h, x + w, 0);
}

// Five sheets of paper sea, each with a pale edge and two drawn lines. Each one follows its own small circle.
export function createWaves({ root, materials }) {
  const rows = ROWS.map(([z, count, h, color, y], i) => {
    const row = new Group(), w = WIDTH / count, sheet = new Shape().moveTo(-WIDTH / 2, -0.09), edge = new Shape();
    sheet.lineTo(-WIDTH / 2, 0);
    edge.moveTo(-WIDTH / 2, 0);
    for (let k = 0; k < count; k++) for (const shape of [sheet, edge]) crest(shape, -WIDTH / 2 + k * w, w, h);
    sheet.lineTo(WIDTH / 2, -0.09).closePath();
    row.add(solid(plate(sheet, 0.0045), materials.paper(color)));

    const points = edge.getPoints(12).filter((p, k, all) => !k || p.distanceTo(all[k - 1]) > 1e-5);
    const line = (scale, drop, radius, steps) => new TubeGeometry(new CatmullRomCurve3(points.map((p) => new Vector3(p.x, p.y * scale - drop, 0)), false, 'centripetal'), steps, radius, 6);
    const pale = `#${new Color(color).lerp(new Color('#dff3ea'), 0.4).getHexString()}`;
    row.add(solid(line(1, 0, 0.0018, 420), materials.paper('#f3e6c8'), [0, 0, 0.0052]));
    row.add(solid(line(0.68, 0.008, 0.0009, 260), materials.paper(pale), [0, 0, 0.0057]), solid(line(0.4, 0.016, 0.0009, 260), materials.paper(pale), [0, 0, 0.0057]));
    row.position.z = z;
    root.add(row);
    return { row, y, size: 0.0055 + i * 0.0011, phase: i * 1.15 };
  });

  return {
    update({ angle }) {
      for (const { row, y, size, phase } of rows) {
        row.position.x = Math.sin(angle * 0.5 + phase) * size;
        row.position.y = y + Math.cos(angle * 0.5 + phase) * size * 0.7;
      }
    },
  };
}
