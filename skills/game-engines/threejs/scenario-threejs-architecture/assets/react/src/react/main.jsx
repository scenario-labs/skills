import { StrictMode, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { defaults } from '../params.js';
import { fromAddress } from '../core/address.js';
import { pickQuality } from '../core/quality.js';
import { WorldBox } from './WorldBox.jsx';
import { WorldCanvas } from './WorldCanvas.jsx';

// ?box=1 shows the plain project inside a React component, without React Three Fiber
const search = new URLSearchParams(location.search), box = search.has('box');
search.delete('box');
const params = fromAddress(structuredClone(defaults), search), quality = pickQuality();

const View = box ? WorldBox : WorldCanvas;
const root = createRoot(document.getElementById('root'));

let opened, closed;
function Page() {
  const [shown, setShown] = useState(true);
  window.__TJ_APP.unmount = () => new Promise((done) => { closed = done; setShown(false); setTimeout(done, 300); });
  window.__TJ_APP.mount = () => new Promise((done) => { opened = done; setShown(true); });
  return shown && <View params={params} quality={quality} onReady={(app) => { window.__TJ_APP.seek = (t) => app.seek(t); window.__TJ_APP.state = () => app.state; opened?.(); }} />;
}
window.__TJ_APP = { ready: new Promise((done) => { opened = done; }) };
root.render(<StrictMode><Page /></StrictMode>);
