# Manga checks in the cell inspection

`cells.py check` accepts only the parent's defect classes. File manga defects under them:

| Manga defect                                                    | Class        |
| --------------------------------------------------------------- | ------------ |
| Balloons read left to right; invented kana; an SFX not scripted | `lettering`  |
| Captions narrating what the panel shows, one on every panel     | `lettering`  |
| Speed lines ahead of the mover, focus lines off the subject     | `direction`  |
| Mirrored against the sheet: hair part, scar, hand, closures     | `continuity` |
| Smooth gray, airbrush, moire (note starts `tone:`)              | `other`      |
| A symbol the genre refuses (note starts `symbol:`)              | `other`      |

Add to the parent's inspector instruction:

```
reading: balloon order right to left, top to bottom; each tail to the right speaker
effects: speed lines parallel to the motion and trailing it; focus lines converge on the subject
tone (black and white pages): every middle value is a visible dot screen; no smooth gray; no moire bands
script: transcribe every Japanese glyph and sound effect; any word not in the script fails
```

P1 off the top right or a plus-shaped gutter crossing (except the aligned strip gutters of a
two-strip 4-koma page) is a page defect, filed as class `layout` so `cells.py check` sends the page
back: redraw from a corrected layout clause. A reveal on its setup's spread is a script defect: move
the reveal past the page turn in the script, then redraw every page the move changes.

- The cold reader is told the book reads right to left, and lists any panel or balloon it read out
  of order.
- Compare each cell with the script's panel of the same number. `cells.py detect --rtl` numbers
  cells by position in a reversed Z, so P1's content in the top-left cell means the page was laid
  out left to right.

## Fixes

The parent's ladder applies: masked edit, at most two rounds, then a re-roll of the cell, then the
page. The manga defects add these masks and instructions:

- **Speed lines on the wrong side.** Mask both sides of the mover, since the corrected lines land
  where the wrong ones were not. Instruction: "remove the lines ahead of the rider; ruled horizontal
  speed lines trail behind him, to the right".
- **Focus lines across a face.** Mask the face and a margin around it: "the focus lines stop at a
  clear white area around the face".
- **Invented script.** Mask the sound effect with room around it and name the exact characters.
  After two failed rounds, take the parent's next step: re-roll the cell. Name either the exact
  characters, or an English sound effect written into the script first, or no sound effect, with the
  gloss then lettered alone in the overlay.
- **Gray mush in one cell.** Run the export conversion on a copy of the whole page, then paste back
  with `cells.py paste --feather 0` a mask of only the cell's smooth-gray areas (a feathered edge
  leaves a ring of gray). Build that mask with `cells.py mask --grow 0` and one `--box` per gray
  area, never one box over the whole cell. When the gray wraps around figures and boxes would catch
  line work, build the mask from the smooth-gray pixels themselves (low local variance), grown by a
  few pixels. Dots already on the page, in that cell or any other, keep their own screen. Its
  collateral figure reads high, since the whole copy changed: only the mask is kept. After two
  patchy tries, keep the drawn shading and log it as a residual.
- **Mirrored hand or prop.** A masked edit naming the hand in screen terms and against the sheet
  ("his right hand, the far hand, thumb on top of the bar").
- **Mirrored layout.** A page redraw from a layout clause that names every panel's position.
