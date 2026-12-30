---
name: scenario-comic-creator
description: "Use when a user wants to make their own comic, manga, BD, graphic novel or illustrated book with Scenario, from an idea, a script, photos or a video clip: a personalized gift, a branded or training comic, an album, a book adapted from a text, or changes to a finished one (reletter, recast, restyle). Keywords: comic book, manga, webtoon, graphic novel, video to comic, image to comic, photo to manga, comic pages, speech balloons, CBZ."
license: MIT
---

# Scenario Comic Creator

## Overview

A comic fails when a late decision breaks early work: a style change after the cast sheets, a
character invented on page 20, lettering proofread only at the end. Lock decisions in order: story,
direction, style, cast, script, pages, review, delivery. The size of the book changes how much is
locked and recorded, never the order. A comic can pass every check and still be stock. Taste is a
phase here, with a gate: [art-direction.md](references/art-direction.md). Every cell gets its own
inspection: [cell-inspection.md](references/cell-inspection.md). A short comic takes under an hour,
held there by gates: [budget-and-gates.md](references/budget-and-gates.md).

Connection and the core loop: `scenario` skill. Identity across pages: `scenario-consistency`.
Reference roles: `scenario-multi-reference`. Exact text: `scenario-text-overlay`. Iteration:
`scenario-refine-loop`. Manga adds `scenario-mangaka`. Storyboards and animatics for film, games or
ads stay in `scenario-storyboards`. If a sibling skill named here is missing from your available
skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Pick the lane

- **Quick**: 1 to 12 pages, one hero, one tale. Gift comics, strips, explainers, a branded story.
  Phases 1 to 8, kept lean.
- **Album**: 13 to 120 pages, recurring cast, chapters, places. Adds a written bible, the cast gate,
  full three-tier review, a manifest and a cover.
- **Book**: over 120 pages, adapted from a text, several sessions. Adds a coverage plan and project
  files.

Start in the smallest lane that fits. Move up when the recurring cast passes four characters or the
work will outlive one session.

## Pick the mode

- **Showpiece**: the reader chose a comic, as with a gift, a fan book or an art book. The art can
  lead.
- **Clear-first**: the reader must understand a message, as with employees, customers, students or a
  board. Plain words and a light page come first, and the art serves them.

Ask who reads it and what they do afterwards. Training, onboarding, safety, compliance, sales,
internal and explainer comics are clear-first. Write the mode in the brief card.

## Intake: one round

Ask every question in one message, each with a default, then run without asking again: story,
reader, length, format, look, cast, language, deliverable, budget and time. A number the user gave
beats every default: a title and a dedication fit inside the pages they asked for. Unattended, take
the defaults, pick where the user would pick (style, likeness) and choose the bolder option, then
log each choice with two reasons in the brief card. Spend is the exception: proceed past the
estimate only when the user gave a ceiling it fits or said to spend; otherwise stop at the brief
card with the number. If the user has no story or no look, propose options instead of asking an open
question. A finished script, images or a video clip each have their own route:
[starting-points.md](references/starting-points.md). A comic from a film asks its choices one at a
time, and its leads are picked before the other sheets are drawn.

## Quick reference

| Phase        | Do                                                                                                 | Gate                        |
| ------------ | -------------------------------------------------------------------------------------------------- | --------------------------- |
| 1. Brief     | Brief card: mode, reader, takeaways, lane, pages, estimate, clock                                  | Mode and reader written     |
| 2. Story     | Story card, short story, bible, story in prose, sense and consistency check, user OK, page scripts | Cold reads pass, user OK    |
| 3. Direction | Look bible: two named influences, hard rules, FORBIDDEN list                                       | Rules are facts about pages |
| 4. Style     | Two or three directions, each staged differently, run at once                                      | Lettering readable at 100%  |
| 5. Cast      | Character sheets, height lineup, place sheets, at once                                             | Faces differ, sizes fixed   |
| 6. Pages     | Proofs at a low-cost quality, then finals, each batch at once                                      | Proofs read, finals drawn   |
| 7. Review    | Every cell inspected by two readers, the cold read, the taste                                      | Every cell has a verdict    |
| 8. Fix       | Masked cell edits; redraw a page when more than a third of its cells fail                          | Edits re-inspected          |
| 9. Deliver   | Manifest, PDF, CBZ or strip, collection, clock log                                                 | PDF read in order           |

## Rules that carry the quality

- Never edit in a chain. Editing an edit melts faces and costumes. Every page and every redraw
  starts from the original sheets and the original prompt. A masked cell repair starts from the
  unedited page and pastes back only its mask.
- Check every page as it lands: the major checks on the whole page
  ([cell-inspection.md](references/cell-inspection.md)), then every cell with `scripts/cells.py`.
  Confirm a defect on the whole panel; acting is not a defect. Two readers, never the prompt. A
  flagged cell gets a masked edit of the defect region, at most two rounds, then a re-roll of the
  cell; a page is redrawn only when more than a third of its cells fail.
