# Revisions: changes the user asks for after delivery

A delivered book is a manifest, a script, sheets and page prompts. Every change goes through the
cheapest tool that can make it, and starts from those files, never from an edited page. List the
changes the user wants, sort them by tier, price the expensive tiers with `dry_run`, and confirm
once.

| Change                       | Tier | Mechanism                                         |
| ---------------------------- | ---- | ------------------------------------------------- |
| Rewrite a balloon or caption | 0    | Overlay: reletter only. Integrated: masked edit   |
| Change a language            | 0    | Overlay: a new lettering pass                     |
| Repair one panel             | 1    | Masked edit on the accepted page (fix ladder)     |
| Reframe one panel            | 2    | Page redraw with that panel's clause replaced     |
| Swap one character's look    | 2    | New sheet, then each page the character is on     |
| Reorder, add or cut pages    | 2    | Script first, new pages through proof and final   |
| Recast every character       | 3    | New sheets, every page fresh from the same script |
| Restyle the whole book       | 3    | Style round, sheets, every page fresh             |
| Change the format            | 3    | New layouts from the same script (webtoon, posts) |

Tier 0 in overlay mode costs no generation; in integrated mode it costs one masked edit per changed
balloon, or per page for a new language, and the estimate counts them before the user confirms. Tier
1 costs one edit per panel, tier 2 one page per affected page, tier 3 a new book minus the writing.

## Tier 0: words

- Overlay mode: edit the script file, then run the lettering pass again on that page
  (`scenario-text-overlay`). Proofread the balloon at 100%.
- Integrated mode: a masked edit of the balloon only, with the exact new words and the size clause
  in the instruction ([cell-inspection.md](cell-inspection.md), fix ladder). Measure its capitals
  and crop the balloon's edge: letters under the floor, or old strokes or a tint left at the mask's
  edge, fail it. Past two balloons on one page, a new line a third longer, or a failed edit, switch
  to overlay: blank the balloons as [page-production.md](page-production.md) says, then letter them,
  the whole book in one face.
- A new language on an integrated book: blank every balloon once and letter in overlay. Never
  regenerate pages to change words.

## Tier 1 and 2: panels and pages

- A panel repair takes the fix ladder from the accepted page. A second change to the same panel
  starts from the accepted page again, never from the first edit.
- A reframe is a new page: the original prompt with the panel clause replaced, the same sheets and
  style anchor, proof then final. Review the page with its neighbors for state and place.
- A swapped look: settle the new outfit or face in words, draw the new sheet in the book's style,
  and pass the cast gate. Then find every page the character is on in the state ledger. One or two
  panels: masked edits with the new sheet attached. More: page redraws.
- New or moved pages: change the script, then check the turns. In a manga, reveals stay on even
  pages and spreads on an even page (`scenario-mangaka`). Renumber the manifest.

## Tier 3: recast, restyle, reformat

- Recast keeps the script, the layouts and the style anchor. Each role gets a new sheet from the
  user's photo or description. Every page is a fresh generation: never swap faces on finished pages.
- Restyle keeps the script and the cast descriptions. Run the style round again on the densest page,
  redraw the sheets in the new style, then every page. Black-and-white manga to color manga changes
  the look bible's tone and palette rules ([art-direction.md](art-direction.md),
  `scenario-mangaka`).
- Pages to a vertical webtoon: one panel per generation, restaged for a phone screen, stacked at
  assembly. Cropping finished pages into a strip leaves gutters and tiers that read wrong scrolled.
- Recast and restyle only the user's own book or a story they hold rights to.

## After each round

1. Write a new manifest version (`manifest-v2.json`). Keep every file of the previous version.
2. Hash, check, and rebuild the PDFs and every export the user had (`build_book.py build`, then
   `export`).
3. Review the changed pages and their neighbors, and cold-read the book again after tier 2 or 3.
4. Add the round to the brief card: what changed, which pages, what it cost.
