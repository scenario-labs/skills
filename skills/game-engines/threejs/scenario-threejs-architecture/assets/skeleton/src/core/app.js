// mount(): the one entry for a page, a component in a site, React, and the tests.
import { createStage } from './stage.js';
import { loadAssets } from './assets.js';
import { createInput } from './input.js';

/**
 * world: a module with files, createState(params) and createWorld({ scene, assets, params, state, quality })
 *        createWorld fills the scene it is given and returns { picks, update(dt), seek(t), dispose() }
 * signal: aborts a mount whose host has gone before the files arrived
 */
export async function mount(host, { world: module, params, quality, signal, onProgress, onHover }) {
  let stage = await createStage(host, params, quality, { onLost: rebuild });
  let assets, state, world = null, input = null, dead = false;
  try {
    assets = await loadAssets(module.files, stage.renderer, onProgress);
    signal?.throwIfAborted();
    state = module.createState(params);
    open(); // a warm-up of programs and textures belongs here, between build() and stage.show()
  } catch (error) { // the caller gets no app to dispose: leave nothing behind
    dead = true;
    close();
    assets?.dispose();
    await stage.dispose();
    throw error;
  }

  function build(next) {
    close();
    module = next;
    Object.assign(state, { ...module.createState(params), ...state }); // a new version may have new values
    world = module.createWorld({ scene: stage.scene, assets, params, state, quality });
    input = createInput(stage, world.picks, onHover);
  }

  function open(next = module) {
    build(next);
    stage.show(world);
  }

  function close() {
    if (!world) return;
    stage.show(null);
    input?.dispose();
    world.dispose(); // the function of the version that built it
    world = null;
  }

  // the graphics device is gone (driver reset, laptop that changes its card): new stage, same values, same camera
  async function rebuild() {
    if (dead) return;
    const position = stage.camera.position.clone(), target = stage.controls.target.clone();
    close();
    await stage.dispose();
    if (dead) return; // the host closed the app in the meantime
    stage = await createStage(host, params, quality, { onLost: rebuild });
    if (dead) return stage.dispose();
    stage.camera.position.copy(position);
    stage.controls.target.copy(target);
    open();
  }

  return {
    params, state, open, close, rebuild,
    get stage() { return stage; },
    get world() { return world; },
    changed() { stage.invalidate(); }, // call it after a change of params when the page draws on demand
    seek(t) { world.seek(t); stage.invalidate(); },
    async dispose() { dead = true; close(); assets.dispose(); await stage.dispose(); },
  };
}
