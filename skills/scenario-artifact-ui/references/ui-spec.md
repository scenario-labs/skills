# UI spec: the numbers to match

Measured on app.scenario.com in December 2026, in a window 1440 px wide. Values are CSS px. The live
app wins: re-measure a value that looks off before sending it in a change request.

## Frame

| Part           | Value                                                           |
| -------------- | --------------------------------------------------------------- |
| Left panel     | 375 px wide, `#1a1a1a`, 1 px `#343434` line on its right        |
| Workspace      | from 375 px to the right edge, `#121212`, 32 px padding         |
| Panel head     | 64 px tall, 1 px `#343434` line under it                        |
| Head text      | one line, 14 px `#b3b3b3`, vertically centered, no tool name    |
| Tab row        | 64 px tall, 1 px `#333333` line on the same y as the panel head |
| Tabs           | 14 px weight 500, first tab 32 px into the workspace            |
| Open tab       | `#ffffff`, 2 px `#ffffff` line on the row's bottom edge         |
| Other tabs     | `#737373`                                                       |
| Count badge    | about 25 x 22 px, `#262626`, 12 px `#b3b3b3`, corners 6 px      |
| Panel switches | icons at the right end of the tab row, 32 px from the edge      |
| Help corner    | nothing of the tool in the bottom right 80 x 80 px              |

- The app draws its own help bubble over the bottom right corner, outside the Artifact. Never add a
  help button of the tool's own there.
- Counts go on History and Project tabs, not on the first tab.

## Step cards

| Part         | Value                                                              |
| ------------ | ------------------------------------------------------------------ |
| Card         | 326 px wide, 24 px from the panel's edges, corners 8 px            |
| Card border  | 1 px `#333333`, background `#1a1a1a`                               |
| Card spacing | first card 16 px under the panel head, 16 px between cards         |
| Header       | 52 px tall, the whole header is a button with `aria-expanded`      |
| Number       | plain `#0088cc` text, then " · ", no circle and no badge           |
| Name         | 14 px weight 500, `#ffffff` when open, `#b3b3b3` when closed       |
| Summary      | 12 px `#737373`: a value, "Optional", or nothing when empty        |
| Done mark    | a `#0088cc` check, about 12 x 9 px                                 |
| Chevron      | down when closed, up when open                                     |
| Body         | 16 px padding                                                      |
| Field        | 36 px tall, `#262626`, corners 8 px                                |
| Hint         | 12 px `#737373`                                                    |
| Drop zone    | 96 px tall, `#262626`, 1 px dashed `#333333`, text 12 px `#b3b3b3` |
| Library pick | "Select from Library", full width, 28 px tall, 8 px under the zone |

- Clicking a closed header opens that card and closes the other. Clicking the open one closes it, so
  every card can be closed.
- Closing a card never changes the current step, its summary or the main button.

## Panel foot

Pinned to the bottom of the left panel.

| Part         | Value                                                             |
| ------------ | ----------------------------------------------------------------- |
| Note         | full width, `#002233`, corners 8 px, padding 8 px 12 px           |
| Note text    | 12 px `#ffffff`, one line, an (i) icon in `#0088cc`               |
| Error note   | the same box in a dark red, text `#ffe7e3`, up to two lines       |
| Note gap     | 8 px above the main button                                        |
| Elapsed line | "0:02 elapsed", 12 px `#737373`, just above the button            |
| Main button  | 326 x 48 px, corners 8 px, `#0088cc`, 32 px above the bottom      |
| Button label | 16 px weight 600 `#ffffff`, then " · 24 CU" in weight 400         |
| Disabled     | the same label at about 40% opacity                               |
| Running      | the action's verb and a spinner, looking disabled                 |
| Saved line   | "Every result is saved to this project.", 12 px `#737373`         |
| Step flow    | Back 48 x 48 px secondary, 8 px, then the main button 270 x 48 px |

## Workspace

| Part            | Value                                                         |
| --------------- | ------------------------------------------------------------- |
| Heading         | 16 px weight 600 `#ffffff`                                    |
| Caption         | 13 px `#737373`, 4 px under the heading, 16 px before content |
| Result card     | about 327 px wide, picture whole on a `#202020` tile          |
| Card caption    | title 14 px weight 500 `#ffffff`, line 12 px `#b3b3b3`        |
| Compare         | two media side by side, 8 px apart, both whole, corners 8 px  |
| Media label     | 12 px `#ffffff` on a `#000000` tag at 60% opacity             |
| Play controls   | centered 12 px under the media, 36 px tall                    |
| Thumbnails      | 80 x 80 px, corners 8 px, selected with a 2 px `#0088cc` line |
| Empty state     | outline icon 32 px `#737373`, title 14 px, sentence 12 px     |
| Running pane    | spinner, elapsed time 12 px `#b3b3b3`                         |
| Earlier results | a fold with a count badge and a chevron                       |

## Dialogs

| Part           | Value                                                          |
| -------------- | -------------------------------------------------------------- |
| Library picker | about 1040 x 750 px, centered over a dark scrim, `#1a1a1a`     |
| Picker corners | 12 px                                                          |
| Picker title   | 20 px weight 600                                               |
| Picker tiles   | square, 8 px apart, picture whole on `#202020`                 |
| Picker footer  | Load More, a count, Cancel secondary and Select primary, 36 px |
| Result detail  | full window, top bar 56 px `#1a1a1a`, picture whole on black   |
| Detail actions | Close, Download, Use as Reference, Reload Parameters           |
| Info panel     | 320 px `#1a1a1a`, labels 12 px `#737373`, values 14 px white   |
| Help dialog    | title 20 px weight 600, cards with 16 px titles, 24 px padding |

- The result detail has previous and next buttons, and the arrow keys move between results. Esc
  closes it.
- A viewer or a compare is sized to the window: never cropped, never scrolled.

## Type

| Use                         | Size     | Weight |
| --------------------------- | -------- | ------ |
| Workspace heading           | 16 px    | 600    |
| Dialog title                | 20 px    | 600    |
| Dialog card title           | 16 px    | 600    |
| Main button                 | 16 px    | 600    |
| Step name, tab, label, head | 14 px    | 500    |
| Body                        | 14 px    | 400    |
| Caption, hint               | 12 to 13 | 400    |

- Poppins only, with a real font file for each weight in use. Without the 600 file the main button's
  bold is faked and looks heavier. Check with `document.fonts`.
- No weight above 600. No text under 12 px.
- One-line text has a line height of 1.4 or more.

## Spacing

- 16 px between field blocks.
- 8 px from a label to its control, and from a control to its hint.
- 24 px between zones, and as dialog padding.
- At least 8 px around every note.
- Control heights: 28, 36, 48 or 52 px.

## Color

| Token             | Value     |
| ----------------- | --------- |
| Workspace         | `#121212` |
| Panel, cards      | `#1a1a1a` |
| Tiles             | `#202020` |
| Fields, secondary | `#262626` |
| Lines             | `#333333` |
| Text              | `#ffffff` |
| Secondary text    | `#b3b3b3` |
| Hints             | `#737373` |
| Blue              | `#0088cc` |
| Blue, hover       | `#0099e6` |
| Blue, selected    | `#002233` |

- One blue. Status colors appear only inside notes.
- No gradients, decorative shapes or new colors outside the artwork.

## Icons

- One icon style: line icons, stroke 1.75, one color.
- An icon-only button carries a tooltip and an `aria-label`.
- No emoji in a heading or a button.
