// dress.js: gives a loaded person the materials of a real one. It works by part, so the file needs separate parts with clear names.
import * as THREE from 'three/webgpu';
import { skinFrom, glowOf, thickness, veil } from './skin.js';
import { eyeFrame, eyeMaterial, aimEye } from './eyes.js';
import { hairMaterials } from './hair.js';

// Part -> pattern on the name of the mesh, then of its material. Another file: pass your own through options.names
export const PARTS = {
  tears: /lacrimal|caruncle|tear|eyeedge|saliva/i,
  lashes: /lash/i,
  brows: /brow/i,
  eyes: /eye_?(l|r|left|right)\b|eyeball/i,
  teeth: /teeth|tooth/i,
  hair: /hair|beard|moustache/i,
  skin: /skin|face|head|body(?!suit)/i,
};

// lights: those that reach the face, for the glow of the ears.
// options: { names, skin: skinFrom options, eyes: eyeMaterial options, hair: hairMaterials options when the hair is cards, sheen: 0.3, front: where the eyes look in the file }
// Returns { parts, found, missing, eyes, face(weights), update(camera) }: call update before each render, after the pose
export function dress(root, lights = [], { names = {}, skin = {}, eyes = {}, hair, sheen = 0.3, glow = 0.5, front } = {}) {
  const patterns = { ...PARTS, ...names },
    parts = Object.fromEntries([...Object.keys(patterns), 'other'].map((k) => [k, []])),
    meshes = [];
  root.updateMatrixWorld(true);
  root.traverse((o) => o.isMesh && meshes.push(o));
  for (const mesh of meshes) {
    const kind = [mesh.name, mesh.material.name].map((n) => Object.keys(patterns).find((k) => patterns[k].test(n || ''))).find(Boolean) || 'other';
    parts[kind].push(mesh);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
  }
  for (const mesh of parts.skin) {
    thickness(mesh.geometry, 0.03, mesh.getWorldScale(new THREE.Vector3()).x);
    mesh.material = skinFrom(mesh.material, { ...skin, glow: lights.length ? glowOf(lights, glow) : undefined });
  }
  const balls = parts.eyes.map((mesh) => {
    const frame = eyeFrame(mesh.geometry, front);
    if (frame.bulge < 0.02) console.warn(`dress.js: ${mesh.name} has no cornea, the eye will look flat`);
    mesh.material = eyeMaterial(frame, eyes);
    mesh.castShadow = false;
    const bone = mesh.isSkinnedMesh ? mesh.skeleton.bones[mesh.geometry.attributes.skinIndex.getX(0)] : null;
    return { mesh, bone };
  });
  for (const { material: m } of parts.tears) Object.assign(m, { clearcoat: 0, roughness: 0.38, specularIntensity: 0.5 });
  for (const mesh of [...parts.tears, ...parts.lashes, ...parts.brows]) mesh.castShadow = false;
  for (const { material: m } of parts.hair) Object.assign(m, { specularIntensity: 0.22, roughness: 0.62 });
  if (hair)
    for (const mesh of parts.hair) {
      mesh.geometry.computeBoundingBox();
      const [mass, ends] = hairMaterials(hair.atlas || mesh.material.map, { center: mesh.geometry.boundingBox.getCenter(new THREE.Vector3()), ...hair }),
        second = mesh.clone();
      second.morphTargetInfluences = mesh.morphTargetInfluences; // one list for both layers, or a beard leaves its ends behind when the jaw opens
      mesh.material = mass;
      second.material = ends;
      second.castShadow = false;
      second.renderOrder = 2;
      mesh.parent.add(second);
    }
  for (const mesh of [...parts.lashes, ...parts.brows]) if (mesh.material.transparent) veil(mesh.material);
  // generators write a strong sheen: at 1, a wool coat glows like velvet
  for (const mesh of parts.other) if (mesh.material.sheen > 0) mesh.material.sheenColor.multiplyScalar(sheen);
  const shaped = meshes.filter((m) => m.morphTargetDictionary),
    found = Object.fromEntries(Object.entries(parts).map(([k, list]) => [k, list.map((m) => m.name)]));
  return {
    parts,
    found,
    missing: ['skin', 'eyes', 'lashes', 'brows', 'hair', 'teeth'].filter((k) => !parts[k].length),
    eyes: balls.map((b) => b.mesh),
    face(weights) {
      for (const mesh of shaped)
        for (const [name, value] of Object.entries(weights)) {
          const i = mesh.morphTargetDictionary[name];
          if (i !== undefined) mesh.morphTargetInfluences[i] = value;
        }
    },
    update(camera) {
      for (const { mesh, bone } of balls) aimEye(mesh, camera, bone);
    },
  };
}
