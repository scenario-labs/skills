# The style sheet: a style is data, built by the skill from a request

"A Japanese temple", "a Tunisian village", "a fishing hamlet of the north, poor, a century ago".
From one sentence the agent **builds** a sheet, shows it on one gray house and one finished bay, and
**freezes** it. Every site, building and trade then reads the same sheet. A new style is a new file,
never a new page or new code.

**Status.** The form is new. [`assets/sample/style.json`](../assets/sample/style.json) was taken out
of this skill's own catalogs (a hill town of rubble and slate) and never drove a build as one file;
four figures in five there are `usual`. **Two sheets have been built from a sentence**, by testers
with these pages alone, and drove a log house and a ruined gatehouse of a dry plateau, offline. Of
43 figures each, 12 then 20 had a page, 26 then 17 were `usual`: one good survey is worth ten pages.
No sheet has driven the engine yet.

## 1. How it is built

1. **Read the request for four words: place, age, standing, climate.** Each is `said`, `inferred`
   (with the reason) or `default`. "A temple" says a standing; "Kyoto" says a climate. An imagined
   people takes the building culture of a real place with the same climate and matters, named in
   `leans_on`; two parents at most, and what is taken from each.
2. **Ask only what changes the whole sheet and no rule answers.** Unattended, take the likeliest
   reading and mark it `inferred`.
3. **List what tells this style from its nearest neighbor**, three to seven signs a passer-by would
   see (a curved eave, a blind street wall, a jetty). They are `signs`: if they are not on the gray
   house, the sheet failed.
4. **Look the facts up**, best first: conservation guides and trade bodies, survey drawings with a
   scale, museum and heritage records, an encyclopedia for words. A picture gives a mood and a sign,
   **never a figure**, unless something of known size stands in it (then `measured`, with what gave
   the scale).
5. **Fill every field.** Each figure is one of four:

   | Written                                               | Means                                                                                          |
   | ----------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
   | `{"v": .., "source": url, "says": words of the page}` | Read on a page                                                                                 |
   | `{"v": .., "measured": how}`                          | Taken off a survey or a scaled photograph                                                      |
   | `{"v": .., "usual": true}`                            | The trade's order of magnitude, from memory: no page found. Said, never dressed up as a source |
   | `{"v": .., "inferred": why}`                          | Follows from another field (a pitch from the snow)                                             |

   A range where the style has a range: it is what later lets neighbors differ.

6. **Write `never`**: what people wrongly put in this style, and what this place had not got (no
   glass, no sawn boards, no chimney). It catches more faults than any other field.
7. **Call the trades** (section 3). A trade that is not there is **said**, with what would be lost;
   the nearest one is offered as a choice, **never used in silence**.
8. **Check it** (section 4), then **show it**: one ordinary house in gray with the signs named on
   it, and one finished bay with a corner, an opening, the foot and the eave, at the profile's near
   eye and at 20 m.
9. **Freeze it**: `frozen` takes the date, who judged, and the file's hash. After that it is changed
   by a decision, with everything that reads it made again; never bent for one building.

## 2. The fields

