# The flow: one number a river

E, O, S, K, C: as in the [entry page](../SKILL.md). Numbers in brackets like [5] are in
[sources](sources.md).

**Discharge**, `flow_m3_s`: cubic meters that pass each second. Say it once at the head; it is the
same all the way down, but for what joins. Width, depth and speed then answer to each other:

> flow = width x mean depth x mean speed (K)

Change one and another moves. That is why a pool is slow and a narrow is fast, with no hand on
either.

## From the flow to the section

| Ask                            | Law                                                                                                           | Known                                       |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| **Width**, when none is drawn  | 4 x square root of the flow, meters                                                                           | K for the root, C for the 4                 |
| **Speed**                      | R^(2/3) x S^(1/2) / n. R = section / wetted edge, S = slope in meters a meter                                 | K                                           |
| **Roughness** n of a stony bed | 0.32 x S^0.38 x R^-0.16. Read for slopes of 0.002 to 0.04, depths of 0.15 to 1.7 m; past both it is stretched | S for the form [5, 7]; the 0.32 from memory |
| **Depth**                      | The one at which the three above give the flow: halve an interval twenty times                                | K                                           |
| **Mean depth of a trough**     | 0.6 of the depth in its middle                                                                                | C                                           |
| **Full banks**                 | Five times the everyday flow (between 3 and 10), every year and a half to two                                 | C, S for how often                          |
| **Flood**                      | Twice the depth of full banks                                                                                 | S [10]                                      |
| **Summer's low water**         | A fifth of the everyday flow                                                                                  | C                                           |

Worked out by these laws (K), mean depths:

| Flow, m3/s | Slope | Width, m | Depth, m | Speed, m/s | Froude | One says              |
| ---------- | ----- | -------- | -------- | ---------- | ------ | --------------------- |
| 0.05       | 0.02  | 0.9      | 0.16     | 0.34       | 0.27   | A rill one steps over |
| 0.3        | 0.03  | 2.2      | 0.25     | 0.55       | 0.35   | A brook one jumps     |
| 1          | 0.02  | 4        | 0.35     | 0.72       | 0.39   | A brook one wades     |
| 1          | 0.06  | 4        | 0.32     | 0.77       | 0.43   | A torrent on blocks   |
| 3          | 0.01  | 6.9      | 0.49     | 0.89       | 0.41   | A small river         |
| 10         | 0.004 | 12.6     | 0.71     | 1.11       | 0.42   | A river               |

**A steep bed is not much faster, it is rougher.** The fast look of a torrent comes from its narrows
and its steps, not from its mean.

## From the section to the look

**Froude number** = speed / square root of (9.81 x depth): the water against its own waves. Under 1
a wave can climb the current; over 1 it cannot, and the water breaks when it slows.

- Under **0.18** a pool, over **0.41** a riffle (S [3], one river). Between, a run.
- Slope over **0.03** steps and pools, over **0.065** a cascade (S [1]). Steps stand 1 to 4 widths
  apart (S [2]).
- A stone a quarter as high as the water is deep shows at the surface, whatever the Froude number
  (C).
- A drop of 1 m and three depths, **no longer than its drop / 1.2**, is a fall. Longer, it is a
  slide: its face is stretched ground, unless it is cut as a leaning rock or as a chain of steps
  (E). From 0.3 m a drop is a [low step](low-steps.md) (C).

**Mean Froude numbers say little about white.** Most steep streams are under 1 in the mean and white
in places: white comes at a stone or a break, where it passes 1 for a meter ([foam](foam.md)).

## The bed follows

**The bed's grain is what a full river can just carry**: grain = depth x slope / (1.65 x T), T the
greater of 0.045 and 0.15 x S^0.25 (S [6]). A brook of 1 m3/s at 2% has cobbles of 20 cm; at 6%,
blocks of 40. What is larger stays where it fell, and the river goes round. What is finer has gone.

- In a **pool** the everyday water sorts: fine gravel, sand, then silt where it hardly moves.
- **Names by size**: over 64 mm stones, 2 mm gravel, 0.0625 mm sand, below it silt, then mud (S
  [13]).
- **At a bank** the pull is 0.77 of the bed's along a straight, up to 2 at the outside of the
  tightest bends, some 0.4 inside (S [9]; the last C). So the outside is dug and steep, the inside
  is a bar of what fell there. **Two banks alike all along are a canal.** Earth stands no steeper
  than some 35 degrees over more than 0.6 m: past it, real pieces (scenario-unreal-cartography,
  W15).
- **In rock** the river keeps to a joint, polishes, digs a pool where it lands. Its form is the
  cliffs' skill's.

Cut the bed as a trough, deep near its edge: clear water of 5 cm is not seen (E). Cut it **last**,
once the ground is whole: hills, fields and terraces laid after it moved one bed by up to 0.9 m
where it was 0.45 deep, and left dry reaches (E).

What lies on a bank and grows there is scenario-unreal-vegetation's; it reads your
[wet lines](files.md).

## What joins, what is lost

- **Two rivers**: flows add. Widths add as squares: 3 m and 4 m give 5 (K, from the root law).
  Levels meet at one height; no bank of one crosses the bed of the other.
- **A spring** adds `l_s` / 1000 to the flow, and its heat: T = (flow1 x T1 + flow2 x T2) / (flow1 +
  flow2) (K). Six liters a second is nothing to a river and all to a rill.
- **A fork**: flows split, and their sum is what arrived.
- **A pool passes on what it gets.** Two reaches joined by a pool have one flow.
- **A stream has an end that is seen.** It joins a water, its last point in it and at its level; or
  it sinks into its gravel. Sinking, its flow goes evenly over its last 8 m (C): width = 4 x root of
  the flow, so 2 m become 0.5, 21 cm become 6; its level goes down through its bed, so the gravel
  cuts the sheet and no edge shows; the gravel stays wet 3 m on, less and less. Let the level fall
  evenly: gathered in the middle it broke like a rapid (E). **An end that stands over its bed and
  joins nothing is refused.**
- **A spring out of a wall is a source with its own `at`**, not a river that begins from nowhere. A
  head in open ground is a fault of the map.

## When it does not hold

Compare the flow that the map says with what its bed can carry at its slope. Many drawn rivers ask
for more than they hold (E). Then:

1. Say it: river, point, flow asked, flow held. The cause goes to who draws the map.
2. Until it is mended, hold **the whole river** to what its beds carry, by its head: at each bed,
   what it carries less all that has joined above it; the least of these is the head's flow. Springs
   and tributaries still add their own on the way. Never a stretch alone: the eye sees water vanish.
   If what joins is by itself more than a bed carries, stop: the map must change.
3. Never lift the banks to hide it: a river on a dike is worse.

Also refused: water that climbs; a reach with under 5 cm of water; a level over its bank; a river
that crosses a contour with no step; a lip in one file and another in the next.

**The check, by hand**: at ten points, width x depth x speed against the flow. Within a fifth, or
find why.
