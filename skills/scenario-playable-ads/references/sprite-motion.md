# Moving sprites: any body, any direction

Most playables need no sprite sheet. Generate one only when a character visibly travels for a while
and the way it moves is part of what the viewer reads (a hero walking an arena, a runner, a creature
marching a path). When a sheet is needed, it is one generation, one `sheets` entry in the manifest
and one `PA.actor` in the game. Never generate a sheet per direction or per frame.

## Does it need a sheet?

| Case                                                                                           | What to make                                                                                   |
| ---------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Pieces that are tapped, dragged, poured, merged or pulled (sort, merge, pin pull, match)       | plain sprites in the normal sheet; motion is tweens                                            |
| Things that slide, drop, pop or teleport between spots (cards, tiles, a shooter on a conveyor) | plain sprites; tweens                                                                          |
| Walking units under about 60 px, a crowd, a swarm of walkers                                   | one sheet for every walker type, 2 frames each (one leg forward, then the other), subtle `bob` |
| Blob, ball, slime, ghost, hover robot, jelly; vehicles and projectiles seen from above         | one still (`grid [1, 1]`) and `PA.actor` procedural motion or `rotate`                         |
| A character that travels on screen for seconds and whose gait the viewer sees                  | a sheet: the motion set below (4 frames when it is big on screen)                              |
| The recording shows the character only standing (a mascot, a shopkeeper, a boss)               | one still; idle `breathe`, plus one or two pose stills if they react                           |

Every body that walks gets at least two frames, one leg forward and then the other, and a subtle
bounce of 2 to 3% of its height per footstep: a still that slides, bobs or splits its legs reads as
broken. Stills with procedural motion stay right only for bodies without legs (blobs, hover bots,
vehicles, projectiles) and for characters that only stand.

| Step | What                                                                                   |
| ---- | -------------------------------------------------------------------------------------- |
| 1    | Pick the motion set from the table below: which rows to generate, how many frames      |
| 2    | One image edit: the cut-out from a recording frame as the reference, the prompt below  |
| 3    | One `sheets` entry; `prep_assets.py` writes one atlas and prints warnings              |
| 4    | Look at `assets/raw/<name>_sheet_check.png` once: a sharp onion skin is a steady cycle |
| 5    | `PA.actor(name, opts)`: `update(dt, vx, vy)` and `draw(c, x, y)`; it picks the view    |

Three bodies were built this way in past builds, each from one image edit at 2048 x 1024 with a
transparent background: a 3/4-view biped (2 rows of 4), a crab seen from the side and the front, and
a flying dragon seen from the side and the front.

## 1. The motion set (when a sheet is needed)

Generate the fewest rows the game shows. Mirroring gives the other side for free, procedural motion
makes one still frame look alive, and 4 frames is enough at ad size (2 for a crowd).

| Body, as the camera sees it                                 | Rows to generate                   | Frames | `PA.actor` options                                   |
| ----------------------------------------------------------- | ---------------------------------- | ------ | ---------------------------------------------------- |
| Biped or quadruped, high 3/4 camera (survivor, idle arcade) | `dr` walk; `ur` if it walks away   | 4      | `step`; mirror gives `dl`, `ul`                      |
| Anything seen from the side (platformer, side runner)       | `r` walk (+ `r` jump, 1 to 2)      | 4      | `step`; mirror gives `l`                             |
| Runner seen from behind (crowd runner, lane shooter)        | `u` run                            | 2 to 4 | `step`; `phase` per unit in a crowd                  |
| Enemies coming at the camera (lane shooter, tower defense)  | `d` walk                           | 2 to 4 | `step`; add `r` when they turn on a path             |
| Many legs (crab, spider, bug, robot walker)                 | `r` walk, `d` walk                 | 4      | `step`, `tilt: 3` to `5`                             |
| Blob, slime, ball, ghost, hover robot, jelly                | none: one still (`grid [1, 1]`)    | 1      | `bob`, `squash`, `breathe`, `shadow`                 |
| Flyer (bird, bat, bee, dragon)                              | `r` fly, `d` fly                   | 4      | `fps: 8` to `12`, `bob`, `lean`                      |
| Swimmer (fish, eel)                                         | `r` swim                           | 2 to 4 | `fps: 6`, `tilt`                                     |
| Seen from straight above (car, boat, ship, bug, projectile) | none: one still facing up or right | 1      | `rotate: true`                                       |
| Turret or cannon                                            | base still + barrel still          | 1 each | rotate the barrel in game code, or aim views as rows |
| Snake, worm, train, conga line                              | head + one body segment            | 1 each | chain segments along the path in game code           |

- Add an action row to the same sheet when the game shows it: `attack`, `hit`, `jump`, `carry` (3 to
  4 frames). `PA.actor(...).setAnim('attack')` switches to it.
- Skip a back view nobody sees (enemies that only come toward the camera).
- One-handed weapons, badges and lettering flip with the mirror. When that reads wrong, generate the
  other side as its own row and pass `mirror: false`.

## 2. The prompt

One reference: the character cut out of the clearest recording frame, on white, upscaled about 3x.
Use an image edit that returns a transparent background (`recommend` for `img2img`, then
`model_schema_get` for its size and background fields), at 2048 x 1024 for 4 x 2 cells or 2048 x
2048 for 4 x 4. One row (4 x 1) keeps 2048 x 1024: each cell is 512 x 1024, tall enough for a
standing body. `dry_run` the payload and state the price first; unattended, run it only within the
build's stated budget, else report and stop.

