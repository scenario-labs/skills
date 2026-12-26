# P-Image 2: test notes and example prompts

Read after the main skill when the job runs on P-Image 2. Confirm its id with `search`, and treat
`model_schema_get` as the contract: this file names no field, so take every field name from the
schema. Everything below comes from one round of testing at authoring time, not from the provider:
check the first output.

## What held up

- **Exact new text**, spelled right on curved glass, engraved brass, neon, embroidery, and
  packaging, in both photo and 2D anime styles.
- **Photoreal product and packaging shots.**
- **One simple edit per run**: one garment swap, a masked fix, text added to an empty area.
- **Transparent cut-outs.**
- **Speed**: most jobs finished in 8 to 40 seconds, which suits fast iteration.

## What failed, and what to do instead

- **Several changes in one prompt**: some were ignored, and "replace one oyster" added an urchin
  instead. Split the edit into one change per run, each output passed back as the next input.
- **Many references**: with 10, one character went missing and another was drawn twice. With 4,
  faces kept their own photo's lighting. Send as few references as the job allows.
- **A change to existing text**: only the simplest text and a neon sign changed. A label and an
  engraving were ignored, even on retry.
- **Relighting**: the room changed, but objects kept their old light.
- **A style reference image**: the style carried over, but the result came out deformed.
- **2D illustration and busy scenes**: bent windmill legs, blurred hands, deformed props.
- **Callouts on a poster**: wrong labels, and leader lines pointing at the wrong parts.

For a change to existing text or a relight, try P-Image Edit first. For the other three, and when
that misses, call `recommend` and take the general-purpose lane (see the main skill).

## Output checks seen in testing

- A transparent background was not always fully transparent: check the alpha channel before
  compositing.
- A masked edit on one quality setting returned a different size than its input: compare both with
  `asset_get`.
- An input of 16 MP or more sat at progress 0 for several minutes before it started. Keep waiting
  with `jobs_wait`, never a second `model_run`.
- A grayscale PNG mask failed in `upload_asset`. Converting it to RGB first worked.

## Example prompts

Each plays to a tested strength. Quote every word that must appear.

- **Text on packaging**:
  `A matte black coffee bag on a light oak counter, soft daylight from the left. The front label reads "NORTHSIDE ROASTERS" in bold white capitals, with "Single Origin" in small serif type below.`
- **Engraved text**:
  `Macro photo of a brass pocket watch lid, engraved in fine script with the words "For Ada, 1921". Shallow depth of field, warm light.`
- **One garment swap**:
  `Change the red hoodie to a navy wool overcoat. Keep the face, pose, hands, lighting, and background identical.`
- **Text in an empty area**:
  `Add the words "SUMMER SALE" in large white sans-serif letters to the empty blue sky at the top. Keep everything else identical.`
