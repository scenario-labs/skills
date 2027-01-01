# Antialiasing

## Choose

| Situation                                                                   | Use                                                             | Condition                                                                                                    |
| --------------------------------------------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Occlusion or bounce light computed over time                                | `traa`                                                          | Every moving object writes velocity                                                                          |
| Thin wires and rails that you build                                         | `neverThinner()`, below, with `traa`                            | 7% of shimmer against 9 to 19% with `msaa`                                                                   |
| Fences and wires of a loaded model, still or slow camera, no occlusion pass | `msaa`, 4 samples                                               | Smooth normal maps. MSAA smooths only the outlines                                                           |
| Objects that cross the frame in under a second                              | `smaa` after tone mapping, or `traa` with shutter blur after it | Fast objects lose their history                                                                              |
| 4K output, graphics card at its limit                                       | `taau` at 0.67                                                  | The same scale on every pass. With lens blur, look for a dark line inside the edge of the subject `[verify]` |
| Phone                                                                       | `msaa`, without the pre-pass                                    | Tile-based chips resolve samples cheaply `[verify]`                                                          |
| Lamps at 5 or more against a dark wall                                      | `smaa` or `fxaa`, after tone mapping                            | Not `msaa`, not `traa`: see below                                                                            |
| WebGLRenderer                                                               | 4 samples in the target, or `SMAAPass`                          | No velocity there                                                                                            |

Never two of them at once. `antialias: false` on the renderer with any chain. The reason depends on
the renderer:

- `WebGLRenderer` with a composer: only the last full-screen triangle would get the samples. You pay
  and see nothing.
- `WebGPURenderer`: each `pass()` without a `samples` option takes those of the renderer, so 4.
  Every scene pass is multisampled, and `traa()` receives multisampled inputs. In a pass written by
  hand, give `samples: 0`.

### The edge of a lamp

Samples are averaged in linear light, before the tone curve. One sample at 20 among three at 0.01 is
still white on the screen, so the edge keeps its stairs, and more samples do not help. SMAA and FXAA
read the display values. Pixels of a middle level in each column of a slanted edge, without bloom:

| Level of the surface | msaa  | traa  | smaa | fxaa |
| -------------------- | ----- | ----- | ---- | ---- |
| 0.8, white paper     | 0.5   | 0.6   | 0.7  | 0.5  |
| 5, a lamp            | **0** | 0.3   | 0.7  | 0.6  |
| 20, a bright lamp    | **0** | **0** | 0.7  | 0.6  |

## Measured on one set

Mean error against 64 samples per pixel, then change between two frames at rest or in motion. Levels
of 255, on the edges of the region. The fallback gave nearly the same values.

|      | Still wires and fence | Crane shot, train at 7 m/s | Walking camera  |
| ---- | --------------------- | -------------------------- | --------------- |
| none | 2.85 / 0.02           | 3.54 / 4.99                | 7.70 / 10.57    |
| msaa | 1.98 / 0.01           | 2.69 / 3.48                | 7.13 / 9.41     |
| traa | **1.80** / 0.42       | 5.16 / 6.52                | 7.56 / **8.50** |
| smaa | 2.01 / 0.02           | **2.30 / 3.17**            | 6.87 / 9.29     |
| fxaa | 2.69 / 0.01           | 2.37 / 3.09                | **6.53** / 8.63 |

Read it this way: TRAA is the best on a still or slow picture. It is the worst on a train that moves
50 pixels per frame. There the history is thrown away and the raw jittered edge shows.

## Silent failures

| Seen                                                                | Cause                                                                                                          | Fix                                                                                                                                         |
| ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Edges crawl with a still camera                                     | `taau()` reads inputs of different sizes. A formula (`color.mul( ao )`) becomes a full-size texture by default | One `setResolutionScale()` on every pass, and `convertToTexture( c, null, null, { resolutionScale } )`. Pixels that move: 0.24%, then 0.05% |
| Stairs around lamps only                                            | The average is made before the tone curve                                                                      | `smaa` or `fxaa`, above                                                                                                                     |
| Smear or ghost on a waving flag, a wind shader, a morph             | `positionNode` moves the vertex and velocity does not know                                                     | Write `positionPrevious`, below                                                                                                             |
| Rain, sparks, thin particles half gone                              | The temporal pass takes them for noise                                                                         | Draw them as an overlay after it                                                                                                            |
| Smear for one frame at each cut, then a pale trace of the last shot | Velocity holds the jump of the camera. The history is kept wherever the old and the new depth agree            | `chain.cut()`: no blur, no history. Proof by command: [proof.md](proof.md)                                                                  |
| A reflection smears or crawls in a slow move                        | The velocity is that of the floor, not of the image in it                                                      | `createMirror()`: [mirror.md](mirror.md)                                                                                                    |
| Sparkling normal map                                                | One sample per pixel of shading                                                                                | More roughness, mipmaps, or `traa`                                                                                                          |
| Wire breaks into dashes far away                                    | Thinner than a pixel                                                                                           | `neverThinner()`, below, with `traa`                                                                                                        |
| SMAA does nothing, but only at first                                | Its two lookup images are still decoding                                                                       | Wait before the first capture                                                                                                               |

