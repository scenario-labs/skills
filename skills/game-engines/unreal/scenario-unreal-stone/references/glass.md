# Colored glass: held by its stone, broken, solid, and the color it throws

Great windows, some of them broken, and the colored light they lay on piers and floor. The stone of
a rose: [wheels.md](wheels.md). Tracery: [spans.md](spans.md), 5. Whether there is glass at all, its
colors and its lead: the sheet's `openings` and `ornament`. "The trunk" is the skill
scenario-unreal-buildings.

**Status**, Unreal Engine 5.9. **Proved in the engine**: the glass, its breakage, the solid (32,520
balls and 72 jumps, none through), colored patches on piers, arches and an aisle's floor, soft when
they fall from high, forty-three windows of a whole church, apse glass read from 100 m, air that no
longer veils its far end, glass dark and smooth from outside, the cost of the beams chosen by the
eye. **Weak**: the colored shafts, faint and mauve. **Awaited**: glass cut to the stones as made
(section 4: offline on three wheels and forty-three windows of one church). Not tried: an overcast
sky.

## 1. One scale for the whole building

- Fix one number, cm of wall a texel, for every ground, border and medallion (0.0664 here: a picture
  of 2,048 px is 136 cm of glass, a lead 9 mm); a second one for standing figures (0.1172: 1.80 m
  tall). **A picture is never stretched, squeezed or resized to fill an opening.**
- A wider light shows more ground, a taller one more of the field; the head cuts them. Two lights
  side by side share one datum, so the lozenges stand at one height. Where two blocks meet, a wide
  lead and an iron cover the joint.
- Reason: two panes of one drawing at two sizes side by side is the first thing a viewer names.
  Measure it: the ratio of scale over every triangle that stands (1.000 to 1.001 here). Never set a
  scale on the window's actor.
- Pictures of one hand (nine were enough) are cut once along their own leads into panes. The windows
  take their outlines from the tracery's data, never drawn again.

## 2. Glass is a wall for the player

One closed block over the whole opening, tracery included, a little thinner than the bars (30 cm in
34), **for every window, whatever is left of its glass**. Never the glass's own mesh: a body stands
on its edge or jumps through a hole. An opening meant as a passage is a passage in the plan, with no
window. Prove it from both sides, by a body and by the camera.

## 3. How it breaks

- Loss runs in patches (three noises of 150, 52 and 17 cm), last near the stone. States by share
  gone: whole 1%, worn 10%, half 46%, shreds 90%, bare. No two neighbors alike.
- At a hole's edge: empty leads, panes cracked in two to five, a shard in its groove, a lead that
  curls. **What no lead ties to the stone falls**: nothing floats.
- **The stone that fell takes its glass with it** (4). The sheet sags up to 5 cm. Shards and lengths
  of lead lie on sill and floor, about half of what fell.
- Near (a player within 8 m): leads and solder in relief. High: the lead of the picture is enough.
- Keep one window whole where nobody expects it.

## 4. No glass where its stone fell

The plan says what fell; the stones that stand are fewer, for each check takes some. Glass cut from
the plan then hangs in the air. **Glass asks the stones as made, never the plan.** The same for
whatever is drawn round a stone: plants, light, lead.

1. Walk the border of each opening every 3 cm: it is held where standing stone is found 1, 2.5 or 4
   cm past it. A frame that fell leaves 8 cm of air before the wall behind: not held.
2. **At a pane, the share of the full turn round it that is standing stone.** Over 0.66, give or
   take a ragged 0.14, the glass stands. A light that lost its head keeps its foot.
3. Under it, a remnant stays in the groove of a stone that stands, 3 to 44 cm deep, by patches, its
   last panes broken across. Elsewhere nothing. No straight cut: the line follows two noises.
4. A sheet is glass whose leads touch. One that holds to stone by less than about a third of the
   line round it falls whole. Where a lead is too thin to be drawn it holds nothing.
5. An iron is let into two stones: with one left, a broken length; with none, gone.

### The check that refuses

The making **stops** on a sheet held by less than 28% of its border, or on more than 0.10 m2
standing where the stone round it does not.

| Three wheels, and all windows | Border held | Glass held by nothing, m2                                      |
| ----------------------------- | ----------- | -------------------------------------------------------------- |
| West wheel                    | 28% to 90%  | 27.5 to 0                                                      |
| South wheel                   | 35% to 88%  | 12.7 to 0                                                      |
| North wheel, 218 degrees down | 43% to 58%  | 1.2 to 0                                                       |
| Forty-three windows           |             | 41.8 to 0, in 10 of them; glass standing 551 before, 552 after |

- **Order: stones, then glass, then the check.** Stones made again with other bars have their glass
  made again; the check says so when it was forgotten.
- Ask the distance field inside each stone's own box, or stay under 1 cm (trunk page `checks`, 3):
  at a limit of 2.5 cm, small stones held glass 8 cm away.
- A wheel's glass takes 2 to 3 minutes, nearly all of it what holds each pane.

## 5. The light

**The engine's own ways are gray.** A light function is reduced to one number a light, in the fog
too, and translucent glass casts no colored shadow for the sun under virtual shadow maps. What
works:

1. The glass is opaque (Nanite). It stops the sun: a hole lets white sun in, a pane none. Its inner
   face shines by the sky and sun behind it times the picture; its outer face wears a dark film and
   mirrors the sky (below).
2. **A beam a window**: a spot light born far up the sun's own line (300 m), of the sun's lux, color
   and disc, whose light function is the window's own light map. The glass stands on another
   lighting channel than the beam, so only stone shadows it. The patches then lie where the sun puts
   them, move with the hour, are cut by piers. Lead it again when the sun has turned 2 minutes of
   arc.
