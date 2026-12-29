---
name: scenario-artifact-ui
description: "Use when building, restyling, or reviewing a Scenario Artifact, a custom tool page the agent builds in the Scenario app (app.scenario.com/artifacts), so it looks and works like a page of the app: writing a build prompt or change request, the left panel, step cards, the main button with its CU price, empty, loading and error states, the result viewer, dropdowns, wording, or a check before sharing it. Keywords: Artifact, UI, UX, layout, design system."
license: MIT
---

# Scenario Artifact UI

## Overview

An Artifact is a custom tool page that the Scenario agent builds inside a project, at
app.scenario.com/artifacts. A shared Artifact reads as one more page of the Scenario app, so anyone
who has generated there knows where things are without reading anything.

Three rules carry the rest:

1. **A page of the app.** Same layout, components, numbers and words as the app.
2. **One clear path.** Inputs on the left, one main button with its price, the work in the middle.
3. **The artwork is the subject.** Shown whole, never cropped. Inputs come from the project and
   results go back to it.

Who applies them:

- The agent that builds the page applies this skill directly.
- An agent that writes for the builder pastes the blocks in
  [references/prompts.md](references/prompts.md) under the tool's description.

Scope:

- These rules are the default for a tool page. A game, a playable, or a page with art direction of
  its own keeps the frame only where the user asks for it.
