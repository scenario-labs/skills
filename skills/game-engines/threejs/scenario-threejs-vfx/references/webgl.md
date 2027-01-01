# The same effects on WebGLRenderer

`fx_gl.js` holds the GLSL form of the parts that differ. It ran on `WebGLRenderer` r188 with the
same sheets, by day and by night: fireball, explosion, smoke, flame, waves, half-size pass with its
join.

| Part                       | `WebGPURenderer`, both backends                             | `WebGLRenderer`                                                                       |
| -------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Material                   | `MeshBasicNodeMaterial`, `fragmentNode`, `CustomBlending`   | `ShaderMaterial`, `premultipliedAlpha: true`, `NormalBlending`                        |
| Time                       | `fxTime.value`                                              | `clock.value`, one uniform object shared by all materials                             |
| Depth for the soft fade    | One `viewportDepthTexture()`, or the depth of the main pass | `DepthTexture` on the main target, passed as a uniform                                |
| Post chain                 | `createFxPipeline`                                          | `createFxPipelineGL`                                                                  |
| Instance data              | `attribute('fxA', 'vec4')`                                  | `attribute vec4 fxA;`, same `InstancedInterleavedBuffer`                              |
| Bloom                      | Included                                                    | `UnrealBloomPass` in your composer                                                    |
| Floor marks                | Projected box                                               | `DecalGeometry`, or the box with the same depth texture `[verify]`                    |
| Fog                        | `fxFog(scene.fog)`                                          | None: a `ShaderMaterial` gets no fog unless you write it. Mix the fog color times `a` |
| Beam, shield, warning zone | `hold.js`, `zone()`                                         | Not ported                                                                            |
| Dissolve, rim, burns       | `fxSurface`                                                 | `onBeforeCompile` `[verify]`                                                          |

```js
import { WebGLRenderer, Color } from 'three';
import { fxNoise } from './fx/noise.js'; // scripts/fx, copied beside this file
import { clock, createSheetGL, createCometsGL, createFxPipelineGL } from './fx/fx_gl.js';

const pipe = createFxPipelineGL(renderer, scene, camera), noise = fxNoise(); // renderer: antialias false, the main target has 4 samples
const boom = createSheetGL(pipe.heavy, { map, info, noise, pipe, sun: new Color(2.6, 1.9, 1.3), sky: new Color(0.5, 0.6, 0.8), order: 12 });
const comets = createCometsGL(pipe.heavy, { noise, pipe });
boom.spawn({ at, vel: [0, 0, 0], now: clock.value, life: 0.85, size: [0.5, 1.5], drag: 5, heat: 1.08 });
pipe.fire({ at, now: clock.value, radius: 3, life: 0.42, strength: 0.022 });

function frame(now) { clock.value = now; pipe.render(); } // draws the scene, the effects and the screen
// after renderer.setSize(): pipe.resize()
```

`map` is the PNG of the sheet, `info` the JSON beside it. The spawn arguments are those of the node
version.

## What bites on WebGL

- Read the depth in the pass that draws the smoke, never in the pass that writes it. Sampling the
  attached depth texture gives a feedback loop and a black picture.
- The tone curve and the output color space come once, in the last draw:
  `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. In a render target
  `WebGLRenderer` applies no tone curve.
- `pow()` of a varying is dangerous at edges. Multisampling extrapolates it slightly under 0, `pow`
  returns NaN, and bloom spreads the black dot. Clamp first. The fallback of `WebGPURenderer` does
  the same, and WebGPU does not show it.
- `gl_PointSize` is capped and `THREE.Points` is clipped when its center leaves the screen. Use
  instanced quads.
- A new project with many effects should start on `WebGPURenderer`: one source for both backends.
  For an existing `WebGLRenderer` project, this file is cheaper than a port.
