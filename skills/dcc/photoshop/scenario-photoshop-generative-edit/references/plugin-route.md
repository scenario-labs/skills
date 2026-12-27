# Plugin route: what replaces the toolkit calls

Read this with the lead's Live channel, when the plugin's tools are connected and signed in. Not
tested end to end.

- `capture_reference` (`purpose: "edit"`) replaces `GE.capture`.
- `inspect_result_previews` replaces stage 5's code gates, `polarity_suspect` included. Keep a take
  when `aspect_ok` and `edited` are true and no badge reads "May be misaligned".
- The width gate is `resolution_ratio` at least 1.
- `edit_selection` with the kept `takes` replaces `GE.place_edit`.
- The Live channel's outside gate replaces stage 7's `v["untouched"]`.
- `GE.check` and `GE.verify` need a toolkit capture, so they do not run on this route.
