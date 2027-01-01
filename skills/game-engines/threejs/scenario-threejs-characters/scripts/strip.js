// strip.js: one move as rows of small pictures, from cameras that follow the character. Motion is judged here: a single still hides slides, pops and bad timing.
import * as THREE from 'three';
import { worldPos } from './rig.js';

// A camera that stays beside the hips. angle: degrees around the character, 0 = in front, 90 = its left side. distance, up and aim in meters
export const follow =
  (rig, { angle = 90, distance = 6, up = 0.1, aim = -0.1, fov = 20, bone = 'hips' } = {}) =>
  () => {
    const h = worldPos(rig.bone[bone]),
      a = angle / 57.3,
      f = new THREE.Vector3(Math.sin(a), 0, Math.cos(a)).applyQuaternion(rig.facing());
    return {
      position: h
        .clone()
        .addScaledVector(f, distance)
        .add(new THREE.Vector3(0, up, 0)),
      target: h.clone().add(new THREE.Vector3(0, aim, 0)),
      fov,
    };
  };

// seek(t) puts the whole scene at time t. It is called in order, so springs and live feet may be stepped inside it. views: one function per row. Returns a canvas
export async function strip({ renderer, scene, seek, times, views, width = 220, height = 330, columns = times.length }) {
  const lines = Math.ceil(times.length / columns),
    out = document.createElement('canvas'),
    g = out.getContext('2d'),
    camera = new THREE.PerspectiveCamera(20, width / height, 0.05, 500),
    size = renderer.getSize(new THREE.Vector2()),
    ratio = renderer.getPixelRatio();
  out.width = width * columns;
  out.height = height * views.length * lines;
  g.font = '13px sans-serif';
  g.fillStyle = '#fff';
  try {
    renderer.setPixelRatio(1);
    renderer.setSize(width * 2, height * 2, false);
    for (let i = 0; i < times.length; i++) {
      await seek(times[i]);
      scene.updateMatrixWorld(true);
      for (let r = 0; r < views.length; r++) {
        const v = views[r](times[i]),
          x = (i % columns) * width,
          y = (Math.floor(i / columns) * views.length + r) * height;
        camera.position.copy(v.position);
        camera.lookAt(v.target);
        camera.fov = v.fov;
        camera.updateProjectionMatrix();
        // WebGPURenderer updates skeletons once for each tick of its frame counter, and only its own loop ticks it: without this every picture shows the first pose
        renderer.updateFrame?.();
        renderer.render(scene, camera);
        g.drawImage(renderer.domElement, x, y, width, height);
        g.fillText(times[i].toFixed(2), x + 6, y + 16);
      }
    }
  } finally {
    renderer.setPixelRatio(ratio);
    renderer.setSize(size.x, size.y, false);
  } // also when seek() fails
  return out;
}
