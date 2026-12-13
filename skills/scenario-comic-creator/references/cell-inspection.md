# Cell inspection and repair

A whole-page generation hides defects that a reader spots in one second: a hand with no thumb, an
oar through a lap, a watch on a glove. A reviewer who looks at the whole page misses them, because
the page reads well at a glance. Inspect every cell on its own, at native resolution, against a
fixed list. In one review of twelve shipped panels, nine failed where two things meet: a hand and a
prop, a body and its support, an oar and a boat. Generators draw objects and people correctly alone
and fail at their contact.

## When

- **Proofs**: the staging classes only (pass-through, long objects, direction, perspective). Staging
  survives the quality change, so a staging error on the proof returns on the final. Fix it in the
  prompt clause before the finals run.
- **Finals and every redraw**: the full list, on every cell of every page.
- Run it in parallel with the taste review and the cold read. It is its own gate
  ([budget-and-gates.md](budget-and-gates.md)).

## Major checks after every generated page

Run these on the whole page the moment it comes back, before the cell crops, and again after every
repair. Each one, missed in a 16-book review, broke the page for a careful reader:

1. **Every scripted figure is there.** Count the figures in each panel against `IN FRAME`. A speaker
   whose balloon has no one to point at is missing.
2. **Objects are possible.** A vehicle, building or prop is seen from one side only: a van does not
   show its front and its open rear doors to the camera at once.
3. **Faces stay on model.** Every face, close-ups first, matches its sheet side by side. Check the
   lead in every panel, not only the close-ups: in one build the lead looked like a generic young
   man on every page. Copies, clones and doubles are checked against the same sheet, including the
   outfit pattern (the same four stripes, not any stripes). With the face, check against the sheet:
   **head size** relative to the body, **both hands** (count them; a left arm ends in a left hand,
   thumb on the correct side, no hand or arm without a body: trace every hand back to a shoulder,
   background figures included) and **which way the figure faces** (toward the person they talk to
   or the thing they look at). Any one of these wrong is a fix, not a pass.
4. **Hero props and vehicles stay the same.** Shape, handles, color and count match the ledger
   reference on every panel.
5. **Reveals stay hidden.** Nothing the script reveals later shows in an earlier panel.
6. **A line reaches its target.** When a character calls out about or to someone, the reader can
   tell who: a shout of "There's somebody out there!" is not aimed at the reader.
7. **Diagrams and arrows mean their words.** An exit arrow points into the door; a danger diagram
   shows the danger.
8. **Sizes match the place sheet and the height lineup.** People against each other (an adult is not
   a giant beside a child), people against furniture and vehicles, props against their containers (a
   root ball fits its pot), furniture against the last panel (a counter does not stretch to hold
   more props). Compare with the previous panel and the place sheet, not by eye alone.
9. **The place matches its plan.** Furniture in its place and at its size, the kitchen on the cook's
   side, doors and handles where the plan has them, walls whole (no wall that stops halfway behind a
   figure), counts as scripted (five floors, twelve steps), perspective with one vanishing point and
   vehicles running along their road.
10. **Bodies use the furniture.** A seated customer sits along the counter facing the cook, two
    people at a table sit on opposite sides, a sleeper lies along the bed, a driver sits at the
    wheel.
11. **Every figure has its limbs.** Count arms and legs per figure: legs up on a rail with a third
    leg hanging below, a single leg, an arm with no shoulder are blockers.
12. **Group gaze.** When a moment is about one thing (the woman who just surfaced), the figures it
    concerns look at it or at each other about it. Flag only a figure who looks somewhere unrelated
    with an expression that changes the reading (a blank stare away from the rescuer). A figure
    turning to a companion, or a crew looking up toward a sound, is acting, not a defect.
13. **Each `READS AS` line reads.** Look at the panel as a stranger: does it say what the script
    promised (an excuse, not an alarm; looking back at the steps, not the wrong way)? If not, the
    acting or staging is wrong even when every body part is right.

A failed major check is never shipped as a residual while budget remains: it gets a masked edit, a
re-roll of the cell, or a page redraw with the clause rewritten, then the check runs again.

## Judge before you flag

A false alarm wastes an edit and can make a good panel worse. In a review of 16 books, a human
editor rejected about a third of the reported defects. Before any defect is recorded:

- **Confirm it on the whole panel and its neighbors**, not on the crop alone. A hand inside a coat
  can look like folded arms in a crop; a head bent against a boulder can look missing.
- **Acting is not a defect.** A shy glance away, a roar thrown at the sky, a wink to the reader and
  a character looking at what comforts them are valid choices. Flag gaze only when it contradicts
  the script's `LOOKS` line or makes the line read as said to the wrong person.
- **Severity by the reader.** Major: a careful reader notices it on a normal read, or it breaks the
  story or the instruction. Minor: only visible at zoom or on a second look. Fix majors first;
  minors only while budget remains.
