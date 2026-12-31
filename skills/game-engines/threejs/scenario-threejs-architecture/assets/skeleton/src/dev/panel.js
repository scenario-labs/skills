// Only for work: __PANEL__ is false in a delivery, and nothing of this file is in the build.
import GUI from 'three/addons/libs/lil-gui.module.min.js';
import Stats from 'three/addons/libs/stats.module.js';

export async function createPanel(app) {
  const gui = new GUI({ title: 'values' });
  const add = (folder, owner) => {
    for (const [name, value] of Object.entries(owner)) {
      if (typeof value === 'number') folder.add(owner, name, 0, Math.max(1, value * 3)).onChange(app.changed);
      else if (value && typeof value === 'object') add(folder.addFolder(name).close(), value);
    }
  };
  add(gui, app.params);
  gui.add({ copy: () => navigator.clipboard.writeText(JSON.stringify(app.params, null, 2)) }, 'copy').name('copy values');

  if (app.stage.renderer.isWebGPURenderer) { // times of every pass on the processor and on the graphics card
    const { Inspector } = await import('three/addons/inspector/Inspector.js');
    app.stage.renderer.inspector = new Inspector(); // its button stands top right
    Object.assign(gui.domElement.style, { left: '15px', right: 'auto' });
    return;
  }
  const stats = new Stats();
  document.body.append(stats.dom);
  const tick = () => { stats.update(); requestAnimationFrame(tick); };
  tick();
}
