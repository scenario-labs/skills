# Whole houses of timber: one word a house, a village, what it costs

For a house, a village, a camp or a mill of wood laid by data. One house by hand from a sentence:
[first-house.md](first-house.md).

**Status.** Two houses seen in the engine on trial levels (two stories and a jetty under slates with
brick and daub; a low old one under thatch): thatch, frames, brick and slates hold from 1.5 to 40 m.
Forty more made for their count, offline. **Awaited**: a stair between stories in the engine, and
the frame of a village. All are of one medieval European manner.

## 1. One word, in the order of the trades

| Said                | What it holds                                                                                                                                            |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| size, plinth, bays  | Length along the ridge, depth, height of the stone under the sill. On a ground floor of stone the plinth is that floor's height, and the mason builds it |
| stories, from below | Height, jetty over the front, fill (daub, brick, rubble), braces (down, up, cross, none), distance between uprights                                      |
| gable               | Daub with the truss showing, or boards                                                                                                                   |
| roof                | Cover, pitch (50 to 52 degrees here), eaves, sag, repairs, moss, the shaded side                                                                         |
| openings            | Story, side, place, width, height, sill; then the joiner's words                                                                                         |
| stairs              | The story it starts from, the piece of floor it goes through, its width: the joiner's flight, a well with its trimmers and its rail                      |
| chimney, dormers    | Place and size; refused where a chimney meets the ridge or a truss                                                                                       |
| years               | Lean, settling, lime gone, share of panels fallen                                                                                                        |

Everything else is the region's data, from the style sheet. Two makings give the same file.
**Neighbors differ by size, fill, cover, paint and years, never by a new form.**

**Frame first, true; then the years.** Check the house as it was built; then send every end, panel
and opening through one smooth field (it leans, its floors go down). What was joined stays joined.
The stone under it does not lean.

## 2. What it costs (offline; engine files and frame are estimates by ratio)

|                                                        | Pieces     | Own forms | Triangles made | Engine files |
| ------------------------------------------------------ | ---------- | --------- | -------------- | ------------ |
| Two-story house, alone                                 | 1,164      | 445       | 2.09 M         | 40 MB        |
| Low thatched house, alone                              | 806        | 356       | 1.50 M         | 29 MB        |
| The tenth house                                        | 1,169      | 40 new    | 0.17 M new     | 3 MB         |
| **Forty houses**: 4 sizes, 3 covers, 3 fills, 4 paints | **41,600** | **2,100** | **9.2 M**      | **176 MB**   |
| Hall, half its roof lost on purpose                    | 4,187      | 441       | 2.24 M         | about 43 MB  |
| The next hall, whole, another bay                      | 5,522      | 124 new   | 0.83 M new     |              |
| Log shelter with palisade                              | 2,189      | 210       | 1.26 M         | about 24 MB  |

About 0.04 ms of ray tracing scene for the forty, by the same ratios. A house is made in 5 s. Laid
in the engine: hall and shelter, 1,179 meshes and 8,143 pieces, in 82 s, 26 s again after a change,
142 MB on disk; hall and two houses from nothing, 21 materials compiled, 1,762 meshes: 399 s, 223
MB.

- **Count forms, not houses.** Few forms, or the second building costs as much as the first: a mesh
  is made to a step (lengths by 5 to 15%, board width 4 cm) and drawn in by its scale; three to
  eight variants each. Three halls took 441, then 124, then 75 new forms.
- A change of the tool that names forms by their content renames all of them: a making ends by
  removing those no building names (1.5 GB once). The sweep must know every word of a matter: one
  with two words lost 52 forms still in use.
- Slates and laths are half of all instances: lost area is what costs, not roof area.

## 3. A village or a camp of wood, in order

1. The gray walk of the whole site (page `grey-walk` of scenario-unreal-sites): ways, fights if the
   profile has any, views. Streets of timber are made of few volumes and move in seconds.
2. The wall and the cover by what the place has: the table of [first-house.md](first-house.md), 1.
   Sheds, mills and barracks are boards on a frame; shingle or thatch comes before slate.
3. Two sizes and two covers as samples, looked at from 1.5 m, 10 m and 40 m, and from the attic by
   day. Then the rest by data.
4. Open buildings are bents: posts in a line, a beam, braces, under a plank roof. A shed, a saw
   floor, a gallery, a gate or a lookout is this word with boards on joists. A camp's wall is the
   palisade ([walls.md](walls.md)).
5. Working gear (wheel, drum, hoist), a bridge on trestles: [machines.md](machines.md).
6. One building in the engine, both sun hours, before the site is laid. Then its frame.

## 4. Checks

Hanging, through, past its bearing, walked boxes against boards, rays from under each slope. **Never
cure a "goes through" by raising the allowance.** Cut the timber: a rail ends at the face of the
stud that stands there, a dormer's post is sawn on the slope, its plate stops in the head that
crosses it. With the limits put back, forty houses say 0.

**Check many, not three.** Three samples passed a trimmer that three houses of forty refused. Forty
varied houses (sizes, covers, fills, braces) run in 42 s: after each change.

A light test says nothing of a patch it was not run on: test each kind of roof in the site.

## 5. Weak, or never built

- **Weak**: slates in the shade are dark at 40 m; rails at two heights by turns read even at 10 m;
  brick has one bond and no fallen brick; dormers are blind, the slates go on under them; attics
  black.
- **Written from sources, never built**: valleys and gutters ([roof-water.md](roof-water.md)); open
  fires ([hearth.md](hearth.md)); a stair to the attic ([joinery.md](joinery.md)); stave walls,
  cloth roofs and tents ([walls.md](walls.md)); a jetty on two sides ([shell.md](shell.md));
  trestles and log cribs ([machines.md](machines.md)); roofs of boards as studied
  ([roofing-boards-turf.md](roofing-boards-turf.md)).
- **Tried once, offline, by one tester**: turf on bark, snow, a mass stove, panes that let light in,
  wood with no photograph ([timber.md](timber.md), 7). Weak: bark, small snow, the grain of the
  logs, the fire.
- **No method**: curved principals and crucks, bracket sets, paper screens, flumes.
