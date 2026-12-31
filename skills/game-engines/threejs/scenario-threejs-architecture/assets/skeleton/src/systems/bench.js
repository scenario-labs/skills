import { board, solid } from '../shapes.js';

// The planks, and the one model that comes from a file.
export function createBench({ root, assets, materials }) {
  root.add(solid(board(2.6, 0.04, 1.3), materials.planks, [0, -0.02, 0]));
  const compass = assets.models.compass.clone(); // geometry and pictures stay those of the file: a clone costs nothing
  compass.traverse((o) => { o.castShadow = o.receiveShadow = true; });
  compass.scale.setScalar(1.25);
  compass.position.set(0.1, 0, 0.29);
  compass.rotation.y = -0.7;
  root.add(compass);
}
