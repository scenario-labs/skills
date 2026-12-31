// Pointer to object. Works in a page and in a box inside a page. A drag that turns the camera is not a click.
import { Raycaster, Vector2 } from 'three';

export function createInput(stage, picks = {}, onHover) {
  const { canvas, camera } = stage, stop = new AbortController(), at = { signal: stop.signal };
  const ray = new Raycaster(), point = new Vector2(), down = new Vector2();
  let hot = null;

  function find(event) {
    const box = canvas.getBoundingClientRect();
    point.set(((event.clientX - box.left) / box.width) * 2 - 1, 1 - ((event.clientY - box.top) / box.height) * 2);
    ray.setFromCamera(point, camera);
    let best = null;
    for (const [name, pick] of Object.entries(picks)) {
      const hit = ray.intersectObjects(pick.objects, false)[0];
      if (hit && (!best || hit.distance < best.distance)) best = { name, distance: hit.distance };
    }
    return best?.name ?? null;
  }

  function hover(name) {
    if (name === hot) return;
    hot = name;
    canvas.style.cursor = hot ? 'pointer' : '';
    onHover?.(hot && picks[hot].hint);
  }

  canvas.addEventListener('pointermove', (event) => { if (!event.buttons) hover(find(event)); }, at);
  canvas.addEventListener('pointerleave', () => hover(null), at);
  canvas.addEventListener('pointerdown', (event) => down.set(event.clientX, event.clientY), at);
  canvas.addEventListener('click', (event) => {
    if (down.distanceTo({ x: event.clientX, y: event.clientY }) > 5) return;
    const name = find(event); // asked again: a touch has no hover before it
    if (name) { picks[name].press(); stage.invalidate(); }
  }, at);

  return { dispose() { stop.abort(); hover(null); } };
}
