# The price

Measured on one project in Unreal Engine 5.9. Read your own: same eye, same hour, the game alone on
the machine, warmed up, shadows apart from the rest. Where the card was not noted it says so: take
the proportions.

| What                                                                                  | Before                                          | After                                                                                                                                                              | Resolution, card                   |
| ------------------------------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------- |
| The ground's own shading, one master over arrays                                      | 1.04 ms, a material of three pictures a surface | 0.39 dry, 0.46 wet                                                                                                                                                 | 1,920 x 1,080, card not noted      |
| The ground's matter alone, a whole screen of it, drawn on the card outside the engine |                                                 | 1.6 ms in a wood, 2.2 at a tree's foot, 3.1 in a street; its branch for loose things near the eye is 0.2 of the first two, nothing of the third (noise 0.1 to 0.2) | 2,560 x 1,440, card not noted      |
| Its instructions, its reads of a picture                                              | 9,483 and 195                                   | 13,921 and 52; 14,573 with rain, snow and ash that lie                                                                                                             | Compiled                           |
| Textures it binds                                                                     | 63                                              | 7                                                                                                                                                                  |                                    |
| Memory of its two arrays                                                              |                                                 | About 128 MB each at 24 slices, once for the world (worked out from 23)                                                                                            |                                    |
| Virtual textures for the meeting                                                      | Pools of 121 MB                                 | 3.8 held: 32 and 16 are enough there                                                                                                                               |                                    |
| **A closed oak wood**, the plot                                                       |                                                 | **+3.1 ms**, all of it shadows; 14.5 in all, for 12 aimed at                                                                                                       | 2,560 x 1,440, card not noted      |
| Shadows of that wood with every tree still                                            | 6.5 to 7 ms                                     | 0.8 to 0.9                                                                                                                                                         | The same                           |
| 1.4 km of hedge on 6.4 ha                                                             | 10.1 ms, 5,692 MiB                              | 10.6 ms, 5,825 MiB                                                                                                                                                 | 2,560 x 1,440, card not noted      |
| Plants pushed by a walker                                                             | 0.080 ms                                        | 0.097                                                                                                                                                              | 2,560 x 1,440, GeForce RTX 5070 Ti |
| A great oak: foot of 100,000 triangles in a mesh of 368,000                           | 48.7 MB loaded                                  | 47.7                                                                                                                                                               | In the editor                      |

- **A count of instructions is a weight, not a cost.** The ground with more of them costs less than
  half.
- The ground's _shadows_ in the same capture were not settled: a capture redraws every page.
- A wood of heavy trees on a 12 GB card is **not proven**.

## Where the weight of a plant is

| Plant                                               | Bones          | Leaf triangles                |
| --------------------------------------------------- | -------------- | ----------------------------- |
| Adult oak, as first grown                           | 10,700         | 13.6 million                  |
| The same silhouette, fewer cycles and larger sprays | About 4,000    | 4.9 million                   |
| Tall slim oak for the middle of a wood              | About 1,100    |                               |
| Pine                                                | 1,000 to 1,800 | 20 to 35 million              |
| Dead pine                                           | 600            | 0.1 million                   |
| A stand of hedge                                    | 460 to 580     | 0.3 to 1.3 million            |
| Fern, seven fronds                                  | 4              | 0.016 to 0.019 million, whole |

## What to cut, in order

1. Growth cycles of trees; larger sprays.
2. Bones under trees: thorns and young trees share theirs.
3. The middle trees of a wood: slim ones, whose crowns are not seen whole.
4. Reads of pictures that weigh nothing.
5. Range of a layer, once its end is hidden by the far color.

**Not without the word of whoever decides the look**: a coarser sun shadow (saves 2 ms and more, and
shows), still trees, shorter ranges. **A near tree is never taken away to pay for a far one.** Show
a before and an after from one eye.

## The far ground

Grass stops at 60 to 90 m, ferns at 130 and 320, trees never. What holds the far country is the
ground's color, taken from the meadow it stands for ([matter](matter.md)), the drifts of 4 to 18 m,
and crowns that differ. Not measured: a view from a height over several square kilometers.
