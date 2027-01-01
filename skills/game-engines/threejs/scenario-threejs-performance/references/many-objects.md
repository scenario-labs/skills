# Drawing many objects

For a frame limited by the main thread inside `render()`, or by submission. When the limit is
pixels, shading or vertices, nothing on this page helps.

## Choose

| Case                                                 | Take                                 | Condition                                            |
| ---------------------------------------------------- | ------------------------------------ | ---------------------------------------------------- |
| Same shape, many copies, moving or not               | `InstancedMesh`                      | One material look. Color can differ per copy         |
| Different shapes, never move                         | `mergeGeometries`, one mesh per zone | Same attributes in every piece                       |
| Different shapes, each one moves, hides or is culled | `BatchedMesh`                        | One material look. Read the fallback trap below      |
| Static, many materials that cannot be shared         | `BundleGroup`                        | WebGPU only. The fallback gains nothing              |
| A few hundred objects that all differ                | Leave them separate                  | Under the draw budget there is nothing to win        |
| More than about 100,000 copies                       | Culling by tree and LOD, or compute  | `scenario-threejs-worlds`, `scenario-threejs-webgpu` |

**First, share the look.** Grouping works inside one material. Move the color to the instance, put
signs and labels in one atlas, replace ten flat materials with one small palette texture. A scene
with one material per object cannot be grouped at all.

## What each costs

5,000 objects of 80 triangles at 1280 x 720. Milliseconds per frame, frames back to back, best of
five tries, all variants in one run. Desktop, so read the ratios, not the values.

|                                                   | WebGLRenderer | WebGPU | WebGL 2 fallback |
| ------------------------------------------------- | ------------- | ------ | ---------------- |
| Separate meshes, one material                     | 2.1           | 5.4    | 5.3              |
| Separate meshes, one material each                | 7.2           | 9.6    | 9.5              |
| `matrixAutoUpdate = false` on them                | 2.4           | 5.6    | 6.3              |
| `InstancedMesh`                                   | 0.1           | 0.1    | 0.1              |
| Ten `InstancedMesh` of ten shapes                 | 0.1           | 0.1    | 0.2              |
| Merged geometry                                   | 0.2           | 0.1    | 0.2              |
| `BatchedMesh`, defaults                           | 1.1           | 0.3    | **3.5**          |
| `BatchedMesh`, fallback line applied              | 1.0           | 0.3    | **0.8**          |
| `BundleGroup`                                     | none          | 4.3    | 6.6              |
| **All moving:** separate                          | 2.8           | 12.0   | 12.9             |
| All moving: `InstancedMesh`, all matrices written | 0.1           | 0.2    | 0.1              |
| All moving: `BatchedMesh`                         | 1.0           | 0.5    | 3.6              |

What to remember:

- `WebGPURenderer` costs more per separate mesh than `WebGLRenderer`: 2.5 times as much when still,
  4 times when moving. Changing renderer to repair a slow scene of separate meshes makes it slower.
  Once grouped, they are equal.
- One material per object costs up to three times more than a shared one, before any grouping.
- `matrixAutoUpdate = false` alone did not help here.
- A bundle removes the JavaScript, not the work after it. It also hides its content: the counters
  say one draw.

## Repair an existing scene

This module groups separate static meshes and keeps the picture: colors, shadow flags, layers,
render order. It returns what it left alone and why. Compressed attributes
(`gltf-transform quantize`, meshopt) become plain numbers in the merged geometry, about twice the
bytes. Instanced copies keep them compressed.

