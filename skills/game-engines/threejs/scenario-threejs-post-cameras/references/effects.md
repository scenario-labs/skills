# Effects: settings, and the signs of too much

A good chain changes the picture without being noticed. The right-hand column is what a stranger
names first when an effect is too strong. "Share" is the part of the pixels that changes by more
than 6 levels of 255, measured in a hero shot at night with the settings of this page.

## Contents

- At a glance
- Bloom, lens blur, occlusion, shutter blur
- Grain, vignette, color grading, dithering
- A look in code, or from a file

## At a glance

| Effect       | Start here                                  | Share        | Too much looks like                               |
| ------------ | ------------------------------------------- | ------------ | ------------------------------------------------- |
| Bloom        | strength 0.03, radius 0.55, from emissive   | 0.7%         | Fog. Blacks turn gray. Halos touch each other     |
| Lens blur    | the real lens: millimeters, f-number, focus | 11%          | A model railway. The subject's own hands are soft |
| Occlusion    | radius 0.45 m, scale 1.5, 16 samples        | 6%           | Dirty corners, a dark outline around people       |
| Shutter blur | 180 degrees at 24 per second                | 0.2% at rest | The subject smears. Still things leave ghosts     |
| LUT          | contrast +30% of an S curve, 2% tint        | 23%          | Teal faces. No clean white left                   |
| Vignette     | 0.12                                        | 4%           | A dark oval, visible on a plain wall              |
| Grain        | 0.03                                        | 0%           | Sand. It moves on flat skies before anything else |

The same shot with bloom 0.3, vignette 0.55 and grain 0.09: bloom raised the mean by 9%, the
vignette lowered it by 11%, grain changed 30% of the pixels. All three are easy to like for ten
minutes.

## Bloom

- Give lamps real values: emissive 5 to 20 in half float. Then 0.02 to 0.05 reads as a lens. At 0.10
  blacks turn gray, at 0.30 the street is in fog.
- No threshold. Lamps and signs: read the emissive attachment. Sun on water or chrome: read the
  picture above 1.
- `bloom()` adds five blurs with a total weight of 3. Strength 1 means three times the source.
  `UnrealBloomPass` multiplies by 3 once more.
- Out-of-focus lamps must be discs first, then glow. So bloom comes after the lens.
- Fog does not reach the emissive attachment. A lamp of 8 that the fog reduces to 1.25 in the
  picture still glows like 8. In the `mrt()` of the module, write
  `emissive.mul( rangeFogFactor( near, far ).oneMinus() )`, or `densityFogFactor( density )`, with
  the values of your `scene.fog`. With range fog both attachments then read 1.25.
- The far halo has a reach in pixels. Close to the lamp the glow stays the same at any size. Far
  from it, it depends on the resolution: around a lit window, at 45% of the height, 4.1 thousandths
  at 1080 lines and 0.1 at 2160. For the same picture everywhere:
  `chain.nodes.bloom.setResolutionScale( 0.5 * 1080 / height )`, with the height of the drawing
  buffer, after each resize. The levels then agree within 5%.

## Lens blur

Choose a lens and an f-number. The disc follows. Radius in pixels for a 1920 wide picture, at
infinity, and one meter behind the subject:

| Lens, f-number, focus | Far lights | 1 m behind |
| --------------------- | ---------- | ---------- |
| 24 mm f/2.8 at 3 m    | 1.8        | 0.5        |
| 35 mm f/2 at 3 m      | 5.5        | 1.4        |
| 50 mm f/1.8 at 3 m    | 13         | 3          |
| 85 mm f/1.4 at 3 m    | 47         | 12         |
| 85 mm f/2 at 5 m      | 20         | 3          |

- A wide lens does not blur. A 24 mm picture with a melted background is a fake that people sense.
- 48 taps stay clean up to about 14 pixels of radius. Beyond that, discs show dots: raise the taps,
  or close the lens.
- **`dof()` of three.js averages the sharp subject into the soft background.** Around a bright
  subject, 90% of the pixels just outside the outline moved by more than 10 levels. With the lens of
  this skill, 0.1%, at the same cost.
- **Glass, spectacles, hair cards in focus.** The depth comes from the pre-pass, and the pre-pass
  draws opaque objects only. A transparent subject takes the blur of what stands behind it. Hair and
  leaves: `alphaTest` or `alphaHash`, not `transparent`. Glass: give it an opaque twin that only the
  pre-pass sees. Fine lines on a pane in focus went from a contrast of 65 to 196, out of 255.

For `createChain()` with lens blur on. Call it once after the chain is made, and again after each
new chain:

