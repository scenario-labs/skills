# Costs that three.js does not announce

Each line below was found in the r188 source, then counted on a page: the usual code against the
cured code, with the same picture. Nothing warns you about them. Counts are per frame unless stated.
They say how much work disappears, not how many milliseconds: repair what your page measures, not
the whole list.

## See them on your page

`tj.mjs measure` prints `frame.perFrame`: what reaches the graphics API once the page is settled.

| Reading        | Normal                               | Otherwise, look at                         |
| -------------- | ------------------------------------ | ------------------------------------------ |
| `pipelines`    | 0                                    | Two targets, below. The gate fails above 0 |
| `bufferWrites` | About the number of things that move | Shared uniforms, skeletons                 |
| `bufferKB`     | The size of what changed             | Dynamic usage, pools, `uniformArray()`     |
| `copies`       | 0 to 2                               | Soft particles, glass, composer samples    |
| `mipmaps`      | 0                                    | Canvas, video and computed textures        |
| `passes`       | Scene, shadows, effects: count them  | Effects at zero, views, `clearDepth()`     |

## Both renderers

| You write                                                                      | What happens                                  | Count                     | Cure                                                                                                     |
| ------------------------------------------------------------------------------ | --------------------------------------------- | ------------------------- | -------------------------------------------------------------------------------------------------------- |
| Lamps with shadows, dimmed to `intensity = 0`                                  | The shadow map is still drawn                 | 192 draws, 82             | `light.shadow.autoUpdate = light.intensity > 0` after each change. Not when a material reads that shadow |
| A second view: minimap, split screen, `CubeCamera`, `OutlinePass`, `BokehPass` | Every shadow map is drawn again for each view | 278 draws, 181            | Block A                                                                                                  |
| A procedural `Sky` or `SkyMesh`                                                | Shaded under the buildings that hide it       | 1.44 million pixels, 0.28 | `sky.renderOrder = 1`                                                                                    |
| `texture.needsUpdate` each frame on a canvas                                   | The mip chain is rebuilt, whatever the filter | 12 passes, 2 (WebGPU)     | `generateMipmaps = false`, `minFilter = LinearFilter`. Keep mips if it is seen small                     |
| `mesh.count = alive` on a pool of instances                                    | The draw shrinks, the upload does not         | 640 KB, 32 KB (WebGL)     | `instanceMatrix.addUpdateRange(0, count * 16)` before `needsUpdate`                                      |

```js
// A. one set of shadow maps for all the views of a frame
light.shadow.autoUpdate = false;                       // once
light.shadow.needsUpdate = true;                       // each frame, before the first view
```

The first view decides who casts: an object hidden there has no shadow in the others. With a
`CubeCamera`, set `needsUpdate` after its update. Not for cascaded shadows, which follow one camera.

## WebGPURenderer, fallback included unless noted

| You write                                               | What happens                                                                                                              | Count                           | Cure                                                                                 |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------ |
| The same meshes in a HalfFloat target and on the canvas | Two color spaces share one slot, so each mesh gets a new pipeline at every draw. WebGPU only, when type and samples match | 20 pipelines, 0                 | `new RenderTarget(w, h, { type: HalfFloatType, colorSpace: LinearSRGBColorSpace })`  |
| One animated `uniform()` read by 400 meshes             | Written once per mesh                                                                                                     | 800 writes, 1                   | `uniform(0).setGroup(renderGroup)`. Never for a value that differs from mesh to mesh |
| `uniformArray()` that never changes                     | Sent whole for each mesh                                                                                                  | 410 KB, 1 KB                    | `.setGroup(renderGroup)`                                                             |
| `softParticles()` in 8 materials                        | One copy of the depth buffer each, and each copy cuts the render pass                                                     | 8 copies and 10 passes, 1 and 3 | One `viewportDepthTexture()` for all: `softParticles({ viewportDepth })`             |
| `instanceMatrix.setUsage(DynamicDrawUsage)`             | The buffer is sent again even when nothing moved                                                                          | 640 KB, 0                       | Drop it. Set `needsUpdate` when matrices change                                      |
| `colorNode = texture(map)` on still scenery             | One node turns off change detection, `static` and most of `BundleGroup`                                                   | 1,992 objects checked, 1        | `map`, `color`, `roughnessMap` when the node only repeats them                       |
| `bloom()` or a blur at strength 0                       | All its passes run                                                                                                        | 16 passes, 2                    | A second `RenderPipeline` without them. Render the full one once while loading       |
| `sharpen(smaa(color))`                                  | The inner result is copied to one more full-size texture                                                                  | 8 passes, 6                     | `smaa(color).getTextureNode()`. Not with `dof()`: empty picture                      |
| Six `renderer.compute(x)` calls                         | One pass and one submit each                                                                                              | 8 submits, 3                    | `renderer.compute([a, b, c])` when JavaScript changes nothing between them           |
| `clearDepth()` before a second scene                    | A pass of its own, and a copy of the frame                                                                                | 6 passes, 4                     | `autoClearColor = false` around the second render, depth cleared by it               |
| A new environment texture when the sun moves            | Every lit object is built again, once per change                                                                          | 100 objects, 0                  | Give `fromScene()` the same `renderTarget` each time                                 |
| Four views with `setViewport()`                         | One full output pass per view                                                                                             | 8 passes, 2                     | `ArrayCamera`                                                                        |
| `reflector()` and a pre-pass                            | The mirrored scene is drawn in both                                                                                       | 164 draws, 124                  | `reflector({ bounces: false })` unless mirrors face each other                       |
| One `Sprite` with `count` per emitter                   | The shader is built again for each                                                                                        | 41 builds at start, 1           | One `Sprite` for all, `instanceIndex.div(n)` as emitter number                       |

