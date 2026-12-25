# The brief and the resolver (the client and the builder's office)

How it is resolved: standing, shared libraries, order, program, rules across catalogs:
[`brief-rules.md`](brief-rules.md).

A hundred buildings cannot each be a set of decisions. A building starts as a brief of a few lines.
Everything else is resolved from catalogs by rule, checked, and written down with its reason.

**Nobody chooses a detail.** Not the person who writes the brief, not the agent that builds. A
choice the catalogs cannot make is a missing rule. Add the rule, with its source, to the catalog.
Never settle it in a session: the next building would not get the same answer.

**Status:** every step and the resolved file are built, with the three general catalogs, the
cross-catalog checks, standing and imports, the batch that resolves every brief, and the contact
sheet with its costs. The plan is drawn for ten kinds: house, farm, town hall, hunting cabin,
workshop, inn, stall, shrine, town gate and ring wall ([`plan.md`](plan.md)). A kind whose plan
needs a word not built yet is refused by name. A kind grows by stages
([`plan-stages.md`](plan-stages.md)).

## From a definition to a brief

The skill is used like a text-to-3D model whose output stands in Unreal, not like a form. It is
given a definition of what is wanted, in words or as fields: "a two-story inn for the hill region,
stone ground floor, timber above, on a corner plot of 14 m by 9 m". It returns the building in the
level: meshes, surfaces, furniture, lights, collision. Every pass runs under the definition's
constraints.

1. Read the definition and write the brief below. A field the definition gives is a constraint.
2. A field it does not give is resolved by rule from the region, the people and the kind. Never ask
   for what a rule can answer, and never guess what no rule answers: add the rule.
3. Show the brief back in one screen before building, as a model shows its prompt and seed.
4. Run the passes. Each one reads the resolved file and nothing else.

The same definition and seed give the same building. Another seed gives a variation, as with a
generative model.

## The brief

The only file a person writes for a new building. The resolver draws the plan from it
([`plan.md`](plan.md)).

| Field         | Says                                                               | Example               |
| ------------- | ------------------------------------------------------------------ | --------------------- |
| `kind`        | the program: what the building is for                              | `inn`                 |
| `style`       | the vocabulary of forms                                            | `gothic`              |
| `region`      | where it stands: the matters at hand, the climate                  | a region id           |
| `people`      | who built it: their manner among what the region allows            | a people id           |
| `plot`        | the surface available, and what each of its four sides gives on    | 14 m by 9 m, detached |
| `stage`       | how far the building has grown; with none, the last stage built    | 2 of 3                |
| `state`       | `site` or `works`, when the stage does not simply stand            | `works`               |
| `of`          | the brief this one is a stage of: every other word is that brief's | a brief id            |
| `seed`        | which sibling of its kind it is                                    | 41                    |
| `constraints` | what is imposed: walls, floors, covering, stories, era, counts     | walls `cob`           |

A brief names one style, a **frozen style sheet** ([`style-sheet.md`](style-sheet.md)) or an entry
of the shelf below: forms are never mixed inside one building. A request that names a style nobody
has written starts by building its sheet. With none, or with one no catalog holds, it is refused by
the rule `a style has its forms`: no rule picks a style.

A brief also carries its `id`. The sample's brief is [`brief.json`](../assets/sample/brief.json): a
two-story house of rubble stone under slate, in a rainy hill region.
[`brief_dry.json`](../assets/sample/brief_dry.json) is the same house in a dry region.

A constraint narrows a choice. It never switches a rule off: a covering imposed on a pitch it cannot
take is a fault. The keys of `constraints` are `walls`, `floors`, `covering`, `ridge`, `hip`,
`verge`, `ends`, `junction`, `pitch_deg`, `stories`, `head`, `eave_overhang_m`, `roof_age`, `era`,
`counts` (the people counted), `rooms`, `functions`, `shape`, `walk_m` and `roomy` (rooms sized for
the camera: [`plan.md`](plan.md), "Traps"). A word that is none of them, in a brief, a plot or its
constraints, is refused by the rule `a brief has its words`.

**The size a brief gives is its plot's, never the building's.** `plot` holds `size_m`, `sides` and
`neighbors`. `size_m` is the plot: its length along the street, then its depth.

- The footprint is drawn inside the plot. The kind's entry says the margin it leaves before it, at
  each side and behind, and the share of its plot it takes: a house leaves 2 m behind and takes 0.3
  to 0.9 of its plot. The sample's plot of 14 m by 12 m gives a main range of 8.8 m by 5.8 m and a
  wing of 4.5 m by 5.0 m behind it, written in the resolved file.
