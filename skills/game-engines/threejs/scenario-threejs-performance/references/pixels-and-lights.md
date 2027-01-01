# Pixels, lights and shadows

For a frame that gets much faster at half resolution, or with an unlit material (the fourth test in
[diagnosis.md](diagnosis.md)). In order of gain for the least visible change. When only the unlit
test changed the time, start at 3.

1. **Cap the pixel ratio.** `Math.min(devicePixelRatio, 2)`, 1.5 on phones. Cost follows the pixel
   count: a ratio of 3 draws 2.25 times the pixels of 2.
2. **Remove blended layers that cover the screen.** Merge three mist planes into one shader. Cut the
   empty border of particle textures, since transparent pixels cost the same.
3. **Stop lighting what glows.** Lanterns, screens, windows, signs in the dark: `MeshBasicMaterial`
   with the emissive map as `map`. Check the fog and the bloom threshold after it. Keep the lit
   material where a lamp visibly lights the object itself.
4. **Reduce the lights each pixel computes** (below).
5. **Freeze shadow maps** that do not move (below).
6. **Cheaper materials on large surfaces.** `MeshPhysicalMaterial` on a floor or a wall costs on
   every pixel of the screen. Keep clearcoat, sheen and transmission for the object people look at.
7. **Effects at half size**, or resolution scaling with a temporal upscaler on WebGPURenderer:
   `scenario-threejs-post-cameras`.

## Many lamps

`WebGLRenderer` computes every light for every lit pixel, whatever the distance. Sixty lamps with a
range of 7 m cost sixty lamps everywhere. In the worked example, this one change took a frame from
84 to 7.8 ms, with the same triangles and the same picture.

| Case                                              | Do                                                                                                                                        |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Lamps that never change, static room              | Bake them into a lightmap: free at run time                                                                                               |
| WebGPURenderer                                    | `ClusteredLighting` from the addons: each pixel reads only the lamps near it. Conditions below                                            |
| WebGLRenderer, a lane, a corridor, a row of rooms | Draw zone by zone, each with the lamps that reach it: below                                                                               |
| WebGLRenderer, open space                         | Keep the 4 to 8 lamps nearest to the camera, moved from a pool of constant size, and paint the far pools of light into the ground texture |

`ClusteredLighting` helps under four conditions, and says nothing when one is missing:

- Assign it before the first render: `renderer.lighting = new ClusteredLighting()`.
- Give every lamp a finite `distance`. With the default, 0, a lamp enters every cluster and nothing
  is saved.
- One cluster holds 64 lamps, and the others go dark. With 100 lamps on one spot, 64% of the light
  arrived. Raise the fourth argument: `new ClusteredLighting(1024, 32, 24, 128)`.
- Point and spot lights only. A lamp with `castShadow`, a `colorNode` or a projected `map` is still
  computed for every pixel.

A light that is added, removed or hidden changes the program of every lit material, which freezes
the frame. Keep the count constant and set `intensity = 0`. A dark light with a shadow still draws
its map, so add `light.shadow.autoUpdate = light.intensity > 0` after each change. One exception: a
light kept at 0 because a material reads its shadow, below.

`zones` are `Box3`, front to back. Each object is on layer zone + 1. The picture stays the same as
long as every zone box holds its objects. The module sorts point lights with a finite `distance`. A
lamp without one, the sun, the sky light and the spots are given to every zone, at full price. The
place of a lamp is read once: name the lamps that travel with `moves`, and they are given to every
zone too. Lit transparent things stay on layer 0: the last pass gets the lamps that reach them.

