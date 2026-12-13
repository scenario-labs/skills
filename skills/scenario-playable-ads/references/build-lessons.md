# Build lessons and known gaps

Lessons that held across the archetype builds. Genre-specific tuning, bot patterns and mistakes live
in each `archetype-*.md` guide.

## Game code

- **Act on pointerdown.** Set the move target or the tap result in `onDown`. A quick tap can press
  and release between two frames; acting on move or up loses it. When the verb is a tap, also set
  `onTap`: `PA.input` tracks one finger, and `onTap` gets a second finger's tap (the template sets
  `onTap: onDown`).
- **Keep your own `started` flag** and clear it in `reset()`. `PA.input.touched` survives Replay,
  and the game must wait again after Replay. The template does this.
- **Clamp actors to a traced floor polygon** of the plate, inset per actor size, so nobody walks on
  walls, water or the HUD.
- **A 4-direction walk is 2 rows mirrored.** Draw the front and back rows, mirror them for the other
  side, and step frames by distance walked (one frame per about 26 px), not by time.
- **Every walker walks.** A body with legs that travels on screen gets at least two frames, one leg
  forward and then the other, and four when it is big on screen. This holds at crowd size too: one
  sheet holds every walker type.
  - Add a bounce of 2 to 3% of its height per footstep.
  - Offset the cycle per unit in a crowd, so the units do not step together.
  - A still that slides, bobs or splits its legs is a placeholder only. Check the legs at game size.
  - Bodies without legs (a blob, a hover robot, a vehicle, a projectile) and characters that only
    stand stay stills.
- **A boss drops in onto the floor** (about 0.65 s from above, with a shake). It never pops in
  mid-air or under the HUD.
- **Auto-fire always targets the boss** once it is on screen. Helpers must not reward hugging the
  boss: slow their hits on it, or the losing path wins.
- **Pieces at the game's scale.** Measure piece sizes on the frames and match them. A thin swarm, a
  carpet of tiny units, or a payoff on the horizon reads as off-model. In 3D, match the camera
  framing instead: the hero's screen size and position and the horizon height.
- **The PLAY FREE pill in plain logical coordinates,** so `PA.pillRect` is right.
- **Redraw every number baked into HUD crops.** Paint it out with row-profile fills, then draw it
  live.
- **Crop off or lock every non-functional control** in HUD crops (a pause tab, unused ability
  buttons). A locked control shows a padlock and a toast, never a CTA. Locked abilities double as
  the tease.
- **Banners clear of the hero:** the top band when the hero is low, the lower band when it is high.
- **Timed or moving hint targets** (an air jump, a closing gap) use
  `PA.draw.hintHand(c, at, null, {urgent: true})`.
- **`PA.hit` under a transformed context** registers the coordinates it is given and fails silently.
  Pop the transform before drawing buttons.
- **Freeze the world once the result shows:** no boss charge, no new damage numbers, no spawns. Hide
  the hint hand.
- **The hint's tip never covers the instruction text.**
- **Slow motion only through `PA.setTimeScale`.** Never tween `PA.timeScale` yourself.
- **Simulation games keep their own fixed-step accumulator** (physics, pins, liquids), so QA at
  speed 2 and a slow device give the same result.
- **Nothing in the game opens the store.** No booster, hint button, locked feature or decorative
  tile calls `PA.net.cta`. Only the install pill and the end card do.
- **The loop earns its length.** Something changes every few seconds: the board, the speed or the
  stakes. Fill a long cap with escalation, never with identical taps.
- **Counters show the game's own number.** Count up by the reward the viewer just saw, from a start
  value taken from the recording. A currency that jumps by thousands on a "+375" reward reads as
  broken.
- **End-card art is cropped to the hero.** Crop key art to the character or product, then frame it
  or cut it out. Never paste it as a flat square with a cut-off line of its own copy.

## Places, props and physics

Before QA, look at each storyboard frame as a person who knows how things behave would. When a frame
breaks one of these, fix the layout, not the check. The read that feeds them is
[gameplay-read.md](gameplay-read.md).

- **Everything at rest sits on what holds it in the recording.** Buildings, props and characters sit
  inside the platform, island, shelf or floor that holds them, with a margin from its edge, never
  over air. Their base touches the ground with a contact shadow, at a believable scale to each
  other. A boat rests on water, and a jump, a fall or a flier follows the recording instead.
