# The brief and the resolver (the client and the builder's office)

A hundred buildings cannot each be a set of decisions. A building starts as a brief of a few lines.
Everything else is resolved from catalogs by rule, checked, and written down with its reason.

**Nobody chooses a detail.** Not the person who writes the brief, not the agent that builds. A
choice the catalogs cannot make is a missing rule. Add the rule, with its source, to the catalog.
Never settle it in a session: the next building would not get the same answer.

**Status:** every step and the resolved file are built, with the three general catalogs, the
cross-catalog checks, standing and imports, the batch that resolves every brief, and the contact
sheet with its costs. The plan is drawn for ten kinds: house, farm, town hall, hunting cabin,
workshop, inn, stall, shrine, town gate and ring wall ([`plan.md`](plan.md)). A kind whose plan
needs a word not built yet is refused by name. A kind grows by stages ([`plan.md`](plan.md),
"Stages").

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

A brief names one style: forms are never mixed inside one building. With none, or with one no
catalog holds, it is refused by the rule `a style has its forms`: no rule picks a style.

A brief also carries its `id`. The sample's brief is [`brief.json`](../assets/sample/brief.json): a
two-story house of rubble stone under slate, in a rainy hill region.
[`brief_dry.json`](../assets/sample/brief_dry.json) is the same house in a dry region.

A constraint narrows a choice. It never switches a rule off: a covering imposed on a pitch it cannot
take is a fault. The keys of `constraints` are `walls`, `floors`, `covering`, `ridge`, `hip`,
`verge`, `ends`, `junction`, `pitch_deg`, `stories`, `head`, `eave_overhang_m`, `roof_age`, `era`,
`counts` (the people counted), `rooms`, `functions`, `shape` and `walk_m`. A word that is none of
them, in a brief, a plot or its constraints, is refused by the rule `a brief has its words`.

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
`neighbors`, by side: it carries a party wall ([`plan.md`](plan.md), "Party walls"). A side may say
what it is from each stage on (`by_stage`): it is shared only once both neighbors have reached the
stage that says so.

**The front is always typed `street`, street or not.** A building has its entrance on its front, so
a brief whose front says `open` or `shared` is refused (`a brief has its words`). A building that
stands on no street, a farm in a field, still has a front: the side it is entered from. Which way
that front looks is not the brief's: the place says it, as the bearing of the plot ("A town is a
list of briefs"). No rule picks the bearing of a building that stands alone.

**A shape may be imposed.** The constraint `shape` asks `plain`, `L` or `U` among those the kind
takes ([`plan.md`](plan.md), "Bodies"). Without it the seed draws the shape.

**A place may say how high its wall stands.** The constraint `walk_m` gives a run of town wall the
height of its walk. The place knows what stops its people, so that height is then the least the wall
is held to, and the wall keeps the thickness of the page. The resolved file notes when it stands
under the usual least ([`masonry.md`](masonry.md), "The town wall").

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
Coverings as in [`roofing.md`](roofing.md). Examples of styles: vernacular, gothic, contemporary,
futuristic.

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

## Standing, what is at hand, what is imported

One method builds from a hunting cabin to a cathedral. What changes between them is their standing,
not their rules.

- **A program has a standing:** humble, common, notable or monumental. A cabin is humble, a house
  and a farm common, a town hall notable, a cathedral monumental.
- **A construction serves a range of standings.** Cob serves the humble and the common. Dressed
  stone serves the notable and the monumental. Thatch stops at the notable.
- **A region lists what is at hand, cheapest first, and what it imports, with where from.** An
  import is a matter the region does not have, carried from another region.
- **A region names its climate: a kind and a wind** (`climate.kind`, `climate.wind`). The catalog of
  constructions maps a kind to a class of rain and a class of snow, and those set pitch and
  overhang:
  - rain is `dry` (a pitch of 10 degrees at least) or `wet` (30 degrees, and an eave with no gutter
    stands 0.3 m out at least);
  - snow is `none`, `light` or `heavy`, and only heavy snow asks a pitch: 45 degrees at least;
  - two kinds are written, both wet: `continental` (heavy snow) and `oceanic` (light snow). A dry
    region is a new kind: one entry that names its two classes. The sample writes one, `dry_plateau`
    (dry, light snow), to carry its house to a dry region. It is the sample's own entry, never a
    third kind of the method: the sample's copy of the catalog lists it under `climate`, beside the
    two;
  - wind is `sheltered` or `exposed`. An exposed region raises its gables
    ([`roofing.md`](roofing.md), "The ends of a roof").

  The figures of the classes are usual. A kind or a wind the catalog does not hold is refused by the
  rule `a region has its look`, and so is a region the project holds no entry for.

