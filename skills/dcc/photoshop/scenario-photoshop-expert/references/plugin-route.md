# Plugin route (the Live channel)

Read this when the Scenario for Photoshop plugin's local server is connected and signed in. Partly
verified live: a paid selection edit (2026-10-20) and the free steps (2026-10-23).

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

## Not tested

- The toolkit gates after a plugin landing.
- `inspect_result_previews` on an edit.
- A masked landing through the proposal card, and the upload card.
- A specialist's pipeline end to end through the plugin.
