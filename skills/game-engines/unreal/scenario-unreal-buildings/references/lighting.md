# The light (the lighting designer)

The lighting designer makes each room readable at every hour. Daylight comes first, through the
openings. A light is added only where a room judged at noon, dusk and night asks for it.

## What the lighting designer checks

- By day, a room is read from its door without a single added light.
- At dusk and at night, each added light has a source one sees: a flame, a lantern, a hearth.
- From outside at night, the windows glow and the door is found.
- No light burns through a wall.
- **No light from nowhere**, day or night, above ground or under it: each is a flame, a glowing
  thing one sees, or true day by a true opening. Written in a page it was broken all the same: make
  it a check. Every lamp names its `source`, and a thing stands within half a meter of it; one with
  none is refused (31 lamps of one hall passed so, offline; the check does not know a flame from a
  stone).
- A player who walks in from a sunlit street reads the room within about a second.

## Rules

- **Daylight is Lumen's, through the openings.** No fill light. A dark room first asks for a window,
  a paler wall or a smaller depth.
- **One mesh a part** is what lets Lumen light a room: see [`unreal-runs.md`](unreal-runs.md), "What
  a mesh must be".
- **A light is a line of the plan and a kind of the look.** The plan says where (a room and a place
  for a hung light, a wall and a height for a lantern on its bracket). The look says what: the piece
  that carries it, lumens, color, radius, shadows.
- **A piece that carries a flame casts no shadow.** The light is inside it: with its own shadow, the
  room is black under a chandelier. It is the piece's mesh that casts none. The light keeps its own
  `shadows`, as the table below says.
- **A hearth and its smoke are two fires.** The flame in the fire box has no smoke. The smoke is
  another kind, above the stack. One kind for both filled the room with smoke.
- **Two or three lamps a room cast a shadow**, the profile says how many: fifteen took 7.9 ms of a
  frame of 16.9 in one great hall.
- **One exposure a place, said once, with its floor.** A picture taken a stop darker than the game's
  floor condemns a room that reads well: write the stops of a view beside it.
- **A lit hollow behind a broken wall or vault** shocks more than any fault of the stone: what lies
  behind is ground, a room, or the sky.
- **Candles on tables** each carry a small light without shadows.
- **The eye follows the player through a door.** A room lit by its windows stands five to six stops
  under a sunlit street. The exposure's speed toward the dark is set so that gap closes in about a
  second: 6 stops a second in the draft, where the engine's default is 1.
- Units, exposure and the cost of shadowed lights: scenario-unreal-lighting-rendering.

## Rooms the day must reach, rooms it must not

From sixteen rooms in rock under a hill and a church, in Unreal Engine 5.9. **Turn off one light at
a time before tuning any** (lamps, sun, sky): exposure hides that a lamp lights nothing, or that the
sun comes in.

| Seen                                           | Cause                                                                                                                          | Cure                                                                                                                                                                                                  |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A well open to the sky, black at its foot      | The hole cut in the Landscape was no hole for the rays: Lumen met a lid of ground. The shaft had no exposure of its own either | `r.RayTracing.Geometry.Landscape.VertexMask=1`: the foot went from 10 to 24 of 255 with nothing else changed, at no cost seen. Then a box of air with its own exposure: 95                            |
| A hall under a church, washed by colored light | The windows overhead threw their beams and shadows into the rock                                                               | **What burns overhead and is not seen from a room in the rock goes out** for an eye in that room: here any lamp whose lowest light is 5 m over the eye. 22.1 to 19.7 ms on the card, the same picture |
| A white ball in the dark                       | A window outside, seen by an eye made to the dark                                                                              | Less bloom in that room, and a ceiling to its exposure                                                                                                                                                |
| A sheet of milk on a pool                      | The water's scattering is lit by a sun and a sky that no rock shuts out                                                        | Hardly any scattering in a pool under the ground                                                                                                                                                      |
| Water over the rim of its basin                | The waves of open water lift it by 50 cm                                                                                       | No wave offset in a basin                                                                                                                                                                             |
| A room pale at its door                        | A lamp for the day of 1,000,000 lumens                                                                                         | Some 28,000, and the exposure held                                                                                                                                                                    |