- **No rule reads a climate from the words of a definition.** "A rainy hill region" names no kind of
  climate. The region's entry names it, and that entry is project data. A definition that describes
  a region the project does not hold asks for that entry first: its climate, what is at hand, its
  roofs, its imports. Whoever writes the entry picks its kind of climate among those the catalog
  holds. When nobody answers, the pick is shown back as assumed, like any default. The resolved file
  has no key that marks a word as assumed: `understood` shows the brief as it was read, and the
  report says what was taken for want of an answer. A default the resolver takes itself is a choice
  like any other, whose rule says the brief named none (`stage` in the sample).
- **A region's entry is the `region` block of its look** ([`look.json`](../assets/sample/look.json),
  and [`look_dry.json`](../assets/sample/look_dry.json) for the dry region):
  - `climate`: its `kind` and its `wind`;
  - `at_hand`: its `matters`, then its `walls`, `floors` and `coverings`, each cheapest first;
  - `roofs`: for each standing, how often it takes each covering
    ([`roofing-coverings.md`](roofing-coverings.md), "A region has several roofs");
  - `imports`: each matter carried in, with where `from` and `what` it is. The dry region imports
    its slate from the hills, so its common house takes stone slate.

- **A region's wall stone is the region's own rock.** It is taken from the same family of surfaces
  as the region's outcrops and boulders. A wall never wears a stone the land around it does not
  show.
- **A people is a manner tied to a kind of place:** a town, a farm, a camp, a ruin. Manners are
  never mixed inside one place: the player reads who built what at a glance. A people with no
  preference builds in the region's order.
- **A brief always names its people.** With none, or with one the project does not hold, the rule
  `a people has its manner` refuses it. Each people lists the kinds of place it builds, so a
  building takes the people of the place it stands in. A project with one manner still declares one
  people: those who live in the region, with no preference. A people's entry
  ([`peoples.json`](../assets/sample/peoples.json)) holds the kinds of place it `builds`, the
  `walls`, `floors` and `coverings` it prefers, the first most, how high it builds (`stories_most`),
  where in a covering's range its roofs stand (`pitch`), and whether its fronts are `symmetric`
  whatever the style.

Three rules follow. Each has a name and a broken brief the check sees refused.

| Rule                                   | Says                                                      |
| -------------------------------------- | --------------------------------------------------------- |
| a construction serves its standing     | a town hall is not given cob, nor a cabin dressed stone   |
| an imported matter serves the notable  | only notable and monumental buildings take an import      |
| the humblest take the cheapest at hand | a humble building takes the region's first wall and cover |

A new region redoes the least: its rock, its timber, its covering. The catalogs, the programs, the
furniture and every rule stay.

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

## Shared libraries

A building owns no asset. Its shell is computed, and everything else is asked of libraries shared by
every building and every region ([`library.md`](library.md)).

| Library               | Shared across                    | A region changes                   |
| --------------------- | -------------------------------- | ---------------------------------- |
| Furniture and props   | every building, every region     | nothing, or a few signature pieces |
| Small works           | every building of a construction | nothing: hinges, latches, brackets |
| Tiling surfaces       | every building of a region       | the region's stone, timber, slate  |
| Kinds of room         | every building                   | nothing                            |
| Lights and fire kinds | every building                   | nothing                            |

- A hundred buildings cost the surfaces of their regions and one common library of props. They do
  not cost a hundred sets of assets.
- The resolver lists what a brief needs as requests. The library answers with what it holds. What is
  missing is generated once, checked, registered, and reused by every building after it.
- A piece enters a library only when a catalog entry needs it: a kind of room, a construction, a
  program. Never for one building.
- Consistency from region to region comes from this: the same pieces in rooms furnished by the same
  rules, inside shells that change their matter.

## The order of resolution

Each step narrows what the next may choose. The seed picks only among what is left.

