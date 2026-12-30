# Assembly and delivery

## Manifest first

One ordered file names the accepted asset of every page: page number, asset ID, local file, sha256.
Number the cover 0 and the back cover one past the last page. Download each accepted page with
`asset_download` (format `png`) and `curl -L`, and name the files by page number. Every export
derives from it: the reading PDF, the print file, the page folder, the collection. Rejected attempts
stay filed and are excluded from the manifest.

A download link expires, and `curl -L` then saves the error message under the page's `.png` name.
List the pages in the manifest and run `build_book.py check` right after downloading, with Pillow as
in the Reading PDF commands: it refuses a file that is not an image. Call `asset_download` again for
that page.

## Pages around the story

- **Cover**: generate it as its own page after the style and cast are approved. Title text follows
  the lettering mode: integrated if the test passed, otherwise an overlay card.
- **Front matter**: title page, dedication, a cast page if the story has many characters.
- **Back cover**: a short blurb and a quiet image.
- **Page count**: printers have rules. Many need an even count, and stapled booklets need multiples
  of 4. Ask for the printer's spec before fixing the total.

## Trim, margins and spreads

- Keep lettering inside the safe margin written into the prompts.
- For bleed, extend art past the trim with `scenario-image-editing` (expand) or crop with margin to
  spare.
- A two-page spread is generated as one wide image and split at assembly. Keep faces and lettering
  away from the center fold.
- Folio numbers are typeset at assembly, never drawn by the model.

## Reading PDF

- Keep a lossless PDF as the archive. Re-encoding a page into JPEG inside it changes pixels the
  review accepted. At 3,500 px a page, six pages weighed 120 MB.
- Send the light PDF (`--light-pdf`): downsized JPEG pages, labeled as a proof copy. On flat color
  art it can weigh more than the archive: compare the two sizes, then lower `--light-max-edge`
  (default 2000 px) or `--light-quality` (default 88), or send the archive.
- A black-and-white book embeds as gray (`--grayscale`), a third of the size.
- Set the PDF page size to the trim size. With no trim, both PDFs use the art's own proportions at
  `--dpi` (default 300), so the archive and the light copy have the same page size.
- Right-to-left books: files stay in reading order. Tell the printer the binding is on the right.
- [scripts/build_book.py](../scripts/build_book.py) builds the PDFs from a manifest, writes a
  contact sheet, fills and checks page hashes, and builds a labeled contact sheet from any images
  (the style round). An agent runs it:
  `uv run --with img2pdf==0.6.3 --with pillow==13.0.0 python3 scripts/build_book.py --help`.
  `scripts/cells.py` needs Pillow only:
  `uv run --with pillow==13.0.0 python3 scripts/cells.py --help`.
- The manifest is a JSON file. `trim_mm` is optional, `sha256` is filled by
  `build_book.py hash --write`, and page numbers run in order (0 is allowed for a cover). Keep the
  pages in the manifest's folder or below it: the script refuses any other path. `check`, `build`
  and `export` also refuse a file that is not an image; `hash` does not open the images. Leave
  `sha256` out until `hash --write` fills it:

  ```json
  {
    "title": "The Shortcut",
    "trim_mm": [170, 240],
    "pages": [{ "page": 1, "file": "pages/001.png", "asset_id": "asset_..." }]
  }
  ```

- Fill the hashes, then build both PDFs and the contact sheet:

  ```bash
  uv run --with img2pdf==0.6.3 --with pillow==13.0.0 python3 scripts/build_book.py \
    hash book/manifest.json --write
  uv run --with img2pdf==0.6.3 --with pillow==13.0.0 python3 scripts/build_book.py \
    build book/manifest.json --pdf out/book.pdf --light-pdf out/book-light.pdf \
    --contact-sheet out/pages.png
  ```

- Open the finished PDF page by page, or read a contact sheet, in order. A complete manifest is not
  proof the PDF is right.

## Several languages