| Field             | Holds                                                                                                                            | Read by                                                                              |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `id`, `request`   | The sentence, word for word                                                                                                      | reports                                                                              |
| `read`            | `place`, `age`, `standing`, `climate` (rain, snow, wind, sun), each with `from`; `leans_on`                                      | the resolver's region, people and standing ([brief-rules](brief-rules.md))           |
| `signs`           | Three to seven, each with where it is seen                                                                                       | the gray house, the sign check ([brief](brief.md))                                   |
| `proportions`     | Story heights by standing, width to depth, bay, share of openings in a wall, window height to width                              | [plan](plan.md), [plan-bodies](plan-bodies.md)                                       |
| `plans`           | Plan types with their use, rooms, what one enters by, the open space (street front, inner court, raised veranda), and the source | [plan-rooms](plan-rooms.md)                                                          |
| `settlement`      | How houses group, street widths and why, plot frontage, what stands at the middle, enclosure                                     | scenario-unreal-sites                                                                |
| `openings`        | How one is headed and its widest span, sill, door, leaf or screen, glass or none, depth of reveal                                | the wall's trade, joinery                                                            |
| `roofs`           | Forms, coverings with their share by standing, pitch, eave, ridge, verge, curve of the slope or none                             | the roof's trade                                                                     |
| `structure`       | What carries (mass wall, frame, posts and bracket sets, slab), supports, spans, thickness                                        | [checks](checks.md), the trades                                                      |
| `matters`         | Each matter: where it is used, unit sizes, **joint** (width, material, how it is finished), its finish, color                    | [surfaces](surfaces.md), the trades                                                  |
| `colours`         | A few, by matter and place, with a value where one was measured in daylight, what is painted and what never                      | surfaces                                                                             |
| `ornament`        | What, where, how much by standing, and what it is made of                                                                        | the trades                                                                           |
| `ageing`          | How this matter ages in this climate: what fails first, stains, growth, repairs, what people keep clean                          | pages `worn` (how far, with the profile's `worn`) and `age` of scenario-unreal-ruins |
| `ground`          | The foot of walls, yard, paving                                                                                                  | sites, `plot-edges`; their soil: vegetation, `built-ground`                          |
| `never`           | What is never seen there, each with why                                                                                          | the last check                                                                       |
| `trades`          | Called trades with `state`: `laid`, `offline`, `studied`, `absent`, and `for`; **the people's own work** among them              | section 3                                                                            |
| `vary`            | Which figures a seed may draw, inside which range, and which hold for a whole row or site                                        | section 5                                                                            |
| `proof`, `frozen` | The two pictures, who judged, date, hash                                                                                         | everybody                                                                            |

## 3. The trades there are

| Trade                                                                                                                                                                                                                                                                                                                                                                                                                    | State                                                                                                                                                                                                                                                                                                 |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rubble with lime; squared stone, arches, vaults, buttresses; glass in lead; works in the sea; rooms in rock                                                                                                                                                                                                                                                                                                              | Laid in the engine and walked                                                                                                                                                                                                                                                                         |
| Frame with daub or brick, slates, thatch, log walls, boards, doors and windows                                                                                                                                                                                                                                                                                                                                           | Laid on trial levels, then on whole sites; ridges of tile, lead and boards: made, never looked at                                                                                                                                                                                                     |
| Stone slate, wood shingle, cob, weatherboard as shells of the catalog                                                                                                                                                                                                                                                                                                                                                    | Gray shells in 5.8.4, checked; not as real pieces                                                                                                                                                                                                                                                     |
| Plain tile, barrel tile; board roofs, turf on bark, stave walls, stoves and open fires, tents, lined valleys, gutters, snow (scenario-unreal-timber)                                                                                                                                                                                                                                                                     | In the engine: turf on bark on a camp, walls of staves without their grooves, open fires, a lead valley, snow on a mill and a camp (small things under it are the weak part). A mass stove, light through panes: once, offline, by one tester. The rest studied, not built as real pieces             |
| What years, falls and plants do, on any trade: worn, broken, fallen, overgrown (scenario-unreal-ruins)                                                                                                                                                                                                                                                                                                                   | In the engine: broken heads, lost facings and growth of squared stone and rubble; two torn gables and the heaps of one chapel, heaps too steep; fallen wood on a mill, a hall's end and lodges under snow. Long heads, gables in a series, heaps without cones: offline. Walls of earth: from sources |
| **Absent**: lime render and limewash over earth or stone as a finished wall; adobe and rammed earth; flat roof and terrace, earth laid over a vault, dome of brick or earth as a dwelling's roof; carved interlace; bracket sets, curved eaves, paper screens, sliding doors; side-lapped pantile; thick fire doors and shutters of earth and plaster; glazed tile walls; reinforced concrete, steel frame, curtain wall | None written                                                                                                                                                                                                                                                                                          |

**Name the people's own work too.** A trapper's house, a potter's, a fisherman's have the same
walls: what tells them is five things or so of their work, seen from outside and from inside (skins
on stretching boards, traps, a sledge). Write each in `trades`, with where it is seen and who makes
it (page [furniture](furniture.md), a model found or generated), or `absent`. Forgotten, they are
guessed on the last day.

So a white village with flat roofs, a pagoda or a glass tower **cannot be finished today**: the
sheet can be built, the gray house stood, and the report says which trades come first. A new trade
begins with its study, its layers as data, its checks with a broken case, then its surface
([method](method.md), 4).

## 4. Check the sheet

- No empty field that a called trade reads.
- Every figure carries `source` and `says`, `measured`, `usual` or `inferred`. A figure the request
  gives has the request as its source. Report the share of `usual`: past half, say that the sheet
  rests on memory.
- Every page named opens and says it. Two sources that disagree are both kept, with the choice.
- **The fields agree with one another**: the pitch lies in the covering's range and over the
  climate's least; the wall carries the roof's weight; the head bridges the widest opening; the
  matters exist in the place or are said imported; nothing of `never` stands in another field.
- Every sign has the field that makes it.
- Every trade called exists, or is written `absent`, with what is lost.

## 5. Coherence: neighbors compared over the whole site

Before the finished work and again after it, one table a site, a building a row: story heights,
floor line, eaves, ridge, pitch, covering, wall, joint, openings (height to width, head), colors,
years, state, size, plan type, seed, hash of the sheet, of the profile, version of the stock.

| Test                    | Refuses                                                                                                                                                                                        |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **One sheet**           | A building made under another hash of sheet, profile or stock                                                                                                                                  |
| **In range**            | A value outside the sheet's range: a fault, named with its building                                                                                                                            |
| **Shared by the row**   | What `vary` holds for a row and differs: floor line, pitch and wall at a party wall, height of courses in what one campaign built                                                              |
| **The one that is out** | A value inside the range that stands alone among its neighbors (the only hip, the only brick, an eave a story over both sides): named, and kept only with a reason (the hall, the later house) |
| **Not twins**           | Two neighbors with the same size, plan, openings and wear; two of one state of ruin side by side; a figure that does not vary where the sheet gives a range                                    |
| **Joints of trades**    | A joint width, a block's scale or a tone that changes where nothing in the plan changes                                                                                                        |

Half the range drawn, at the least, over a dozen houses of one kind (`varied`,
[plan-bodies](plan-bodies.md), runs so). The rest of this table is a method not yet written as one
tool. Then look: a contact sheet of the row from the street, the same eye for each
([plan-rooms](plan-rooms.md)), and the site at 40 and 80 m.

## 6. Traps

- **A style told by its ornament.** Take the ornament off: if the gray house could stand anywhere,
  proportions, plan and roof are not said.
- **The monument taken for the village.** Most pictures of a style show its temples and palaces. Say
  the standing first.
- **Ages mixed**: a tile, a window or a glass that came two centuries later.
- **One region for a whole country.**
- **Figures of one house taken as the range.**
- A style word inside a tool. If a tool asks "is it Gothic", the field is missing here.