```js
// collapse.js: turn an existing scene of separate static meshes into instances and merged geometry, picture unchanged.
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// Everything a material looks like, except its color: two materials with the same text can share one draw.
function look(material) {
  const out = [material.type];
  if (material.customProgramCacheKey) out.push(material.customProgramCacheKey());
  for (const key of Object.keys(material).sort()) {
    if (/^(uuid|id|name|version|color|userData|_listeners)$/.test(key)) continue;
    const v = material[key];
    if (v === null || v === undefined || typeof v === 'function') continue;
    if (v.isTexture) out.push(`${key}:${[v.source.uuid, v.channel, v.mapping, v.wrapS, v.wrapT, v.magFilter, v.minFilter, v.anisotropy, v.generateMipmaps, v.format, v.internalFormat, v.type, v.colorSpace, v.flipY, v.premultiplyAlpha, v.matrixAutoUpdate ? [...v.offset, ...v.repeat, ...v.center, v.rotation] : v.matrix.toArray()]}`);
    else if (v.isNode) out.push(`${key}:${v.uuid}`);
    else if (v.isColor) out.push(`${key}:${v.r},${v.g},${v.b}`);
    else if (v.toArray) out.push(`${key}:${v.toArray()}`);
    else if (typeof v === 'object') out.push(`${key}:${JSON.stringify(v)}`);
    else out.push(`${key}:${v}`);
  }
  return out.join('|');
}

// Merging writes world positions into the vertices. Compressed files store them as normalized integers between -1 and 1, which cannot hold a world position: every attribute becomes plain Float32 first.
function plain(THREE, geometry, withColor) {
  const g = geometry.clone();
  for (const [name, a] of Object.entries(g.attributes)) {
    if (name === 'color' && !withColor) { g.deleteAttribute(name); continue; }                    // present in the file, not used by the material
    if (a.array instanceof Float32Array && !a.normalized && !a.isInterleavedBufferAttribute) continue;
    const out = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) out[i * a.itemSize + k] = a.getComponent(i, k);
    g.setAttribute(name, new THREE.BufferAttribute(out, a.itemSize));
  }
  return g;
}

export function collapse(THREE, root, { zoneOf = () => 0, minInstances = 3, keep = () => false } = {}) {
  root.updateWorldMatrix(true, true);
  const toRoot = root.matrixWorld.clone().invert(), looks = new Map(), groups = new Map(), left = {}, center = new THREE.Vector3();
  const skip = (why, n = 1) => { left[why] = (left[why] || 0) + n; };
  const shape = (g, withColor) => Object.keys(g.attributes).filter((k) => k !== 'color' || withColor).sort().map((k) => k + g.attributes[k].itemSize).join() + !!g.index;
  const cut = (g) => g.drawRange.start > 0 || g.drawRange.count < (g.index || g.attributes.position).count;
  let before = 0;

  root.traverseVisible((o) => {
    if (!o.isMesh) return;
    before++;
    if (o.isInstancedMesh || o.isBatchedMesh || o.isSkinnedMesh) return skip('already grouped or skinned');
    if (Array.isArray(o.material)) return skip('several materials');
    if (o.material.transparent) return skip('transparent: draw order matters');
    if (Object.keys(o.geometry.morphAttributes).length) return skip('morph targets');
    if (keep(o)) return skip('kept by you');
    const m = new THREE.Matrix4().multiplyMatrices(toRoot, o.matrixWorld);
    if (m.determinant() < 0) return skip('mirrored: an instance would turn inside out');
    if (!looks.has(o.material)) looks.set(o.material, look(o.material));
    if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
    const zone = zoneOf(center.copy(o.geometry.boundingSphere.center).applyMatrix4(m), o);
    const place = [zone, o.castShadow, o.receiveShadow, o.renderOrder, o.layers.mask, looks.get(o.material)].join('#');
    if (!groups.has(place)) groups.set(place, { zone, model: o, byGeometry: new Map() });
    const by = groups.get(place).byGeometry;
    if (!by.has(o.geometry)) by.set(o.geometry, []);
    by.get(o.geometry).push({ o, m });
  });

  const made = [], gone = [];
  const finish = (mesh, { model, zone }, sources) => {
    mesh.castShadow = model.castShadow; mesh.receiveShadow = model.receiveShadow;
    mesh.renderOrder = model.renderOrder; mesh.layers.mask = model.layers.mask;
    mesh.userData.zone = zone;
    mesh.userData.sources = sources.map(({ o }) => ({ name: o.name, userData: o.userData }));  // picking: sourceOf(hit)
    mesh.matrixAutoUpdate = false;
    made.push(mesh); gone.push(...sources);
  };
  for (const group of groups.values()) {
    const material = group.model.material.clone(), rest = new Map();
    if (material.color) material.color.set(0xffffff);                                            // the color moves to each instance
    for (const [geometry, list] of group.byGeometry) {
      if (list.length < minInstances && cut(geometry)) { list.forEach(({ o }) => { o.userData.zone = group.zone; }); skip('drawRange: merging would show the hidden part', list.length); continue; }
      if (list.length < minInstances) { const k = shape(geometry, material.vertexColors); rest.set(k, [...(rest.get(k) || []), ...list]); continue; }
      const mesh = new THREE.InstancedMesh(geometry, material, list.length);
      list.forEach(({ o, m }, i) => { mesh.setMatrixAt(i, m); if (o.material.color) mesh.setColorAt(i, o.material.color); });
      mesh.computeBoundingSphere();
      finish(mesh, group, list);
    }
    for (const list of rest.values()) {
      if (list.length === 1) { list[0].o.userData.zone = group.zone; skip('alone of its kind'); continue; }
      const pieces = list.map(({ o, m }) => {
        const g = plain(THREE, o.geometry, material.vertexColors).applyMatrix4(m), n = g.attributes.position.count, c = o.material.color || { r: 1, g: 1, b: 1 };
        if (!g.attributes.color) g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3));
        const a = g.attributes.color; for (let i = 0; i < n; i++) a.setXYZ(i, a.getX(i) * c.r, a.getY(i) * c.g, a.getZ(i) * c.b);   // material color times vertex color
        return g;
      });
      const merged = material.clone(), mesh = new THREE.Mesh(mergeGeometries(pieces), merged); merged.vertexColors = true;
      let end = 0; mesh.userData.ends = pieces.map((g) => (end += (g.index || g.attributes.position).count / 3));   // last triangle of each source, plus one
      finish(mesh, group, list);
    }
  }
  for (const { o } of gone) { for (const child of [...o.children]) o.parent.attach(child); o.removeFromParent(); }  // children move up first
  root.add(...made);
  return { before, after: before - gone.length + made.length, instanced: made.filter((m) => m.isInstancedMesh).length, merged: made.filter((m) => !m.isInstancedMesh).length, left };
}

// name and userData of the original under a raycast hit: an instance, a piece of a merged mesh, or an object that was left alone
export function sourceOf(hit) {
  const { sources, ends } = hit.object.userData;
  return sources ? sources[hit.instanceId ?? ends.findIndex((end) => hit.faceIndex < end)] : hit.object;
}
```

