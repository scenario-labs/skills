// Only for work: __PANEL__ is false in a delivery, and nothing of this file is in the build. Gives back { dispose() }.
import GUI from 'three/addons/libs/lil-gui.module.min.js';
import Stats from 'three/addons/libs/stats.module.js';

export async function createPanel(app) {
  const gui = new GUI({ title: 'values' });
  const add = (folder, owner) => {
    for (const [name, value] of Object.entries(owner)) {
      if (typeof value === 'number') folder.add(owner, name, 0, Math.max(1, value * 3)).onChange(app.changed);
      else if (value && typeof value === 'object' && value !== app.params.view) add(folder.addFolder(name).close(), value);
    }
  };
  add(gui, app.params); // without view: the stage reads it once, at the start
  gui.add({ copy: () => navigator.clipboard.writeText(JSON.stringify(app.params, null, 2)) }, 'copy').name('copy values');

  if (app.stage.renderer.isWebGPURenderer) { // times of every pass on the processor and on the graphics card
    const { Inspector } = await import('three/addons/inspector/Inspector.js');
    app.stage.renderer.inspector = new Inspector(); // its button stands top right. The renderer disposes it
    Object.assign(gui.domElement.style, { left: '15px', right: 'auto' });
    return { dispose() { gui.destroy(); } };
  }
  const stats = new Stats();
  document.body.append(stats.dom);
  let next;
  const tick = () => { stats.update(); next = requestAnimationFrame(tick); };
  tick();
  return { dispose() { cancelAnimationFrame(next); stats.dom.remove(); gui.destroy(); } };
}
