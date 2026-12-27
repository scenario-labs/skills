# Plugin route: what replaces the toolkit calls

Read this with the lead's Live channel, when the plugin's tools are connected and signed in. Run
live end to end on 2026-12-27, with every step on a card and with an allowance.

- `capture_reference` (`purpose: "edit"`) replaces `GE.capture`.
- `inspect_result_previews` replaces stage 5's code gates, `polarity_suspect` included. Keep a take
  when `aspect_ok` and `edited` are true, `polarity_suspect` is false and no badge reads "May be
  misaligned".
- The width gate is `resolution_ratio` at least 1.
- `prepare_result_application` (`purpose: "edit_selection"`) with the kept `takes`, then
  `apply_result_application`, replace `GE.place_edit`.
- `outside_check` replaces stage 7's `v["untouched"]` only past the plugin's 2 px feather. Run the
  lead's outside check; when nothing outside may change, its mask trim too.
- "Seam ok" does not mean the object fits: look for a part cut off at the selection edge.
- `GE.check` and `GE.verify` need a toolkit capture, so they do not run on this route.