Opaque objects are sorted by depth and not by material, unlike `WebGLRenderer`. With several shaders
in a dense scene, `setOpaqueSort()` by material took pipeline changes from 999 to 7. It gives up
front-to-back order, so measure both.

## WebGLRenderer

| You write                                         | What happens                                          | Count                                    | Cure                                                                                                                        |
| ------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `scene.environment = hdr`                         | The source file stays on the GPU after its conversion | 4K file: 176 MB, 64                      | Block B                                                                                                                     |
| `SkeletonUtils.clone(character)`                  | One skeleton per mesh, not per character              | 12 avatars of 10 meshes: 120 uploads, 12 | Block C                                                                                                                     |
| The same clone during play                        | Every vertex is skinned in JavaScript at first sight  | 196,000 vertices, 16,000, once           | `computeBoundingSphere()` on the skinned meshes of the source, after loading                                                |
| `EffectComposer` given a target with `samples: 4` | Every pass is multisampled                            | 4 resolves, 1                            | Only the scene gets samples: its own target, then `TexturePass`                                                             |
| `compileAsync()` before a composer or glass       | Programs are built for the canvas, not for a target   | 8 more at the first frame, 0             | `warmUp()` in [warm-up.md](warm-up.md), or call it with the target bound                                                    |
| A `BatchedMesh` where nothing moves               | All instances walked and sorted for each pass         | 6,000, 0                                 | `sortObjects = false`, `perObjectFrustumCulled = false`, when most are in view                                              |
| Transparent `DoubleSide` leaves                   | Two draws, and a program change at each               | 400 draws, 200                           | `forceSinglePass = true` on flat cards                                                                                      |
| The same picture loaded by eight calls            | Eight uploads, even with `THREE.Cache`                | 8, 1                                     | Load once, then `texture.clone()`. On `WebGPURenderer` each clone uploads again: one texture, and the repeat in the UV node |

```js
// B. keep the converted maps only. Run it again after a lost context
const pmrem = new THREE.PMREMGenerator( renderer );
scene.environment = pmrem.fromEquirectangular( hdr ).texture; pmrem.dispose();
scene.background = new THREE.WebGLCubeRenderTarget( hdr.image.height, { type: hdr.type, depthBuffer: false } )
	.fromEquirectangularTexture( renderer, hdr ).texture;   // only if the sky is visible
hdr.dispose();

// C. one skeleton per character
function cloneCharacter( source ) {
	const copy = SkeletonUtils.clone( source ), kept = new Map(), a = [], b = [];
	source.traverse( ( o ) => a.push( o ) ); copy.traverse( ( o ) => b.push( o ) );
	b.forEach( ( o, i ) => {
		if ( ! o.isSkinnedMesh ) return;
		const s = a[ i ].skeleton;
		if ( kept.has( s ) ) o.bind( kept.get( s ), o.bindMatrix ); else kept.set( s, o.skeleton );
	} );
	return copy;
}
```

## Find the next one

These were found by reading, not by luck. On any version of three.js:

1. Count first. Take a still page: whatever `perFrame` shows is work for nothing.
2. Search the source for what runs per frame, per object or per view: `updateBefore`, `needsUpdate`,
   `copyFramebufferToTexture`, `renderer.render(` inside an addon.
3. Write the usual code and the cured code side by side, draw both, compare the pictures, then the
   counts.
4. Try to prove yourself wrong. About four suspicions in ten were wrong: the renderer already shared
   the work, or the docs said so.
