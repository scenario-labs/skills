# Nano Banana 3: what the runs showed

Field notes for Nano Banana 3 and its tools, from several dozen runs made at authoring time. Read
the part that matches the job. Fields and caps are in [SKILL.md](../SKILL.md).

## The generator

- **Video in, image out.** It reads a clip directly, with no frame export. A 45 second clip became a
  poster that combined several shots, with every word exact. For a clip over the size cap, re-encode
  it smaller and drop its audio before cutting it.
- **Dense exact text.** A full timetable (headline, six routes, a grid, three rules, a footer) came
  back word-perfect at `2K`.
- **Mask.** Pixels outside the white area did not visibly change. A 2752 px wide source once came
  back 2048 px wide, though the schema now says the size is kept: check with `asset_get` before
  upscaling.
- **Transparency.** Smoke and steam fade properly. Glass stays opaque, even when asked to be
  see-through.
- **Grounding.** Headline facts were right, some secondary numbers were not, and a requested title
  was reworded. Check numbers before publishing.
- **8K** arrived in about 95 seconds and was sharp at full size.
- **Stock subjects.** An unusual tower beside water was drawn as a lighthouse. Avoid words that name
  a more common thing.

## Style: name the process, or show it

- A style label drifts. A flat vector label with a grain and a period came back as an outlined
  storybook drawing.
- A physical process holds. A two-ink print prompt that named both inks, their overprint color, the
  halftone, the misregistration, and the paper came back as asked. Name the inks, paper, tool, lens,
  or light.
- A style reference holds best. Say which image is the content and which is the style.
- **Restyle or simplify a character.** Image 1 is the character and the next images are the style.
  Ask to keep identity, pose, and outfit exactly, and to adopt only the style images' proportions,
  line, shading, palette, and texture. A detailed painted character came back as a clean, outlined
  game character.
- **Stylized game props.** Spell out the shape language, the edges, how the color is painted, and a
  silhouette that reads at icon size. Without that, props came back as realistic collectibles.

## Pixel art

It lands on a clean grid, but a finer one than asked: 16 px blocks came back as 8 px, and a crowded
scene asked at 8 px came back at 3 px. For big pixels, use two runs:

1. Generate the detailed scene.
2. Pass it back as the only reference: "rebuild it on a coarse grid of 120 by 68 pixels, each a 16
   px block, and simplify every shape to fit".

That gave a clean grid with the layout kept, though at 12 px, not the 16 asked. Measure the block
size in the result before scaling it. It also uses more colors than a stated limit, so quantize
afterwards when the palette must be exact.

## Seamless textures

Not reliable from the prompt alone. One of two textures matched left to right and failed top to
bottom. Tile the result 3 by 3 and look at both seams before using it. For production tiles:
`scenario-textures`.

## Vectors: make the picture first, then vectorize it

SVG Layering writes every coordinate as code, so text alone gives crude faces, hands, and
instruments. Vectorizing a finished picture gave real, close vectors in every run checked.

1. Make the picture with the generator at `1K`: flat illustration, hex palette, "flat color shapes,
   two tones per object, no gradients, no texture, no outlines". Settle the design here.
2. Pass it in `referenceImages` to SVG Layering, with `thinkingLevel: "MEDIUM"`: "Redraw the
   reference illustration as a clean flat vector graphic, matching its composition, proportions, and
   colors exactly." Then name every object, and ask for 50 to 120 shapes and one named group per
   object.
3. Ask for large lettering "as vector shapes, not font text". Fonts are named in the file, not
   embedded, so a live headline can change width and run off the edge. Small lines can stay live. If
   the user must retype the headline, keep it as live text and tell them which font to install. Bold
   lettering traces well, flowing script breaks.
4. **Open the file before trusting the preview.** Painterly prompts (glow, gradients, textured
   strokes) returned an `.svg` that wraps one bitmap and holds no shapes. Count them:
   `grep -oE '<(path|rect|circle|ellipse|polygon|image)' out.svg | sort | uniq -c`. An `image` with
   no shapes is not a vector.

Keep the picture's detail moderate. A very busy cutaway traced into 293 shapes and did not hold up.

## Segment or Layer Decomposition

Start with Segment. At authoring time `dry_run` priced both the same for the same number of outputs,
and Segment does more:

- Add "recreate the missing parts of each layer" and covered parts come back filled in.
- Name "the background" as an object and it returns a filled, opaque plate with the subjects
  removed.
- Character parts for cut-out animation work: head, hair, each arm, legs. Name the head "with both
  eyes, without the glasses", or the eyes can leave with the glasses.
- For layers that stack, keep `placement` at `original`: every PNG shares the source canvas.
- List `objects` back to front. Each asset's `outputIndex` follows that order, while the job lists
  assets in another.
- `placement: "centered"` ignores `resolution` and returns the object at its size in the source. Use
  a large source, and do not pay for 4K there.
- Ten objects returned eleven files in two runs, one of them a duplicate. Compare before counting.

Use Layer Decomposition when nobody can name the layers: it splits from `numLayers` alone. A middle
layer can stay cut off where a nearer one covered it.

## Upscale

8K needs inputs of about 1500 px or more on the short side. The result is a JPEG, so a transparent
PNG loses its alpha.
