# Page production

## Production unit

Default: one complete page per request. The model draws panels, gutters and balloons together, so
tone, gutter width and lettering match across the page. Separate panels are for vertical-scroll
webtoons, for animation, and for a single panel that keeps failing.

## Lettering mode test

Printed words on props (a flier, a sign, a screen) count in the test like balloons.

Do not assume the model letters well. Test it on the first two pages.

1. Pick the two pages with the most printed words. Put every word in their prompts.
2. Proofread each balloon against the script at reading size and in a 100% crop. Check accents,
   apostrophes, capitals and which balloon belongs to which speaker.
3. Run both pages together and proofread both the same way.

Then choose:

- **Integrated**: every word of both pages is exact. Keep generated lettering for the whole book,
  one language.
- **Overlay**: any word breaks, or the book ships in several languages, or the text will be edited
  later. Generate the art with empty balloons sized for the word count (or with no balloons), then
  add exact text with `scenario-text-overlay` and measure each balloon interior first. Generated
  balloons can come back smaller than the prompt asked. When an interior cannot hold its words at
  the size floor, paint the balloon larger in its own fill and outline, or split it in two, before
  lettering; never letter under the floor.

Record the mode in the brief card. Never switch a book to empty balloons silently. A text-only
repair on an accepted page can use an in-place text-edit model found with `recommend`. Compare
unchanged areas at native scale, keep the original if anything else moved, and never edit that page
twice.

## Lettering size

Most readers see a page on a phone. Lettering a reader must zoom to read is too small, even when
every word is correct (a 16-book review flagged a whole book for it). Authoring-time defaults:

- **Page formats** (comic, manga, album): capital letters at least 1.25% of the page height (30 px
  on a 2400 px page); captions the same as balloons, never smaller.
- **Vertical webtoon**: capitals at least 2% of the strip width (16 px on 800 px).
- **Square posts and a page of 4-koma strips**: capitals at least 2% of the image height. One 4-koma
  strip posted alone scrolls like a webtoon and takes the webtoon floor, 2% of its width.