- **Check placement by footprint, with a short script of your own** (none ships). Centers placed by
  eye on a coarse grid leave pieces hanging off an edge.
  1. Trace the walkable surface on the plate as a polygon, cut out what is not walkable, and shrink
     it by about 10 px.
  2. Measure each piece's ground footprint from its cut-out's alpha, at its largest size.
  3. Require every footprint, contact shadow and empty-slot outline inside the surface that holds it
     in the recording: the walkable surface for a unit, the ground it was cut from for an obstacle
     (a rock, a wall), the water for a boat. No two resting footprints may overlap; a contact the
     recording shows, such as a pickup, may. Save an overlay image of the result.
- **Special units at the game's scale.** Measure a hero or champion unit against a normal unit on a
  recording frame and keep that ratio.
- **Seat pieces by their face, not their image center.** A sprite of a thick tile, a stack or a
  piece on a plate carries its side and shadow below the face seen from above.
  - Measure where the top face's center sits on the cut-out, as a fraction of the image height.
  - Draw so that point lands on the cell center traced from the plate, and stack layers upward.
  - Check one storyboard frame zoomed in on a cell.
- **Containers have a back and a front.** Draw anything that catches pieces (a cart, a jar, a
  basket) in two layers from one sprite: the whole container behind the contents, then its front
  face, cropped from the rim line down, over them. The pile then reads as inside.
- **Props behave like the real object.** Watch the recording zoomed in where things meet the prop.
  - An opening swallows what walks into it: draw the unit over the prop, clipped to the dark
    opening, shrinking and fading only when the recording shows it. It leaves the other opening the
    same way.
  - The parts on the ground are solid: steer the crowd around them, never through.
  - The raised parts hide what passes under them. Measure the prop's lowest edge per x on its
    cut-out: feet above that edge draw before the prop, feet below it after.
- **Shots leave from the muzzle:** the tip of the barrel or the end of a wand, measured on the
  sprite for each level and view, never the sprite's center.
- **Outcomes follow the game's own logic.** A hazard that reaches the hero does what it does in the
  game (costs health, a shield or the round), never a softer effect invented to avoid a loss. A pin
  leaves through its wall, a door swings on its hinge, and falling things land where they fall.
- **Keep the game's own screen flow.** A shop or a build screen behind its own button stays behind
  it. Flatten a second screen onto the first only as a choice written in the brief.

## Physics and levels

- **One shared simulation module.** Put the level, the physics and the hint table in `src/sim.js`,
  which runs in the ad and in Node. Include it before `game.js` with a second `<!-- include: -->`.
- A Node script that plays the route finds unreachable ledges and loops before any browser run. It
  can also enumerate every move order of a puzzle and write the hint table.
- **Scrolling levels are drawn in code.** For a level taller than the screen:
  - draw the blocks into one offscreen canvas at boot, from colors sampled on the frames;
  - scroll a camera that follows the hero, clamped to the level;
  - draw the plate behind it at about 0.25 parallax.

## Libraries

- Vendor any library locally, pin it, and tree-shake it. Never load from a CDN: `build.py` refuses
  external references.
- An include whose path ends in `.min.js` or sits under `vendor/` is not scanned for `fetch` or
  storage calls. Zero network requests at run time is still checked by `qa.py`.
- Keep `vendor/package.json`, the lock file and the built bundle. `node_modules` is restorable with
  `npm ci`.

## Known gaps in the runtime and scripts

These are not built. Work around them in the game's own code and write the gap in `notes.md`:

- `PA.input` tracks one pointer. A game whose controls need two thumbs collapses to one finger (see
  [unknown-genre.md](unknown-genre.md)).
- No `PA.world(w, h)` to center a fixed-size world on non-9:16 screens.
- No `PA.camera` for follow, clamp and world-to-screen in scrolling levels (about 15 lines per
  game).
- No plate-space helper (`toPlate` / `toLogical` with a contain fit): about 40 lines per plate-based
  game, described in [archetype-merge.md](archetype-merge.md).
- One-axis QA bots (crowd runner, lane shooter) need the game's drag gain to convert `move`.
- No plate inpaint step for static road markings the game redraws scrolling.
- Paint-outs of baked HUD numbers are hand-written Pillow code.
- No helper fits a path to a mask for loop and track genres.
- None of the bundled fonts is pixel-style. A pixel-art HUD needs the user's font or another OFL
  pixel face.
- `asset_download` returns one signed URL per asset. Keep take counts low, then regenerate only the
  bad ones.
