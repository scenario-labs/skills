# What lies between the walls

A cliff is seldom one wall. It is a stack: hard beds that stand, soft beds that slope, rubble on
both, and somewhere a way up. All of it is ground, planned with the walls by `scripts/wall_line.py`.
**Only a made ground is shaped** (`beds` or a `river` in the wall's file): gullies, cones, aprons,
ledges, `no_bank`, `no_pit`. A ground that is read (`walls`) stays as the map drew it: the planner
lays rock and stones on it, says what hangs and what is trapped, and the map mends its own slopes.
The walls themselves: [laying](laying.md).

## A stack: walls, slopes, ledges

- A soft bed is a slope of the ground, with thin ribs of harder rock that stand 1 to 2 m out.
- **Ledges widen, narrow and die.** Even ones make a wedding cake. Each brow wanders on its own;
  where its ledge is far too narrow for its slope to lie at 36 degrees (`lie_deg`), the wall above
  comes forward and stands on the one below. Where it lacks a little, that wall goes back by what it
  lacks. On the trial a quarter of the upper ledge died, and widths ran from 1 to 47 m.
- **A cone has its head in the mouth of its cleft**, in the rock. It runs straight at 32 to 36
  degrees, eases at its foot, and is wider than high. A cone laid free of a wall is a dome.
- **Gullies start at the wall's clefts.** Rubble thins toward the brow under it: carried past it, a
  cone became a pillar before the lower wall.
- **The slope meets the heads of the pieces at a shallow angle**, here near the edge and there
  meters behind it (`bare_rim_m`). Left at the height the brow was drawn, it was a pale bank along
  each ledge.
- **Loose ground slides until it rests**, and comes up to a foot that hangs. What stayed steeper
  than rubble lies was a smooth bare face.
- **A river runs by the outer bank of its bend** (`lean_m`, as far as the floor lets it when
  unsaid). In the middle of its floor it undercuts nothing, and `causes.py` found no notch.
- **No brow turns tighter than its pieces.** `nose_m` and `recess_m` follow the widest family (0.6
  and 0.9 of its width). On noses of 14 m, rocks of 35 m stood as a fan of cards.
- **The ground goes back behind the rock** by 2.5 m, or its own steep face shows between two pieces.
  A height map cannot draw a face: its cells make a comb of it.

## Scree

A picture alone is a picture on a dome. `scripts/scree.py` sows real stones, from the family's loose
stones or its blocks:

- small high, large low; dense at the foot of a cone, in trains down a gully, in drifts on a soft
  bed, rare on a rib, none in water;
- each drawn at random in its cell, laid on its flat side, sunk by its own share. No grid. **The
  script does not ask whether a stone hangs**: draw some 240 as laid and ask them by the rule of
  loose stones (scenario-unreal-vegetation, page `matter`); over 2 in 100 in the air, raise
  `scree_sunk`;
- not drawn past the distance where its size is a pixel and a half wide, one size at a time. Those
  over a meter are always drawn, and from half a meter they stop a walker.

| Word (`words`) | When unsaid | What                                                                          |
| -------------- | ----------- | ----------------------------------------------------------------------------- |
| `scree_per_m2` | 60          | stones a square meter at the densest; 0 for none                              |
| `scree_m`      | [0.06, 2.8] | the smallest and the largest, meters                                          |
| `fall_per_m2`  | 0.4         | blocks of 0.9 m or more a square meter, where an event's rock fell on a slope |
| `scree_power`  | 2.2         | how fast their number falls with size; under 2 boulders rule                  |
| `scree_sunk`   | 0.4         | share of its thickness a stone is sunk by                                     |
| `scree_far`    | 1           | stretches every distance                                                      |
| `growth`       | 1           | how much of what grows is left, on rock and slope; 0 for a desert             |

The picture under them has its true size: `tile_m` in the rock's `slope`. The largest stone of a
photograph is about a quarter of its side, so 1.7 m keeps it under 0.4 m. At 4.6 m it was shards a
meter wide. It is projected on the nearest of seven planes: level, four leaning 35 degrees, two
upright. It is laid twice, turned, at two sizes.

## Ways back up

Which wall has a way back up, how far one may walk to find it, and what gives it: that is the map's
work, before the ground is drawn. See scenario-unreal-cartography, the rule "Who falls climbs back".
The laying does this:

- **It keeps the map's ways open.** Say them in the wall's file:
  `"ways": [{"name": "chute", "line": [[190, 110], [262, 110]], "wide_m": 6}]`. No piece, no heap
  and no stone a step high stands on that width, nor within `margin_m` (1 m, chosen) on each side,
  nor over it; `"roofed": true` for one that passes under rock keeps 6 m of air alone. A story that
  reaches in goes back or aside; a block or a heap is taken out.
- **It walks each again** once all is laid, for the walker of `"body": {"slope_deg", "step_m"}`: the
  project's profile, never a number of this skill (45 degrees and 0.5 m when unsaid). Read `ways` in
  the plan: a width of 0 is a closed way. On a trial wall, seven pieces stood in a chute before,
  none after, and it went from closed to 2 m wide at its narrowest for one of 6 m drawn.
- **It keeps a fall's water clear**: `"falls": "<name>.causes.json"`. Eighteen pieces stood in the
  water of four falls before, none after. Where a story would have to go back more than 14 m it is
  not laid: that face is the fall's own, cut for its place.
- **It opens a way by itself only when no map gives one**: a stack or a gorge made from its beds
  alone. It writes it before that ground is drawn, never after. On a ground that is read, it opens
  none.

Then one way goes through each hard bed of each bank (`ways`: 1, 0 for none; `way_deg`: 36; `way_m`:
13). A piece of the wall has fallen: a chute of rubble goes back from the ledge below until it meets
the slope above.

- It needs a long slope. The planner takes the widest ledge, goes askew, and sets the wall above
  back in a bay when the length still lacks.
- No story, block or heap stands in it, and its stones stay under 0.45 m.
- The plan says each one's width at the narrowest, slope and climb, with the pieces laid. On the
  trial: three a bank, 1.5 to 4.5 m wide between rock and steep ground, 34 to 36 degrees, 27 to 41 m
  of climb.