- A brief has no field for a footprint, and no rule turns a footprint into a plot. A definition that
  gives only the size of the building gives no plot: the plot is asked for.
- A plot the size of the building wanted is refused. The sample's house holds on no plot of 9 m by 7
  m (`a plan is drawn within its rules`), nor on one the size of its own footprint
  (`a program fits its plot`).
- A refusal stops the build and gives its reasons: the ground the rooms take, the share of the plot,
  the bays the front cannot take. Nothing is forced to fit: a room is never drawn under its least
  area. The answer is a larger plot, given by whoever wrote the definition.

**A plot types its four sides.** `sides` says what the `front`, the `back`, the `left` and the
`right` give on: `street`, `open` or `shared`. The front is the street side. Left and right are the
plan's own walls. A shared side is the left or the right one and names its neighbor's brief in
`neighbors`, by side: it carries a party wall ([`plan-bodies.md`](plan-bodies.md), "Party walls"). A
side may say what it is from each stage on (`by_stage`): it is shared only once both neighbors have
reached the stage that says so.

**The front is always typed `street`, street or not.** A building has its entrance on its front, so
a brief whose front says `open` or `shared` is refused (`a brief has its words`). A building that
stands on no street, a farm in a field, still has a front: the side it is entered from. Which way
that front looks is not the brief's: the place says it, as the bearing of the plot (page
`streets-plots` of scenario-unreal-sites). No rule picks the bearing of a building that stands
alone.

**A shape may be imposed.** The constraint `shape` asks `plain`, `L` or `U` among those the kind
takes ([`plan-bodies.md`](plan-bodies.md), "Bodies"). Without it the seed draws the shape.

**A place may say how high its wall stands.** The constraint `walk_m` gives a run of town wall the
height of its walk. The place knows what stops its people, so that height is then the least the wall
is held to, and the wall keeps the thickness of the page. The resolved file notes when it stands
under the usual least (page `town-wall` of scenario-unreal-stone, "The town wall").

**A plan given is a constraint too.** A brief may carry `plan`: the plan's id and which room of the
program each of its rooms is. The resolver draws nothing then. It holds the plan to the program, the
plot, the signs and the constructions it resolved. A rule the plan breaks and keeps is listed in the
brief as left standing, with its reason, and every report repeats it. Use it for a building that
exists already, such as a regression building.

A brief kept as a proof of a refusal says what it proves: the rules that must refuse it. The batch
fails when such a brief resolves, or is refused for another reason.

## The catalogs

Written once, shared by every building. An entry carries its rules, its figures, its sources, and
one proof building with its views.

| Catalog           | An entry is                                                | It holds                                                                                              |
| ----------------- | ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Programs**      | a kind of building                                         | rooms, areas, layouts, bays, its standing, how it scales with plot and stage, the signs of its kind   |
| **Constructions** | a way to build a wall, a floor, a frame or a roof covering | thickness, height and span limits, how an opening is headed, edges and junctions, the standing served |
| **Styles**        | a vocabulary of forms                                      | opening shapes and proportions, bay rhythm, roof forms, symmetry, ornament, constructions allowed     |
| **Regions**       | a place (project data)                                     | the matters at hand, cheapest first, the imports and where each comes from, the kind of climate       |
| **Peoples**       | a manner (project data)                                    | the kinds of place it builds, preferences among what the region allows, how high it builds            |

Examples of constructions: walls of rubble stone, dressed stone, timber frame with daub, cob,
planks, logs, canvas on poles, brick, concrete, glass. A wall may be of two: a stone plinth with a
timber frame or earth above. Floors of flagstones, beaten earth, planks on joists, tiles, concrete.
Coverings as in page `roofing` of scenario-unreal-timber. Examples of styles: vernacular, gothic,
contemporary, futuristic.

Catalogs of programs, constructions and styles are general and belong to the method. Regions and
peoples belong to the project that uses it.

- **A figure says where it comes from.** It carries its page and the page's wording (`v`, `source`,
  `says`), or it is marked usual (`v`, `usual`). A check refuses a figure with neither.
- **An entry says whether it is built** (`built`). A brief that needs an entry not built yet is
  refused by the rule `a construction is built`. It is never given another entry in silence.
- **A surface is a slot, not a file.** A construction names the slots it wears (`slots`), as
  requests. The region maps each slot to one of its surfaces.

The sample holds one entry of each kind its house draws on, as the catalogs write them. It is an
excerpt, never the whole catalogs: the hall asks for twelve kinds of piece and the file holds three;
the dry house takes stone slate and the file holds slate alone.

