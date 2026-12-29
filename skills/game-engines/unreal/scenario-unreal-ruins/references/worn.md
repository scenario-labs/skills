# How worn: the dial, the people, the neighbors

Read before any break is drawn. It turns one word of the profile into what is seen, then deals it
out by place.

**Status.** Section 3 comes from one church whose plan gives a state to each buttress and window;
its drawings offline showed no two alike. The five steps of section 1 have not run as one setting,
and section 2 and the settings of section 4 are readings from the pages of [sources](sources.md) and
usual practice: **never built**, but for the cold dry plateau, once, offline, and in the engine one
camp of logs under snow and one chapel with an end slept in.

## 1. The dial

The profile's `worn.state` is the world's default; a building, or a bay, says its own. `years` count
from the day care stopped, or from the building's making when it never did. All shares are usual, a
start to be judged by eye.

|                              | `new`              | `lived_in`                                   | `worn`                                 | `abandoned`                                          | `ruin`                                              |
| ---------------------------- | ------------------ | -------------------------------------------- | -------------------------------------- | ---------------------------------------------------- | --------------------------------------------------- |
| In a sentence                | Just finished      | Swept, mended                                | Used, short of care                    | Nobody mends                                         | Nature or people take it back                       |
| Lines ([age](age.md), 3)     | True               | 0.7 to 1 of the matter's figure              | 1                                      | 1, and one part near its limit                       | Past it only where it has fallen                    |
| Walls                        | Whole              | Whole; coat patched                          | Coat gone at the foot and under ledges | Joints open, single stones gone, a head begins to go | Heads torn, facings lost, a gable open              |
| Roof ([roofs](roofs.md))     | `new`              | `weathered`, a few pale repairs              | `old`                                  | Old, one hole that grows round a leak                | Lost by bays, or gone                               |
| Doors, shutters, glass       | All work           | All work; one repainted                      | One hangs, a pane patched              | Shut, forced or fallen; panes gone                   | Openings alone                                      |
| Growth ([growth](growth.md)) | None               | On the shaded slope and at feet nobody walks | In joints and gutters                  | Heads under the hole, sills, courts; saplings        | Ivy masses, mantles, trees, where the place is rich |
| Ground                       | Chips of the works | Trodden ways, clean step                     | Ruts, puddles                          | Turf over all, one broken path                       | Heaps under the holes                               |

- **`nature`** moves the growth line alone, and wins over it: it names the families allowed
  ([growth](growth.md), 3), the state's cell says the most they reach: `none` (a desert, a cellar, a
  gardened monument), `edges`, `taking_back`. **`people_now`** true inside a ruin keeps a swept core
  in it (2).
- **The steps are not doses of one thing.** From `worn` to `abandoned` it is the mending that stops;
  from `abandoned` to `ruin` something bearing has failed. So a ruin needs an event
  ([falls](falls.md), 1), and a worn house must not have a torn gable.
- **Years alone say little.** What decides is the roof: a wall under a sound cover hardly moves in a
  century, an open one goes from its head down (usual). Say the year the cover was lost beside the
  year people left.
- **Too clean and too even are two faults.** Asked for "more abandoned", first give the few rich
  places more, never the whole building a little.

## 2. What an inhabited building shows

Its wear is of **use and of care**, and both have a place.

| Where                                                       | What shows (usual)                                        | Why                                                                   |
| ----------------------------------------------------------- | --------------------------------------------------------- | --------------------------------------------------------------------- |
| Threshold, first steps, stair nosings                       | Hollowed and polished along the line of feet              | Everybody goes there                                                  |
| Handles, a rail, the jamb beside a door, to shoulder height | Darker, smooth, a little greasy                           | Hands                                                                 |
| Corners at a gate or yard, under 2 m                        | Arris knocked off; a guard stone                          | Carts, animals                                                        |
| Foot of walls                                               | Splash, damp, a coat gone and made good in a fresher tone | Rain off the ground                                                   |
| Round the hearth and over the flue                          | Soot, dark timbers                                        | Fire                                                                  |
| The roof                                                    | A few paler units, a patch, a retied ridge                | Mended piece by piece                                                 |
| Coat of lime or mud                                         | Layers, rounded arrises, one side whiter than the others  | Renewed often: a preservation guide speaks of yearly whitewash (page) |
| Shaded back wall, gutter                                    | Moss, a fern, a stain nobody minds                        | Seldom seen, never in the way                                         |

- **Kept clean**: the doorstep, the way to water, the bench, the window one works at, the
  hearthstone, the shrine. The sheet's `kept_clean` names them. No plant roots there.
- **A repair does a job and can be reached**: a splint bridges its crack, a patch covers its hole
  and laps it. Newer, paler, often in a poorer matter; the oldest work is the finest. The same patch
  in every bay is an ornament.
- **No torn head, no open core, no stone on the floor.** A fault that lets rain in is covered this
  week, with whatever is at hand.
