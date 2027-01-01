# Method: contract, passes, critic

## The contract

Write it before any code, keep it in the project, and change it only on purpose. Half a page is
enough.

```
SUBJECT      one sentence a stranger would understand
REFERENCE    files, and which part of each counts (shape, light, material, mood)
MUST SHOW    five things without which it is not this subject, most important first
DEVICES      the slowest one that must work, its screen, its input
BUDGET       first picture in s, download in MB, frame in ms per device, draw calls, texture MB
DELIVERY     folder or single file, online or offline, oldest browser
SOURCES      what is code, what is generated, what the client supplies
OUT          what this version does not do
PROOF        cameras, times, profiles that will be captured and measured
```

"MUST SHOW" is the line that saves projects. For a mechanical octopus: eight arms, plates that
overlap, brass joints, a glass dome with a visible mechanism, two lens eyes. A critic checks these
five first.

## The layout file

One module, no imports, only numbers in meters, read by every part of the build and by the tests.

```js
export const SPACE = { eye: 1.62, wall: 0.12, eaves: 4.4, ridge: 6.3 };
export const ROOMS = [ { id: 'living', x: 8.4, z: 0, w: 7.8, d: 6.6 } ];
export const OPENINGS = [ { id: 'patio', wall: 'north', from: 9.2, to: 11.6, sill: 0, head: 2.5 } ];
export const CAMERAS = { living: { position: [15.8, 1.5, 3.6], target: [8.4, 2.2, 3.0], fov: 62 } };
```

Write a check beside it: rooms do not overlap, every opening lies inside its wall, every door has a
clear floor area, a stair ends exactly at its floor, no camera stands inside furniture. The check
costs ten minutes and finds errors that no render shows from the chosen camera.

## Reading a reference

Look at the picture and write numbers before writing geometry.

1. **Frame:** where the horizon crosses, how wide the lens is, where the subject sits.
2. **Proportions:** pick one part as the unit and measure the others against it. Six ratios are
   enough to hold a likeness.
3. **Counts:** arms, windows, treads, bolts per flange. Counts are the first thing a person checks.
4. **Light:** direction and height of the key from the shadows, hard or soft edges, warm or cool,
   how dark the darkest readable area is.
5. **Materials:** for each, a base color, how sharp its reflection is, what wear it carries and
   where.
6. **Guesses:** what the picture hides (the back, the underside, the mechanism). List each guess,
   and report them at the end.

## Critic

Use a fresh context every time. Give it the pictures, never the story of the build.

```
Here is a reference and N captures of a browser build made to match it.
1. Which picture would a paying client choose, and why, in one sentence.
2. The defects you can point out, worst first, at most six. For each: where, what you see. No causes, no code.
3. The single biggest gap.
4. What already works and must not be touched.
Do not give a score.
```

Then decide. The builder looks for the cause of the biggest gap, fixes that one, and captures the
same views. When the critic and the builder disagree, look at both pictures at full size and say
what you see.

**When to stop.** After one or two rounds. Earlier when the critic lists only taste, or when the
last change is not visible side by side. A third round is worth it only for a defect that breaks a
MUST SHOW line. More rounds add more things, rarely more quality. Keep a frozen copy of each
version, because the best one is often not the last.

**When a round fails twice the same way,** the approach is wrong, not the setting. Change the
technique: a different geometry construction, a baked texture instead of a shader, a generated model
instead of code.

## Words that change the picture

Use the trade's words in a brief, with what must be visible. Add one at a time, with an on/off
switch, and compare before and after.

| Say                                                                  | You should then see                                          |
| -------------------------------------------------------------------- | ------------------------------------------------------------ |
| Roughness contrast (wet beside dry, polished edge on a brushed face) | Highlights that change width across one surface              |
| Contact occlusion, small radius                                      | Objects that sit on the floor instead of floating            |
| Aerial perspective                                                   | Far things lighter, bluer, with less contrast                |
| Warm key, cool fill                                                  | Two color temperatures, form that turns                      |
| Planar reflection broken by ripples                                  | The surroundings, distorted, in the water                    |
| Volumetric light through an opening                                  | Visible beams that fade with distance                        |
| Edge wear, grime in cavities                                         | Lighter ridges, darker corners, never uniform dirt           |
| Depth separation                                                     | Foreground, subject and background at three different values |

Not every technique helps every scene. Choose the ones the reference shows.

## Control panel

For anything tuned by eye, build the panel with the scene: every meaningful parameter live, grouped
by feature, presets saved to a file, and one key to flip between before and after. A slider settles
in seconds what takes many edits. Remove it from the delivery, or keep it behind a query parameter.

## Before you hand over a plan or a piece of code

Read the request again, sentence by sentence, with this table beside it. An empty cell is a hole
that the client will find.

| Each sentence of the request         | Decision and reason    | Setting or code       | Check, with a number                                                             |
| ------------------------------------ | ---------------------- | --------------------- | -------------------------------------------------------------------------------- |
| "parts give their name when touched" | one mesh for each part | the ray and the label | tap every part in the real page: the right name for all of them, open and closed |

- **Write the hard part out.** The tooth of the gear, the reset at a cut, the shader of the blade.
  Naming it instead leaves the work to the reader.
- **A block runs as pasted.** Paste it into an empty page. Imports, renderer switches, sizes and the
  call that starts it are inside, or the line above says where they come from.
- **Count what each new system draws.** Hide it, then show it, with everything else unchanged. If no
  pixel changes, it is culled, behind the camera, or never updated, and no message says so.
- **Totals come from the running page,** never from the size of a file. A library keeps its own
  copies: read the memory after loading, and again after ten minutes.
- **Say what is left out,** and what the client must supply.
