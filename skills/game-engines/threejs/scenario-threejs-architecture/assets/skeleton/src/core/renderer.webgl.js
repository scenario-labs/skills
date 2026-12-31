// Picked by the alias #renderer in vite.config.js, so that only one renderer is shipped.
import { WebGLRenderer } from 'three';

export const createRenderer = async (options) => new WebGLRenderer(options);

export async function dropRenderer(renderer) {
  renderer.dispose();
  renderer.forceContextLoss(); // without this line the memory stays with the browser
}
