# A wall as an entry of a catalog: stone, cob, a wall of two

How a wall's study becomes data that a brief can call and a shell can build. Laid stone by stone:
[rubble.md](rubble.md), [squared.md](squared.md). The foot and the threshold:
[walls-foot.md](walls-foot.md). Frames, logs, boards, canvas: page `walls` of
scenario-unreal-timber. "The trunk" is the skill scenario-unreal-buildings.

A wall is not a face with a picture on it. It is what a mason or a mud mason builds, from the
footing up, and it reads as what it is from the street by its parts: a plinth, courses, a soft
rendered mass, a line between two matters.

**Status.** Dressed stone, cob, stone below cob and stone below a frame were built in gray from a
brief alone (Unreal Engine 5.8.4), held to the checks below and swept on drawn houses and farms. Any
wall or plinth a player sees at 2 m is laid of real stones instead. `[not yet built]`: studied,
never run. Cob is a shell with a made surface, never real pieces; lime render or limewash as a
finished wall is a missing trade. A quoted fact is a page's, in
[sources-walls.md](sources-walls.md); "(usual)" is the trade's order of magnitude, no page.

## A wall in four steps

1. **The study**: its signs, how it is built from the footing up, how an opening is framed in it,
   what keeps the rain off it.
2. **The layers, as data.** The catalog entry carries signs and layers; common layers build them. A
   function written for one wall is a fault.
3. **The checks**, each with its broken case.
4. **The surface, last**, on geometry that already reads as the wall in gray.

Nothing is built that is not a sign or a layer of the study, nor that is not seen from the player's
height.

## What every wall holds

- **Boots and a hat.** Earth and timber rot where they stay wet: every wall of them stands on a
  plinth of masonry, clear of the ground and of the splash of the eave, under an eave that throws
  the water clear. Cob holds "provided a tall foundation and large roof overhang are present"
  (page).
- **The plinth is the region's own masonry**, same stone, same joint, as thick as the wall it
  carries at least (usual). The floor inside lies at its top or just under it (usual).
- **The wall plate** is the last timber of every wall: the rafters' feet sit on it. On a mass wall
  it is bedded on the wall head.
- **A gable** follows its roof. A mass wall rises as masonry and may be coped; frame, logs and
  boards carry on in their own way under an overhung verge.
- **An opening is headed and framed in the wall's own trade.** A stone lintel in a timber wall is a
  fault, and so is a frame post in a stone wall.

## Three walls, as studied

|                | Rubble                                                                                                                                                              | Dressed stone in courses (ashlar)                                                                                                                                                                                                                                                     | Cob                                                                                                                                                                                                                                                                                           |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Signs**      | Stones of many sizes in rough courses, a wide lime joint; cut stones long and short up corners and jambs; one long stone or a timber over an opening; a deep reveal | Level courses, squared stones, joints that read as lines; every upright joint over the middle of a stone below (usual); the courses turn the corner themselves, long and short (usual); a plinth course a few centimeters proud under a weathered edge (usual)                        | One thick soft surface under lime render and limewash (page), no joint, no course; a stone plinth under it; deep reveals, few and small openings, none near a corner (usual); corners never sharp (usual, rounding `[not yet built]`), no quoin; a hipped roof more often than a gable (page) |
| **Built**      | Two leaves and a core on a footing of large stones (pages)                                                                                                          | A footing course wider than the wall (usual); a taller plinth course `[not yet built]`; courses "about 12 inches high", stones "8 to 24 inches long" (page); the face bonded to a rubble backing by through stones "about two thirds across" the wall (page). The backing is not seen | Plinth of rubble or brick, 0.15 to 1.2 m (page); **lifts** of earth and straw of 0.6 m at most, each left to dry, then trimmed (page), not seen under the render; "about 24 inches (61 cm) thick", two stories at most (pages); plate bedded on the head (usual)                              |
| **An opening** | One long stone, timbers, or an arch where the people make them                                                                                                      | Jambs are the courses, their ends dressed; an arch of cut voussoirs ([spans.md](spans.md)), or one stone up to 1.5 m (usual)                                                                                                                                                          | Timber lintels through the wall (page), bearing well past each jamb (usual); reveals of the cob itself; a timber sill or the render turned (usual)                                                                                                                                            |
| **Rain**       | The lime, kept up                                                                                                                                                   | None needed; the plinth's edge sheds the foot                                                                                                                                                                                                                                         | An eave of 0.4 to 0.7 m (page). Lime render, never cement (usual)                                                                                                                                                                                                                             |