- Decide hard cells at script time. A hand gripping a small prop, oars, ropes, crowds, mirrors,
  watches and screens get a reference or a staging that avoids the failure.
- Reference by role: style anchor, identity, costume state, prop, place. The prompt says what each
  image sets and what it never sets. The style anchor sets line, color, paper and lettering, never
  characters or compositions.
- Ask for the whole page, not panels, unless the comic scrolls vertically or will be animated.
- Decide the lettering mode by test, never by assumption (next section).
- Write into each panel its state (costume, injuries, held objects), who is in frame, where each
  figure sits or stands, and where each looks and moves.
- Fix through the prompt. A defect traces to one clause: replace that clause, never append a history
  of corrections.
- Direct before drawing. Name two influences, a material, three hard rules and a FORBIDDEN list. A
  mood or a bare genre label returns stock.
- Name one light source per scene and where its shadows fall. Even light is stock.
- Check the story before showing it. A fresh agent reads the prose cold, and a fact ledger catches
  names, props, time of day and counts that change with no cause
  ([story-and-script.md](references/story-and-script.md)).
- Write dialogue inside each panel beat, after the action and the image, and only for what the
  picture cannot show. Read it aloud, then a fresh dialogue reviewer reads the script cold
  ([dialogue.md](references/dialogue.md)).
- Make every page readable cold: plain sentences, captions only where the picture and balloons
  cannot carry it (one or two a page), names labeled at first appearance in clear-first mode only,
  pages mostly light ([clear-first.md](references/clear-first.md)). Cover the art and read the words
  alone: the story must survive.
- Run the taste review. In showpiece mode aim to ship only distinctive pages, anchor first. In
  clear-first mode a competent page ships when it reads. When the attempt cap runs out below the
  bar, show the best try and ask, or unattended ship the strongest and record the gap.
- Keep a clock. Quick lane: about 60 minutes for six to eight pages. Run independent work at once,
  give each reviewer an evidence pack, check each gate, and take the cuts when one runs late. Never
  answer a late gate with a longer run ([budget-and-gates.md](references/budget-and-gates.md)).
- Use the top-ranked model at the highest quality value its schema offers for the style round,
  sheets and final pages, even when `recommend` suggests a lower tier. Prompts run 600 to 1,000
  words once a template exists.
- Proof before the final. Draw every page once at the lowest quality value that keeps balloons
  readable at 100% (never `auto`), read words, beats and layout, fix the prompt text, then submit
  the same prompt and references at the top value. A final is a fresh generation: never edit a proof
  or attach it as a reference ([page-production.md](references/page-production.md)).
- Cap attempts by lane. Quick: one proof, the final plus one fresh alternative per page, at most
  four top-quality generations per page across the job. Album and Book: up to four fresh tries per
  page until pages pass on the first try, then the first plus one alternative. Later rounds hold
  only pages with a confirmed defect.
- Keep the model validated on the first pages. Switching mid-book shifts the look.

## Lettering mode

Run the two pages with the most printed words, every word in the prompt, and proofread each balloon
at 100%.

- Every word exact: **integrated** lettering for the whole book, one language.
- Any word breaks, several languages ship, or text will be edited later: **overlay**. Generate art
  with empty balloons, then add exact text with `scenario-text-overlay`.

Record the mode in the brief card. Never switch silently.

## After delivery

Sort change requests by tier: words, one panel, pages, the whole book. Each starts from the
manifest, script and sheets, never from an edited page, and ends in a new manifest version
([revisions.md](references/revisions.md)).

## Worked example: a six-page personalized comic from one photo

1. Intake. The user answers: "Ines turns 8, she rides her grandfather's old yellow bicycle every
   Sunday, French, ink and gouache, PDF", and attaches Ines's photo.
2. `recommend` with capability `img2img` and the user's own words: one complete comic page, several
   panels, readable dialogue, several reference sheets. Read `next_step.type`. On `ask_user`, show
   the options (unattended: apply the `proceed` rule and log the options). On `no_match`, stop and
   report `unmet_requirements`, and do not generate. On `proceed`, take `specialty` unless its
   `caveats` or `when_general_better` name this task, else the first ranked entry not marked
   deprecated in its `caveats`, `tradeoff` or `explanation`. Never run an entry flagged
   `requires_plan_upgrade`. `model_schema_get` on the pick for the reference field, its cap and
   array rule, and page sizes. A pick whose schema has no image reference field cannot carry the
   photo or the sheets: take the next entry.