- When unsure, re-read the script and the page in reading order. If the page still reads as
  intended, it is not a defect.

What the editor rejected, so never flag:

- **A balloon tail that points roughly at its speaker**, toward the right side of the head, across a
  border, or at the helmet instead of the mouth, as long as nobody would misread who speaks.
- **Ordinary framing**: a swimmer seen from behind, a figure sitting with knees apart. Flag only a
  camera that poses the body for display.
- **Small acting variations**: eyes a little off the listener, a grin on a worried line, a look at
  the speaker instead of the thing shown.
- **Background and secondary details a reader does not track**: a vest's stripes in one panel, a
  stove's model, a bag's fullness, a blanket on the bed and around the child, a far vehicle's
  facing, a key's teeth in an insert, an object resting against a chest.
- **Mood over logic** in horror and night scenes: a shadow larger or stranger than its caster, a
  light cone that misses what it should light, a hand that looks older in the dark.
- **Picture-book looseness**: the picture shows the moment without matching every verb of the text.
- **A diagram that reads clearly** even if the physics is drawn loosely.
- **A repeated camera setup** that still reads.
- **A figure from behind with feet drawn ambiguously**, when the pose reads at reading size.
- **An arm whose shoulder is hidden** behind another head or body, when the arm clearly belongs to
  its figure.
- **A missing period at the end of a balloon**, or a balloon edge touching a limb without covering a
  face, a hand or the key object.

## Defect classes, most frequent first

| Class        | Look for                                                                                                        |
| ------------ | --------------------------------------------------------------------------------------------------------------- |
| contact      | A hand that grips nothing, a lean with no support, a perch with no feet                                         |
| hand         | No thumb, two thumbs, thumb on the wrong side, fused or extra fingers                                           |
| pass-through | An oar, a sword, a strap or a rope through a body; a figure inside a wall                                       |
| long-object  | Oars with no oarlock, a rope with no knot, two strands merging into one                                         |
| direction    | Gaze, head or motion against the script; a rower facing the bow                                                 |
| worn-object  | A watch over a glove, glasses on the nose and on a cord, a floating hat                                         |
| perspective  | Two vantage points in one panel, stairs landing on a roof, rails in air                                         |
| scale        | A palm wider than the torso; furniture or people resized between panels                                         |
| shadow       | A shadow that is not its caster's shape, or falls against the light                                             |
| lettering    | Clipped, garbled, a tail to the wrong speaker, balloons out of order                                            |
| duplicate    | Two figures sharing one body, a background clone of the hero, extra limbs                                       |
| continuity   | Costume, held object, seat or screen side against the state and blocking                                        |
| composition  | A head touching the border, a face cut by a balloon, a crop at the wrist                                        |
| layout       | An empty, extra or missing panel; a 2-panel shot drawn as two panels                                            |
| place        | A landmark on the wrong side, a building that changes shape or height, a ladder that moves walls or stops short |
| face         | Off-model against the sheet, eyes looking two ways                                                              |
| stray-mark   | A line that belongs to nothing, a half-drawn object                                                             |

## Steps

1. **Cells.** Write the panel boxes from the layout, or run
   `scripts/cells.py detect page.png --out cells.json` (`--rtl` for manga). A balloon that crosses a
   gutter merges two cells: inspect the merged cell as one and set `"panels": 2` on it in
   `cells.json`, or correct the boxes by hand. Then count the drawn panels against the script's
   layout line, empty ones included. A missing, extra or empty panel is a `layout` defect: the page
   is regenerated with the layout clause rewritten. `cells.py check --expect-panels N` enforces it.
