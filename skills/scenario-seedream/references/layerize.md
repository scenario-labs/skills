# Seedream Layerize in depth

Layerize returns a base plus transparent PNG cutouts and rebuilds what each cutout hid. It edits
nothing, and there is no layered file export: the stack is rebuilt from separate PNGs.

- **Prompt**: empty runs a full automatic split. A list of parts ("Separate this poster into
  transparent layers: headline, product, shadow, background") cuts better than "all layers". A list
  of depth planes (sky, clouds, hills, town) gave parallax layers at authoring time.
- **Region**: on the 5.0 members, `<bbox>x1 y1 x2 y2</bbox>` in the prompt (0 to 1000 grid, origin
  top left) confined the split to one region; 5.5's card names only full and named-part splits.
- **5.5 Layerize**: `maxImages` (3 to 100, base included, default 10) caps the split. Higher usually
  splits finer, and the run is billed for `maxImages` even when fewer layers come back.
- **Price**: a split often costs several times its source image. Before spending on the source,
  `dry_run` it on any image you already have, then again on the real one: the call needs an existing
  `image`.
- **Text recognition**: `textRecognition: true` returns the text, font, and style of printed-text
  layers. It works best with no prompt and a high `maxImages`. At `maxImages` 4 a one-line sign
  stayed baked into its graphic and no text came back. Artistic or handwritten text is never read.
- **Pro Layerize**: the model sets the layer count (up to 16 cutouts at authoring time); `fast`
  trades split fidelity for speed.
- **Size**: set `size` explicitly, since auto inherits the source's tier and the tier moves the
  price.

Placement, at authoring time:

- On the 5.0 members, layers came back cropped to their own bounds.
- On 5.5, a layer came back full-frame or cropped and rescaled (1312x799 for an 800x487 box), and
  the base came back opaque, a rebuilt background, even from a transparent source.
- `job_get` with `verbose: true` holds each layer's `name`, `bounding_box` (`absolute` in source
  pixels, `normalized` on a 0 to 1000 grid), `z_index`, and `text_recognition` under
  `metadata.output.layers`. `asset_get` on a layer holds none of them.