```js
// light-zones.js: WebGLRenderer computes every light in every lit pixel. A lane or a corridor is drawn zone by zone, each zone
// with the lights that reach it, so the picture stays the same. Every point light needs a finite `distance`.
// Layers: 1 to 30 = zones (set them on your objects), 0 = the rest, drawn last: sky, transparent things. 31 stays empty.
// Every other light (sun, sky light, spots, a point light without a range) is given to all zones. Any background is kept.
// Places are read once, here. moves: (light) => true for a lamp that travels: it is given to all zones too.
export function lightZones(THREE, { scene, zones, margin = 0.7, moves = () => false }) {
  const lights = [], everywhere = [], p = new THREE.Vector3(), view = new THREE.Frustum(), p4 = new THREE.Matrix4(); let most = 0;
  const roomy = zones.map((box) => box.clone().expandByScalar(margin));                            // what sticks out of its box is still drawn
  scene.updateMatrixWorld(true);
  scene.traverse((o) => { if (o.isLight) (o.isPointLight && o.distance > 0 && !moves(o) ? lights : everywhere).push(o); });
  const reach = zones.map((box) => lights.filter((l) => box.distanceToPoint(p.setFromMatrixPosition(l.matrixWorld)) < l.distance + margin));
  reach.forEach((list) => { most = Math.max(most, list.length); });
  lights.forEach((l) => l.layers.disableAll());
  reach.forEach((list, z) => {
    list.forEach((l) => l.layers.enable(z + 1));
    for (let i = list.length; i < most; i++) { const dark = new THREE.PointLight(0, 0, 0.01); dark.layers.set(z + 1); scene.add(dark); }  // same count, same programs
  });
  // lit glass stays on layer 0, drawn last: the lamps that reach it light that pass too. An opaque lit object left there gets no zone light and turns dark without a message: name it
  const unzoned = [], glass = [], lit = (m) => m.lights !== false && !m.isMeshBasicMaterial;
  scene.traverse((o) => { if (!o.isMesh || !o.layers.isEnabled(0)) return; const m = [o.material].flat().filter(lit); if (m.some((x) => x.transparent)) glass.push(new THREE.Box3().setFromObject(o)); if (m.some((x) => !x.transparent)) unzoned.push(o.name || o.uuid); });
  lights.forEach((l) => { if (glass.some((box) => box.distanceToPoint(p.setFromMatrixPosition(l.matrixWorld)) < l.distance)) l.layers.enable(0); });
  if (unzoned.length) console.warn(`lightZones: ${unzoned.length} lit objects have no zone and lose the lamps: ${unzoned.slice(0, 5)}`);
  const casting = [...everywhere, ...lights].filter((l) => l.castShadow), live = casting.filter((l) => l.shadow.autoUpdate);   // a map that you froze stays frozen
  everywhere.forEach((l) => l.layers.enableAll());
  casting.forEach((l) => { l.shadow.camera.layers.enableAll(); l.shadow.autoUpdate = false; });    // casters of every zone, or a shadow stops at the border of its zone
  return {
    most, total: lights.length, unzoned,
    render(renderer, camera, { order = zones.map((_, i) => i), shadows = true, all = false } = {}) {            // all: for the warm-up, zones behind the camera included
      const mask = camera.layers.mask, auto = renderer.autoClear, matrices = scene.matrixWorldAutoUpdate, back = scene.background;
      scene.updateMatrixWorld(); if (!camera.parent) camera.updateMatrixWorld();
      scene.matrixWorldAutoUpdate = false;                                                        // once per frame, not once per zone
      view.setFromProjectionMatrix(p4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
      renderer.autoClear = false; renderer.clear();
      if (back) { camera.layers.set(31); renderer.render(scene, camera); scene.background = null; }   // alone and first: left in the scene, it would cover the zones already drawn
      if (shadows) live.forEach((l) => { l.shadow.needsUpdate = true; });                          // drawn once, by the first zone
      for (const z of order) { if (!all && !view.intersectsBox(roomy[z])) continue; camera.layers.set(z + 1); renderer.render(scene, camera); }
      camera.layers.set(0); renderer.render(scene, camera);
      scene.background = back; camera.layers.mask = mask; renderer.autoClear = auto; scene.matrixWorldAutoUpdate = matrices;
    },
  };
}
```

```js
const zoner = lightZones(THREE, { scene, zones });
renderer.setAnimationLoop(() => zoner.render(renderer, camera));
// in the warm-up, zones behind the camera too: draw: () => zoner.render(renderer, camera, { all: true })
```

It costs one scene traversal per zone, on the main thread, one more for a `scene.background`, and
more draws, since instances are split by zone. Use 6 to 12 zones, not 60. When the processor is the
limit, on a phone for example, use fewer. An opaque lit object left on layer 0 loses the lamps and
turns dark: the module names it in the console.

## Shadows

Each directional or spot light with a shadow draws its casters again, each point light up to six
times. These draws and triangles are in the counters of `tj.mjs measure`.

- **Static light, static casters:** `light.shadow.autoUpdate = false`, then
  `light.shadow.needsUpdate = true` once, and again when something moved. After a lost context too.
  `lightZones()` leaves such a map frozen.
- **A few moving casters in a static set:** one frozen map for the set, one small map on another
  light for the movers. Leave that second light at intensity 0, or it adds light, and read its map
  with `shadow( light )` in the material `[verify]`. Its `autoUpdate` stays true: the rule on dark
  lights does not apply to it.
- **Casters:** a piece of fruit on a table inside the shade of an awning casts nothing anyone sees.
  Turn `castShadow` off by kind, then compare the pictures.
- **Tight frustum.** A 1024 map on 20 m is sharper than 4096 on 200 m.
- **Never six shadowed point lights.** One shadowed spot from above reads the same.
