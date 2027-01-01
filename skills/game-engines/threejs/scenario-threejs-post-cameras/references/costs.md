# Costs, and what to cut

One set: a station at night, 368 draws in the picture, shadows, a mirror in the puddles. Whole
frames, best of five tries, all variants alternating in one run, on a fast desktop graphics card.
Read the ratios. Your own numbers: `tj.mjs measure` of `scenario-threejs-expert`, once per variant.
For a budget pass by pass on `WebGPURenderer`: `new THREE.GPUTimer( renderer )`, `begin()`, one
pass, `await end()`, with the loop running. `trackTimestamp` and `resolveTimestampsAsync()` do
nothing on r188.

## What you save by switching off each effect

| Effect                                   | WebGPU 1080p      | WebGPU 4K      | Fallback 1080p | WebGLRenderer 1080p             |
| ---------------------------------------- | ----------------- | -------------- | -------------- | ------------------------------- |
| Whole chain                              | 2.4 ms, 466 draws | 7.6 ms         | 3.3 ms         | 2.4 ms, 308 draws               |
| Lens blur                                | 0.4               | 2.0            | 0.6            | 0.6                             |
| Ambient occlusion, half size             | 0.3               | 1.6            | 0.3            | 0.5                             |
| Bloom                                    | 0.2               | 0.4            | 0.2            | 0.2                             |
| Temporal antialiasing                    | 0.15              | 0.6            | 0.2            |                                 |
| Shutter blur                             | 0.05              | 0.6            | 0.1            |                                 |
| LUT, vignette, grain, dithering, rain    | under 0.1 each    | under 0.2 each | under 0.1      | under 0.1                       |
| Picture alone                            | 0.9               | 2.3            | 1.5            | 1.5 with 4 samples, 1.3 without |
| Phone set: 4 samples, bloom, LUT, finish | 1.3 ms, 380 draws | 2.9 ms         | 1.9 ms         |                                 |

- **The pre-pass costs the processor.** It draws the opaque scene again: about 80 draws here,
  several hundred in a rich scene. Occlusion, temporal antialiasing and shutter blur share it.
  Remove only one of the three and it stays.
- **Pixels decide.** From 1080p to 4K the cost of the lens grew five times and that of the picture
  two and a half times.
- **`taau` at 0.67:** 7.2 ms against 9.1 at 4K. At 1080p it gains nothing, because the processor was
  the limit.
- `dof()` of three.js and the lens of this skill cost the same within noise: 1.8 to 1.9 ms at 1080p,
  for a frame of 1.4 without blur.

- **A planar mirror** draws the scene once more: 46 calls on 254 in the set of
  [mirror.md](mirror.md). `mirror.hidden` and `scale` are the two levers.

## Cut in this order

1. **Lens blur** while the user moves or plays. Keep it for stills and for shots with one subject.
2. **Occlusion to half size**, then to none with baked `aoMap`. Never cut its samples: 8 in place of
   16 saved almost nothing and changed 2.9% of the pixels.
3. **The pre-pass.** Drop occlusion, temporal antialiasing and shutter blur together, and use 4
   samples. This is the phone set.
4. **Pixel ratio** to 1.5, then to 1.
5. **Bloom, LUT, vignette, grain, dithering stay.** Together they cost little, and they carry the
   look.

## Phone

No phone was measured for this skill `[verify]`. Start from the phone set, given to
`createChain( renderer, scene, camera, phone )` on a `WebGPURenderer( { antialias: false } )`. A
mirror fits in it as it is: `{ ...phone, mirrors: [ mirror ] }`.

```js phone
export const phone = { aa: 'msaa', ao: null, dof: null, motion: null, bloom: { strength: 0.035, radius: 0.55, from: 'emissive' } };
```

Then measure on the device after five minutes, when it is warm. `scenario-threejs-performance` has
the adaptive quality loop.