1. **Program.** The kind gives its layouts, its signs and its scale. Its rooms are derived from what
   the place is for ("The program derived"). A plot too small for the program is a fault.
2. **Region.** The matters at hand and the climate: rain and snow set pitch and overhang ranges.
3. **People.** Their preferences order what the region allows, among what serves the standing.
4. **Style.** Its vocabulary filters constructions and gives the forms: how an opening is headed,
   the proportions of a window, the rhythm of bays, the roof forms.
5. **Constraints.** What the brief imposes replaces a choice, then passes the same rules.
6. **Constructions.** The wall sets the stories it can carry and the widest opening. The covering
   sets pitch, ridge, eave and verge. The frame follows span and weight.
7. **Plan.** Bays, rooms, openings, stairs and hearths are drawn from the program, the plot and the
   seed, in the plan format of [`plan.md`](plan.md), "The plan drawn". A plan given is held instead.
   The ends of the roof are resolved here, once the footprint, the side of the stack and the lines
   of the trusses are known ([`roofing.md`](roofing.md), "The ends of a roof").
8. **The resolved file.** Every choice is written with the rule that made it, as in the line below.
   It is the input of every later step and the first thing to read when a building looks wrong.

   ```text
   hip: mortar_roll (covering slate allows mortar_roll, hip_tiles, lead_roll)
   ```

The resolved file also lists the requests of the building ([`library.md`](library.md)) and its
faults. A fault names its rule and stops the build. A note is said and stops nothing.

As a file ([`resolved.json`](../assets/sample/resolved.json), and
[`resolved_dry.json`](../assets/sample/resolved_dry.json) for the dry region):

| Key             | Holds                                                                                                                         |
| --------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `id`, `status`  | the brief's id; `resolved` or `refused`                                                                                       |
| `understood`    | the brief as it was read: kind, style, region, people, `plot_m`, `sides`, `neighbors`, `stage`, `seed`, `constraints`, `plan` |
| `program`       | the program derived: `era`, `standing`, `stories`, `people`, `rooms`, `pieces`, `outside`, `dropped`                          |
| `choices`       | every choice under its key (`roof.hip`, `walls.outer`, `plan.bays`), each a `value` and the `rule` that made it               |
| `notes`         | what is said and stops nothing                                                                                                |
| `faults`        | each a `rule` and its `why`; empty when the brief resolved                                                                    |
| `left_standing` | the faults of a plan given that its brief leaves standing                                                                     |
| `requests`      | what the building asks of the library                                                                                         |
| `plan`          | the plan drawn or given ([`plan.md`](plan.md), "Fields"); none when the brief is refused                                      |

`program.rooms` is what the place asks for, and the plan holds the rooms of the layout drawn. The
sample derives seven rooms (a hall, a parlor, three chambers, a pantry, a buttery). Its layout,
`one_unit`, lays the hall and one chamber, and the wing holds a store. No note names the rooms that
are not laid: the two lists are compared.

The two resolved files of the sample differ by data alone. In the dry region the least pitch falls
from 30 to 10 degrees and the least overhang from 0.3 m to none. The wind raises the gables, so the
verge is coped where it overhung. The covering is no longer imposed: the house takes stone slate,
the one covering the region has at hand, which is heavy where slate was light.

## The program derived

The rooms of a building are not written in the brief. They are derived from what the place is for,
by the catalog of rooms, in this order. Each choice is written in the resolved file with its rule.

1. **Era.** The style gives the era its rooms are planned in: medieval, early modern, late
   vernacular, modern, future. An era is a way of planning, not a look.
2. **People.** Who lives, sleeps, works and is received there: the brief's own counts, else the
   usual ones of the kind and its standing.
3. **Functions.** The kind says what it is for: live, cook, sleep, relieve, wash, store, enter,
   climb. Some functions come only from a standing, in some eras, or when the brief counts horses,
   cattle or vehicles.
4. **Holders.** Each function is held, in the era and for the standing, by a room, by a piece in
   another room, by a thing outside, or by nothing.
5. **Counts.** How many of each room: a formula on the people, a table, or a figure by standing.
   Toilets and baths are then shared between a toilet alone, a bathroom and an en suite.
