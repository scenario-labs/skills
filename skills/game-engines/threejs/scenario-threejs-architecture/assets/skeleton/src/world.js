// The world: which systems it has, what they share. Everything here is rebuilt after an edit; the stage is not.
import { createWorldFrom } from './core/system.js';
import { createMaterials } from './materials.js';
import { advance, seek } from './state.js';
import { createBench } from './systems/bench.js';
import { createBoat } from './systems/boat.js';
import { createBox } from './systems/box.js';
import { createCrank } from './systems/crank.js';
import { createLights } from './systems/lights.js';
import { createSky } from './systems/sky.js';
import { createWaves } from './systems/waves.js';

export const SYSTEMS = [createBench, createBox, createSky, createWaves, createBoat, createCrank, createLights];
export { files } from './files.js';
export { createState, advance, seek } from './state.js';

export const createShared = (given) => ({ ...given, materials: createMaterials(given) }); // given: scene, assets, params, state, quality

export function createWorld(given) {
  const { params, state } = given;
  return createWorldFrom(SYSTEMS, createShared(given), {
    state,
    advance: (dt) => advance(state, params, dt),
    seek: (t) => seek(state, params, t),
  });
}