```js
const report = collapse(THREE, city, { zoneOf: (center) => Math.floor(center.z / 12), keep: (o) => o.userData.moves });
console.log(report);   // { before: 17464, after: 400, instanced: 322, merged: 21, left: { 'alone of its kind': 57 } }
```

Picking afterwards: `sourceOf(hit)` gives the name and `userData` of the original. A merged mesh has
no `instanceId`, so the module keeps the triangle count of each piece and reads `hit.faceIndex`.

The addon `SceneOptimizer.toBatchedMesh()` looks like the same thing. On r188 it returns a mesh with
`castShadow` and `receiveShadow` off, so the shadows leave without a message. Set them again after
it.

## Traps

- **One group is culled as one.** An `InstancedMesh` across the whole city is drawn entirely when
  one copy is in view. Grouping can raise the triangle count: 24.4 to 27.8 million in the worked
  example. Split by zone, about one screen deep.
- **Copies that vanish at the edge of the screen.** The bounding sphere is computed once, at the
  first draw. After moving copies, call `mesh.computeBoundingSphere()`, or set
  `frustumCulled = false` for a group that is always around the camera.
- **Mirrored copies turn inside out.** A negative scale works on a plain `Mesh`, not in an instance,
  a batch or a merged geometry. `collapse()` leaves them separate. Flip the triangles of a second
  geometry instead.
- **Transparent copies** are drawn in the order of their index, not by distance. Sort the matrices
  back to front, or use `alphaTest` or `alphaHash`.
- **A buffer that is too small.** `count` can go down and up again, never above the size given at
  creation.
- **`BatchedMesh` on the WebGL 2 fallback, on Apple GPUs,** takes about four times longer than it
  should, because of the way its flat varying is read. One line before the first frame:
  ```js
  const gl = renderer.backend.gl, ext = gl && gl.getExtension('WEBGL_provoking_vertex');   // gl is undefined on WebGPU
  if (ext) ext.provokingVertexWEBGL(ext.FIRST_VERTEX_CONVENTION_WEBGL);
  ```
- **Writing every matrix because three moved.** `mesh.instanceMatrix.addUpdateRange(i * 16, 16)` for
  each changed copy, then `needsUpdate = true`. The renderer clears the ranges itself.
- **Instances remove draws, not vertices.** 5,000 trees of 2,000 triangles are 10 million triangles
  in one draw. Add a coarser geometry for far zones. Trees beyond 120 m: one picture each,
  `plants.md` in `scenario-threejs-worlds`.

## Levels of detail without popping

Swap the geometry of a whole zone, by its distance: `mesh.geometry = kits[level][kind]`, same
matrices, same material, no new program. Keep full detail in the zone people stand in. In the worked
example, small objects went one level lower everywhere, every average passed, and the pots on the
nearest table had visible facets.
