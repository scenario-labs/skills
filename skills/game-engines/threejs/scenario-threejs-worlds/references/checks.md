# Checks that look at the place

The eye stops seeing a floating tree after the third capture. `scripts/world_check.mjs` does not.

```bash
node scripts/world_check.mjs lake.html --root .                      # all six
node scripts/world_check.mjs lake.html --root . --only support,walk
node scripts/world_check.mjs lake.html --root . --only tone --views shore,path --reference photo.jpg
node scripts/world_check.mjs lake.html --root . --backend webgl --param mood=rain --out shots/
```

It needs `scenario-threejs-expert` beside this skill, or `TJ_LIB` set to its `tj_lib.mjs`. It prints
JSON and exits with 2 when a gate fails. A check that misses what it needs, such as `walk` without a
walker, counts as a fault too: leave it out with `--only`.

| Check     | Fails when                                                                                                                                                                                                                                         |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `support` | A foot is over 2 cm above the lowest ground under it, or deeper than its `sink`. A `dry` thing is in water, on the path, in a building. A `wet` thing has under half its feet in water. A kind named in `floats`, `dry` or `wet` is not in `items` |
| `ground`  | More than 2% of the drawn ground is over 3 cm away from `height()`. It renders the ground from above and compares                                                                                                                                  |
| `horizon` | On foot, the land stops under the horizon in some direction: a hole at the end of the world                                                                                                                                                        |
| `tiling`  | A repeat shows, from 30 m above or at eye height. It compares the ground with itself shifted, by up to 6 m                                                                                                                                         |
| `walk`    | One of 40 random walks leaves the ground, enters a wall or the water, or climbs over one meter on a slope 7 degrees above its own limit                                                                                                            |

`tone` never fails on a picture, it warns. It captures each view (the first three, or `--views`) and
reads the brightness of the whole picture: darkest 2%, middle, lightest 2%, spread.

| Warning                                 | When                                                      |
| --------------------------------------- | --------------------------------------------------------- |
| Blacks are lifted                       | The darkest 2% sit above 45 of 255                        |
| Flat                                    | Spread under 0.17. A clear day is about 0.2               |
| Nothing is bright, or too much is white | The lightest 2% start under 205, or over 6% is pure white |
| Far from the reference                  | Middle off by 25, blacks by 15, spread by 0.04            |

The limits come from one reference picture and the two versions of the lake. Fog, rain and night
warn on purpose. The cove, at midday under a high sun, gets the first two warnings: it is pale. The
light version of the lake gets them too, because it has no final contrast pass. For the exposure of
one subject, use `look.mjs meter` of `scenario-threejs-look`: it reads a gray ball in the scene,
this reads the picture.

Notes, without failing: an eye height far from 1.6 to 1.7 m, and a horizon in the middle of a view.

One fault was found late: the jetty of the lake stood in the meadow through eight rounds of
captures, 25 m from the water, because the search for the shore had run out without an error. Hence
`wet`. A search that finds nothing must throw.

Faults planted on purpose were all found: a stone 13 cm up, trees on the path, a tree 7.9 m under
water, ground 12 cm off its function, tiles of 2.2 m (0.30 to 0.49 against 0.08 for a clean ground,
limit 0.12), a walker that reads the slope on the step (52 degrees, limit 45).

## What the page gives

```js
window.__TJ_APP = {
  ready: true, scene, camera, renderer, draw, seek, cameras,       // as for every page of this family
  world: {
    T, S,                                  // three/webgpu and three/tsl
    height: (x, z) => land.heightAt(x, z), // the function that places everything
    far: (x, z) => land.wideAt(x, z),      // the same out to the last ridge
    water: 0,                              // level, or leave out
    area: [-60, 25, -120, 10],             // x0, x1, z0, z1 of the walk
    ground: [groundMesh],                  // what is drawn as ground
    isPath: (x, z) => pathDist(x, z) < 0.6,
    isBuilding: (x, z) => houseDist(x, z) < 0,
    items: { trees: [{ x, z, y, r: 0.2, trunk: 0.3 }], stones: stones.items, jettyPosts: [{ x, z, y, r: 0.1 }] },   // y: lowest point, r: radius of the foot
    floats: ['trees', 'stones'],           // kinds that must touch the ground. All when left out
    dry: ['trees'],                        // kinds that stay out of water, path and buildings
    wet: ['jettyPosts'],                   // kinds that stand in the water
    walker, start: [-6, 9],                // a Walker and where it begins
  },
};
```

`cameras` is `{ name: { position, target, fov } }`. Give the views you chose, and one from above.

For trees drawn in separate parts, also give `crowns` and `trunks` as `[{ x, z, r }]`, read from
what is drawn at this distance, not from the list you planted. A crown without a trunk then fails.

## Then look, at full size

Three views, at the size of the screen, one of them at 1.65 m with plants near the lens. In this
order:

1. Shrink to 200 px. Do the three distances separate by brightness?
2. Cover the sky. Does the ground still say where the sun is?
3. The feet. Can you count blades and stones? Is there a dark line where things meet?
4. One meter of any border: grass and path, water and sand, wall and ground. In a photo it is never
   a line.
5. Turn the haze off. No hole, no edge of mesh, no missing ground.
6. Compare with a photo of the same kind of place, hour and lens. A render is nearly always greener
   and more even.

Write down defects, not a score. Correct the three that a stranger would point out, once or twice,
and keep the best version.

## Walking

`Walker` in `walk.js`, for a page without a physics engine: eye at 1.65 m, 1.4 m/s, 3 m/s running,
slopes up to 38 degrees, water up to 30 cm, 28 cm around the body. It slides along trunks, stones
and walls.

Read the slope 35 cm ahead of the feet, not on the step itself. Tested on the step, a slow walker
climbs any cliff two centimeters at a time.

`stroll()` plays a walk along a line as a function of time, for a film or a comparison. For jumping,
platforms, other bodies and touch controls, use `scenario-threejs-games`.