- Use overlay mode. Art stays fixed, and each language is a lettering pass.
- Integrated mode needs a fresh generation per language, and the layout drifts. Re-review every
  page's lettering and anatomy.
- A reader fluent in the language proofreads every balloon.
- Page order follows the edition, not the language: a translated manga still reads right to left.

| Language             | Text in balloons          | Watch for                                  |
| -------------------- | ------------------------- | ------------------------------------------ |
| English              | Horizontal                | Crossbar I only for the pronoun I          |
| Japanese             | Vertical in tall balloons | No spaces; rare kanji get furigana         |
| Korean               | Horizontal, word spaces   | Webtoons scroll; pages read left to right  |
| Chinese, traditional | Often vertical in manga   | Match the edition's direction              |
| Chinese, simplified  | Mostly horizontal         | Match the edition's direction              |
| French               | Horizontal                | Space before ! ? : ; and around guillemets |
| Spanish              | Horizontal                | Opening ¡ and ¿ marks                      |
| German               | Horizontal                | Long compounds; ß in caps is SS or ẞ       |
| Italian, Portuguese  | Horizontal                | Accents on capitals                        |

- Text runs longer than English in most European languages: plan about a fifth more in French,
  Spanish, Italian and Portuguese, and about a third more in German. Size balloons for the longest
  edition, or shorten the line with the translator, never the font below the book's minimum.
- Horizontal text in a balloon drawn for vertical Japanese needs more, shorter lines. Hyphenate
  rather than shrink.
- Use one font family per script for the whole book, with every glyph the language needs. Test
  accents and CJK glyphs on the densest page before lettering the book.

## Web, reader and platform files

`scripts/build_book.py export` writes them from the accepted manifest, after `check` passes:

```bash
uv run --with img2pdf==0.6.3 --with pillow==13.0.0 python3 scripts/build_book.py \
  export book/manifest.json --cbz out/book.cbz \
  --png-dir out/png --webtoon-dir out/strip --slice-width 800 --slice-height 1280
```

- **CBZ**: the page files unchanged, in reading order and named by page number like the PNGs, with a
  `ComicInfo.xml` (title, page count, language, cover), plus the manifest keys `series`, `number`,
  `summary`, `writer` and `language`: put a license credit in `writer` and `summary`. Comic reader
  apps open it as a book. Add `--rtl` for a manga: it writes `<Manga>YesAndRightToLeft</Manga>`.
- **PNG**: one file per page, `000.png` for the cover, for social posts and platform uploads.
- **Vertical strip**: every page at one width, stacked, then cut into slices no taller than
  `--slice-height`. Each cut moves up to the nearest blank row (a gutter) within about a third of
  the slice, so faces are not cut in half. The 800 by 1280 default is one platform's upload limit at
  authoring time: check the platform's own page before uploading.
- A vertical-scroll comic is one panel per generation, stacked at assembly. Slicing a page-format
  book into a strip keeps its tiers: offer it as a preview, not as a webtoon edition
  ([revisions.md](revisions.md)).
- `build --rtl` marks both PDFs right to left (`/Direction /R2L`), so two-page view opens as a
  manga.
- Output folders must be new or empty; the script refuses to write over an input.

## Filing in Scenario

- Quick lane: one collection for the book is enough.
- Album and Book: one collection per chapter for accepted pages, one for the reference sheets, one
  for the full history of attempts.
- Name assets `Page 007 - asset_ID`. Tag by chapter, character, place and status.
- Use `collection_create`, `collection_add_assets` and `asset_add_tags` through the tool catalog
  (`scenario_tools_search` finds their schemas).
- Read the collection membership back after adding. Search can lag new uploads.

## Delivery check

1. Every exported page's asset ID and hash match the manifest.
2. The PDF page count matches.
3. The user opens the PDF and reads a few pages at full size.
4. Report where each deliverable is: the PDF, the reader and platform files, the page folder, the
   collection. State which pages carry known residual findings, and add the clock log with the
   elapsed time at each gate.
