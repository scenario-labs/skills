# The method: one building, from a request to the engine

One road for a cottage, a church and a mill. A plan in data says words; each trade turns its words
into real pieces; checks prove them with no engine open; the engine is asked only for what it alone
can say.

**Status, honestly in two halves.** Steps 1 to 3 and 7 ran as code in Unreal Engine 5.8.4 on houses
drawn from a brief (one proof hall, a street of six, a row of ten, a workshop at four stages, a town
of some thirty). Steps 4 to 6 and 8 to 10 ran in 5.9 on a church, a village, a mine and a stable
yard whose plans were **composed by hand**, with real stones and timbers. The two halves joined, a
drawn plan finished in real pieces with its furniture, have not run as one. Items marked
`[not yet built]` were designed only.

## 1. The files

| File                    | Says                                                                                       | Page                                             |
| ----------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------ |
| **Profile**             | Who walks here and what he needs                                                           | [profile](profile.md)                            |
| **Style sheet**, frozen | What is built here and how it ages                                                         | [style-sheet](style-sheet.md)                    |
| **Brief**               | Kind, plot, stage, seed, what is imposed: a few lines a building                           | [brief](brief.md), [brief-rules](brief-rules.md) |
| **Plan**                | Bodies, rooms, walls, openings, stairs, roof form, years, what ruined it: words, no matter | [plan](plan.md)                                  |
| **Look**                | For one region: matters, sections, wear, lights                                            | [surfaces](surfaces.md)                          |
| **Libraries**           | Stock of stones and timbers, surfaces, furniture: made once, asked by request              | [library](library.md)                            |

The brief's catalogs (programs, constructions, styles, regions, peoples) are the general shelf. The
sheet picks from it for one place and adds what the shelf lacks; a brief whose `style` is a frozen
sheet reads the sheet first.

## 2. The order

1. **Profile and sheet**, once a project and once a style. The site is composed and walked in gray
   first (scenario-unreal-sites): a building alone needs its plot and its approach only.
2. **Brief to plan.** Drawn by the resolver for the kinds it knows; for a great or a ruined building
   composed by a script that holds the measures, once. Show the brief back with what was assumed.
   The plan's checks: every room reached, spans, signs of the kind.
3. **Gray.** The plan as volumes, the contact sheet beside its neighbors, the coherence table
   ([style-sheet](style-sheet.md), 5). Look for twins, a door on a corner, a stair that eats a room.
   Fix the rule, never one building.
4. **The trades the plan names**, each a word with a builder of its own: study, layers as data,
   checks with a broken case, surface last. A shape no trade makes is a missing trade: say it.
5. **One small piece whole**: a bay with its corner, opening, foot and eave, in the matter, from 1.5
   m to 80. Then the hardest connected section, then an ordinary building, before any number of
   them.
6. **Make, check, mend**: [checks](checks.md). 0 fault before any import. Keys:
   [unreal-runs](unreal-runs.md), "Making".
7. **Furnish** what is entered ([furniture](furniture.md)), by kind of room and by seed. Doors,
   stairs and ways stay free.
8. **Light** ([lighting](lighting.md)): day through the openings first; every lamp has a source one
   sees.
9. **Lay**: one road for all pieces ([unreal-runs](unreal-runs.md)). Then walk it, heights included
   ([ways-stairs](ways-stairs.md)), and measure the frame.
10. **Age and growth** are chosen by the place, over a sound body that is shared; plants after the
    stones are final: scenario-unreal-ruins.
11. **Judge**, worst first, at each of the profile's `eyes_m`, both sides, two hours. Name what is
    unseen.

## 3. What to ask, and the default when silent

| Input                            | Default                                                    |
| -------------------------------- | ---------------------------------------------------------- |
| Body, camera, fights             | Read on the project ([profile](profile.md)); never guessed |
| Style, age, standing             | Built from the request, shown back as assumed              |
| Kind of building                 | Ask; a house of two bays                                   |
| Plot                             | Ask: a size of building is not a plot                      |
| Entered or seen only             | The profile's `entered`                                    |
| Count of buildings, frame budget | scenario-unreal-performance defaults                       |