- **People in a ruin** hold a part smaller than the whole: one vault, one tower's foot. There the
  fallen stone is piled aside or built into a blocking, the floor swept, the way trodden; one step
  outside it the ruin begins at once. Their marks lie on the ways they need.

## 3. No two neighbors alike

The eye finds a repeated loss before a repeated shape: one buttress laid ten times with the same
hole was seen at once.

- **Share the sound body; choose the wear by place.** Shared: walls, piers, vaults. Not shared:
  heads, losses, stains, ivy, heaps, paving; those belong to the ground of the place, laid once
  each.
- **Say the events first** (a spire that fell north, a bell through its floors, a rock that
  settled): they give each bay its state, its open light and its heap.
- **Five states, each a history, not a dose**, said here of a buttress: 0 nearly whole; 1 the great
  pinnacle gone and the head torn; 2 the low one broken at half; 3 both broken and the foot open; 4
  nearly down. What fell lies at that foot. Write the five for your own member: a bay of posts, a
  roof slope, a court wall.
- **No two neighbors of one state**, no state twice on one side of a row of five or fewer. Over a
  long building one nearly whole and one nearly down in five, the ruin gathered where the event
  struck, never spread evenly. One side read 4 2 0 1 2 3.
- **Across a street** the same law: two houses side by side differ in state or in what failed, and
  share climate, matters and years unless the plan says why not.
- **Draw from the place**: seed = the site, the building and the bay, never an instance's number in
  a loop. The same bay is worn the same at each making; moved elsewhere it is worn otherwise.
- **Proof before building**: one picture of the whole row at 40 m. If two are alike, it is not done.

## 4. Settings by climate and matter

What to turn first. [`wear.json`](../assets/sample/wear.json) writes out four settings, from three
of these rows; the figures there are examples, not a style.

| Place                                                  | Fails first                                                                                 | Shows                                                                                                                                        | Grows                                                     | Not there                                    |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- | -------------------------------------------- |
| Rainy temperate, stone and slate                       | Lime at the foot and head, then the roof's battens                                          | Dark ledges, damp foot, torn heads over a core of lime                                                                                       | Moss, ferns, ivy in shade, birch, bramble                 | Even green; dust drifts                      |
| Hot and dry, mud brick or earth under lime             | The coat at the foot and the parapet; then the foot is hollowed, the head rounds            | Furrows, ribs of brick, a low smooth bank of melted earth, ends of roof poles                                                                | Next to nothing: a shrub in a corner that holds water     | Torn stone heads, moss, blocks in heaps, ivy |
| Warm coast, soft limestone and limewash                | Coat blown by salt, faces honeycombed, iron bursting its stone                              | Rust runs, pitted blocks, white in the shelter of ledges                                                                                     | Low shrubs in wall heads, a fig at a cistern              | Deep moss, black slate tones                 |
| Snowy forest, timber                                   | Sill and lowest logs by rot; ridge under the load of snow                                   | Gray faces, brown under the eave, a lean, a roof down in its own room                                                                        | Moss on the shaded slope, saplings in the roof turf       | Stone rubble; ivy masses                     |
| Humid, posts and tiled roof, paper or board infill     | One leak, then the bracket or post end under it; infill goes at once                        | Bare frame, a roof that slides by one corner, stone bases left in rows                                                                       | Moss on bases and paving, bamboo or creeper from the edge | Torn masonry, open core                      |
| Cold and dry plateau, squared stone over a poured core | Frost where stone stays wet: the foot, copings, sills; then robbing. A dry wall hardly ages | Pale faces with crisp joints, lichen by colonies, drip marks under ledges alone; angular breaks; a bank of silt at the foot, dust in the lee | Tussocks, cushions, gray shrubs, a third of the ground    | Ivy, moss masses, saplings, turf, green runs |
| Cold and windy, thin soil                              | Joints washed out on the weather side                                                       | One bare face, one lichened; stones low and scattered downwind                                                                               | Lichen, short turf, no tree                               | Bramble, tall saplings                       |

- **When a place falls between two rows**, the **matter** says how walls go and what lies at their
  feet, the **climate** says what starts it and what grows. An earth wall on a high plain with
  frost: the shapes of the second row, the frost at the foot and the plants of the sixth, none of
  its angular breaks. Write which row gave what.
- **Another climate changes the kind of wear, never its amount alone.** A desert ruin is not a rainy
  one with its moss off: its earth walls melt or are blown, they do not tear. Stone in a dry country
  still breaks at an angle.
- **Another structure changes the ruin's shape**: masonry keeps its walls and loses its roof; a
  frame leans, folds and hangs on its joints; earth goes back to a mound; concrete hangs on its bars
  (no page for it here: say so).

## 5. Checks

- Each loss names its event; each bay its state; no two neighbors equal, by number.
- `lived_in`: 0 torn heads, 0 fallen stones, 0 plants on a way or a step, every door opens.
- What the sheet's `never` forbids is absent from the wear too.
- The ways of the profile are walked again after the heaps and after the growth.
