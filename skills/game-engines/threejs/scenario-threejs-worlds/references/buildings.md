# Buildings that hold up at ten meters

A box with a picture of a facade fails for one reason: every element of a real wall has a thickness,
and the sun shows it. The cure costs little, a few tens of thousands of triangles in two or three
draw calls, because everything of one material goes into one mesh.

`assets/world/chalet.js` builds a wooden house on a stone base in code. Read it as a method, and
replace the parts for another style.

## Build with parts a carpenter could name

`Kit` keeps two growing meshes, wood and stone, and has four tools:

| Call                                      | Makes                                                                                   |
| ----------------------------------------- | --------------------------------------------------------------------------------------- |
| `beam(at, size, options)`                 | A squared timber, a plank, a post                                                       |
| `bar(from, to, width, thickness)`         | The same between two points                                                             |
| `log(from, to, radius)`                   | A round post, a rail, firewood                                                          |
| `masonry(x0, x1, y0, y1, z, axis, holes)` | Courses of stones of unequal length, joints never aligned, mortar 5 cm behind the faces |

Each block has its edges cut: 24 vertices, 44 triangles. **The thin line of light along those edges
is what separates a beam from a stripe in a picture.** The cut is 14 mm on a beam, 22 mm on a wall
log, 34 mm on a stone.

```js
import { Kit, woodMaterial } from './world/chalet.js';
const k = new Kit(5), y = land.heightAt(x, z);
k.beam([x, y + 0.46, z], [1.7, 0.055, 0.38]);                       // seat of a bench
for (const s of [-1, 1]) k.beam([x + s * 0.62, y + 0.2, z], [0.09, 0.5, 0.32]);   // feet, 5 cm into the ground
scene.add(new T.Mesh(k.wood.geometry(), woodMaterial(maps, land)));
```

## Depths that read

| Element                    | Value                                                                                |
| -------------------------- | ------------------------------------------------------------------------------------ |
| Glass behind the wall face | 6 to 7 cm in a wooden wall. 15 to 30 cm in stone                                     |
| Frame, sill, lintel        | 2 to 8 cm proud of the wall. The sill sticks out most                                |
| Shutters                   | Four boards on two battens, 12 cm from the wall                                      |
| Eaves                      | 0.7 to 1.2 m, on rafters that show from below                                        |
| Roof covering              | Slab by slab in lapped rows, 0.30 to 0.64 m wide, 2 to 4 cm thick                    |
| Base                       | Goes 0.7 m into the ground                                                           |
| Small tilt                 | 1 to 2 degrees on slabs, 5 to 10 mm on boards. More looks ruined, none looks printed |

Under a flat roof or a plain wall, the same rule applies to coping, gutters, joints and door frames.

## Behind the glass

A window without a room shows the inner face of the far wall, lit by the sun. Three things fix it:

1. A dark box behind all windows, close to black, with a very weak warm color.
2. A curtain edge with folds, 17 cm behind the wall, narrow and darker than the wall outside. Wide
   pale curtains read as white boards.
3. Glass as a separate mesh drawn last. Each pane is tilted by a hair, so one shows sky and its
   neighbor shows trees. Opacity 0.15 seen straight on, up to 1 at grazing angles.

At dusk, raise the color of the box in two or three windows, never in all. At night,
`buildHouse(..., { glow: 14 })` lights one floor.

## Age follows the weather

One flat color per material is the second reason a facade looks cheap. `woodMaterial` has one input
per vertex, `shelter`, from 0 in the open to 1 under the eaves:

- sheltered wood stays amber, wood in the sun burns to brown, wood in the rain turns silver;
- cut ends are paler, with the grain in rings;
- paint on frames and shutters is worn along the fibers;
- wet and snow stop where it is sheltered.

Change the tone of each part by plus or minus 20%. The grain runs along the longest side of each
block.

## Seat it

- Cut a pad in the terrain: `fine()` blends to one height near the house, over 4 to 6 m.
- Keep grass, trees and stones back by a set distance, then let a few tall plants touch the wall. A
  clean strip around a house makes it look like a tabletop model.
- A path to the door, worn where people stand.
- Feet of a jetty or a fence are measured one by one: `kit.feet` holds `[x, z, ground]` for the
  checks.
- `house.solids` holds the boxes that stop a walker, and a jetty gives its own floor height.

For a street, no two neighbors share the same width, height and tone at once. Vary the bay, the
floor height and the roof line before the color.

A single hero building at arm's length, with carved stone or a statue, is a job for a generated
asset, see SKILL.md. Repeated or straight architecture is better in code: flat walls, straight
edges, exact repeats.
