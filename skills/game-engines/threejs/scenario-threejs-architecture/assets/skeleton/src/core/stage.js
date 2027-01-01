// The stage: renderer, canvas, camera, controls, clock, size. One per page. It knows nothing about the world it shows.
import { NeutralToneMapping, PCFShadowMap, PerspectiveCamera, Scene, Timer } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createRenderer, dropRenderer } from '#renderer';

export async function createStage(host, params, quality, { onLost } = {}) {
  const { view } = params;
  const renderer = await createRenderer({ antialias: true });
  const canvas = renderer.domElement;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.toneMapping = NeutralToneMapping;
  canvas.style.cssText = 'display:block;width:100%;height:100%;touch-action:none';
  host.append(canvas);

  const scene = new Scene(); // one for all worlds: WebGPURenderer keeps a background sphere for every Scene it has drawn
  const camera = new PerspectiveCamera(view.fov, 1, view.near, view.far);
  camera.position.set(...view.position);
  const controls = new OrbitControls(camera, canvas);
  controls.target.set(...view.target);
  controls.enableDamping = true;
  controls.minDistance = view.minDistance;
  controls.maxDistance = view.maxDistance;
  controls.maxPolarAngle = view.maxPolarAngle;
  controls.update();

  const timer = new Timer();
  timer.connect(document); // a hidden tab does not come back with one huge step
  let world = null, wanted = true, onScreen = true, pixelRatio = 0;

  const draw = () => {
    renderer.toneMappingExposure = params.exposure;
    renderer.render(scene, camera);
  };

  function resize() {
    const { clientWidth: w, clientHeight: h } = host;
    if (!w || !h) return; // hidden by the page: keep the last size
    pixelRatio = window.devicePixelRatio;
    renderer.setPixelRatio(Math.min(pixelRatio, quality.maxPixelRatio));
    renderer.setSize(w, h, false); // false: CSS owns the size on the page
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (world) draw(); // setSize clears the canvas: draw now, not at the next frame
  }

  function frame(now) {
    timer.update(now);
    if (!world || !onScreen) return;
    if (window.devicePixelRatio !== pixelRatio) resize(); // browser zoom, or the window moved to another screen
    const dt = Math.min(timer.getDelta(), 0.1);
    const moving = world.update(dt); // true while something still moves
    controls.update(); // fires "change" while the damping runs
    if (params.loop === 'demand' && !moving && !wanted) return;
    wanted = false;
    draw();
  }

  const invalidate = () => { wanted = true; };
  controls.addEventListener('change', invalidate);
  const sizes = new ResizeObserver(resize);
  sizes.observe(host);
  const seen = new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; invalidate(); });
  seen.observe(host);

  // WebGLRenderer sends its files again when the context comes back. What was drawn once is lost: draw it again here (PMREM of a scene, baked target,
  // shadow map with autoUpdate = false). WebGPURenderer stops for good: the app builds a new stage.
  canvas.addEventListener('webglcontextrestored', invalidate);
  const report = renderer.onDeviceLost;
  if (report) renderer.onDeviceLost = (info) => { report.call(renderer, info); onLost?.(info); };

  resize();
  renderer.setAnimationLoop(frame);

  return {
    renderer, scene, camera, controls, canvas, invalidate,
    show(next) { world = next; invalidate(); if (world) { world.update(0); resize(); } },
    async dispose() {
      world = null;
      renderer.setAnimationLoop(null);
      sizes.disconnect();
      seen.disconnect();
      timer.dispose();
      controls.dispose();
      canvas.remove();
      await dropRenderer(renderer);
    },
  };
}
