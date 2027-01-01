# What the rock hands on

Three files leave this skill, all in meters of the world (x north, y east, z up; `looks_deg` 0
north, 90 east). A reader opens them as they are: no ledge is guessed, no fall is measured twice.

**`"axes": "[north, east, up]"` stands at the head of the plan and of the seats**: the scripts write
it. Maps, sites and buildings write east first, and a ledge read in the other order lies on another
wall: read the word, never assume it.

| File                                                | Made by                                     | Read by                                                             |
| --------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------- |
| `<name>.plan.json`                                  | `wall_line.py`                              | who lays, and who asks where a wall stands (`walls`: foot and head) |
| `<name>.causes.json`, its places of the form `fall` | `causes.py` ([causes](causes-and-forms.md)) | the cutter of its rock, who makes the water                         |
| `seats.json`                                        | `seats.py`                                  | who plants, who wets the rock                                       |

## Seats

`scripts/seats.py <plan or marks> <folder of the GLBs> seats.json --ground <height> <table.json> --causes <name>.causes.json`
reads each mesh once, then carries what it found to every place the piece stands, turn, scale and
mirror kept. It takes a plan of `wall_line.py` or any list of what a level holds (its head says the
words). One line a seat:

```json
{
  "line": [
    [-93.1, -48.7, 68.5],
    [-94.5, -48.6, 68.3]
  ],
  "width_m": 1.08,
  "long_m": 12.5,
  "slope": 14,
  "looks_deg": 214,
  "soil": 0.8,
  "piece": 148,
  "shade": 0.41
}
```

| List      | A line holds                                                                                                                                                                                                                |
| --------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ledges`  | `line`, `width_m`, `long_m`, `slope` (under 0 it leans back and holds rain), `looks_deg`, `soil` 0 to 1, `shade`: the share of the sky it does not see (a plain wall hides half), `damp` when the mesh or a fall says water |
| `joints`  | an upright cleft a root can enter: `line` from foot to head, `width_m`, `deep_m`, `looks_deg`, `shade`                                                                                                                      |
| `hollows` | a pocket: `at`, `width_m`, `high_m`, `deep_m`                                                                                                                                                                               |
| `feet`    | where the face leaves the ground: `line`, `looks_deg`                                                                                                                                                                       |
| `falls`   | the falls of `causes.json`, whole                                                                                                                                                                                           |

- **A ledge** lies within 35 degrees of level over a forearm, is 0.25 m wide and 0.5 m long at least
  (chosen: a root's room, and the angle loose earth slides at). What another piece or the ground
  covers is none, nor what has rock over it nearer than 6 m: no rain comes there.
- **A field left out is not known.** `soil` comes from the blue the cutter writes, `damp` from its
  alpha where a run is strong, and from a fall within 8 m.
- Give it the ground. Without it, what the ground buries is counted.
- `--draw <picture> <bearing>` puts the seats over the rock. Look once: a gardener would plant
  there.

On one coast as laid, 300 pieces of twelve meshes: 2,129 ledges, 1,006 of them under half a meter
wide and 261 over 2 m; 412 joints, 180 hollows, 333 m of foot. Each mesh took 1.4 s, once; the
whole, 38 s with its picture. The heads of the walls count as ledges. Nobody has planted from it
yet.

**`deep_m` has two meanings, told by the word it stands in.** Never copy it without its parent:

| Stands in                                                         | Is                               |
| ----------------------------------------------------------------- | -------------------------------- |
| `joints`, `hollows` here; `behind` of a fall; `hollows` of a mass | How far **into the rock**, level |
| `pool` of a fall                                                  | How deep the **water** is, down  |

**It gives seats, never plants.** Moss, ferns, the grass of a ledge and the plants among the last
stones of a heap are scenario-unreal-vegetation's: it reads `width_m`, `soil`, `damp`, `shade` and
chooses. The film, lichen and algae on the face stay the rock's own ([matter](matter.md)).

## A hollow that keeps a walker

Loose rock leaves holes one drops in and does not leave. `scripts/traps.py` lays everything, floods
it from the edges on foot and by any fall, and asks of each place reached whether it leads back.
`wall_line.py` asks it of every plan, scree included, for the walker of `body`.

- **Filled**: stones up to a step under the lowest rim, then asked again until none is left. They go
  in with the scree.
- **Deeper than 3 m**: a chimney between a story's back and the ground, mostly where the ground's
  face turns a corner and the straight story cuts across it. No wider than 4 m (the largest round it
  holds; chosen: a block that a wall in beds drops jams in it), it is choked from its floor up, the
  largest blocks below. Wider, it is named under `traps.deep`, and the ground is raised there or a
  block laid.
- **Asked of the whole plan before a laying, with every body in it**, events, caves and what fell
  too, and again once the choking stones stand: 0 left, or nothing is laid. The ground's own check
  knows no rock and said "no hollow" of a place with one 8 m deep: its face turned a corner, a
  straight story cut across it, and 17 m2 stood open between them.
- What is under a roof is not seen: the ground is known by its top. A gap narrower than the body
  holds nobody.

On the same coast: 16 traps, 73 m2; 274 stones closed ten, and six from 3 to 10.5 m deep were left
to the ground. On a made one, a closed ring of blocks 1.5 m high under a ledge was found and filled;
the same ring with a gap, or a step high, was not taken for one. A trial gorge of 163 pieces held
134 traps on 321 m2, 47 of them deep: 1,630 stones went in with its scree, and its pieces are the
same to the last figure as before the check. It adds 20 to 70 s to a gorge's plan, the first time
the most.

**Read rock by its triangles, never by its points alone**: a hidden head is a few great triangles,
and its points let one fall 30 m through whole rock. The same gorge counted 378 traps so.
