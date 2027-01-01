// A system is one visible thing: a function that fills its own root and gives back { update(state, dt), picks }.
// The root is what makes it removable: everything it added goes with it.
import { Group } from 'three';
import { disposeTree } from './dispose.js';

export function createSystem(make, shared) {
  const root = new Group();
  root.name = make.name;
  const system = make({ ...shared, root }) ?? {}; // a system that never moves returns nothing
  return { ...system, root, dispose() { system.dispose?.(); root.removeFromParent(); disposeTree(root); } };
}

// advance(dt) changes the state and says whether anything still moves; seek(t) sets the state of a given second
export function createWorldFrom(makers, shared, { state, advance, seek }) {
  const { scene } = shared, systems = [];
  try {
    for (const make of makers) systems.push(createSystem(make, shared));
  } catch (error) { // one system failed: release those before it
    for (const system of systems) system.dispose();
    throw error;
  }
  scene.add(...systems.map((system) => system.root));
  const pose = (dt) => { for (const system of systems) system.update?.(state, dt); };
  pose(0);
  return {
    picks: Object.assign({}, ...systems.map((system) => system.picks)),
    update(dt) { const moving = advance(dt); pose(dt); return moving; },
    seek(t) { seek(t); pose(0); },
    dispose() { for (const system of systems) system.dispose(); disposeTree(scene); },
  };
}