```js twin
import * as THREE from 'three/webgpu';

export function focusTwin( chain, glass ) {
	const pre = chain.passes.find( ( p ) => p.name === 'pre-pass' ); if ( ! pre ) { glass.material.depthWrite = true; return null; }   // no pre-pass: the lens reads the depth of the picture, and the glass writes its own there
	const twin = new THREE.Mesh( glass.geometry, new THREE.MeshBasicNodeMaterial() ); twin.layers.set( 1 ); glass.add( twin );   // the camera does not show layer 1
	const seen = new THREE.Layers(); seen.enable( 1 ); pre.setLayers( seen );                                    // layers 0 and 1
	return twin;                                                             // no castShadow on it
}
```

- Focus on the eyes, not on the chest. In a move, animate the focus distance with the same curve as
  the camera.
- A focus change must be readable: 85 mm at f/1.4, from 7 to 11 m, works. 60 mm at f/2 did not show.

## Occlusion

- Radius is the size of the contact: 0.4 to 0.6 m in a room, 0.1 on a tabletop. Look at the
  occlusion buffer alone first.
- In the lighting it touches ambient light only. That is correct, and in a scene lit by lamps it
  changes 1% of the pixels. Then also multiply a share of 0.25 to 0.5 onto the picture: 6% changes,
  and things sit on the ground.
- More than half on the picture darkens lamps and bright walls.

## Shutter blur

- 180 degrees at 24 per second is the look of cinema. At 60 per second on a live page, the same
  formula gives streaks as long as in a film. Use 90 there, or leave it out for play.
- Checked against 32 averaged sub-frames of a train at 7 m/s. Error without blur 6.4, with this
  chain 2.2, with raw velocity 9.3.
- **Wheels, propellers, fans.** A velocity is a straight line, and a spoke moves in a circle.
  Rotation between two frames at 24 per second: 60 km/h on a car wheel is 47 degrees, so 23 in the
  exposure. Use the `wheels` option of the WebGPU chain.

| Turn during the exposure | No blur | By velocity | Along the circle |
| ------------------------ | ------- | ----------- | ---------------- |
| 6 degrees                | 1.0     | 0.6         | 0.5              |
| 23 degrees               | 1.7     | 2.1         | 0.9              |
| 60 degrees               | 2.6     | 4.8         | 1.5              |

Mean error on the whole picture, in levels of 255, against 64 averaged moments, on both backends.
Past about 10 degrees, blur by velocity is worse than none. What remains: highlights turn with the
rim, where real ones stand still. With more than one turn in the exposure, the blur stops at one
turn.

- Cap the smear at 5% of the frame.
- Off on the frame of a cut, and off for a still.

## Grain, vignette, color grading, dithering

- Grain: zero mean, white noise, one pixel, new every 1/24 s, weakest in black and in white. It goes
  after tone mapping. `film()` of three.js multiplies: it brightens the picture (mean 72 to 79 at
  0.35) and leaves blacks clean.
- Patterned noise (interleaved gradient) as grain shows a woven hatch at full size. Keep it for
  sample offsets.
- Vignette: under 0.15. If the light already leads the eye, it is not needed.
- Grade last, on the finished chain. A middle gray must stay gray within 2 levels. Skin and the
  brand color are checked by number.
- Dithering is the whole answer to bands: flat steps on a dusk sky fell from 9 pixels to 1. It costs
  nothing measurable. An 8-bit texture anywhere before it brings steps of 150 pixels that cannot be
  repaired.

## A look in code, or from a file

`createLut( look )` of the chain bakes this function into 33 steps in half float. Input and output
are display values from 0 to 1.

```js look.js
// The look of the film, on display values 0..1: a little contrast, cool shadows, warm lights, grays stay gray in the middle.
const mix = ( a, b, k ) => a + ( b - a ) * k, sm = ( a, b, x ) => { const t = Math.min( 1, Math.max( 0, ( x - a ) / ( b - a ) ) ); return t * t * ( 3 - 2 * t ); };
export function look( [ r, g, b ] ) {
	const curve = ( v ) => mix( v, v * v * ( 3 - 2 * v ), .32 ) * .985 + .008; let c = [ curve( r ), curve( g ), curve( b ) ]; const l = .2126 * c[ 0 ] + .7152 * c[ 1 ] + .0722 * c[ 2 ];
	c = c.map( ( v ) => mix( l, v, 1.08 ) ); const sh = sm( .38, .02, l ), hi = sm( .5, .95, l ), cool = [ - .004, .001, .008 ], warm = [ .022, .006, - .026 ];
	return c.map( ( v, i ) => Math.min( 1, Math.max( 0, v + cool[ i ] * sh * Math.min( 1, l * 14 ) + warm[ i ] * hi ) ) );
}
```

A `.cube` file from a grading tool works too. It must be made for a picture that is already in sRGB,
and not for camera log footage.

```js cube
import { loadLook } from './chain_webgpu.js';
export const lut = await loadLook( 'look.cube' );                        // your file, next to the page. Then createChain( renderer, scene, camera, { lut } )
```

`loadLook` converts to half float. The loader's default is 8 bits. At 32 bits, linear filtering is
missing on some phones. The file and the function gave the same picture: 0.1% of the values differed
by more than one level.
