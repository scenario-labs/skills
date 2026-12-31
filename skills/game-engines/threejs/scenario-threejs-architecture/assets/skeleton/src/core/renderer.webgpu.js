// WebGPURenderer: WebGPU where the browser has it, WebGL 2 elsewhere. Same world code.
import { WebGPURenderer } from 'three/webgpu';

export async function createRenderer(options) {
  const renderer = new WebGPURenderer(options);
  await renderer.init();
  return renderer;
}

export const dropRenderer = (renderer) => renderer.dispose(); // a promise: wait for it before making another one
