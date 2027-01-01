// The page: chooses the world, starts it, keeps it alive while the code changes.
import * as world from './world.js';
import * as values from './params.js';
import { mount } from './core/app.js';
import { fromAddress } from './core/address.js';
import { pickQuality } from './core/quality.js';
import { createUI } from './ui.js';

const host = document.getElementById('app');
const params = structuredClone(values.defaults);
let app, ui, panel;

async function start() {
  fromAddress(params);
  app = await mount(host, { world, params, quality: pickQuality(), onHover: (hint) => ui?.hint(hint) });
  ui = createUI(host, app);
  if (__PANEL__) panel = await (await import('./dev/panel.js')).createPanel(app);
}

async function stop() {
  panel?.dispose();
  ui.dispose();
  await app.dispose();
}

const ready = start();
ready.catch((error) => { host.textContent = `This scene could not start: ${error.message}`; throw error; });

// For the tests: fixed times, and a world (or, with ?whole=1, the whole page) that can be closed and opened again.
const whole = new URLSearchParams(location.search).has('whole');
window.__TJ_APP = {
  ready,
  seek: (t) => app.seek(t),
  state: () => ({ ...app.state }),
  mount: () => (whole ? start() : app.open()),
  unmount: () => (whole ? stop() : app.close()),
};

// An edit of the world, or of anything it imports, rebuilds only the world: camera, values, clock and files stay.
// An edit of core/ reloads the page, because the stage itself has changed.
if (import.meta.hot) {
  // value by value: the panel holds the groups of params, so a group must stay the same object
  const renew = (group, next) => {
    for (const [name, value] of Object.entries(next)) {
      if (value && typeof value === 'object' && !Array.isArray(value) && group[name]) renew(group[name], value);
      else group[name] = value;
    }
  };
  import.meta.hot.accept('./world.js', (next) => { if (next) app.open(next); }); // undefined after a typing error: keep the old picture
  import.meta.hot.accept('./params.js', (next) => {
    if (!next) return;
    const { view, ...rest } = structuredClone(next.defaults);
    renew(params, rest);
    app.open();
  });
}
