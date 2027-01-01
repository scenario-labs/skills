# Plan, section and photos: numbers you can defend

Load this before modeling a real place from a client's documents. The result is a set of sizes, each
with a source and a tolerance. Then follow [walkable-house.md](walkable-house.md) or
[buildings.md](buildings.md). Code: [`survey.js`](../assets/survey.js), no library, runs in Node.

## Contents

1. List what you received
2. Plan to meters
3. Dimensions that disagree
4. Heights and cameras from photos
5. North and the sun
6. What the documents cannot tell
7. Proof that a measurement on screen is right

## 1. List what you received

One line per document: date, what it shows, how good it is. Newer beats older for what was built. A
design drawing may differ from the house as built.

| Source                          | Reads                                    | Tolerance used by `settle`                 |
| ------------------------------- | ---------------------------------------- | ------------------------------------------ |
| On-site measurement             | Anything                                 | 3 mm                                       |
| Printed figure, plan or section | Structural sizes, often without plaster  | 5 mm, plus 10 to 20 mm of plaster per face |
| Photo, solved                   | Heights, sills, doors, what exists today | 20 mm                                      |
| Pixels of a scan, times scale   | What has no figure                       | 30 mm                                      |
| Assumed                         | The rest                                 | 100 mm                                     |

A section gives what a plan cannot: floor to floor, slab thickness, slope of the roof, headroom of
the stair. Treat its heights as a chain, as in part 3.

## 2. Plan to meters

A scan is often turned, stretched or folded, and a phone photo of a sheet is in perspective. Give
points whose position is printed: two for a flat scan, three when x and y differ, four corners of a
rectangle for a photo. Flatten a folded sheet under glass, or map each panel by itself.

```js
import { planMap, settle, sunOf, northOf, across, applyFit } from './kit/survey.js';

export const toMeters = planMap( [ // a phone photo of the plan. Overall sizes printed on it: 11.7 x 8.9 m
  { px: [ 500, 2600 ], m: [ 0, 0 ] }, { px: [ 2752, 2773 ], m: [ 11.7, 0 ] },
  { px: [ 2547, 1313 ], m: [ 11.7, 8.9 ] }, { px: [ 604, 739 ], m: [ 0, 8.9 ] },
] );
export const sheet = toMeters.check( [ // every other printed figure, with the pixels of its two ends
  { name: 'living, x', a: [ 644, 1491 ], b: [ 1650, 1700 ], m: 5 },
  { name: 'hall, x', a: [ 1668, 1704 ], b: [ 2053, 1784 ], m: 2.03 },
  { name: 'study, x', a: [ 2117, 2332 ], b: [ 2652, 2403 ], m: 3.5 },
  { name: 'kitchen, y', a: [ 992, 2556 ], b: [ 1001, 1835 ], m: 3.3 },
  { name: 'living, y', a: [ 1001, 1814 ], b: [ 1013, 919 ], m: 4.8 },
] ); // verdict: 'out of line with the others: hall, x, printed 2.03, read 2.298'
```

- **Same ratio along one direction, another along the other:** the scan is stretched. Give more
  pairs.
- **One figure off, the others fine:** that figure is wrong, or was misread. Go to part 3.
- A mirrored set of points is refused. Pixels go down the page, plan y goes up.
- _Gate:_ `verdict` is `consistent`, or each name it gives is settled below.

## 3. Dimensions that disagree

Write each direction as a chain between named faces: rooms, walls, overall length. The chain must
close. Add pixels as second readings.

```js
export const chain = settle( [
  { name: 'west wall', from: 'W', to: 'a', m: 0.35 }, { name: 'living', from: 'a', to: 'b', m: 5 },
  { name: 'partition 1', from: 'b', to: 'c', m: 0.1 }, { name: 'hall', from: 'c', to: 'd', m: 2.03 },
  { name: 'partition 2', from: 'd', to: 'e', m: 0.1 }, { name: 'study', from: 'e', to: 'f', m: 3.5 },
  { name: 'east wall', from: 'f', to: 'E', m: 0.35 }, { name: 'overall', from: 'W', to: 'E', m: 11.7 },
  { name: 'living, pixels', from: 'a', to: 'b', m: 5.02, by: 'pixels' },
  { name: 'hall, pixels', from: 'c', to: 'd', m: 2.298, by: 'pixels' },
] ); // conflicts: hall printed 2.03, the others give 2.299. chain.at holds every face in meters
```

- `by` is `site`, `plan`, `section`, `photo`, `pixels` or `assumed`. A better source weighs more.
  Error is never spread over the rooms.
- One suspect: the kit leaves it out and `ok` stays true. Look at the figure again: 2.03 for 2.30 is
  a misread digit.
- Several suspects, `ok: false`: the documents cannot tell. Keep the value that moves the fewest
  rooms, mark it open, and ask for that measurement.
- A gap of 10 to 40 mm on every room is often plaster: structural against finished faces. Model
  finished faces.
- A recent photo that contradicts the plan wins on what exists: a door that was moved, a wall taken
  down.
- Record each conflict: both figures, sources, choice, reason. The client reads this list first.

## 4. Heights and cameras from photos

```bash
node "$M/scripts/model.mjs" lens photo.jpg                       # focal length, angle, size, date, location, heading, start of the job
node "$M/scripts/model.mjs" fit job.json --out camera.json         # prints "file": the name it wrote
node "$M/scripts/model.mjs" flatten photo.jpg --camera camera.json --out flat.jpg   # --camera: that name
```

No command overwrites a file. When `camera.json` exists, `fit` writes `camera-2.json`. Give the
`file` it printed to `flatten`, to `overlay` and to the page.

