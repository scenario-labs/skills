# Messages for the builder

Templates for the messages sent to the agent that builds the Artifact. Paste them as written, and
fill the braces.

## Build prompt

```
Build "{Tool Name}": a tool to {what it does, one sentence}.

{Input}: upload a file or pick one from my project's assets. {Optional input or setting.}

1. {Step, named by my verb}: {model, exact catalog name} {does what}. {How results show.}
2. {Step}: ...
{N}. {Last step}: {model} renders {the result} at {size} from {inputs}. Other options: {model B}
   and {model C}.

Save {the result, the intermediate files, the prompt used} to my project.

Layout: left panel with {cards or numbered steps} and one main button ({labels}) with its price.
{Middle}. {Right}. {Bottom}.
```

- Confirm each model name against the catalog before sending: names change every few weeks.
- Never write a price. Ask for the price from a dry run.
- Put example images in the project first. A local file does not travel with a message.

## Look block

Send it as its own stage, under the tool's description. It stays under 1,500 characters.

```
Match the Scenario app (CSS px):
- Panel 375, #1a1a1a, 1 px #343434 line right. Workspace #121212, padding 32.
- Panel head and tab row both 64 tall, bottom lines on the same y. Head: one line saying what the
  tool does, 14 #b3b3b3, no tool name.
- Step cards 326 wide, 24 from the panel edges, 16 apart, corners 8, 1 px #333333 border, 16
  inside. Header 52: number in plain #0088cc text, " · ", name 14 weight 500 (#ffffff open, #b3b3b3
  closed); right: summary 12 #737373, a #0088cc check when done, a chevron.
- Spacing 16 between field blocks, 8 label to control, 8 control to hint, 24 between zones.
- Workspace headings 16 weight 600 #ffffff, caption 13 #737373 4 below. Body 14.
- Drop zone 96 tall, #262626, 1 px dashed #333333; Select from Library 28 tall, 8 under it.
- Foot pinned: note #002233 with an (i) icon on its own full-width line, padding 8 12, 12 white, 8
  above the main button 326 x 48, label 16 weight 600, price " · N CU" weight 400.
- One blue (#0088cc) button per screen, the main action. Secondary #262626, 36 tall.
- Tabs 14 weight 500, open #ffffff with a 2 px white line, others #737373.
- Media whole (contain), never cropped.
- Poppins, a real file per weight (400, 500, 600). Corners 6, 8, 12. Dropdowns: appearance none,
  SVG chevron at right 14px center, 38 right padding.
- Keep the bottom right 80 x 80 free.
```

## Behavior block

The next stage.

```
Behavior rules:
1. Steps named by my verb, once. Merge two steps that feel the same. One word, one meaning.
2. Fewer words: no description under options, labels or buttons; help in one small (i) tooltip. A
   few short options are a dropdown with an icon each; its list opens right under the field, inside
   the window; nothing picked shows "None". Hidden tooltips take no room.
3. Clicking the header of any open step card or fold closes it.
4. Every state designed: empty (drop zone, Select from Library, one sentence on what to do first),
   loading (loader centered over the dimmed content, elapsed timer, no invented percentage), done
   (the asset shown at once), error (plain words in the note within 10 s, the button ready again).
5. No call with a price before I press a button, and that button shows the price from a dry run.
6. Nothing destructive: "Remove from Viewer", never "Delete". Start Over as an icon with a tooltip.
7. Every result saved to my project, and a short line under the main button says so. Keep the
   tool's own state in the project, not in browser storage.
8. Keep few calls in flight at once, and never save a failed lookup as a result.
```

## Change request

One change per message.

```
{Improve / Change} the {part} ({where it shows}). Today {what is wrong}. Goal:

1. {detail, with the measured number}
2. {detail}

Keep everything else as it is.
```

Example:

```
Two changes to the result viewer:

1. Make it cover the whole page with a 12 px margin, not just the middle area, so the picture is as
   large as the window allows. The whole picture, never cropped, never scrolled.
2. While the two pictures load, show a small spinner and reveal them together once both have loaded.

Keep everything else as it is.
```

## Working with the builder

- Short numbered stages, under 2,000 characters, one topic each. One stage per message when work
  stalls.
- Check the text in the box against the file before sending.
- Restyling a tool: ask the builder to list the tool's files first. Keep its logic files unchanged
  and say so in the message.
- Simplifying a tool: list for the user what folds, what becomes a dropdown and what merges, before
  anything is sent. No feature is removed.
- A big tool may stop partway and ask to continue. Answer with the order: behavior tests first, then
  the look, then publish.
- A stalled turn: "Publish the current state now and report in 2 lines."
- The builder can lose its workspace between conversations. Re-send the rule, not only the change.
- Each change publishes a new version. Look at the version menu before every round: it says what
  viewers see, the latest version or a pinned one.

## Before it is shared

- [ ] Someone who has never seen it knows what to do first, in an empty project.
- [ ] One main button with its price, disabled with a reason while an input is missing.
- [ ] Every step tried with real art. A failed job shows a plain message.
- [ ] Every result lands in the project, and the tool says so.
- [ ] Viewer and compare show the whole picture at about 1288 px and 1728 px wide.
- [ ] Nothing cut or overlapping at both widths. The first screen fits without scrolling.
- [ ] Every dropdown, fold and dialog opened by hand.
- [ ] `check_ui.js` returns `MATCH` on each step.
- [ ] Models under their exact catalog names.
- [ ] Example art is original: no existing characters, logos or brands.
- [ ] The tested version is pinned.

## Report

```
Artifact: {name} {link}, live version {time}, viewers pinned on {time}
Seen on the live page: {list, with measured values or screenshot paths}
Reported by the builder only: {list}
Open: {what was not run for real}
```
