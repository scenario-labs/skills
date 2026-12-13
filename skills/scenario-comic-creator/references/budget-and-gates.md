# Clock, budget and gates

A short comic is under an hour of work. It becomes three hours through sequential review rounds, a
fourth try chasing a verdict, reviewers that explore every file, and a stalled step nobody checks.
The gates below keep a short comic short. Every number is an authoring-time measurement or default,
and a number the user gave wins.

## Where the time goes

Measured on one 8-page comic, made twice with the same model:

| Share of the run                 | Without the caps | With the caps |
| -------------------------------- | ---------------- | ------------- |
| Total                            | 199 min          | 43 min        |
| Waiting on reviewers             | 53 min           | about 1 min   |
| A stalled step nobody noticed    | 27 min           | none          |
| Image generation                 | 21 min           | 13 min        |
| The agent's own reasoning, prose | 78 min           | 26 min        |

- One page image at the top quality takes about 70 to 100 seconds. Pages submitted together finish
  together, so eight pages cost about one image's time plus the launch spacing.
- Lower quality values take nearly the same time and cost far less. In one test the lowest value was
  about 20% faster and cost about a seventeenth of the top value. The middle value cost about a
  tenth.
- With the caps, the agent's own writing is the largest share. Shorter prompts for proofs and fewer
  rewrites are the next saving.

## Defaults for the Quick lane

| Item        | Default                                                                                                                  |
| ----------- | ------------------------------------------------------------------------------------------------------------------------ |
| Wall clock  | About 60 minutes for 6 to 8 pages, plus about 4 minutes per page after                                                   |
| Hard stop   | 1.5 times the target, then ship what exists and list the gaps                                                            |
| Generations | At most 4 top-quality images per page across the job, sheets and style round included                                    |
| Style round | 3 directions (2 in clear-first mode), one image each, run at once                                                        |
| Sheets      | All at once, one try each, one redo for a sheet that fails its gate                                                      |
| Pages       | One proof per page, then one final; one fresh alternative for a flagged page                                             |
| Review      | One pass over all pages, one fix round                                                                                   |
| Cells       | One inspector call per page (up to 10 cells), a second opinion per hand or contact zoom, one image per call, in parallel |
| Cell fixes  | Up to 2 masked edits per flagged cell, all cells at once; past a third, redraw the page                                  |

Album and Book lanes take the maturing-template caps in [review-and-fix.md](review-and-fix.md) and
add a gate per chapter.

## Start the clock

Write the start time in the brief card and keep a short log: gate, time, elapsed, result. Print the
elapsed time at every gate. Tell the user the expected duration with the estimate.

## Run independent work at once

- The style directions run together.
- All character sheets run together.
- All proofs run together, then all finals, up to the team's concurrency limit. Never review page 1
  while pages 2 to 8 wait to be submitted.
- The reviewers of one pass run together, plus one cold reader for the sequence.
- Check a delegated agent or a background step that has been silent for about ten minutes before
  waiting longer. A crashed one looks the same as a slow one.

## Reviewers

- Write each reviewer's brief and evidence to files before it starts: the page at reading size,
  three or four crops you cut (faces, hands, balloons), the look bible and the questions. The
  reviewer reads only those files.
- A reviewer that explores the project folder took 3 to 6 minutes and about 80 file reads. One with
  an evidence pack took about one minute.
- For 6 to 8 pages, about twenty runs of about a minute each, most of them at once:
  - one reviewer for the style round and one dialogue reviewer on the script;
  - one cell inspector pass per page and one second-opinion call per hand or contact zoom;
  - a taste review on the contact sheet;
  - two cold reads, the script's words and then the pages.
- A masked cell edit took about one minute on the precise editor and nearly two on the general one,
  at authoring time. Ten of them at once cost about two minutes of clock.

- When the run cannot start a helper agent, a different model takes each reader role (`recommend`
  with `capability="img2txt"`), and the review record says the reads were not independent.

## Gates

Each gate has a pass condition, a time box and a fallback. A gate that fails takes its fallback
once, then the run moves on and logs the gap.