6. **Sizes and levels.** Each room takes an area between its least and its usual, and the level its
   era gives it: below, ground, upper, under the roof, in the yard. The resolved file writes
   `below`, `ground`, `upper`, `roof` and `yard`. The catalogs write the ground `0`, and a program
   gives its own rooms a story number (`0`, `1`) or `roof`.
7. **Ties.** A room entered only through another is tied to a room of that kind on its level.

| The same house   | Medieval                | Early modern               | Modern                     |
| ---------------- | ----------------------- | -------------------------- | -------------------------- |
| live and cook    | the hall, its cauldron  | the hall                   | living room, kitchen       |
| sleep            | a chamber, the parlor   | the parlor, chambers above | bedrooms by the bedspaces  |
| relieve and wash | a yard privy, a tub     | a privy, a washstand       | bathroom, en suite, toilet |
| store            | buttery and pantry      | buttery and pantry         | a store, a utility room    |
| the vehicle      | a cart shed in the yard | a cart shed in the yard    | a garage in the house      |

- **No room out of its era.** A room kind exists in the eras it lists. A brief that asks for a
  bathroom in a medieval house gets what stood in its place, a tub in the chamber, and the resolved
  file says the bathroom was replaced and why. A room with nothing in its place is dropped by name.
- **No function lost.** Every function of the kind has a holder in the era, were it a piece or a
  thing outside. A function whose rooms all count none keeps one.
- **The counts follow the people.** A household of nine has more bedrooms and more rooms to wash in
  than a household of two. A count is never a constant of the kind.
- **What lies outside the body is said, not laid.** A privy, a stable, a barn, a cellar or a loft is
  listed with its level. It waits for the word that builds it.
- **A count worded in the catalog carries its arithmetic beside it.** A rule that cannot be computed
  is reported as not read. It is never guessed.
- **The program is derived even when the brief is refused.** A style that is not built still gives
  its era, so a contemporary house can be read and laid as floors before its style exists.

The brief may impose the era among those of its style, the people counted, and room kinds asked by
name. Each passes the same rules.

## Rules that cross catalogs

Each is a check with a name. A brief that breaks one is refused before anything is built, and the
message names the rule.

| Rule                                     | Example                                                        |
| ---------------------------------------- | -------------------------------------------------------------- |
| a wall carries so many stories           | cob and canvas stay low; dressed stone goes high               |
| a wall carries so much roof              | a light wall refuses stone slates                              |
| a covering has its pitch range           | thatch is steep, barrel tile is low                            |
| a covering has its ridges                | thatch takes a ridge of straw or sedge                         |
| a covering has its verges                | a coped verge asks a wall that makes a raised gable            |
| a gable rises for a reason               | dressed stone, standing or wind; otherwise the verge overhangs |
| a covering has its ends                  | thatch is laid over gables, hips and half hips                 |
| a raised gable stands to its ridge       | a coped verge goes with a gable end, never with a hip          |
| a flue rises in a gable                  | under a hipped roof the end with the stack stays a gable       |
| a hipped end clears the trusses          | a truss under a hip's own rafters steps the end down           |
| a roof keeps its ridge                   | two hips on a short building step down to half hips            |
| a wall heads its openings                | an arch in stone, a timber lintel in a frame, a flap in canvas |
| a wall has its widest opening            | set by the lintel or the arch of that construction             |
| a floor has its level                    | beaten earth only on the ground                                |
| a style allows its constructions         | a glass wall is not vernacular                                 |
| a wall has its foot and its top          | cob needs a stone plinth and a wide eave                       |
| a climate sets the least pitch           | a low tile roof is refused where it rains                      |
| a frame spans and carries                | a deep body under a heavy covering takes a truss               |
| a program fits its plot                  | its ground rooms, its free ground, its share of the plot       |
| a plan is drawn within its rules         | no shape the seed draws holds: the fault gives the reasons     |
| a kind is drawn when its words are built | a kind that asks a cross wing or a tower waits for it          |
| an entrance reads as the entrance        | no window of its story taller or headed above the door         |
| a wide door has two leaves               | a hinged door over 1.22 m wide is made of two                  |
| a shared side has its neighbor           | a shared side is left or right and names the neighbor's brief  |
| the two sides of a shared wall agree     | they name each other; the lower outline lies inside the higher |
| a stack stands on a wall of its own      | never on a shared wall another roof rises above                |
| a shape is drawn within its rules        | an imposed shape whose bodies no rule accepts is a fault       |

