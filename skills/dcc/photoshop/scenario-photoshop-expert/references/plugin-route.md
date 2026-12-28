# Plugin route (the Live channel)

Read this when the Scenario for Photoshop plugin's local server is connected and signed in. Verified
live on plugin 0.9.1 (2026-12-27): paid selection edits, an expand and a cutout, with every step on
a card and with an allowance.

The `scenario-photoshop` skill teaches the plugin's tools. It installs from the plugin's repository,
https://github.com/scenario-labs/photoshop-plugin, so `skill_get` cannot fetch it: ask the user to
install it when it is missing; unattended, proceed from the tools' schemas and flag the gap.

Stages 3 to 5 of a step in the plugin's lanes (image, edit, upscale, expand, background removal) go
through the plugin, with its take checks, warnings and card stops. Never mix the two routes'
Scenario calls inside one stage. Toolkit reads between plugin calls are fine.

- Stage 3: `capture_reference` replaces `IO.export_region` and `IO.export_mask`.
- Stage 4: `list_models` and `model_schema` replace `recommend`; `upload_reference`,
  `estimate_cost`, `generate`, `wait_for_job` and `inspect_result_previews`. Its checks cover the
  edit lane only: in the other lanes, judge the pictures it returns. When it returns none, say so
  before the landing, and look right after it.
- Stage 5: `prepare_result_application` with the kept `takes`, then `apply_result_application`,
  replace `IO.place`. Gate on the returned `history_state` ("Scenario agent: <action>") and an
  edit's `outside_check`. Switch off, neither returns: once `job_status` reads `committed`, gate on
  its `history_state` and run the outside check below.
- They replace a specialist's capture and History gates. Stages 6 to 8 run as written.

## Before the capture

- Before an edit of a selection, export that selection and the document. A landed edit leaves the
  active selection about 3 px wider per side, so stage 6's `G.diff` outside no longer tests the
  user's own. A whole-layer edit has no selection, so skip this and the outside check:

```python
s = A.doc_state()
FULL = [0, 0, s["width"], s["height"]]
IO.export_mask(OUT + "/selection.png", bounds=FULL)      # white where selected, any shape
IO.export_region(OUT + "/before.png", bounds=FULL)
```

- The upload card is asked once per document and client. A document you create mid-task asks again.
- Some models are priced only after the upload: `estimate_cost` refuses until then.
- Call `inspect_result_previews` after `wait_for_job` returns, never beside it: it answers an empty
  `takes` with no error.

## What a landing changes outside the selection

`outside_check` skips the plugin's own soft edge, so `untouched: true` does not mean the user's
pixels are exact.

- **Edit:** the mask is feathered 2 px. Up to 3 px outside a hard selection, pixels moved by up to 5
  of 255.
- **Expand:** the new frame fades in over the original's edge (about 31 px deep with the default
  overlap), and repaints it visibly.

The outside check for an edit of a selection, in place of `G.diff(..., region="outside")` (needs
Pillow):

```python
from PIL import Image, ImageChops
IO.export_region(OUT + "/after.png", bounds=FULL)
a, b, sel = (Image.open(OUT + "/%s.png" % n) for n in ("before", "after", "selection"))
worst = Image.new("L", a.size)
for x, y in zip(a.convert("RGBA").split(), b.convert("RGBA").split()):       # color and transparency
    worst = ImageChops.lighter(worst, ImageChops.difference(x, y))
worst.paste(0, mask=sel.convert("L").point(lambda v: 255 if v else 0))     # keep the outside only
changed = worst.width * worst.height - worst.histogram()[0]
print("outside: changed", changed, "worst", worst.getextrema()[1])
```

When the brief says nothing outside may change, trim the landed mask, then run that check again:

```python
TRIM = r"""
var d = app.activeDocument, a = %ARGS%, c = charIDToTypeID, b = a.rect;
function pick(ref) {
  var s = new ActionDescriptor();
  s.putReference(c("null"), ref);
  s.putBoolean(c("MkVs"), false);
  executeAction(c("slct"), s, DialogModes.NO);
}
var L = new ActionReference(); L.putIdentifier(c("Lyr "), a.id); pick(L);
var M = new ActionReference(); M.putEnumerated(c("Chnl"), c("Chnl"), c("Msk ")); pick(M);
var q = [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]];
d.selection.select(q);
if (a.keep === "inside") d.selection.invert();
var k = new SolidColor(); k.rgb.red = 0; k.rgb.green = 0; k.rgb.blue = 0;
d.selection.fill(k);
if (a.keep === "inside") d.selection.select(q); else d.selection.deselect();
d.activeChannels = d.componentChannels;
return {layer: d.activeLayer.name, id: d.activeLayer.id};
"""
# The trim is a script, so neither of the plugin's switches stops it. True only when scenario_status
# shows agents_may_modify and agents_may_run_commands both on, or the user said yes to this trim.
TRIM_ALLOWED = False
assert TRIM_ALLOWED, "ask the user first; unattended, report the changed pixels and leave the mask"
# Edit: rect = the user's selection as [left, top, right, bottom], keep "inside".
# Expand: rect = where the original sits on the new canvas, keep "outside".
# Several takes: the mask is on their group, so pass group_id.
args = json.dumps({"id": group_id or layer_ids[0], "rect": [480, 180, 720, 440], "keep": "inside"})
res = ps_run.run(TRIM.replace("%ARGS%", args), undo="Scenario: Trim mask")
assert res["ok"], res
```

- It takes a rectangle. For another selection shape, report the soft edge instead.
- With **Agents may modify the document** or **Agents may run Photoshop commands** off, the script
  would bypass the user's switch: ask first.
- A trimmed expand can show the tone step the fade was hiding. Read both joins at 100% and report
  them.

## Not tested

- The plugin's refusals and retries: `DocumentClosed`, `DocumentChanged`, `PhotoshopBusy`.
- An upscale landing asked by an agent through these skills. The plugin's own skill was tested with
  one.
- The key-art, mockups and game-art pipelines through the plugin.