| Gate     | Elapsed | Passes when                                                     | If it fails                                   |
| -------- | ------- | --------------------------------------------------------------- | --------------------------------------------- |
| Brief    | 5 min   | Brief card holds mode, reader, takeaways, lane, pages, estimate | Take the defaults and log them                |
| Script   | 13 min  | Script check, cover tests and the dialogue reviewer pass        | One rewrite of flagged lines, then go on      |
| Style    | 18 min  | One direction chosen, anchor page lettering readable at 100%    | Rewrite the direction once, keep the stronger |
| Cast     | 23 min  | Sheets exist, faces differ, costumes read at thumbnail size     | Keep the better sheet and log it              |
| Proofs   | 31 min  | Every page proofed; words exact, no staging defect in any cell  | Fix the clauses once, then go on              |
| Finals   | 38 min  | Every page drawn at the top quality from the corrected prompts  | Submit the late pages now, inspect the rest   |
| Cells    | 45 min  | Every cell has a verdict from two readers in `cell_report.json` | Second opinion on hands and contacts only     |
| Review   | 45 min  | Taste on the contact sheet and the cold read, run with Cells    | Skip the taste detail, keep the cold read     |
| Fix      | 54 min  | Cell edits re-inspected, flagged pages redrawn or reverted      | Ship the strongest with a residual list       |
| Delivery | 60 min  | PDF opens, pages read in order, paths and clock log reported    | Never skipped                                 |

Elapsed times fit 6 to 8 pages. Cells and Review run at the same time.

## When a gate runs late

A gate more than a third over its box triggers the cuts, in this order:

1. The stock twin and per-page taste rounds.
2. The alternative try for pages that already read well.
3. Cover, dedication and other extras.
4. The fix round, narrowed to pages the cold read could not follow or that show a wrong character.

Never cut the lettering proofread, the cell inspection, the cold read or the reading of the finished
PDF.

## Under a spend ceiling

When the user's ceiling cannot hold the full plan at the top quality, cut in this order, only as far
as the plan needs to fit, and log each cut in the brief card. When the user asked to see options,
keep three style directions and move that cut to the end.

1. The stock twin.
2. The third style direction.
3. The style round's quality (one step below the top).
4. The alternative try per page.
5. The second style direction: the style round runs one direction, and its page is the anchor.
6. The place sheet of a place seen on one page only.
7. The height lineup and hand or prop pose sheets: write the heights and grips into the page prompts
   instead.

A place on two or more pages keeps its sheet: cut the second style direction before it.

A cap on the number of generations cuts in the same order. Every image the model returns counts,
masked edits included; text-only critic runs and local composites do not. Several defect regions on
one page can share one masked edit when the mask covers them all. Keep one fix generation per page
in the plan: after style, sheets, proofs and finals, a cap with nothing left cannot honor a
`regenerate`. When the cap is spent, cells still failing take the verdict `accepted` with the
residual in `final`, and the delivery lists them. A cell a reader marked `regenerate` keeps that in
`final` ("regenerate, unaffordable") with its `major` severity. The delivery offers the page redraw
when `check` says so, otherwise the cell re-roll, at its `dry_run` price. A body or object through a
solid, a wrong panel count, or a place that changes between panels is never accepted: drop the
alternative try, a minor cell's fix or the second style direction to pay for its redraw. When
nothing unspent is left to drop, stop before delivery: keep the defect unaccepted and report the
page and its redraw price. Lettering is the other exception: a final under the size floor is
relettered in overlay, which costs no generation, and never ships as it is.

Never lower the quality of the sheets or the final pages. Masked and crop edits run one step below
the top value; price them with `dry_run`, since a small crop at the top value can cost nearly a full
page. Put re-inspection, the cold read and one redraw per page in the estimate. When the review
calls for more redraws than the ceiling holds, redraw in this order: a wrong layout (an empty, extra
or missing panel), wrong staging (gaze, path, who is in frame, a carry), then anatomy (hands,
limbs). The rest ship with their residuals listed, and the delivery offers each redraw with its
`dry_run` price.

## Why each cap exists

- A style round of five directions on two pages is ten images and one long wait. Three images on one
  page tell the same story.
- A review round per page in sequence is one round per page of waiting. One pass in parallel gives
  the same findings.
- A fourth try rarely beats the second. When the second fails the same way, the clause is wrong:
  rewrite it ([page-production.md](page-production.md)) instead of drawing again.
- A verdict chase has no end. The cap exits in [review-and-fix.md](review-and-fix.md) end it.
- A proof finds a wrong word, a missing beat or a confusing panel at a fraction of the price of a
  final. A final redrawn for those reasons pays the top price twice.

## Close the log

The final report lists each gate with its elapsed time, the deliverable paths and the known gaps.
