# The price

E, O, S, K, C: as in the [entry page](../SKILL.md).

One card, a GeForce RTX 5070 Ti, 2560 x 1440, milliseconds of the graphics card, one project. Take
the proportions; read your own. Allowed for all that is water, near the eye: 1.4 ms (C).

## Falls

| Eye                                           | A fall costs |                                                      |
| --------------------------------------------- | ------------ | ---------------------------------------------------- |
| A fall of 32 m, near; at 15 m                 | 1.77; 0.81   | Whole frame with it less without it, median of three |
| On the bench, near; at 15 m                   | 1.54; 0.97   | Bare bench taken away                                |
| **Eye inside the cloud**, at the blocks' foot | 2.07         | The worst                                            |

Where it goes, on the high fall of 95 m from 15 m (3.0 ms for all falls in view): cloud and drops
0.9, motion vectors 0.5, water 0.6. Triangles, cloud included: 24,500 at 95 m, 10,700 at 35. Two
textures of 2048, one pair for every thin liquid.

## Rivers

The pass of the water alone:

| Eye                  | With the solved flow | The plugin's river | No river, the sea stays |
| -------------------- | -------------------- | ------------------ | ----------------------- |
| 1 m                  | 0.84                 | 1.32               | 0.24                    |
| 8 m                  | 0.81                 | 1.03               | 0.35                    |
| 30 m                 | 0.55                 | 0.64               | 0.35                    |
| By a low step, later | 0.99                 | 1.09               | 0.31                    |

**Water that goes round its stones costs less than water that does not**: nothing is simulated in
play. Two pictures and some thirteen reads, the same with no stone or a thousand. A kilometer holds
10 to 12 MB of pictures, 5 to 10 of mesh, 15 to 31 draws, 114,000 to 223,000 triangles.

**With the eye turning, 1920 x 1080**, median of five: by a low step whose white is a cloud worked
out in the shader, **0.66** (0.76 with the water's depth pass); the returned light of a shaded bed
had taken a river from 0.70 to 0.93, and is out. The sea from the shore at 3 m, its fine zone 768 m
wide: 0.36 (0.46). Other eyes than the table's: do not subtract.

The sea: 1.13 to 1.54 ms near, 1.16 at the last reading from 15 m.

## Made once

| What                                                     | Time                                                                                  |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Flow, a kilometer                                        | 1,100 to 1,600 s of one core; some 4 minutes on eight                                 |
| 440 m of steep brook full of stones; 204 m of a calm one | 700 s; 17 s                                                                           |
| A low step                                               | 23 to 47 s of a core                                                                  |
| Ice on a fall of 12 m (O)                                | 1.5 to 3 minutes; 199,000 to 571,000 triangles, 1,700 to 3,600 icicles from 20 shapes |
| A spring's lip (O)                                       | 119,000 to 203,000 triangles                                                          |

**What is the same is read again.** A stone moved costs its own window.

## Ice and steam

At **1920 x 1080**, median of three, a whole bench in view: a frame of 5.1 to 5.9 ms.

| What                                                 | ms               |
| ---------------------------------------------------- | ---------------- |
| Base pass with a frozen fall near; at 15 m; the pool | 0.43; 0.28; 0.33 |
| **The steam's own pass**, near; at 15 m              | 0.27; 0.42       |
| The frame with the steam less without it, the same   | 0.53; 0.33       |

**Bare ice** (2560 x 1440, median of three): a square meter that fills the view, 5.5 ms opaque, 5.5
in Single Layer Water, 6.5 thin translucent. A lip with its icicles on a place at 1 m: 7.4 with, 6.4
without; the lip in the single layer of water, 7.4 too. A frozen fall at 1 m, its icicles clear and
not Nanite: 6.4 with the ice, 5.1 without; translucency 0.64.

What opaque ice costs over a plain matter is not known. Nor the steam with one's face in it: the
falls' cloud says to fear it.

## Not read

Rain on water, a glowing water, several falls in one view, a card of 12 GB.

## Reading it

- **A whole frame breathes by 2 ms**: read the passes a water can change (motion, base, water,
  lighting, translucency), median of three.
- **With it less without it**, same eye, same second. An unseen sea still costs.
- Shadows are drawn again each frame in a capture: they strayed by 0.4 from one reading to the next.
- The dear eyes: inside a cloud; along a river at 1 m; the sea with a fall before it.

## What to cut, in order

1. What runs and is not water: an editor, a second laying of the same body.
2. See-through layers near the eye: the cloud's steps when the eye is inside it, not its height.
3. Shadows and rays from drops, foam and spray: none.
4. The plugin's river under your own ribbon: hidden, not only covered.
5. White as particles, one system a stone: one mesh a piece of river instead.
6. The solved windows where nothing stands in the water: the known profile.

**Not without the word of who decides the look**: fewer sheets in a fall, shorter ranges, a coarser
sea. Never a fine near fall paid by a far one that crawls.