**Stone below, cob above**: a stone wall to about the sills, 0.45 to 1.2 m (page for the most), the
soft mass above, flush or a little set back, the same thickness; each half keeps its own signs.

## The words as data

A wall construction is an entry of the constructions catalog (trunk page `brief`, "The catalogs";
the sample's is `walls`, `rubble_stone`, in the trunk's `catalog_constructions.json`). It carries:

- `study`, `signs` (each with the layer that shows it), `layers` (in the order they are built),
  `opening` (jambs, head, sill);
- `standing`: the lowest and the highest it serves; `needs`: the matters it is built of;
- `build`, `thickness_m`, `thickness_by_stories_m`, `stories` (the most it carries), `partition_m`;
- `heads`: the ways it heads an opening, in order, and the widest opening each bridges;
- `foot` and `top`: what it stands on, what its head asks of the eave;
- `carries`: the heaviest class of roof it takes; `gables`: whether its gable may rise;
- `slots`: the surfaces it wears, each a request (trunk page `library`).

| Layer             | Builds                                                                                                                             | Driven by                                     |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| `plinth`          | a base of another construction, to a height                                                                                        | `of`, `height_m`, `proud_m`                   |
| `mass`            | the wall as one mass with two faces, in its matter; `inside` is the matter of a lined inner face                                   | `matter`, `inside`, `corners`                 |
| `courses`         | units laid level, each a closed solid with a profile (a flat stone, a board, a log): height, length range, lap, how a corner turns | `unit`, lap, `bonded`, `crossed` or `boarded` |
| `frame`, `panels` | members and infill: scenario-unreal-timber                                                                                         |                                               |

- A `mass` says its own corners: `corners: quoins` on rubble, whose corner stones the shell builds.
  `bonded` is stones long and short in turn.
- **A wall of two** names two entries, `below` and `above`, and the height of the line, drawn by
  rule: under the lowest window sill, inside the entry's range; or at the upper floor when a story
  stands above and the entry allows the whole ground story.
- **A plinth** is the same word with a low line. Its top stands at the ground floor, never lower
  than the entry's least above the ground outside.
- **The thickness** of the plan is that of the part the roof lies on. A thicker part below shows a
  ledge inside.
- **Surface slots are named by matter** (`cob`, `ashlar`, `daub`, `log`), so that a building of two
  constructions wears both. A unit's surface is one continuous matter with no joint in the picture:
  the geometry gives the joints. (The sample's rubble is still named `wall`: `wall.base`,
  `wall.coat`.)

## Checks

Each with its broken case. Those of members, panels and lapped or crossed units are
scenario-unreal-timber's.

- **booted**: a plinth of masonry under every wall of earth or timber, at least as high as the
  entry's least above the ground.
- **carried**: a wall carries the weight class of its roof (the resolver's rule).
- **one thing said**: a wall whose reveal is deeper than its thickness, whose units are thicker than
  the wall, or whose matter is not its entry's is refused.
- **framed**: every opening has the jambs and the head of the part it stands in.
- **bonded**: upright joints never stand one over another.

**Order of work**: one bay in gray with its plinth and window, whose signs must read with no
surface; a corner, for most walls are told by it; a gable under its verge; a whole house from a
brief that imposes the wall, beside the others; the sweep of many drawn buildings; the surfaces.

## Traps

| Trap                                      | What it looks like                    | Fix                                   |
| ----------------------------------------- | ------------------------------------- | ------------------------------------- |
| Earth or timber down to the ground        | a wall that would rot in ten years    | a plinth, checked                     |
| Cob with sharp corners and cut stone      | a stone house painted white           | no quoin, no jamb stone, timber heads |
| One matter named `wall` for every wall    | a stone plinth in daub                | slots named by matter                 |
| A thin wall under the look's stone window | a frame set back deeper than the wall | the opening's figures from the entry  |
| A surface of courses on a unit            | joints printed across a real joint    | one continuous matter a unit          |
| A ledge run through a door                | a shelf across the doorway            | cut the ledge at an opening           |

## Proof views

From the player's height: each wall from the street on its house; one bay at 2 m with its window; a
corner at 2 m; the foot with its plinth; a gable under its verge; for a wall of two, the line
between the two.
