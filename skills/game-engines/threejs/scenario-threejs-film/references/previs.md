# Previs: the code render as the guide of a video model

Code is exact in time and space. A video model is rich in materials, faces and weather. In previs,
code keeps the first and hands over the second.

| The code render fixes                   | The video model invents            |
| --------------------------------------- | ---------------------------------- |
| Length of each shot, cuts, frame rate   | Materials, texture, weather        |
| Camera path, lens, height, framing      | Faces, clothes, hair               |
| Place, size and direction of every mass | The real identity of each stand-in |
| Path and timing of what moves           | Fine motion: cloth, water, smoke   |
| Which light is on, and from where       | The final quality of that light    |

If the guide leaves something open, the model decides it. If the guide is ambiguous, it decides
wrong.

## Make the guide

1. Keep the same page and the same timeline. Add a `previs` look: one flat color per thing, neutral
   light, a soft shadow on the ground.
2. Remove what the model would copy as material: grain, vignette, lens blur, shutter blur, glow,
   titles, textures.
3. **Make shapes say what they are.** A car has a nose, a person has a head, two arms and a
   direction. A bent lamp post can come back as a snake.
4. One saturated color per hero, gray for the set. Write the list: "blue = the oil lamp, yellow =
   the brass compass".
5. Keep moves slow, and every shot 2 s or longer. A pan takes 7 s or more for one frame width.
6. **Close the shutter and the lens**: `shutter: 0` in `timeline()`, a lens radius of 0. The four
   moments of `--samples 4` then fall on one instant and only smooth the edges. With the default
   shutter they leave four copies of what moves.
7. Render each shot as its own clip, with `--params look=previs --samples 4`, at the size and rate
   that the model takes. Read them with `model_schema_get`.

```js
const PREVIS = new URLSearchParams( location.search ).get( 'look' ) === 'previs';
const film = timeline( { fps: 24, duration: 6, shots, shutter: PREVIS ? 0 : .5 } );      // and openLens( ..., { radius: PREVIS ? 0 : radius, focus } )
const paint = ( object, color ) => object.traverse( ( m ) => { if ( m.isMesh ) m.material = new THREE.MeshLambertMaterial( { color } ); } );
paint( table, 0x8a8f94 ); paint( compass, 0xe0a020 ); paint( lamp, 0x2f7fd0 ); paint( books, 0x3fa35a );
scene.environmentIntensity = 0; scene.background = new THREE.Color( 0x2a2d31 ); renderer.toneMapping = THREE.NoToneMapping;
key.color.set( 0xffffff ); key.intensity = 1.6; scene.add( new THREE.HemisphereLight( 0xffffff, 0x777777, 1.6 ) );
```

## Choose what to send

| Need                                       | Send                                                                               | Skill                                 |
| ------------------------------------------ | ---------------------------------------------------------------------------------- | ------------------------------------- |
| The exact camera and timing of a shot      | The guide clip as a video reference, one style still, the color list in the prompt | `scenario-seedance`, `scenario-video` |
| An exact first frame, free motion after it | A finished still of frame 0 as the first frame                                     | `scenario-video`                      |
| An exact start and end                     | First and last frame                                                               | `scenario-video`                      |
| A look for the style still                 | A code still, restyled                                                             | `scenario-image`                      |

A first frame and references are often mutually exclusive. The schema decides.

## Run it with Scenario MCP

1. `recommend` with quality priority, then `search` for the newest. Stop on `no_match`.
2. `model_schema_get`: length, sizes, how many references, whether a video reference is accepted.
3. `upload_asset` for the guide and the still.
4. `model_run` with `dry_run`, on **one** short shot. Then the real run, and `jobs_wait` until
   nothing is pending.
5. Put guide and result side by side at 1 s steps. Compare the cut frames, the place of the hero,
   and the direction of travel. Correct the guide before the prompt.
6. Run the other shots with the same still and the same list.

With nobody there to approve a paid run, stop after step 3 of the first shot: deliver the guide
clips, the color list and the prompts.

For each shot, ask for sound without music, or for none. The score is made once, over the finished
cut: `scenario-audio`, then `scenario-video-assembly` to join clips, or `film_sound.mjs mix` and
ffmpeg.

Words, prices, logos and screens are never left to the model. Render them in code on a transparent
page and lay them over the result: [export.md](export.md#a-film-with-a-transparent-background).