3. With the photo rights confirmed in intake (Ines's parent asks), resize the photo to about 2,000
   px on its long side and upload it with `upload_asset`.
4. Price a representative page payload with `dry_run: true`, using the uploaded asset id as the
   reference: the real size, a prompt of realistic length. Write the brief card with the estimate:
   pages, proofs, sheets, style round and a redraw margin.
5. Story: five loglines cut to one that keeps every fact given (the bicycle, her grandfather,
   Sundays), six beats, the story in prose. A cold reader and the fact ledger pass it, and the user
   confirms it. Then six page scripts in her grandfather's voice with the exact French words,
   accents included, each line inside its panel beat. Read them aloud, cover the art, run the
   dialogue reviewer. Write the look bible: one light source per scene, a four-color palette, a
   refuse list, a camera plan.
6. Style round on the page with the most words. Draw the hero from a written description, not the
   photo. Three directions from the style library, each with two named influences and hard rules and
   its own staging of the same beat, run at once with a plain-prompt stock twin of the same page.
   Show them side by side and run the taste review. The user picks one (unattended: pick and log two
   reasons). Record its asset IDs as the style anchor.
7. Cast: settle outfit details first (coat, scarf, helmet, the bicycle's colors). Redesign Ines from
   her photo's signature traits, written as words, in the chosen style; the photo stays out of the
   request. Then her grandfather. The user approves the likeness (unattended: check each trait
   against the photo and log it). Pages use the sheet, not the photo.
8. Proof the two densest pages together at a middle quality value and apply the lettering test. Then
   submit all the other proofs with `wait: false` and collect them with `jobs_wait`. Stop launching
   at the first 429. On `parallel-custom-jobs` the refused run created no job: keep at most
   `actionLimit` jobs in flight, launching it and the rest only as `jobs_wait` retires jobs (with
   none in flight at the refusal, report the items not launched and stop). Other classes follow the
   `scenario` skill, never a re-submit inside `remainingSeconds`. A return of `in_progress` is not a
   failure: call it again with the returned `pending_job_ids`, and never relaunch or cancel. Read
   the proofs, fix the prompt text, then submit every final the same way at the top quality value
   from the same prompts and references.
9. One review pass, run at once: `scripts/cells.py` crops every panel, the inspector and a second
   reader fill each page's `cell_report.json`, the taste review reads the contact sheet, and a cold
   reader reads the pages in order. Each flagged cell gets a masked edit pasted back with
   `cells.py paste`, then a second inspection. A page with more than a third of its cells failing is
   redrawn once from the guilty clause; `jobs_wait` on each job before comparing.
10. Build the manifest, then the lossless PDF, a light PDF to send and a contact sheet with
    `scripts/build_book.py build`, and a CBZ with `export` when asked. Read the contact sheet in
    order. Report where the files and the collection are.

## Read next

- [intake.md](references/intake.md): the questions, photos, formats, estimate, brief card.
- [starting-points.md](references/starting-points.md): from a finished script, an image set or a
  video clip.
- [clear-first.md](references/clear-first.md): comics a reader must understand.
- [budget-and-gates.md](references/budget-and-gates.md): the clock, attempt budget, gates, cuts.
- [story-and-script.md](references/story-and-script.md): story card, short story, page craft, the
  story checks, page script format.
- [art-direction.md](references/art-direction.md): direction, look bible, camera, acting, taste
  review.
- [style-menu.md](references/style-menu.md): named style presets, the side-by-side preview.
- [style-library.md](references/style-library.md): paste-ready directions that name artists.
- [transformations.md](references/transformations.md): plain versus directed prompts.
- [style-and-cast.md](references/style-and-cast.md): style round, sheets, cast gate, places, props,
  state ledger.
- [dialogue.md](references/dialogue.md): speech rules, voice cards, jokes, balloon order, the
  dialogue reviewer.
- [page-production.md](references/page-production.md): lettering test, prompt anatomy, hard cells,
  defect-to-clause table.
- [cell-inspection.md](references/cell-inspection.md): defect classes, the inspector instruction,
  `cell_report.json`, the fix ladder. The cell cropper and mask tool is
  [scripts/cells.py](scripts/cells.py), run by an agent.
- [review-and-fix.md](references/review-and-fix.md): tiers, mechanism checks, redraws, fix rounds.
- [assembly-and-delivery.md](references/assembly-and-delivery.md): manifest, covers, PDF, CBZ,
  strip, languages. The builder is [scripts/build_book.py](scripts/build_book.py), run by an agent.
- [revisions.md](references/revisions.md): change requests after delivery, by tier.
- [book-scale.md](references/book-scale.md): the Book lane.
- [personalized-and-branded.md](references/personalized-and-branded.md): gift comics and company
  comics.

## Common mistakes

- Writing "same character as before": runs have no memory. Attach the sheet every time.
- Attaching the photo to sheets or pages: every style returns the same realistic face. Redesign from
  its traits.
- Adding a sheet to fix one page: the style drifts everywhere. Fix the clause.
- Skipping the cast gate: unnamed recurring figures get treated as extras and change page to page.
- Reviewing a page alone: check the previous and next page for state and place.
- Keeping printable words only in the prompt: keep them in the script file and paste them unchanged
  into every redraw.
- Judging the page at reading size: hand and contact defects only show in a cell crop.
