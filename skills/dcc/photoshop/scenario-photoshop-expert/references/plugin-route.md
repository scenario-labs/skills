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
  `estimate_cost`, `generate`, `wait_for_job` and `inspect_result_previews`.
- Stage 5: `prepare_result_application` with the kept `takes`, then `apply_result_application`,
  replace `IO.place`. Gate on the returned `history_state` ("Scenario agent: <action>") and an
  edit's `outside_check`. Switch off, neither returns: once `job_status` reads `committed`, gate on
  its `history_state` and run stage 6's `G.diff` outside.
- They replace a specialist's capture and History gates. Stages 6 to 8 run as written.

## Before the capture

- Write down `document_summary`'s selection bounds and export the document. A landed edit leaves the
  active selection about 3 px wider per side, so a later `G.diff` outside no longer tests the user's
  own selection.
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

When the brief says nothing outside may change, trim the landed mask, then compare exports from
before and after:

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
# Edit: rect = the user's selection as [left, top, right, bottom], keep "inside".
# Expand: rect = where the original sits on the new canvas, keep "outside".
args = json.dumps({"id": layer_ids[0], "rect": [480, 180, 720, 440], "keep": "inside"})
res = ps_run.run(TRIM.replace("%ARGS%", args), undo="Scenario: Trim mask")
assert res["ok"], res
```

- It takes a rectangle. For another selection shape, report the soft edge instead.
- "Agents may modify the document" off: the script would bypass the user's switch. Ask first;
  unattended, report the count of changed pixels and leave the mask.
- A trimmed expand can show the tone step the fade was hiding. Read both joins at 100% and report
  them.

## Not tested

- The plugin's refusals and retries: `DocumentClosed`, `DocumentChanged`, `PhotoshopBusy`.
- An upscale landing asked by an agent.
- The key-art, mockups and game-art pipelines through the plugin.