- An explicit design request from the user wins over this skill.
- At authoring time the Scenario MCP server exposes no Artifact tool. The page is built and changed
  in the app's own chat. Use MCP only to confirm model names (`recommend`, `search`), following the
  `scenario` skill. If a sibling skill named here is missing from your available skills, load it
  with `skill_get` (Scenario MCP) or ask the user to install it
  (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
  the gap.

## Quick reference

Every number is in [references/ui-spec.md](references/ui-spec.md). The ones every build needs:

| Part         | Value                                                       |
| ------------ | ----------------------------------------------------------- |
| Left panel   | 375 px wide, `#1a1a1a`, 1 px `#343434` line on its right    |
| Workspace    | `#121212`, 32 px padding                                    |
| Panel head   | 64 px tall, same bottom line as the tab row                 |
| Tab row      | 64 px tall, tabs 14 px weight 500                           |
| Step card    | 326 px wide, 16 px apart, corners 8 px, header 52 px        |
| Main button  | 326 x 48 px, `#0088cc`, label 16 px weight 600              |
| Secondary    | `#262626`, 36 px tall                                       |
| Spacing      | 16 between fields, 8 label to control, 24 between zones     |
| Type         | Poppins 400, 500, 600; body 14 px, hints 12 px, never under |
| Corners      | 6, 8 or 12 px                                               |
| Text colors  | `#ffffff`, `#b3b3b3`, `#737373`                             |
| Bottom right | 80 x 80 px left free for the app's help bubble              |

Layout:

- **Left panel**: the inputs. Numbered step cards for a job with steps, else input cards in the
  app's order: Model, Prompt, the tool's own cards, Reference Images, Settings (closed, with a
  one-line summary).
- **Panel head**: one line saying what the tool does. No tool name, logo, avatar or version label:
  the app's bar already shows the name.
- **Main button**: one blue button per screen, pinned at the panel's foot, named for the action with
  its price: "Generate · 15 CU". In a step flow it reads "Next: Style" until the last step.
- **Middle**: tabs on top, then a grid of results or a stage. Media fit whole
  (`object-fit: contain`).
- **Right panel and bottom strip**: only for what must stay visible while working (layers, notes,
  versions).

Behavior:

- **Disabled**: the main button stays disabled until the inputs are there. A note on its own
  full-width line above it says what is missing.
- **Paid calls**: a call with a price runs only on a button press, and that button shows the price.
  Picking, uploading and changing a setting run only free calls. Read the price from a dry run,
  never type it into the page.
- **Every state designed**:
  - Empty: a drop zone, Select from Library, one sentence on what to do first.
  - Loading: a centered loader and an elapsed timer, no invented percentage.
  - Done: the asset shown at once.
  - Error: plain words in the note, the button ready again.
- **Project in, project out**: every image input offers upload and a pick from the project. Every
  result is saved to the project, and a line under the button says so. Keep the tool's own state in
  the project too, not in browser storage.
- **Nothing destructive**: "Remove from Viewer", never "Delete". Start Over and Reset View are icons
  with tooltips, and nothing in the project is deleted from an Artifact.
- **Folds**: clicking the header of an open step card or section closes it. Simplifying never
  removes a feature: it folds it, at most one click away.
- **Dropdowns**: `appearance: none`, an SVG chevron at `right 14px center`, 38 px right padding. The
  list opens under its field, inside the window. Nothing picked reads "None".
- **Result detail**: a click opens the result large, with Close, Download, Use as Reference,
  previous and next, and the model and prompt that made it.

Words:

- Title Case for labels, buttons, tabs and card titles. Sentence case for help, empty states and
  messages.
- A label says what the control does, in the app's words. No model parameter names.
- Steps are named by the user's verb, once. A word keeps one meaning everywhere.
- Help goes in one small (i) tooltip, not in a line under each option.
- Prices as "15 CU". No exclamation marks, no em dashes.
- No "demo", "beta", "coming soon" or "placeholder". No company, game or brand names: they belong in
  the content people bring.
- Models under their exact catalog names, the newest member of each family.

## Procedure

1. **Describe the tool**: one sentence on what it does, the inputs, numbered steps each with its
   model, what is saved. Keep every existing feature when restyling.
2. **Write the message** from the templates in [references/prompts.md](references/prompts.md): the
   description, then the look block, then the behavior block. Stages stay under 2,000 characters,
   one topic each.
3. **Show the user the message before it is sent.** Unattended, write it to a file and stop: sending
   it spends the builder's turn and publishes a new version.
4. **Check the built page.** Paste [scripts/check_ui.js](scripts/check_ui.js) into the browser
   console of the Artifact's frame. It returns `MATCH` or one `MISS` line per broken rule. Open each
   step, fold and dialog, then run it again: it reads only what is on screen.
5. **Fix one thing per request**, with measured numbers, ending "Keep everything else as it is."
6. **Test with real art**: every step once at about 1288 px and 1728 px wide, once in an empty
   project, once with a job that fails. A test run spends credits: stay inside a budget the task
   states, else report the price and stop.
7. **Pin the tested version** in the version menu, so later changes reach viewers only once checked.
   Pinning and sharing are the user's call: ask, and unattended report the version to pin.
8. **Report** what was seen on the live page apart from what the builder only reported.

## Worked example

A restyle request for a tool that turns one image into four camera views. The description comes
first, then the two blocks from [references/prompts.md](references/prompts.md):

```
Rebuild the page of "Image to Views" on the Scenario app's layout. Keep every feature and the
tool's own logic files unchanged.

1. Upload an Image: upload a file or pick one from my project's assets.
2. Pick the Views: up to four camera angles, in a dropdown with one icon per angle.
3. Generate: {model, exact catalog name} renders each view at 2K. Button "Generate · N CU", the
   price read from a dry run.

Save every view to my project, and say so under the button.
```

`check_ui.js` on the first build:

```
OK   left panel 375 px wide: 375 px
MISS one blue main button on screen: 2 found
MISS dropdowns draw their own chevron: <select> "Angle" keeps the browser arrow
MISS wording: an exclamation mark
```

One change request per miss, with the numbers:

```
Change the Angle dropdown (step 2). Today it shows the browser's own arrow. Goal:

1. appearance: none, with an SVG chevron at right 14px center and 38 px right padding.
2. The list opens right under the field, inside the window.

Keep everything else as it is.
```

After three requests the script returns `MATCH`. A screenshot next to the app's generator page then
catches what no script sees: icon style, alignment, a label that wraps.

## Common mistakes

- **"Make it look like the app."** Words are not enough. Send the numbers, and reuse the app's own
  component where the builder has one.
- **Fixing card by card.** One rule per property, applied everywhere, or the same remark comes back
  on the next card.
- **Two blue buttons.** Next is blue only when it is the next move. Everything else is secondary.
- **The tool's name repeated in the panel.** The app's bar shows it.
- **A price typed into the label.** It goes stale. Read it from a dry run.
- **A paid call on load or on pick.** No credits before a button press.
- **A percentage the API never gave.** Show elapsed time.
- **A note squeezed beside the button.** It sits on its own full-width line above it.
- **Hidden tooltips that still take room.** They widen the panel and it scrolls sideways.
- **One-line text with a line height under 1.4.** Descenders are cut.
- **Trusting the builder's own tests.** Dropdowns and folds pass them and still fail on screen: open
  each one.
- **Calling it done from the chat.** Open the live page and measure first.