Each rule has a broken brief that the check must see refused.

Figures for each rule live in the catalog entry, with their source in [`sources.md`](sources.md).

## Same brief, same building

- The same brief, seed and catalogs give the same building, to the triangle.
- Another seed gives a sibling: the same family, never a twin.
- A catalog entry that changes rebuilds only the buildings and the parts that read it.

## A town is a list of briefs

- A batch takes a list of briefs, or a list of plots with a kind each, and resolves them all first.
  Every fault is reported before one mesh is built.
- It merges the requests of all the briefs and asks the library once. The report gives the hits and
  what stays open.
- A contact sheet shows the gray preview of each building side by side, over its floor plans.
  Consistency across a street is judged there, before the engine opens ([`plan.md`](plan.md), "The
  contact sheet").
- The sheet's file gives the cost of each building and of the batch.
- **A building stands where its plot says.** A place lists plots: the middle of each street line,
  the bearing its front looks to, its size and its typed sides. One rule stands the building: its
  front wall on the street line, in the middle of the plot's width.
- Nobody writes a building's spot from the footprint it happened to have. A drawing rule that
  changes a footprint moves the back and the sides, never the front off its line.
- The batch refuses a building its plot does not hold, and two plots that overlap.

### From a town plan to its briefs

A town plan gives blocks: where each stands, its size, which side fronts a street. A second layer
gives each block a ladder: what stands on it at each level, and which neighbors may come to share a
wall. The batch reads both and writes no brief by hand.

| A brief's word | Derived from                                                             |
| -------------- | ------------------------------------------------------------------------ |
| kind, stage    | the ladder's entry at the plot's level: the highest one at or below it   |
| state          | the site state, at the first entry's stage, for a plot not opened yet    |
| plot           | the block: its frontage and depth, its front on the side the layer names |
| sides          | as the layer types them; the front is always the street                  |
| shared side    | open then shared by stage, naming the neighbor, when the merge holds     |
| seed           | the plot's name, so a plot is the same sibling at every level            |
| constraints    | none: the stage of the catalog says what the level is                    |

- **A merge holds on one row.** The two fronts stand on one line and look one way, and each plot
  lies on the side the other names. Else the merge is refused with its numbers and each keeps its
  wall.
- **A refusal is reported, never patched.** The plot keeps what the level below left standing. With
  nothing below it stands as a site, and with no kind it stays bare. The report gives the rule, the
  reason and what stands.
- **A plot the kind does not fit is tried on the plan's own size first.** The town's file may then
  name what to try next: another plot size, or a constraint. The report lists both, so the sample
  stands and the disagreement stays visible.
- **One key a plot.** The key holds the brief, the briefs of the neighbors it shares a wall with,
  the catalogs and the tools that make a plan or a shell. A plot whose key did not change is read
  back. Tools that only check or draw stay out of the key.
- **A ring keeps the plan's line.** A line rarely divides into whole runs. The batch lays the usual
  run and draws one closing run a stretch, as long as what the stretch leaves, and reports how many
  it drew. A closing run too short to carry a merlon (under 2.4 m here) is a fault. The ring's own
  rule, for a line written by hand, refuses any remainder ([`masonry.md`](masonry.md), "A ring is
  laid, never placed"). A place may say how high its wall stands; the height it says is then the
  least the wall is held to.
- **The same input gives the same town**: its briefs, its plots, its ring and its keys.

The town's own checks, each with a broken case:

| Check                        | Refuses                                                    |
| ---------------------------- | ---------------------------------------------------------- |
| no two buildings overlap     | a house stood on a workshop                                |
| a shared wall exists once    | a wall both neighbors build, or neither; a gap at the line |
| the ring is closed           | a line longer than its runs; an entrance walled across     |
| every door opens on a street | a front turned away from its street                        |
| each level holds the last    | a building that moves between two levels                   |

The batch also measures what it cannot decide, and lists each difference with its numbers:

- the ground a ladder says against the ground drawn;
- a building that leaves its block;
- the walk between work places on the built town against the plan's;
- a level that shows the same building as the level before;
- a ladder written for other stages than the catalog's.

These go to whoever owns the plan.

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
