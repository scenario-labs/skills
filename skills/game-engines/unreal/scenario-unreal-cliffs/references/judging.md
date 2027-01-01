# Judging

The eye that accepts is severe, and it is asked before the user is. **Only pictures from the game
prove the look**, near and far. Gray pictures decide shape alone, early.

## The eyes

| From  | Look for                                                          | In gray              | In the game |
| ----- | ----------------------------------------------------------------- | -------------------- | ----------- |
| 3 m   | True edges, a fracture's grain, one calm place; no seam, no blur  | Yes                  | Yes         |
| 15 m  | Breaks along edges in groups; old edges beside fresh ones; no row | Yes                  | Yes         |
| 60 m  | Great faces, clefts, unequal beds; no band, no grid, no window    | Yes                  | Yes         |
| 200 m | Outline, deep shadow, the country's color; no twin                | A wall of six pieces | Yes         |

- Aim at the worst place, not the best: an edge of two pieces, the foot, an underside, a calm face,
  the end of a wall.
- **Sun and shade, each time.** A low sun shows relief and lies about color; full shade shows
  blotches and false blue. Take noon too for anything with a roof.
- At a person's height, from where one can stand.
- A photograph of a true place of that rock beside it, at the same distance.
- One accepted piece beside it, at the same distance, so that the standard does not slip.
- **In gray, a pale stone in full sun hides its small breaks.** `piece_views.py --stone 0.35` shows
  them; `--foot <heap>` sets a heap before the wall.
- **What is under 15 cm deep, gray does not have.** Crystals, thin layers, hairlines are the
  picture's; `--crystals 0.012` puts a bump that stands for them. Never sharpen the mesh to fill a
  plain face: it comes out as orange peel at 15 m.

## The order

1. **The draft, in gray**, at 60 and 15 m. Is it this rock, by its shape alone?
2. **The fine cut, in gray**, at 3, 15 and 60 m, beside an accepted piece.
3. **Six pieces side by side, two stories**, in gray, at 60 and 200 m: twins and bands.
4. **A trial plot in the game**, a few pieces with real ground and sky. Four distances, sun and
   shade: `scripts/unreal/rock_plot.py make`, then `eyes`, the exposure held. Take the eyes in the
   running game, as that script does: in the editor's own world the bounced light did not settle,
   shade came out as black pools, and a capture to a texture was too bright. A dark rock in shade
   wants a lower `--shade` than a pale one, the same for every picture compared.
5. **The place itself**, after the laying, walked.

A picture is opened when a decision hangs on it. Mend every fault seen at one step before the next.

## The two questions

Show a picture with no title and ask: **which rock is it, and what happened here?** If the answer is
"a rock wall", the sheet did not reach the shape. If nothing happened there, the wall has no
history. Ask yourself last, and somebody who knows rocks when there is one.

## What the eye refuses, its cause, its mend

| It says                    | Cause                                                  | Mend                                                                  |
| -------------------------- | ------------------------------------------------------ | --------------------------------------------------------------------- |
| "Modeling clay"            | A skin was displaced; edges round everywhere           | Cut bodies out; `relief` words back to 0; `blunt` and `softness` down |
| "Concrete"                 | Flat faces, plates drawn on them, one tone             | Breaks from edges; a slow `swell`; a photograph with causes in it     |
| "Crumpled paper"           | Noise made the planes                                  | Breaks on the rock's planes; `scatter_deg` down                       |
| "Bricks"                   | Joints square, crossing, at even steps                 | Long beds; columns `through`; fewer seams; ends that climb out        |
| "Somebody cut this window" | A hollow as high as it is deep, square corners         | Low slots or shallow scars; `corners`, `slant`                        |
| "I saw that one already"   | One strong form, or a picture's own form repeating     | Take it out of the family; look at the fracture picture               |
| "Plaster"                  | Pale patch on unbroken stone; a gray photograph tinted | Color only where the shape has the break                              |
| "It is painted"            | Chroma, stains or streaks too strong                   | `chroma`, `iron`, `bed_tone` down                                     |
| "It was put there"         | No cause; beds that do not run on; a clean foot        | Back to the cause; the wall's own beds; its heap                      |
| "Another rock" at a seam   | Faces, joints or beds of another size                  | Print both sides' numbers; the standing wall rules                    |

## Numbers beside the eye

They catch a drift; they accept nothing.

- Breaks that turn within 1.5 cm: 43 to 49% on accepted stories, 62 to 67% on accepted parts of an
  arch.
- Seen face drawn out past 1.4 times by its photograph: 4.5 to 6.8%.
- Face as thin as a board, under 25 cm: 0.3 to 1.2%.
- Dark hollows, over 55 cm deep and 1.3 m high: one a piece at most.
- Longest straight edge: 8 m at most, asked of the **fine** cut and not of the draft alone. A draft
  held under it and the fine cut drew the line again, 9 m. Stories accepted before it was asked hold
  11 to 20 m, and are to be cut again.
- Small square slots under 0.8 m2: 4 to 16 a story were still there; fewer is better.

All were measured on one limestone. A slate has others.

## What to hand over

Three lines: what to look at, from where, what changed. Then what does not hold, said before it is
found.
