# Checks

Run them in this order. Each one exits with 1 when something is wrong.

| Command          | Finds                                                                | Passes when                                             |
| ---------------- | -------------------------------------------------------------------- | ------------------------------------------------------- |
| `film.mjs same`  | A clock, an unseeded number, an effect with a memory                 | Same bytes in order, shuffled, and in a second page     |
| `film.mjs text`  | Words outside the margins, too small, too short, pale, over the hero | No problem in both sizes                                |
| `film.mjs check` | The faults of the table below                                        | `problems` is empty, and each line of `look` was opened |
| `film.mjs sheet` | What only an eye finds                                               | You looked                                              |

## What `check` sees

It reads the finished file, so it also judges a film made by another tool. Every rule was tried on a
film with one planted fault, and on the clean film.

| Planted fault                                                   | Reported as                                                                                                |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| 3 black frames                                                  | `black`                                                                                                    |
| 20 frozen frames                                                | `frozen`: less than 0.4% of the picture changes for 0.4 s                                                  |
| 1 frame from another moment                                     | `one odd frame`                                                                                            |
| A small area that blinks                                        | `flicker`: the sign of the change flips 5 times in a row. One block of the 10 px grid alone goes to `look` |
| A cut blended with the shot before                              | `two shots blended in one frame`                                                                           |
| A cut 2 frames early                                            | `cut is off`, with the frame it found                                                                      |
| An exposure jump at a cut                                       | In `look`: above 1.2 stops, your choice                                                                    |
| No label, or a `bt709` transfer label                           | `color labels`                                                                                             |
| A loop with one frame too many, or a motion that does not close | `the last frame repeats the first`, `the loop jumps`. Needs `--loop`                                       |
| A film with alpha whose background stayed                       | `nothing is transparent`                                                                                   |
| Index at the end of the file                                    | `+faststart` is missing                                                                                    |
| 1 frame lost                                                    | `frame count`                                                                                              |
| Sound 2 s short, 12 dB low, or clipped                          | Length, loudness, peak                                                                                     |
| Effects 120 ms late                                             | `sound off its picture`, needs `--fx`                                                                      |

**Declare what you do on purpose**, or the check cries wolf: `dark` for a black passage, `light` for
a lamp that fails or flares, `events` for hits. A declared change moves to `look`.

Give both formats in one call. The length and the sound of the two are then compared as well.

## What it does not see

Weak composition, a wrong idea, a part inside another, a foot in the air, a cheap material. Look for
them:

1. One sheet of 12 to 16 frames per format: does the story read without sound?
2. `sheet --around 24.0 --n 12` at every hit and every cut: does the motion make sense from frame to
   frame?
3. One frame per shot at full size, then a crop at 200% of the hero, of each contact and of the
   title. Sheets hide what a crop shows.
4. The sound alone, then the picture alone.
5. The film once, as a viewer, on a phone.

**Two things that move close to each other: measure the whole shot, not one pose.** With
`three-mesh-bvh`, call `intersectsGeometry()` and `closestPointToGeometry()` on every frame, and
note the smallest distance. In the test film the bell stayed 0.8 m from the tower, but a school of
fish swam through both, and no still had shown it. Then draw the two as flat masks from the camera.
Outlines that overlap read as a touch, even with meters between them. A gap of 40 px between the two
outlines, at 1080p, was enough. Measure again after each change of a path.

Write the visible defects as a director would, with their timestamp: "4.2, the pawl shows three
copies". Correct the worst ones in one or two rounds, then keep the best version. An endless list
means the shot has the wrong idea.

## Frequent verdicts

| Seen                                        | Do                                                                                 |
| ------------------------------------------- | ---------------------------------------------------------------------------------- |
| Steps in the blur, three copies of an edge  | More moments: `moments( speedOnScreen( ... ) )`                                    |
| Title edges cut with scissors, white fringe | The texture is premultiplied and the shader divides or multiplies by alpha again   |
| Same shot twice                             | Change size by 1.6 or angle by 30 degrees, or cut one                              |
| The hero is lost in the wide shot           | Haze behind it, or a light on it                                                   |
| Nice, but nothing happens                   | Line 4 of the story is missing                                                     |
| The impact has no weight                    | Sound on the frame, music ducked, 3 to 5 cm of camera shake that fades in 0.3 s    |
| The end stops dead                          | Hold the last picture 1.5 to 4 s with one slow sign of life, music tail to silence |
