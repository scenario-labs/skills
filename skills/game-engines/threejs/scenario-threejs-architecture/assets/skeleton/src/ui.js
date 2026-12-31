// The words and the buttons, inside the host, so that two of them can stand on one page.
import { wind } from './state.js';

const REST = 'Drag to look around. Press the wheel to wind it.';

export function createUI(host, app) {
  const root = document.createElement('div');
  root.innerHTML = `<style>
.wave-box { position: absolute; inset: auto 0 0 0; display: flex; justify-content: space-between; align-items: end; padding: 24px 32px; pointer-events: none; font: 15px/1.4 Georgia, serif; color: #f3e6c8; text-shadow: 0 1px 6px #000; }
.wave-box h1 { margin: 0; font-size: 26px; font-weight: 400; } .wave-box p { margin: 0; opacity: 0.85; }
.wave-box label, .wave-box button { pointer-events: auto; } .wave-box input { vertical-align: middle; accent-color: #d2a24c; }
.wave-box button { margin-left: 16px; padding: 8px 14px; font: inherit; color: inherit; background: #1a120dcc; border: 1px solid #d2a24c88; border-radius: 4px; cursor: pointer; }
</style><div class="wave-box"><div><h1>The Wave Box</h1><p>${REST}</p></div><div><label>Wind <input type="range" min="0" max="3" step="0.1" value="${app.params.wind}"></label><button>Wind it up</button></div></div>`;
  host.append(root);
  const line = root.querySelector('p');
  root.querySelector('input').oninput = (event) => { app.params.wind = Number(event.target.value); app.changed(); };
  root.querySelector('button').onclick = () => { wind(app.state); app.changed(); };
  return { hint(text) { line.textContent = text ?? REST; }, dispose() { root.remove(); } };
}