```json
{
  "image": [ 4032, 3024 ], "lens": 26,
  "params": { "sill": [ 0.9, 0.5 ], "head": [ 2.1, 0.5 ], "door": [ 2.04, 0.3 ], "ceil": [ 2.5, 0.5 ] },
  "points": {
    "floor, north west corner": { "px": [ 313, 2251 ], "at": [ "0", "0", "-4.4" ] },
    "floor, north east corner": { "px": [ 2928, 2074 ], "at": [ "5.2", "0", "-4.4" ] },
    "ceiling, north west corner": { "px": [ 302, 690 ], "at": [ "0", "ceil", "-4.4" ] },
    "ceiling, north east corner": { "px": [ 2971, 914 ], "at": [ "5.2", "ceil", "-4.4" ] },
    "window sill, left": { "px": [ 1059, 1694 ], "at": [ "1.2", "sill", "-4.4" ] },
    "window sill, right": { "px": [ 1917, 1681 ], "at": [ "2.8", "sill", "-4.4" ], "witness": true },
    "window head, left": { "px": [ 1063, 984 ], "at": [ "1.2", "head", "-4.4" ] },
    "window head, right": { "px": [ 1930, 1037 ], "at": [ "2.8", "head", "-4.4" ], "witness": true },
    "door foot, near side": { "px": [ 3789, 2392 ], "at": [ "5.2", "0", "-2.2" ] },
    "door head, near side": { "px": [ 3862, 1070 ], "at": [ "5.2", "door", "-2.2" ] },
    "door head, far side": { "px": [ 3415, 1109 ], "at": [ "5.2", "door", "-3.1" ] },
    "rug, front left": { "px": [ 1016, 2486 ], "at": [ "1.1", "0", "-3.0" ] },
    "rug, front right": { "px": [ 2525, 2340 ], "at": [ "3.4", "0", "-3.0" ] }
  }
}
```

- `at` is `[ x, height, -y ]`: plan sizes known, heights as `params`. This job gives sill 0.919,
  head 2.174, door 2.060 and ceiling 2.580 m. The room was built with 0.92, 2.17, 2.06 and 2.58.
- **`lens`** is the focal length in 35 mm terms. It sets the vertical angle, which depends on how
  the phone was held: 26 mm gives 53° in landscape and 67° in portrait, 52 mm gives 28°, 13 mm in
  portrait 106°.
- With `lens`, the tilt is free, since a hand-held photo is rarely level. Forcing a one-degree tilt
  to zero put heights 57 mm off.
- With 10 points or more, the bend of the lens (`k1`) is solved too. Under 10, stay away from the
  edges of the picture.
- `notes` name the likely cause of a miss: tilt, bend, one wrong point, a crop. No focal length
  means the file was edited or sent through a chat: ask for the original.
- `witness` leaves a point out of the solve and reports its miss.
- _Gate:_ `worstShare` under 0.001 of the width, `witnessShare` under 0.0015. On small pictures
  allow 2 px.
- **Side by side:** `applyFit( camera, c )` sets position, tilt, angle and crop from `camera.json`.
  Compare with the flattened photo, never with the bent one.
- The file holds the location of the home. Keep it out of the page and of the repository.

## 5. North and the sun

```js
export const north = 25; // degrees clockwise from the top of the page to the north arrow
export const sun = sunOf( { lat: 48.86, lon: 2.35, date: '2026-06-21T18:30:00+02:00', north } ); // { elevation, bearing, direction }
export const lightAt = sun.direction.map( ( v ) => v * 20 ); // position of the DirectionalLight, target at the origin
```

- Date and location come from `lens`. The time needs its zone.
- No arrow: `northOf( camera, heading )` turns the heading of a solved photo into north. A compass
  indoors can be 10° off or more. Two photos must agree.
- _Gate:_ the patch of sun on the floor falls as in the photo, on the same side and with the same
  slant. If not, north or the hour is wrong.
- A nicer sun is a choice. Say so in the page.

## 6. What the documents cannot tell

State it beside the model: "Built from the documents listed. It is not a survey: take the
measurements below before ordering anything." Then ask for these, most influential first:

1. Overall length and width of each level, and one diagonal of the largest room. They fix scale and
   squareness.
2. Ceiling height in each room, and floor to floor in the stairwell.
3. Wall thickness, at one window and one inner door.
4. Each door: width, hinge side, room it opens into.
5. Steps between rooms, in millimeters.
6. Sills and heads that no photo shows.
7. One photo of each wall never seen, taken from the opposite corner.

Put each answer in as `by: 'site'`, and run part 3 again.

## 7. Proof that a measurement on screen is right

```js
export function measure( raycaster, solids ) { // solids: walls, finished floors, ceilings. Not the furniture
  const hit = raycaster.intersectObjects( solids, true )[ 0 ], d = hit && across( raycaster, hit, solids );
  return d && { text: `${ d.meters.toFixed( 2 ) } m`, from: d.from, to: d.to, names: d.names };
}
```

- Show two decimals and the source beside them: "2.58 m, from a photo, ± 2 cm". The tolerance is
  that of the weaker face.
- Click by code before the client does: random rays in each room, `across()` against the plan. On a
  test house, 1,481 of 1,484 clicks from wall to wall came within 1 mm. Two of the others met the
  edge of a floor slab, one found no second wall.
- That proves the model repeats the data. The witnesses kept out of the data prove the data. Show
  both in the report:

| Proof                                      | Says                          |
| ------------------------------------------ | ----------------------------- |
| Witness dimensions, worst                  | The plan was read right       |
| `checkRooms`, worst wall                   | The model is what was read    |
| Witness points of each photo               | Heights and cameras are right |
| Conflicts settled, conflicts open          | Where the documents disagree  |
| Share of heights from site, photo, assumed | How much is a guess           |