```text
Sprite sheet of the exact <creature | character | vehicle> in the reference image, for a 2D mobile
game. A <cols> by <rows> grid of <n> equal cells on a fully transparent background. No grid lines,
no text, no numbers, no shadows, no ground. The same <subject> at the same size and scale in every
cell, <BASE: centered horizontally, with its lowest point (the feet | the leg tips | the wheels) on
the same baseline near the bottom of every cell | CENTER: its body centered in every cell>.
Row 1, left to right: seen <from the side, facing and walking right | from the front at a slight
high angle, walking toward the viewer | from behind, running away from the viewer | ...>, a
<cols>-frame <walk | run | scuttling walk | wing-flap | swim> cycle that loops: <the beats, e.g.
"legs alternate in pairs and the body rocks slightly" or "wings fully up, wings level moving down,
wings fully down, wings level moving up">.
Row 2, left to right: <the next view>, the same <cols>-frame cycle.
Keep colors, proportions, face and details identical to the reference; only <the legs | the wings |
the fins> and a small body <bob | rock> change between frames.
```

- Name the beats of the cycle: "a walk cycle" alone gives four near-identical poses. For a 4-frame
  walk: "left foot forward, legs passing, right foot forward, legs passing". Check that frames 1 and
  3 put opposite feet forward: the same foot twice reads as a limp.
- Name the moving parts in the last line, so the model keeps the rest frozen.
- One character per sheet. Several small enemies can share a sheet only as separate rows of the same
  views.

## 3. The manifest entry

```json
"sheets": [
  {"name": "hero", "src": "assets/raw/hero_sheet.png", "grid": [4, 2],
   "rows": [{"anim": "walk", "view": "dr"}, {"anim": "walk", "view": "ur"}],
   "height": 200, "alpha_floor": 60},
  {"name": "dragon", "src": "assets/raw/dragon_sheet.png", "grid": [4, 2], "anchor": "center",
   "rows": [{"anim": "fly", "view": "r", "fps": 8}, {"anim": "fly", "view": "d", "fps": 8}]},
  {"name": "slime", "src": "assets/raw/slime.png", "grid": [1, 1], "rows": [{"view": "r"}], "height": 120}
]
```

- `view`: the direction the row faces, as a compass code in screen space: `r`, `dr`, `d`, `dl`, `l`,
  `ul`, `u`, `ur` (`d` is toward the camera).
- `anchor`: `base` (default) puts every frame's lowest point on one baseline: walkers, crawlers,
  wheels. `center` uses the body's core: flyers, swimmers, things seen from above.
- `frames` on a row when it has fewer than `cols`; `fps` on a row that animates by time.
- `height`: the tallest frame's height in the atlas, in px. Draw size is set in the game.
- `normalize: false` keeps rows at their drawn sizes (by default every row is scaled to the first
  row's median height). `cut: "grid"` forces grid cells when blob detection miscounts.

What `prep_assets.py` does: it cuts the frames by connected regions (falling back to the grid),
cleans each one (`alpha_floor`, largest blob), anchors each frame on its eroded core (so swinging
legs, wings and tails never move it), scales and packs every frame into one atlas of equal cells,
and writes `assets/web/<name>.webp` and `assets/web/sheets.js` (included before the runtime;
`{"name": ...}` loads as `PA.img[name]` with no line in `GAME_CFG.images`).

It prints a warning when a walker frame is more than 12% taller or shorter than its row (a different
pose or a bad cut) or when the top of a walker jumps more than 12% of the cell between frames. With
no warning, one look at `<name>_sheet_check.png` is enough: each row's frames with the baseline,
then the onion skin of the row. A sharp body with blurred limbs is right; a blurred body is jitter.

## 4. In the game

```js
const hero = PA.actor("hero", { size: 120, step: 26, bob: 2 }); // walks: feet never slide
const crab = PA.actor("crab", { size: 90, step: 18, tilt: 4, phase: i }); // one per enemy, out of step
const bat = PA.actor("bat", { size: 80, fps: 10, bob: 6, lean: 8 }); // flaps even when hovering
const car = PA.actor("car", { size: 110, rotate: true }); // turns to its heading
const blob = PA.actor("slime", {
  size: 90,
  step: 40,
  bob: 14,
  squash: 0.18,
  breathe: 0.03,
  shadow: true,
});

// update(dt): pass the velocity in logical px per second, even when it is 0
hero.update(dt, vx, vy);
// draw(c): x, y is the anchor (the feet for base, the body for center)
hero.draw(c, h.x, h.y, { alpha: blink ? 0.4 : 1 });
```

- Velocity drives everything: the view (nearest to the heading, mirrored for the other side, with 25
  degrees of hysteresis so it never flickers), the frame (by distance for walkers, by time with
  `fps`), and the procedural motion. A standing walker shows frame 0, or `idle: 'animName'`.
- Path followers (tower defense, runners) pass the path tangent times the speed.
- `a.heading`, `a.view.row`, `a.view.flip` and `a.frame` are readable for QA and debugging.

## Mistakes seen

- **A sheet per direction.** Four generations for four directions: two rows and the mirror do it.
- **Trimming each frame on its own.** The sprite jumps by the trim difference every frame. The atlas
  anchors every frame on one point instead.
- **Frames by time for a walker.** The feet slide. Use `step` (logical px per frame).
- **Eight frames for a 60 px enemy.** Nobody sees them; they cost bytes. 2 to 4 frames.
- **A sheet nobody needed.** Puzzle pieces, sliding tiles, tiny or far units: plain sprites and
  tweens.
- **A walker shipped as a still.** Units with a leg swap, or a crowd with a hop, read as sliding.
  Two frames per walker, one sheet for all of them.
- **A walk cycle for a blob.** One still with `bob` and `squash` reads better and costs nothing.
- **A back view for enemies that only come toward the camera.**
