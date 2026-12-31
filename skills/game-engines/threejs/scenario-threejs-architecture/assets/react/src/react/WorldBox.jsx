// The whole plain project as one React component. React owns the box, three.js owns what is inside.
import { useEffect, useRef } from 'react';
import * as world from '../world.js';
import { mount } from '../core/app.js';
import { createUI } from '../ui.js';

export function WorldBox({ params, quality, onReady }) {
  const box = useRef(null);
  useEffect(() => {
    const stop = new AbortController(); // StrictMode and fast navigation close a box that is still loading
    let app, ui;
    mount(box.current, { world, params, quality, signal: stop.signal, onHover: (hint) => ui?.hint(hint) }).then((made) => {
      app = made;
      ui = createUI(box.current, app);
      onReady?.(app);
    }, (error) => { if (error.name !== 'AbortError') throw error; });
    return () => { stop.abort(); ui?.dispose(); app?.dispose(); };
  }, [params, quality]);
  return <div ref={box} style={{ position: 'absolute', inset: 0 }} />;
}