- **A day by an opening is a rectangle light** of the opening's size, dimmed by the hour, inside the
  depth of the opening. Where the sky already comes in, none.
- **A trial level needs its lid.** Rooms meant to lie under the ground, stood alone, let the sun in
  through the backs of their stones, and every judgment of light was false. Lay the ground's own
  heights over them, cut at the openings: with its lamps off the hall then read 0.0.
- Judge light with every room laid: a room without its neighbor lacks the lamp that stands in the
  door between them.
- **One light and one shadow for the flames of a crown**, hung under its iron.
- The flame and its ember: page `hearth` of scenario-unreal-timber.

## Numbers of the built draft

| Kind       | Lumens | Radius | Shadows |
| ---------- | ------ | ------ | ------- |
| Chandelier | 2,600  | 13 m   | yes     |
| Lantern    | 200    | 8 m    | yes     |
| Candle     | 110    | 4 m    | no      |

In the look ([`look.json`](../assets/sample/look.json), `lights`) a kind holds the `piece` that
carries it, how it hangs (`hang`, `at_m`), its `lumens`, its tint, `radius_m` and `shadows`; a
lantern adds the length of its bracket. The tint's key is written `colour`, as the draft wrote it.
`fires` names the effect of each kind of fire: the hearth's flame and the chimney's smoke.

Each is a point light. Warm color near (1.0, 0.6, 0.3). The numbers are the draft's, tuned in its
rooms, and stand above a real flame's: where they differ from the physical units of
scenario-unreal-lighting-rendering, that skill's hold. Six shadowed lights and the hearth in one
building held 95 to 104 frames per second on the test machine.

## To come `[not yet built]`

- **A flame one sees** on candles, chandeliers and lanterns. Today they carry a light and no flame.
- **A rule by the hour**: lights burn day and night.
- **Sound**.

## Traps

- **A lantern beside a door lights the wall next to it too hard.** Hold it off the wall on its
  bracket and lower its lumens before widening its radius.
- **A room under a blue-gray veil is the fog, not the lamps.** Height fog as bright as the sky
  outside lies over a dim room too. With every light off the veil stays: start the fog past the room
  (`start_distance`; 25 m cured one house) before tuning a light.
- **A frame seen from below is dark at noon.** A room open to the roof needs a high window or a
  light hung in the frame.
- **Changing a fire kind** needs the effects built before the place is laid, in a run of their own.
- **A room read as unlit was the eye, not the room.** On entering, the picture stayed black for
  three seconds and took six to settle, then the room read well. Adding a light would have burned
  the settled room. Measure before lighting: film the walk through the door.

## Proof view

The same room, same eye, at noon, at dusk and at night. Then the building at night from outside.

The walk through the door at noon, filmed from the street: the mean luminance of each frame is read
against the settled room's. In the draft the room reached half of it 0.85 s after the door and nine
tenths after 1.2 s. At the engine's default speed it took 5.3 s and 6.3 s.

Each view carries its hour, and the capture run sets it before the view is taken.

- The hour is set on the game's own clock, held still. The project's day cycle then moves the sun,
  the sky and the exposure as it does for a player.
- A view that changes the hour waits longer before its capture, 9 s here: the sky light's capture
  and Lumen take frames to follow the sun. **It may not be enough**: in one small whitewashed room
  (5.9.0, macOS) the day was still on the walls after 75 s, cause not found. Take the night views in
  a session of their own, opened at night, and compare one with the lamps off. A game with a day
  cycle must test that change of hour in play.
- Dusk and night are hours of the project's own cycle. A project with no day cycle sets the sun and
  the exposure by scenario-unreal-lighting-rendering.

Colored light through a window is page `glass` of scenario-unreal-stone.
