# The brief of a world

The sheet of whoever orders the map. A brief is one data file: what is asked of the world, before
anything is laid out. It is validated before anything reads it, and each fault is one plain sentence
that names the field. Samples: a world of one region,
[`../assets/sample/brief_one_region.json`](../assets/sample/brief_one_region.json), and the same
world grown to two,
[`../assets/sample/world/sample/brief.json`](../assets/sample/world/sample/brief.json).

A brief says what, never where in meters: no outline, no height, no point. Those are the layout's
([`process.md`](process.md)), and a check holds the two together.

## Fields

```json
{
  "format": 1,
  "world": {
    "id": "sample",
    "frame": {
      "unit": "m",
      "axes": ["east", "north"],
      "origin": "what [0, 0] is, in words",
      "sea_level_m": 0
    },
    "closures": [
      { "id": "back_mist", "kind": "mist", "side": "east", "toward": "by land: the back country" }
    ]
  },
  "regions": [{ "id": "terrace_coast", "map": "terrace_coast", "state": "draft", "...": "below" }]
}
```

**The world.**

| Field                      | What it is                                                                                                                                                    | Rule                                                                                                                               |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `id`                       | the world's name in the data                                                                                                                                  | its folder's name                                                                                                                  |
| `frame.unit`, `frame.axes` | meters; a point is `[east, north]`                                                                                                                            | fixed: one ruler for every region and for the engine                                                                               |
| `frame.origin`             | what the point `[0, 0]` is, in words                                                                                                                          | a thing the engine also knows (a corner of its grid)                                                                               |
| `frame.sea_level_m`        | the zero of every height                                                                                                                                      | 0                                                                                                                                  |
| `closures[]`               | what is neither a region nor open sea on a side of the world: `sea` (closes for good), `mountain` (opens only by a gate), `mist` (covers a ground that waits) | a bank of `mist` says `toward`: what is meant to open there. A closure no border names is no fault: it stands where no region does |

**A region.** The list is ordered: the order the regions were opened in. A world has one region at
least and no most.

| Field           | What it is                                                                                             | Rule                                                                                                                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`            | the region                                                                                             | unique; never the id of a closure                                                                                                                                                      |
| `map`           | the folder that holds its data                                                                         | two regions built together may share one                                                                                                                                               |
| `state`         | `draft`, `proposal`, `in_use`, `in_production`                                                         | [`growing.md`](growing.md); in use or in production it is frozen                                                                                                                       |
| `as_in`         | another world whose ground this region keeps                                                           | a proposal's world lists the regions it does not change this way                                                                                                                       |
| `biome`         | the biome it is made of                                                                                | one the project can make; "to make" is said, not hidden                                                                                                                                |
| `levels`        | `[lowest, highest]` level of the enemies or quests met there, never a height; null in a game with none | whole numbers                                                                                                                                                                          |
| `size_km2`      | `[least, most]` of its own land                                                                        | the check measures the land against it                                                                                                                                                 |
| `shape`         | one sentence of its broad shape                                                                        | what it is and what it lies along; no meter                                                                                                                                            |
| `borders[]`     | what it ends on, side by side                                                                          | below                                                                                                                                                                                  |
| `way_in`        | `null`, or `{ "from": region, "passage": id }`                                                         | from a region written before it; one region at least has `null`                                                                                                                        |
| `holds[]`       | the kinds of place it must hold                                                                        | the project's own words. The sample's are the first project's (`arrival`, `town`, `last_fight`, `elite_camp`), and that project's checks know them by name: the kinds are not data yet |
| `town.plot_m`   | the plot of its town, `[east-west, north-south]`                                                       | the project's number                                                                                                                                                                   |
| `constraints[]` | what the layout must respect                                                                           | below                                                                                                                                                                                  |

**A border** is one side of a region: `side` (a compass point, each once), `with` (`"sea"`, the id
of a closure, or the id of a region), `kind`, and `passage` when a named way through crosses it.

| `with`    | `kind`                                                                                                                                 |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `"sea"`   | `coast`                                                                                                                                |
| a closure | the closure's own kind (`mountain`, `mist`, `sea`)                                                                                     |
| a region  | `arm` (an arm of the sea between the two), `land` (the two grounds meet), `rock_face` (a face too high to pass, with its ways through) |

One border is said by both regions, with the same kind and the same way through. It has one owner:
the region written first holds the ground, the other takes what is left
([Coast and borders](rules-water.md#coast-and-borders), C4).

**A constraint** is of a kind the tools know. A new kind is a rule added to this sheet with its
check, never a free sentence.

| `kind`               | Says                                                                                           | Checked `[stage 1]` by                                                                                                                                                                                         |
| -------------------- | ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `closed_edge`        | `side`, `by` (rock face, sea, mountain), `ways_through` (a count)                              | form only; the sheet says how the edge closes                                                                                                                                                                  |
| `seen_from`          | `what` must be seen `from` where                                                               | form only: the sight-lines layer is not carried                                                                                                                                                                |
| `keep`               | `what` stays whatever is remade                                                                | form only; the region's sheet lists it                                                                                                                                                                         |
| `level_ground`       | `what` is level (a town's plot, fields)                                                        | the town's plot; no river through a field                                                                                                                                                                      |
| `apart`              | `what` stands `least_m` `from` something                                                       | the towns                                                                                                                                                                                                      |
| `reuses_elements_of` | `what` (a region, a kit): no new piece is made for this region, its relief and layout are free | form only; a note on its picture and in its sheet                                                                                                                                                              |
| `no_enemy_zone`      | `around` (a place's id), `radius_m`                                                            | the layout holds a zone round that place; the place has that room in it; no sign of enemies lies in it; drawn and named on the picture. Not checked: that no enemies' zone crosses it (the model carries none) |

## Validation

Run before anything else, with no other file open. Each fault is a sentence a person fixes without
reading the code:

```
regions[2] (reed_fen), borders[0]: it names 'terrace_cost', which is neither the sea, a closure of the world nor a region of the brief
regions[1] (back_country), borders[0]: the region terrace_coast says this border another way (land by back_pass): one border has one kind and one way through
regions[1] (back_country): its way in is 'ferry' from terrace_coast, and no border of it with terrace_coast names that way through
regions: no region is entered from nowhere (way_in: null): the world has no start
```

What it refuses: a missing or doubled id; a state, a side or a kind that is not of its list; a size
or a level range that is not a pair in order; a border named by one region alone or said two ways; a
way in from a region written later; a way through on a side that leads to no region; a constraint of
an unknown kind or without its fields.

## The brief and the layout

A second check holds the brief against what is laid out, and fails by name:

- the world's folder, the brief's regions in their order, the maps the world lists;
- for each region: its level range, what it must hold, the size the check measures, the town's plot;
- each way through of a border exists between those two regions;
- each zone with no enemy a constraint asks stands in the layout round its place;
- each region in use or in production is frozen, and no other is ([`growing.md`](growing.md)).

The brief is the input and stays one: the layout repeats nothing of it that the check does not
compare.

## What a brief does not carry yet

Said as missing, not made up: a biome's wetness as a number (the water's rule reads it in words from
the region's sheet); a budget of places by kind beyond `holds`; how dense enemies are; what a
region's story needs in its order. Each waits for the layer that would read it
([`layers.md`](layers.md)).