## Objects moved in the vertex shader

The velocity buffer knows matrices and skinning. It does not know your formula. A wave of 2.7 pixels
per frame was recorded as 27. With the line below the error fell to 0.01 pixel, on both backends, on
a plain mesh and on an instanced one.

For node materials on `WebGPURenderer`:

```js waving.js
import { Fn, positionLocal, positionPrevious, uniform, vec3 } from 'three/tsl';

export function waving( material ) {
	const time = uniform( 0 ), dt = uniform( 1 / 60 );
	const wave = ( p, t ) => p.add( vec3( 0, 0, p.x.mul( 4 ).add( t.mul( 6 ) ).sin().mul( 0.12 ) ) );
	material.positionNode = Fn( () => {
		positionPrevious.assign( wave( positionPrevious, time.sub( dt ) ) );   // where the vertex was one frame ago. It arrives with the bones and the instance already applied
		return wave( positionLocal, time );
	} )();
	return { time, dt };                                                     // set both before each frame
}
```

Build the wave on `positionLocal` and on the incoming `positionPrevious`, never on
`positionGeometry`. `positionNode` runs after bones, morphs and instances, and its result replaces
theirs: from `positionGeometry`, every blade of an instanced lawn lands on the origin. The wave is
then in the space of the whole mesh. A push along the blade itself has to be turned by the instance.

Particles moved by a compute kernel need the same: keep the previous position in a second buffer, or
draw them in the overlay.

## Thin lines

```js thin.js
import { Fn, cameraProjectionMatrix, float, modelViewMatrix, normalLocal, positionLocal, positionPrevious, screenSize, vec4 } from 'three/tsl';

// A wire, a mast, a rail made of a tube: never thinner than some pixels on the screen, at any distance. radius: that of the geometry, in meters. For a node material on WebGPURenderer.
export function neverThinner( material, radius, pixels = 1.6 ) {
	const grow = ( p ) => { const away = modelViewMatrix.mul( vec4( p, 1 ) ).z.negate(), want = away.mul( pixels ).div( cameraProjectionMatrix.element( 1 ).y.mul( screenSize.y ) ); return p.add( normalLocal.mul( want.sub( float( radius ) ).max( 0 ) ) ); };
	material.positionNode = Fn( () => { positionPrevious.assign( grow( positionPrevious ) ); return grow( positionLocal ); } )(); material.needsUpdate = true; return material;
}
```

The light of one wire, 1 pixel wide, in a slow push at 0.3 m/s. Change from one frame to the next,
on WebGPU and on the fallback:

|                              | none | smaa | msaa              | traa   |
| ---------------------------- | ---- | ---- | ----------------- | ------ |
| As built, 1 pixel            | 48%  | 70%  | 22%, fallback 29% | 16%    |
| `neverThinner()`, 1.6 pixels | 31%  | 18%  | 9%, fallback 19%  | **7%** |

```js wire
import * as THREE from 'three/webgpu';
import { neverThinner } from './thin.js';
export function wire( points, radius = 0.006 ) {                              // points: Vector3 along the wire
	const curve = new THREE.CatmullRomCurve3( points ), material = neverThinner( new THREE.MeshStandardNodeMaterial( { color: 0xb8c2d4, roughness: 0.5 } ), radius );
	return new THREE.Mesh( new THREE.TubeGeometry( curve, 64, radius, 6 ), material );
}
```

The wire gets thicker, not paler: far away it looks a little heavier than it is. Round tubes only,
no flat caps. The command that measures it on your page: [proof.md](proof.md).