2. **Evidence pack.**
   `cells.py crop page.png --cells cells.json --out-dir review/p03 --page-number 3` writes each cell
   at native resolution, a crop sheet, a checklist and an empty `cell_report.json`. It refuses a
   folder that already holds them: write each inspection round to a new folder (`review/p03-r2`), so
   the before and after crops survive. `--force` overwrites only when asked. Add `cells.py zoom`
   crops at 2 to 4 times for every hand, every contact point and every long object. Write the
   expected facts per cell from the script, never the prompt: who is in it, which hand holds what,
   facing which way in screen terms, moving which way, the In and Out state. Add the place plan's
   landmarks in frame with their sides ("ladder on the back wall, ground to roof, clock face on the
   front"). A reviewer who reads the prompt sees what was asked, not what was drawn.
   - Add each character's sheet, detail sheet and kit list to the pack
     ([style-and-cast.md](style-and-cast.md)). For every figure in every cell, the reader compares
     the crop with the sheet side by side: face, hair, build, height, costume, and each kit item's
     count, side and place. Two ink gourds where the kit list has one, a bag on the wrong shoulder
     or a missing headband tail is a `continuity` defect, fixed with a masked edit against the
     sheet.
3. **First reader.** A fresh reviewer with vision reads the pack: every crop and zoom at full size,
   one image at a time, the expected facts and the instruction below. A helper agent, or the running
   agent itself, never the one that wrote the prompts.
4. **Second opinion.** A different model reads every cell crop, plus the hand and contact zooms and
   the long objects: `recommend` with `capability="img2txt"` for a vision critic, a strong model
   chosen where the pick offers a choice, one image per call. A cell passes only when both readers
   pass it.
   - Send a JPEG of about 2,000 px on its long side, or the crops: a full-size page PNG can pass the
     reader's image cap (10 MB at authoring time) and the job fails.
   - At authoring time, twelve panels each held a known defect. A vision agent reading crops one at
     a time named ten. The top img2txt pick, one image per call, named eight and passed one as `ok`.
   - `asset_analyze` with the same instruction passed six as `ok` and named one. Its multi-image
     calls answered only their first image, with no error.
   - Both readers together left no defective panel at `ok`. So never let one reader's `ok` clear a
     cell, and check that every image got an answer.
   - Critics accept what they describe: "the grip clearly makes contact", "a watch over the glove,
     plausible". Put the expected facts in the call so a described defect reads as one.
5. **Report.** Fill `cell_report.json` per cell: `verdict` (`ok`, `fix`, `regenerate`), and for each
   defect its `class`, its `box` in page pixels, a `note` and a one-line `fix`. Mark a defect
   `"severity": "minor"` when a reader would not notice it at reading size (a strap's style, a thumb
   on a small prop); only cells with a major defect count toward the third that sends a page back.
   `pass-through`, `layout` and `place` defects are always major. Then
   `cells.py check review/p03/cell_report.json`: it rejects a report with a missing field and prints
   the page decision. A cell repaired and inspected again takes the verdict `fixed`, keeps its
   defects as history and no longer counts as failing. A residual accepted at the end of the fix
   ladder or the budget takes `accepted`, keeps its defects and logs the residual in `final`; it
   does not count as failing either. `ok` means no defect: a minor left unfixed is `accepted`, never
   `ok`, and `check` rejects an `ok` cell that lists a defect. `check` reports the accepted count; a
   page of three or more cells with more than a third of them accepted is redrawn while budget
   remains, and `check` prints `redraw page while budget remains` for it. Budget remains when the
   ceiling left still holds the redraw's `dry_run` price; otherwise the page ships and the delivery
   offers the redraw at that price. Reletter lettering-size cells in overlay first (no generation),
   and run `check` again before deciding on a redraw. Mark a relettered cell `fixed` with
   `rounds: 1` (a local repaint or overlay counts as a round) only when lettering was its only
   defect; a cell with another defect keeps `fix` until that one is repaired and inspected again.

Inspector instruction (fixed output shape, one block per image):

```
You are a comic panel inspector. Each image is one panel crop; the text inputs list what the
script says each panel shows. For each image in order, reply in this shape:
<index>: verdict=ok|fix|regenerate
hands: count fingers and thumbs on every visible hand, which side the thumb is on, whether each
  grip touches the object it holds
limbs: count arms and legs on every figure, two of each unless a named object hides one; joins at
  shoulder, elbow, wrist, hip, knee; any limb missing, extra or bent wrong
props: every held or worn object: held, supported, worn in the right place, the right size
direction: where each head and pair of eyes points and where each body or vehicle moves, in screen
  terms, against the script
geometry: perspective, horizon, buildable architecture, objects passing through bodies, a figure
  half inside a wall or floor
place: each landmark on its side and at its size, against the place plan and the previous panel
shadows: does each shadow match the shape and side of its caster
gaze: what each figure looks at and which way it faces, against the script's LOOKS line; in a
  conversation the two look toward each other's screen side, even when one is off panel
cast: every figure and body part in frame, against IN FRAME; anything else is a defect, except what
  a scripted figure naturally touches or holds (a driver's hands on the wheel)
character: each figure against its sheet and kit list: face, hair, costume, every accessory's count,
  side and place
continuity: every ledger prop present with its count, shape and facing; the scene's light state;
  the cast's height order; nothing revealed before its panel
words: what the caption or the balloon says the panel shows is drawn (a lift, a look, a diagram)
repairs: an edited or moved area matches the line weight and texture around it, and leaves no ghost
  at the old place
blocking: where each figure sits or stands and on which side, against the blocking and the
  previous panel; a climber is where the last panel left them, on the surface they hold; background figures each in their own seat, every hand on its own arm
path: where each moving figure is headed; a path into a wall or a border is a defect
framing: a camera that poses a body for display (not a figure simply seen from behind or seated)
text: lettering cut off, misspelled or garbled; tails to the right speaker; balloons read in the
  script's order (top to bottom, then left to right; right to left in manga)
other: duplicated or merged figures, scale, tangents, stray marks
worst_defect: one line
fix: one-line instruction for a masked repair, or "regenerate the panel" when the staging is wrong
Be strict. Do not assume anything is correct.
```

## Fix ladder

For each flagged cell, in order. Edits on different cells run at once.

1. **Masked edit of the defect region.** `recommend` with `capability="img2img"` and the need in
   plain words ("change one region of a finished comic page, keep every other pixel and the line
   style"). It ranks purpose-built precise editors and general instruction editors that take a mask.
   On the first flagged cell, run the top one of each at once and keep the editor that fixes it.
   Under a generation cap, run only the editor ranked first.
   - At authoring time, on four real defects, the precise editor changed only 4 to 21% of the masked
     pixels and left a thumbless hand and a watch on a glove in place. The general editor fixed both
     but repainted up to a third of the frame outside the mask.
   - Read the pick's `mask` field: conventions differ (white marks the edit on one family,
     transparency on another). Build the mask with
     `cells.py mask page.png --box X,Y,W,H --exclude <balloon box> --convention white|alpha --out mask.png`
     (repeat `--exclude` to protect a curved balloon with several rectangles), grown about 12 px
     past the defect. When the grown mask touches another figure, paste back through the defect box
     before it was grown. For a long object, the mask covers the path the corrected object must
     take, not only the wrong one: a fix drawn outside the mask is lost in the paste.
   - The instruction names the fix with contact and direction words, the style in one line, then
     "keep everything else exactly the same" plus what must survive.
   - Attach the cast sheet, and a hand or prop reference when one exists, within the mask's
     reference cap.
   - Paste back only the masked pixels:
     `cells.py paste page.png edited.png --mask mask.png --out fixed.png`. Every pixel outside the
     mask, lettering included, stays byte-identical. Read its collateral figure: a high number means
     the edit redrew the page, which is why only the mask is kept.
   - An edit can come back black inside the mask (at authoring time, twice on small background
     masks), or erase the subject it was meant to fix (a hand that vanishes). Run the same
     instruction on the crop without a mask and paste it through the same mask, or run the precise
     editor. Never ship the erased version.
   - A pasted edit that shows a seam, or a part drawn twice (a second sleeve, a limb), is rejected:
     re-roll the cell instead of a second masked round. When the cap is spent and the edit removed a
     `pass-through`, `layout` or `place` defect, keep it if the seam is minor and log the seam as an
     accepted residual.
2. **Re-roll the cell region** when two edits fail, or when the defect is staging: an object through
   a body, an object that needs room the figures occupy, mixed perspective, a wrong direction.
   - Mask the whole cell interior minus its balloons.
   - Prompt with the panel clause from the script, rewritten with contact and direction words.
   - Attach the style anchor and the sheets of everyone in the cell.
   - The re-roll redraws any balloon it sees in the crop. Look for a second tail beside the excluded
     one and paint it out of the edit before the paste.
3. **Regenerate the page** when more than a third of its cells fail, fresh from the original prompt
   with the guilty clauses replaced ([review-and-fix.md](review-and-fix.md)). It counts as one of
   the page's tries. A page of one or two cells (a webtoon screen, a splash) goes back only on a
   `regenerate` verdict: one fixable cell is already more than a third of it.

Rules:

- Re-inspect every edited cell with the same instruction and the same expected facts.
- Read each page's cells in order with the last panel of the page before, against the place plan.
  The building keeps its shape and height, and each landmark its side. Each figure goes on from
  where the last panel left it (on the ladder, at the top, never back at the door). A break is a
  `place` or `continuity` defect.
- A `pass-through`, `layout` or `place` defect is never accepted, whatever the budget: cut something
  else to afford the fix (budget-and-gates.md).
- When the two readers disagree, the stricter verdict and severity win on hands, layout and
  lettering; the running agent never downgrades a reader's `major`. "Cannot verify" is not a
  verdict: zoom closer and ask again, or let the other reader's verdict stand. On gaze, path and who
  is in frame, the verdict that matches the script's `LOOKS`, `MOVES` and `IN FRAME` lines wins. Log
  the disagreement in the review record.
- A framing defect is fixed by a re-roll or a redraw with the camera clause rewritten, never by a
  masked edit.
- At most two edit rounds per cell. Round two starts again from the unedited page with a changed
  instruction, never from round one's output. Then re-roll, regenerate within the page cap, or
  accept the residual: verdict `accepted`, logged in the report's `final` field.
- Never let an edit touch lettering. In overlay mode, letter after the art is clean. In integrated
  mode, exclude every balloon and caption from the mask.
- Fix through the prompt as well: a class that fails on two pages goes into the template's clauses
  before the next page runs ([page-production.md](page-production.md)).
- Keep the before and after crop of every fix. The delivery report shows them in pairs.
</content>