An ask is for what no rule answers. Unattended, never wait: take the task's words, then the default,
and say so. With neither, stop and report.

## 4. Adding a trade

A trade is **a word of the plan and a file of its own**, its numbers in data. No tool belongs to one
building: a cure found on one goes in under a word any plan may say, and is proved on two. In shared
code a new word moves the key of every building; in its own file it moves none. Study (signs, then
layers from the footing up, each figure with its page), layers, checks each with a broken case, a
sample of sixty lines, a look at 1.5 to 80 m, then its line in the table of
[style-sheet](style-sheet.md), 3.

## 5. Evidence before reuse

- Judge the hardest connected section in the engine before trying the method on another building;
  judge that one with its corner, back, openings and yard. Somebody who did not make it chooses the
  worst ordinary approach, the reverse and a close view, and may refuse.
- Same height, lens, light and settings before and after. Name the worst place, the defect, the
  decision. A concept, an import that succeeded or a sample alone closes no missing view.
- A bay at 2 m shows a seam or a soft finish. It says nothing of backs, of a whole approach or of
  the next instance.
- **Sun and shade, at two hours**: a low sun shows relief and lies about color, full shade shows
  blotches. A photograph of a true building of that style stands beside the picture, at the same
  distance.
- **The distances are the profile's `eyes_m`, and nowhere else**: a figure on another page is an
  example.
- A picture is opened only when a decision hangs on it.
- A still proves neither a stair's feel nor a solid contact.

## 6. Numbers of the drawn houses (5.8.4, one machine: orders of magnitude)

| Value                           | Measured                                                |
| ------------------------------- | ------------------------------------------------------- |
| Shell computed; its checks      | 60,000 triangles in 0.5 s; 2 s                          |
| Shell to engine meshes; laid    | 15 parts in 40 s; 14 parts, 47 pieces, 11 lights in 4 s |
| A furniture piece imported once | 2 million triangles, 4096 maps, 40 s                    |
| Street of six drawn houses      | 378,000 triangles, 88 fps walking it                    |
| Capture run                     | Sixteen views in 163 s                                  |

What real pieces cost: the trades' pages and [unreal-runs](unreal-runs.md).

## 7. Common mistakes

| Mistake                                | Looks like                                 | Fix                                                  |
| -------------------------------------- | ------------------------------------------ | ---------------------------------------------------- |
| Triangle order flipped                 | Black building, glowing faces, see-through | [unreal-runs](unreal-runs.md), "What a mesh must be" |
| Rebuilt shell, floor not laid again    | One walks 20 cm low, rugs float            | Lay the ground floor after each rebuild              |
| Roof from imagination                  | A slab, a log on the ridge                 | The covering's study, one corner first               |
| A flat thing generated                 | A door leaf thick and warped               | Leaves, rugs, shutters by script                     |
| A piece's front assumed                | Chairs face the wall                       | Measure the front, write it in the library           |
| "All points reached"                   | The stair never climbed                    | Read the feet's height at each point                 |
| A drawn plan fixed by hand             | The next seed draws the defect again       | Fix the drawing rule                                 |
| A detail settled by taste in a session | The next building differs                  | A rule in the sheet or the catalog, with its source  |

## 8. Handoffs

- **From scenario-unreal-sites:** a brief or a plan a building, its plot, job, age, ruin, what is
  kept clear. **From scenario-unreal-materials:** the master material contract. **From
  scenario-textures, scenario-patina-retexture, scenario-3d:** surfaces and furniture meshes.
- **To the ground, water, snow and air round it:** `built.json`, from the pieces as made
  ([unreal-runs](unreal-runs.md)).
- **To placement:** plot or landmark, footprint, keyed parts. **To
  scenario-unreal-lighting-rendering:** the lights with their units, the rooms to judge by hour.
  **To scenario-unreal-performance:** meshes, triangles, shadowed lights and frame rate a building.
