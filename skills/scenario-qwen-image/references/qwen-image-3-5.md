# Qwen Image 3.5: test notes

Read after the main skill when the job runs on Qwen Image 3.5. Confirm its id with `search`, and
read the current fields with `model_schema_get`. The results come from one round of testing at
authoring time, not from the provider. The advice beside a weak spot is a starting point, not a
tested fix: check the first output.

## What held up

- **Ten references in one picture**: all ten characters came out right.
- **Transparent cutouts**: clean, even with small holes.
- **Short, flat text**: exact, Japanese and Chinese included.
- **Six changes in one prompt**: untouched areas stayed much closer to the original than after eight
  separate edits.

## What to check, and how to prompt around it

- **Many edits in a row**: on a run of eight with `consistentEdit`, an untouched wall already looked
  sharper and shifted in color after three edits, and fur looked oversharpened later in the run.
  Write one prompt with every change, as a numbered list, and end with what stays. After a miss, fix
  the prompt and rerun from the original, not from the last output.
- **Long made-up words on a tilted object**: letters can break. Quote the word, put it on a flat
  surface facing the camera when the picture allows, and read it back at full size.
- **Exact counts**: can be off. State the number and the layout ("five candles in one row"), then
  count them.
- **Front and back views**: can be off. Name the view and what shows from it, send a reference of
  that side when one exists, and check each view.
- **Gaze when combining references**: in one three-reference test, the man looked at the camera
  instead of to the left as asked. Give the gaze its own sentence, then check it. If a rerun misses
  too, 3.0 and 3.0 Pro, legacy but still running, both got it right in that test.

## Against 3.0 and 3.0 Pro

Both are legacy: 3.5 supersedes them. The three ran the same prompts at the same size, one image
each: a cover full of text, a portrait, six changes in one prompt, and the three-reference picture
above. 3.5 did as well or better on the first three, and missed the gaze on the last. One image per
prompt is a small sample: when the output matters and the budget covers it, run your own input on
two versions.

Price order moves with the inputs, so `dry_run` the exact payload. In testing, 3.5 cost less than
3.0 from text alone, the same at 1K with three references, and more at 2K with three. It cost less
than 3.0 Pro in all four cases.

Turning `thinking` off cut one 1K run from 43 to 27 seconds.