Write the size into the prompt ("bold lettering, capitals about 30 px tall on this 1600 x 2400 page,
filling each balloon") and size balloons for it. When a balloon cannot hold its words at that size,
keep the size and shorten the words of a story the agent wrote. In a finished script whose words are
kept, split the balloon or move it. Ask the user before changing a word (unattended: split, never
cut). On the proofs and every final, crop one balloon per page, measure one capital letter's height
(not the text line's box), and view the whole page scaled to a phone (about 1080 px tall): every
balloon reads without zooming. A proof that fails gets a bigger size clause before its final. A
final that fails is relettered (overlay, which costs no generation) or redrawn, never shipped.
Before an overlay, paint each old balloon and caption blank in its own fill color so no generated
word shows under the new one. When `scenario-text-overlay` and its scripts are not installed
(`skill_get` serves its text only), render the lettering layer with Pillow in a bold condensed face,
composite it at the page's exact size, and log the substitution. Once any balloon is relettered in
overlay, reletter every balloon and caption in the book in the same face, so the book keeps one
lettering style.

## Page prompt anatomy

A page prompt runs about 300 to 1,700 words, median near 1,000 on a long project. Length is the
checklist the model follows. Short prompts leave light, camera, acting, cast, state and geometry to
chance, and chance returns the stock look. Aim for 600 to 1,000 words once a book has a template.

| Section       | Holds                                                                             |
| ------------- | --------------------------------------------------------------------------------- |
| Art direction | Named influences, hard rules, a FORBIDDEN list. Reference 1 is the anchor         |
| Anatomy       | Rules for bodies, hands, faces, creatures that failed before                      |
| Setting       | Place, time, fixed landmarks, what must never appear                              |
| Light         | The motivated source, its color, where shadows fall, the darkest area             |
| Cast          | Who is on the page, which sheet is theirs, their state                            |
| Continuity    | Ledger props with count and facing, light state, heights, what is not visible yet |
| Equipment     | What each character wears or holds, per panel when it changes                     |
| Layout        | Exact panel count, each box, reading order; every box has a panel                 |
| Panels        | Camera, action phase, gaze, expression, exact words, speaker                      |
| References    | What each attached image is for, numbered in attachment order                     |
| Rules         | A short list of what must not be drawn                                            |

Excerpt, a three-panel page:

```
Create a finished comic page. Reference 1 sets line, color, paper and
lettering only, never its characters or composition: dry-brush ink on warm
paper, four colors (slate blue, rust, ochre, paper white), rounded white
balloons with narrow hand-lettered capitals. References 2 and 3 set
identity only: Ines and her grandfather, never their pose, expression or
backdrop. No title, no page number.
Light: one oil lamp at the far end of the table, warm, left of frame.
Beyond its reach everything falls to near black. The window is a flat cold
gray rectangle with no sky detail. No glow, no gradients.
Continuity: one folded letter, flat on the table under his two hands; the
lamp lit; Ines barefoot in a white nightgown. The letter's stamps are not
visible until P2.
Three panels. P1 fills the top two thirds. Below it, two small panels.
P1 (dominant): wide, from the doorway, low camera. A narrow night kitchen.
Ines, small, foreground, back to us, her shadow reaching the table. Her
grandfather sits at the lamp, hands flat on a letter. No balloons.
P2 (bottom left): insert on the letter under his hands, thumbs pressing the
corners. Caption: "Eleven stamps, none of them ours."
P3 (bottom right): close on Ines, lamplight on one cheek, the other half
of her face dark. She wants to ask and is afraid of the answer, lips
pressed. She says: "Who is it from?"
References: 1 style anchor, 2 Ines sheet, 3 grandfather sheet.
Rules: no extra people, no lettering outside the balloons.
```

## Writing rules

- Every panel names actor, action phase, camera, gaze, expression, object states and exact words.
- Describe positions in screen terms. Keep one plan per location.
- Groups of three or more moving figures: give each a different readable action phase, spacing and
  gaze. A copied pose reads as marching.
- Background figures: one figure per chair and per desk, each seated square on its own seat. A
  waving or pointing hand belongs to an arm drawn from that figure's own shoulder. Keep gesturing
  extras to one or two per panel, and name which hand each one raises.
- Restate the scene's blocking in every panel clause: who sits or stands where, and on which side
  ([style-and-cast.md](style-and-cast.md#blocking)).
- Say what is absent as well as present.
- **Rebuild a page from rows or panels when the whole page fails.** Ask for the whole page first
  (panels from the start only for a vertical scroll or animation). When a page drifts faces or a row
  holds a crowd, generate each row at its final size with only the sheets of the people in it, then
  assemble the page. A row with more than four characters is split into single panels. A whole-page
  generation drifts faces; repeated masked edits on a whole page wear down its texture and distort
  heads. When a panel fails twice, redraw that panel fresh and swap it in.
- **Fit a panel by even scaling and a trim, never by squashing.** A generated panel that comes back
  at a different aspect is scaled evenly until it covers the target box on both sides, then the side
  that overflows is trimmed.
- **A sheet fix that loses the likeness is rejected, not used.** Keep the original sheet and avoid
  its bad pose in every panel instead.
- **A second style starts from the script, not the pictures.** Re-run every row from the final
  script with the new style's sheets; never restyle the finished pages.
- **A style anchor taken from another story lends its look, nothing else.** When reference 1 is a
  page from a different book, open every prompt with "image 1 is for drawing style only; copy no
  character, creature, place or object from it", name what that page holds that must not appear (its
  creatures, its stone walls and torches), and state this story's setting in every row. Check
  screens, photos and posters inside the panel too: a leaked character can hide in a photo on a
  laptop. In one authoring-time build, a fantasy style page put goblins at an office party and
  dungeon walls in the corridor.
- **Ask for sizes the model can make.** Read the size caps from `model_schema_get`: at authoring
  time one member returned about 3:1 at most, and a 1152×304 request came back 1408×480. Request a
  supported shape and fit it with scale and trim.
- **A row the safety filter blocks twice gets new context, not new synonyms.** Frame it as office
  comedy and drop the words that read as crime (hacking cameras from a van); if it still fails,
  generate the art without lettering and letter it with a masked balloon edit.
- **Face edits in a stylized book attach the sheet only.** Attaching the person's photo to a masked
  face fix made the face photographic, out of place in the manga. The sheet already carries the
  likeness; the photo is for drawing the sheet, not the pages.
- **A trait expression never overrides the beat.** "Always smiling" is his default; the panel where
  he fails gets worry. Write the beat's expression in each panel.
- **A screen shown to someone faces them.** When a character shows a phone, tablet or laptop to
  another, the screen faces the viewer in the story, and the camera sits over that viewer's shoulder
  so the reader sees the screen too. Never a phone held up between two faces with its screen toward
  the camera and away from the person meant to read it. The holder grips the device by its edges,
  thumb on the side, fingers behind, never pinched by a corner or floating.
- **What's on a screen is a prop.** Write the exact screen content (the post, the video frame, the
  key object as on the props sheet) and check it on the image like lettering.
- **The face fits the beat, not the trait.** A cheerful character showing evidence of a theft is
  urgent or serious, not laughing. Write the expression per panel from what just happened.
- **Prop states follow the story beat by beat.** A case stays closed until the panel that opens it,
  and opens the way the prop works (a lid on top is lifted, things go in from above). Write the
  state into every panel that shows the prop.
- **Few references per page, and only the faces in it.** A page that attaches every cast sheet
  (eight or nine images) drifts every face toward generic: the lead looked like a stranger on every
  page. Attach the style page and the props sheet, then the sheets of the characters actually in
  that page (four at most), with the lead's sheet first. When a likeness slipped, fix that face with
  a masked edit from the sheet; the photo stays out of page requests. When a page needs more faces,
  split it into two generations or fix the rest with masked edits.
- Say the panel count and the arrangement outright.
- Write each text container as its own object, so the model never picks the shape: "a round white
  balloon, tail to Mara, reading: ...", "a square-cornered cream caption rectangle at the top left
  of panel 1, reading: ...", "a label rectangle beside Teo reading: Teo, security reviewer". A
  screen message is an enlarged card at page size ([clear-first.md](clear-first.md)).
- For a silent page, write "no balloons, no text, no captions".
- Put a TIME line before panel 1. Repeat it in any panel it affects, and name the sky seen through
  windows. Pages that share a place and hour paste the same setting block and TIME line word for
  word.
- Counts above about four are unreliable in small panels. Stage them in rows ("three in front, three
  behind") or leave them uncounted.
- State relative sizes against the body: "the cat is about half the height of her torso".
- State a costume or object in the scene block and again in each panel that shows it.
- Write printed words in the case that will print. A direction that calls for capitals returns
  capitals, so a script line in mixed case prints in capitals and fails an exact-text check.
- A word in the prompt draws what it names. A rule like "no gray" written with the word gray, a
  season word that adds colored foliage, or "faintly" that asks for a third tone will show in the
  image. State the rule once in positive terms ("two inks, black and orange, on white paper") and
  remove every contrary word.
- A limited-ink style may finish with one deterministic print pass that thresholds every pixel to
  the inks. Run it once on the original render, never chained, and log the threshold.
- Before the first page runs, read the shared light clause against every panel clause. A shadow that
  climbs a wall the same prompt calls solid black loses the story beat.
- Open every page prompt with the one-line style command from [style-library.md](style-library.md),
  and end the art direction with the FORBIDDEN list.

## Contact, direction and hard cells

Most shipped defects sit where two things meet: a hand and a prop, a body and its support, an oar
and a boat ([cell-inspection.md](cell-inspection.md)). The panel clauses prevent them.

- One subject, one action per clause, in a simple verb.
- Every held or touched object gets contact words: which hand, how the fingers close, where the
  thumb is, what carries the weight. "Her right hand grips the baton, four fingers round it, thumb
  on top."
- Directions in screen terms: "facing camera-left", "moving left to right", "looking at Teo, who
  stands screen right".
- Every vehicle and large object gets a facing and a view per panel: "the van seen from the rear
  three-quarter, rear doors open toward camera, its left side running back to screen left, the front
  not visible".

- A speaker in a panel is named in it: a balloon with no scripted figure to point at means the
  figure was dropped.
- Copy each panel's `IN FRAME`, `LOOKS` and `MOVES` lines from the page script into its clause, in
  those words: "Only Ziggy is in this panel." "Caleb looks down at Ziggy, at the bottom left." "He
  runs left to right toward the open alley mouth at screen right."
- End the layout section with the count: "Exactly seven panels. Every panel holds the scene its
  clause describes; there is no empty panel and no extra panel."
- Frame figures the way the story needs them. Unless the brief asks for it, no camera that poses a
  body for display.
- Rowing: the rower faces the stern, the bow points the way the boat moves, one oar per side, each
  in an oarlock on the gunwale, blades in the water outside the hull.
- Long objects get both ends and the pivot: "the rope runs from the hook, knotted, down to her two
  hands".
- Worn objects get their place: "a watch on his bare left wrist, above the glove cuff".
- Shadows repeat the caster's pose and fall on the side the light clause names.
- Anatomy in positive terms, since a word draws what it names: "each hand has one thumb and four
  fingers", never "no extra fingers".
- Write both limbs of a pair into any pose that moves them: "both feet up on the desk corner, two
  trouser legs from the hips, left ankle crossed over the right". Feet on a desk, crossed legs and a
  figure seen from the side often come back with one leg. A limb out of view is hidden by a named
  object ("his right arm behind the desk").
- A defect class that fails on two pages joins the template's Anatomy section, in positive form,
  before the next page runs.

Decide hard cells at script time. A cell is hard when it holds any of these:

- a hand gripping a small prop, or two hands touching (a handshake, a baton pass);
- more than three figures;
- oars, ropes, reins or cables;
- a mirror, a watch or a readable screen;
- an animal standing on a person;
- a carry or a lift (a suitcase carry, a fireman's carry, a figure held off the ground).

For a carry or lift, write the carrier's arm, the grip point, where the carried body hangs and the
side of the carrier it hangs on, and show it from the side: "Mara's right hand grips the back of
Teo's jacket; Teo hangs horizontal at Mara's right hip, face down, like a suitcase."

Write one choice per hard cell into the script:

1. A reference: a hand-pose or prop sheet made with the cast
   ([style-and-cast.md](style-and-cast.md)).
2. A staging that avoids the failure: crop the hand out, show it in silhouette, set the prop on a
   table, show the result instead of the act, cut the figure count.
3. Accept the risk and budget one cell edit.

## Fix through the prompt first

A defect usually traces to one clause. Replace that clause. Do not append a history of corrections.

| Defect                               | Cause in the prompt                    | Replacement that worked                                         |
| ------------------------------------ | -------------------------------------- | --------------------------------------------------------------- |
| Lit lamps after "no fire"            | The light source was never named       | Name the only light and place it. Forbid the others             |
| Built structures in a natural place  | "Doorway" or "alcove" with no material | State the material, say nothing is built, list forbidden items  |
| Rider fused with mount               | Relative position left open            | State order, gap and the rein as one visible line               |
| Piggyback drawn as a shoulder ride   | Legs anchored to the wrong body part   | Anchor at the carrier's hips, "nothing in front of the belly"   |
| Beard or hair changes                | Only one of them described             | Describe hair and facial hair together from the sheet           |
| Crowd missing                        | Only implied                           | Stage it: count, rows, position between named characters        |
| Legs cut off                         | Foreground prop, framing unspecified   | Full-figure camera, feet on the floor, prop at the panel edge   |
| One figure walks against the group   | Direction given for the group only     | Give each figure's direction: chest, face, knees, feet          |
| Costume lost                         | State written once                     | Repeat the costume in the scene block and each panel            |
| Two identical hands                  | Handedness unspecified                 | Left hand on screen left, right on screen right, thumbs inward  |
| Long prop shrinks                    | Length stated in one panel             | State length against the body in every panel it appears         |
| Wrong architecture                   | The reference image itself shows it    | Name what to take from it and what to ignore, or edit the image |
| Extra object                         | A shared block contradicts a panel     | Remove the shared clause                                        |
| Wrong time of day                    | In the plan, absent from the prompt    | A TIME line, repeated in each affected panel                    |
| Text that should go                  | The balloon was a quoted clause        | Delete the quote and write "X says nothing: no balloon"         |
| Absent character appears (seen once) | Named in a shared clause as absent     | Say who is in the scene. Avoid naming the absent one            |
| Hand with no thumb, or gripping air  | The hand action left vague             | Which hand, four fingers round the object, thumb on top         |
| Oar through a seated figure          | Rowing staging left open               | Seats and facing per figure, one oar per side in an oarlock     |
| Watch worn over a glove              | A worn item placed only by its name    | Its place on the body: "bare left wrist, above the glove cuff"  |
| Stairs that land on a roof           | Two places stacked in one clause       | One vantage point, and what the stairs lead to                  |

Before blaming one clause, search the whole prompt for words that contradict the fix. A "night" in
the style paragraph defeats a morning TIME line.

Do not answer every failure with more references or a longer list of prohibitions. When two rewrites
of the clause leave a defect in place, record it as a residual and ship the stronger try.

## Proof pass

Draw every page once at a low-cost quality value before the final pass. Take the value from the
schema: the lowest one that keeps every balloon readable at 100%. Count the levels by rank, `auto`
excluded, and start at the second-lowest (`medium` on a scale from `low` to `max`). On the model
tested the lowest level failed the readability test. Never `auto`.

- In one test, a proof kept the final's panel layout, scene content, balloon placement and every
  printed word. Figure scale, faces and some hand positions changed. The proof cost about a tenth of
  the final and took nearly the same time.
- Read the proofs for words, beats, layout and reading order. Run the lettering check, the cold read
  and the staging classes of the cell inspection on them: an object through a body, a wrong
  direction or impossible architecture on a proof returns on the final.
- Fix what they show in the prompt text: a wrong word, a missing beat, a confusing panel, a hand
  over a label ("her finger stays below the button label").
- The final is a fresh generation from the same prompt and references at the highest quality value.
  Never attach a proof as a reference and never edit one. A seed, where the schema has one,
  reproduces a run only with every other field unchanged, and the quality value changes, so judge
  framing and faces on the finals.
- Sheets and the style round skip the proof: faces and line are what they decide.

## Running pages

1. Write each prompt to a file before sending it. The file is the record of what was asked.
2. Proof the two pages with the most words first, together, and apply the lettering test on them.
   Tune the template.
3. Then submit every other proof at once, up to the team's concurrency limit, with `wait: false`,
   and collect with `jobs_wait`, which takes no timeout. A return of `in_progress` is not a failure:
   call it again with the returned `pending_job_ids`, and never relaunch or cancel a launched job.
   Never review one page while the others wait to be submitted. After the proof fixes, submit all
   finals at once the same way.
4. A 429 with `actionName` and `actionLimit` in `details` means the team's concurrency ceiling. Hold
   that many jobs in flight.
5. After a transport error with no HTTP status, call `jobs_list` before any re-run. The job may have
   landed.
6. Record the job ID right after each `model_run`. Download or file the asset the same hour.
7. Pages that share a failing recipe (a pose, a location) wait until a representative page passes.
8. Keep the reference IDs with each prompt file. A redraw starts from that prompt.

## Size

Choose the size by the deliverable (see [intake.md](intake.md)), in the closest portrait ratio the
schema allows. Read the real size back from the asset with `asset_get`: a model can return less than
requested.

Models often ignore margin instructions. Put captions and balloons inside panel interiors, never on
the page edge, and run the style round at the pages' aspect ratio.
