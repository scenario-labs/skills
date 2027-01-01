// glb_page.js: the browser side of glb_look.mjs and glb_fix.mjs --hidden. Not for a production page.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const bytes = (b64) => Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
let renderer, scene, camera, key, loader, current;

function init(width, height) {
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setSize(width, height); renderer.toneMapping = THREE.NeutralToneMapping; document.body.append(renderer.domElement);
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x9a9a98); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.7;
  key = new THREE.DirectionalLight(0xffffff, 2); scene.add(key, key.target); camera = new THREE.PerspectiveCamera(30, width / height, 0.01, 1000);
  loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setDRACOLoader(new DRACOLoader()).setKTX2Loader(new KTX2Loader().detectSupport(renderer));
}

async function load(url) {
  if (current) { scene.remove(current.scene); for (const t of allTextures()) { t.dispose(); t.source.data?.close?.(); } current.scene.traverse((o) => { if (!o.isMesh) return; o.geometry.dispose(); o.material.dispose(); o.skeleton?.dispose(); }); }
  current = await loader.loadAsync(url); scene.add(current.scene); current.scene.updateMatrixWorld(true);
  let triangles = 0, draws = 0, gpu = 0; const tex = new Set();
  current.scene.traverse((o) => { if (!o.isMesh) return; draws++; const g = o.geometry; triangles += (g.index ? g.index.count : g.attributes.position.count) / 3; for (const v of Object.values(o.material)) if (v?.isTexture) tex.add(v.source); if (o.material.map) o.material.map.anisotropy = 8; });
  for (const s of tex) { const t = [...allTextures()].find((x) => x.source === s); gpu += t.isCompressedTexture ? t.mipmaps.reduce((n, m) => n + m.data.byteLength, 0) : (t.image.width * t.image.height * 16) / 3; }
  const b = new THREE.Box3().setFromObject(current.scene, true); return { triangles: Math.round(triangles), draws, textures: tex.size, gpuMiB: +(gpu / 1048576).toFixed(1), box: { min: b.min.toArray(), max: b.max.toArray() } };
}
function allTextures() { const s = new Set(); current.scene.traverse((o) => { if (o.isMesh) for (const v of Object.values(o.material)) if (v?.isTexture) s.add(v); }); return s; }

// dir: from the model to the camera. fill 1 shows the whole model, 0.3 a part three times closer. at: 0 to 1 inside the box. flat: color map alone, no light.
function shot({ box, dir, fill = 1, at = [0.5, 0.5, 0.5], flat = false }) {
  const lo = new THREE.Vector3(...box.min), hi = new THREE.Vector3(...box.max), size = hi.clone().sub(lo), target = lo.clone().add(size.clone().multiply(new THREE.Vector3(...at))), r = size.length() / 2, v = new THREE.Vector3(...dir).normalize();
  // the distance at which the eight corners of the box just fit, then the zoom
  camera.up.set(0, 1, 0); if (Math.abs(v.y) > 0.98) camera.up.set(0, 0, 1); camera.position.copy(target).add(v); camera.lookAt(target); const q = camera.quaternion.clone().invert(), tan = Math.tan(THREE.MathUtils.degToRad(15)), centre = lo.clone().add(hi).multiplyScalar(0.5); let fit = 0;
  for (let i = 0; i < 8; i++) { const c = new THREE.Vector3(i & 1 ? hi.x : lo.x, i & 2 ? hi.y : lo.y, i & 4 ? hi.z : lo.z).sub(centre).applyQuaternion(q); fit = Math.max(fit, c.z + (Math.max(Math.abs(c.x), Math.abs(c.y)) * 1.04) / tan); }
  const d = Math.max(fit * fill, r * 0.4); camera.position.copy(target).addScaledVector(v, d); camera.near = d * 0.02; camera.far = d + r * 6; camera.updateProjectionMatrix();
  key.position.copy(target).add(new THREE.Vector3(0.6, 1, 0.8).applyAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(v.x, v.z) - 0.6).multiplyScalar(r * 3)); key.target.position.copy(target); key.target.updateMatrixWorld();
  // only the light goes: what is cut out, seen from behind or tinted per vertex stays
  const saved = new Map(); if (flat) current.scene.traverse((o) => { if (o.isMesh) { const { map, color, side, alphaTest, transparent, opacity, depthWrite, vertexColors } = o.material; saved.set(o, o.material); o.material = new THREE.MeshBasicMaterial({ map, color, side, alphaTest, transparent, opacity, depthWrite, vertexColors, toneMapped: false }); } });
  renderer.render(scene, camera); for (const [o, m] of saved) { o.material.dispose(); o.material = m; } return renderer.domElement.toDataURL('image/png').split(',')[1];
}

// Turns one named part by degrees, to see whether its pivot is still where it was. GLTFLoader changes names: spaces to _, and no . : / [ ].
function turn(name, axis, degrees) {
  const o = current.scene.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(name)); if (!o) return false;
  o.rotation[axis] += THREE.MathUtils.degToRad(degrees); o.updateMatrixWorld(true); return true;
}

// Which triangles leave at least one pixel in one of many views? Each opaque triangle has its own color. Transparent ones hide nothing and always stay.
function seen(posB64, clearB64, views, size) {
  const pos = new Float32Array(bytes(posB64).buffer), clear = bytes(clearB64), n = pos.length / 9, color = new Uint8Array(n * 12), index = [];
  for (let t = 0; t < n; t++) { for (let k = 0; k < 3; k++) { const i = (t * 3 + k) * 4, v = t + 1; color[i] = v & 255; color[i + 1] = (v >> 8) & 255; color[i + 2] = (v >> 16) & 255; color[i + 3] = 255; } if (!clear[t]) index.push(t * 3, t * 3 + 1, t * 3 + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(color, 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(index), 1));
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'attribute vec4 color; flat varying vec4 c; void main(){ c = color; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'flat varying vec4 c; void main(){ gl_FragColor = c; }' });
  const r = new THREE.WebGLRenderer({ antialias: false }), target = new THREE.WebGLRenderTarget(size, size), s = new THREE.Scene(), mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; s.add(mesh); r.setClearColor(0, 0); r.setRenderTarget(target);
  const box = new THREE.Box3().setFromBufferAttribute(g.attributes.position), c = box.getCenter(new THREE.Vector3()), R = box.getSize(new THREE.Vector3()).length() / 2, cam = new THREE.OrthographicCamera(-R, R, R, -R, 0.01 * R, 4 * R), px = new Uint8Array(size * size * 4), ids = new Uint32Array(px.buffer), out = new Uint8Array(clear), gl = r.getContext();
  for (let i = 0; i < views; i++) {
    const y = 1 - (2 * i + 1) / views, a = i * 2.399963, q = Math.sqrt(1 - y * y), steep = Math.abs(y) > 0.95; cam.up.set(0, steep ? 0 : 1, steep ? 1 : 0); cam.position.copy(c).add(new THREE.Vector3(Math.cos(a) * q, y, Math.sin(a) * q).multiplyScalar(2 * R)); cam.lookAt(c);
    r.render(s, cam); gl.readPixels(0, 0, size, size, gl.RGBA, gl.UNSIGNED_BYTE, px); let last = 0; for (let k = 0; k < ids.length; k++) { const v = ids[k] & 0xffffff; if (v !== last) { last = v; if (v) out[v - 1] = 1; } }
  }
  r.dispose(); let text = ''; for (let i = 0; i < n; i += 30000) text += String.fromCharCode(...out.subarray(i, i + 30000)); return btoa(text);
}
window.GLB = { init, load, shot, turn, seen };