| File                                                                        | Holds                                                                                                                                            |
| --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| [`catalog_programs.json`](../assets/sample/catalog_programs.json)           | `standings`, the `footprint` ratios, the program `house`, three kinds of room as they are furnished (`room_kinds`), three kinds of piece         |
| [`catalog_constructions.json`](../assets/sample/catalog_constructions.json) | `weights`, `climate`, one way to head an opening, the wall, two floors, the `frames`, the covering `slate`, every edge, two works                |
| [`catalog_styles.json`](../assets/sample/catalog_styles.json)               | the style `vernacular`                                                                                                                           |
| [`catalog_rooms.json`](../assets/sample/catalog_rooms.json)                 | two kinds of room as the program derives them: function, eras, what stands in their place in another era, areas, what they touch, how one enters |
| [`peoples.json`](../assets/sample/peoples.json)                             | the one people of the sample                                                                                                                     |

A kind of room has two entries, read by two trades. The catalog of rooms says what a room is for and
where it lies. The programs catalog says which pieces a room furnished as that kind asks of the
library (`asks`).

## The signs of a kind

A program holds the signs that make its kind read as itself, each a rule with its numbers. They are
used twice.

- **The resolver draws within them.** A town hall's footprint is drawn near a square. Its entrance
  is drawn at the middle of the front, as a main door of two leaves.
- **The sign check refuses a plan that breaks one.** The fault is named after the sign:
  `sign near_square`, `sign centered_entrance`.

| Kind of sign      | Holds                                                         |
| ----------------- | ------------------------------------------------------------- |
| entrance on front | the entrance is in the front wall                             |
| entrance offset   | how far its middle stands from the front's middle, in meters  |
| entrance size     | its width and height as multiples of a house door             |
| main door         | two leaves, a least width, a height as a multiple of width    |
| footprint ratio   | the front's width over the depth                              |
| front width       | the front's width, in meters                                  |
| symmetric front   | every front opening has a twin across the entrance's axis     |
| stories, stack    | how many of each                                              |
| wide opening      | a door of the front at least so wide                          |
| passage           | a wide door of the front faced by one of the back             |
| word              | a body or a work the plan cannot say yet: reported, unchecked |

A sign comes from a page, from the trade's usual practice, or from the words of the catalog's owner.
The entry says which. Where a page and the owner disagree, the owner's words win and the entry says
what yielded. Every kind has at least three signs seen from outside ([`plan.md`](plan.md) gives the
town hall's).

## Same brief, same building

- The same brief, seed and catalogs give the same building, to the triangle.
- Another seed gives a sibling: the same family, never a twin.
- A catalog entry that changes rebuilds only the buildings and the parts that read it.

## Adding to a catalog

1. Read the trade's real rules for the new entry and write them with their source.
2. Write the entry: figures, limits, edges, junctions, what it allows and refuses.
3. Add a new kind of part to the shell only if no existing part can build it.
4. Build one proof building that uses it, with a view of each work the entry adds.
5. Run a batch of ten seeds and judge the contact sheet.

## Traps

- **A session settling a detail by taste.** It works once and cannot be repeated. The first roof of
  this skill got a ridge chosen that way, and it was refused on sight.
- **A look that holds rules.** A region's look holds surfaces and tones. The rule that thatch takes
  a straw ridge belongs to the covering, for every region.
- **An axis folded into another.** Style, region and people are three axes. A gothic building in two
  regions keeps its forms and changes its stone.
- **An asset generated for one building.** A hundred buildings later the library is a hundred
  one-offs and no two rooms match. A piece is requested by a catalog entry and reused.
- **A brief that names a plan.** Then every building is hand-drawn again. The brief names a kind and
  a plot. A plan given is for a building that exists already.
- **A spot written from a footprint.** A street laid by the spots of its buildings moves off its
  line the day a drawing rule changes a depth. The place gives plots, and a rule stands each front.
- **A check that walks every building.** Thirty generated briefs doubled the time of every check.
  Mark what a batch wrote, and let the batch's own checks hold it, a plot at a time.
- **A hand-kept file read and dumped again.** The batch reformatted a whole catalog to add its
  entries. Edit the one block in place and prove the rest unchanged.
- **A town copied to bend it.** A deep copy carries every mesh and costs more than the check. Copy
  what the check bends, and share the meshes.
- **A merge on a plot wider than its kind.** A body against a shared side must reach the plot line.
  A kind whose main room has a largest size refuses the wide plot, and the pair never merges.
- **A people that names every matter.** Then the region no longer decides and two regions look
  alike. A settled people names none and takes the region's order.
- **An import taken by every house.** A street of slate in a land of straw says nothing about who
  matters there. Keep the import for the notable.
- **A building named after a kind it does not show.** The first proof building was a long hall
  called a town hall. The signs now refuse it: the kind is checked, not claimed.
