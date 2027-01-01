// The entry for another site: import { show } from './wave-box/index.js'; const box = await show(element, { wind: 2 });
import * as world from './world.js';
import { defaults } from './params.js';
import { mount } from './core/app.js';
import { pickQuality } from './core/quality.js';
import { createUI } from './ui.js';

// { light: { key: 20 } } changes one value of the group, the others stay. An unknown name is a mistake in the site: say it
function change(values, changes) {
  for (const [name, value] of Object.entries(changes)) {
    if (!Object.hasOwn(values, name)) throw new Error(`no value named "${name}"`);
    if (value && typeof value === 'object' && !Array.isArray(value)) change(values[name], value);
    else values[name] = value;
  }
  return values;
}

export async function show(host, changes = {}, { signal } = {}) {
  let ui;
  const params = change(structuredClone(defaults), changes);
  const app = await mount(host, { world, params, quality: pickQuality(''), signal, onHover: (hint) => ui?.hint(hint) });
  ui = createUI(host, app);
  return {
    params,
    changed: app.changed, // after a change of params
    async dispose() { ui.dispose(); await app.dispose(); },
  };
}
