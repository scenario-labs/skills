# The resolver's rules (standing, order, program)

How a brief ([`brief.md`](brief.md)) becomes a resolved building: what each standing gets, in which
order the rules run, what holds across the catalogs.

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
  - wind is `sheltered` or `exposed`. An exposed region raises its gables (page `roofing-ends` of
    scenario-unreal-timber, "The ends of a roof").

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
  - `roofs`: for each standing, how often it takes each covering (page `roofing-coverings` of
    scenario-unreal-timber, "A region has several roofs");
  - `imports`: each matter carried in, with where `from` and `what` it is. The dry region imports
    its slate from the hills, so its common house takes stone slate.

- **A region's wall stone is the region's own rock.** It is taken from the same family of surfaces
  as the region's outcrops and boulders. A wall never wears a stone the land around it does not
  show, unless `imports` names it and says where it comes from.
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
   seed, in the plan format of [`plan-rooms.md`](plan-rooms.md), "The plan drawn". A plan given is
   held instead. The ends of the roof are resolved here, once the footprint, the side of the stack
   and the lines of the trusses are known (page `roofing-ends` of scenario-unreal-timber, "The ends
   of a roof").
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