3. **A patch must soften with distance**, or a high window is thrown on the floor whole, like a
   poster. Bake the softness in the beam's own picture, the width of the sun's disc over the fall of
   that window (7 m for low ones, 36 for high): the step between texels fell from 0.43 to 0.51 down
   to 0.01 to 0.06. Asking the picture's coarser levels in the material did nothing. The full fall
   takes most of the blue: a shorter one is to be tried.
4. **A hue a beam**: a beam is one color times a gray map. Three (red, green, blue) are the glass
   itself: keep them for the three nearest windows, when their light falls within 20 m of the eye.
   For the others two hues that say the window best (a blue, a warm one); none when the light falls
   out of the picture or the sun does not see the window; a change fades in 0.35 s. One hue alone
   gives a pinkish gray. A plain colored spot with no map is a wash: refused by eye.
5. A pane never gives more than came in: at most 0.9 of the sun for its clearest color, and 0.21 to
   0.25 of it for the panes together.
6. **The color begins at the glass.** A spot has no near limit: born far up, it colors the pinnacles
   on its way. The stones outside the glass stand on a channel the beam does not light, with a
   hidden copy that casts their shadow in it.

**Glass from outside by day.** **What makes it glass is a dark film and a low roughness; its color
hardly counts.** Two errors, both seen in the engine. One flat black sheet is a hole beside sunlit
stone. A pale mineral skin (7 to 15% albedo, roughness 0.46) cured the hole and made lace cut in
stone: as pale and as dull as the wall. What holds: a thin dark film (1.4 to 3.4% albedo), smooth,
the leads dull; and **each pane leans its own way**, for no two lie in one plane once the lead has
crept, so each mirrors its own piece of the sky. The rose then stands dark behind its pale tracery.
Inside nothing changes: the picture's mean moved by less than 4 of 255.

**The light function atlas must be large enough**, or lights without a place in it shine with no
map: full red, green or blue over the opening.

```ini
r.LightFunctionAtlas.Size=8              ; 4 gives 16 places: five sunlit windows of three beams fill it
r.LightFunctionAtlas.SlotResolution=512  ; 128 is 9 cm a texel on a high window
r.LightFunctionAtlas.MaxLightCount=64
```

`r.LightFunctionAtlas.Format=1` would give one beam in full color; it is part of the shaders' key
(every shader compiles again) and was never run.

## 6. Dust that stays air

- **White shafts before a whole window**: the fog reads the sun's shadow in pages where no visible
  stone asked for it, and the engine draws there only the clusters that touch what was asked. A
  leaded window is thousands of small clusters. That is a reading of the source, not a proof: a
  plain hidden sheet of large triangles with the same holes (3 cm wider) casts the shadow in its
  place, but in clear air the sheet, no sheet and the page mask off cannot be told apart.
- **The engine counts the fog's extinction per centimeter.** 0.006 and 0.003, taken for a meter's,
  were a hundred times too thick: a brown veil, then a beige plate in each arch. 0.00025 holds. A
  neutral tint, uneven, faded over 280 cm at its edges, volumes that overlap under the arches. Never
  close a dust volume on an arch; judge it from the darkest bay looking toward the light. If it
  reads as an object, there is too much.
- **Boxes of dust end to end veil a long nave.** What is thin in one bay adds up over 110 m: the
  darks of the far arch stood at 0.230, 0.132 with no dust. The bays near the eye are what shows a
  beam, so **let the dust thin with the way from the eye**, to a quarter at 50 m: 0.126, the beams
  kept. Prove it by the darks on one far arch, dust on and off, before touching the light; what
  pallor is left (a choir at 0.185) is not the dust.

## 7. Choose the window by the sun

- Trace the sun to the glass and on to the first stone, at the hours the player comes. A window on
  the side away from the sun at that hour throws none. One to the north (northern hemisphere) throws
  only between the spring and the autumn equinox, early and late, by a low sun: trace it too. A beam
  through a low row can die on its own sill; a course higher it lands across the room.
- A buttress shades the low lights.
- High windows light the far arcade, low ones their own aisle: here no hour put color on the middle
  of the nave's floor. Say it before it is promised.
- Look for color on the shaded return behind a pier: it means a filter painted in the material, not
  a light. The method above has no such leak, for the stone's true shadow cuts it.
- Give the fire, the fall and the wind their say: which side is whole, which is torn, where the
  wheel is bitten.

## 8. Cost

|                                                                                   | Measured, 1080p                                                                      |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Ten windows in the sun, three beams each                                          | 3.1 to 3.4 ms of GPU, 0.33 a window                                                  |
| The same, beams chosen by the eye (above)                                         | 1.7 ms in the nave, 1.9 in the aisle, from 3.2 and 3.1 in that run                   |
| Of which lights, their shadows' projection, deferred lighting, shadow depths, fog | 0.5 to 0.8, 0.4, 0.3, 0.2, 0.1 to 0.2                                                |
| The glass, shown against hidden                                                   | within the noise                                                                     |
| A window                                                                          | 86,000 to 1.38 M triangles; under a minute to make, no engine                        |
| Twenty windows                                                                    | 13 M triangles, 235 MB; nine pictures 284 MB, once                                   |
| The leads of one hall's plain lights, 15 meshes modeled window by window          | 70 MB; the same 15 made lighter, 30 MB, still the heaviest of its woodwork and leads |

Cap how many burn at once: ten is what was measured.

**Proposed, not yet made: a great plain leaded window as equal panels** between its mullions and its
bars, plus one head cut to the arch: one mesh for all the panels, laid many times. Leads modeled
window by window are paid for each. A window that tells a story keeps its own.
