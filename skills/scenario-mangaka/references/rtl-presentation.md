# Right-to-left presentation

## Page sides

| Page        | Side in a right-to-left book                          |
| ----------- | ----------------------------------------------------- |
| Cover (0)   | Front, bound on the right edge                        |
| 1           | Left-hand page, alone: the inside cover faces it      |
| Even (2, 4) | Right-hand page, read first in its spread             |
| Odd (3, 5)  | Left-hand page, read second; it ends on the turn      |
| Spreads     | 2 and 3, 4 and 5: an even right page, an odd left one |

- Plan by parity in the script: hooks at the bottom left of odd pages, reveals on even pages,
  double-page spreads on an even page and the odd page after it.
- A left-to-right book has the same parity with the sides swapped. Never convert one into the other
  by flipping pages.

## Double-page spreads

- Generate the spread as one wide image (parent rule) with the layout clause written for the whole
  spread: P1 at the top right of the right half.
- Keep faces and lettering off the center fold (parent rule). Lettering reads from the top right of
  the right half across to the left half.
- Split it right half first. The right half is the even page, the lower number:

```bash
magick spread.png -gravity east -crop 50%x100%+0+0 +repage p008.png
magick spread.png -gravity west -crop 50%x100%+0+0 +repage p009.png
```

- A plain `-crop 50%x100%` writes the left half first, as page 0 of its output: renaming those files
  in order swaps the two pages.

## Files, PDF and reader files

- Page files and the manifest stay in reading order, page 1 first (parent rule).
- Print file: the spread as two split pages, with `trim_mm`.
- Screen PDF: a second manifest that keeps each spread as one wide page under the even page's number
  and skips the odd one, with no `trim_mm`, so the spread keeps its own proportions. It is for
  single-page view: in two-page view the wide page shifts every later page to the wrong side.
  `build_book.py check` accepts the gap.
- Build with `build_book.py build --rtl`. It sets the right-to-left reading direction on both PDFs
  (`/Direction /R2L`), so a viewer that honors it lays out two-page view right to left. A viewer
  that ignores it still shows the pages in reading order, which is correct.
- A comic reader app: `build_book.py export --cbz book.cbz --rtl` packs the pages in reading order
  with a `ComicInfo.xml` that says `<Manga>YesAndRightToLeft</Manga>`, so readers that read the
  field open it right to left. Export from the print manifest (split spreads): reader apps pair
  pages themselves.
- Dots can band when a viewer shrinks a page to fit the screen. Read the light PDF at fit-to-screen
  size; when bands show, the screen copy keeps the smoothed light pages and the dots stay in print.
- Print: tell the printer the binding is on the right (parent rule), and send the page count the
  printer's rules allow.

## When a left-to-right edition is required

- Write new page prompts from the same script and sheets, with the panels placed for left-to-right
  reading. Never mirror the right-to-left pages.
- Reveals stay on even pages, now on the left of the spread. Spreads keep their page pair, with the
  left half as the even page.
- Proofread every page again: it is a new set of generations.
