# GIF, SVG, and QR codes with GPT Image

Read this when the job asks for an animated GIF, an SVG, or a scannable QR code. All three need the
current generation's `outputFormat` field or a reference; check `model_schema_get` first.

## Looping GIF

- Set `outputFormat: "gif"`, optionally `frameCount` (2 to 16 at authoring time, 9 when unset) and
  `frameDurationMs` (20 to 655350 by 10, 200 when unset). It is a loop of at most 16 frames, not a
  video.
- The output is scaled to about 1 megapixel, ratio kept, sides on the 16-pixel grid. At authoring
  time on Flare, 512 square came back 512 square, 1024 square came back 960 square, and 1536 by 1024
  came back 1232 by 816.
- Ask for 1 MP or less when size matters (960 by 960, 1232 by 816), read the size off `asset_get`,
  and resize in a post step when an exact size is needed.
- Describe one small motion and keep faces still: a moving face is redrawn and can change identity.
- Check: open the file with an image library and count its frames against `frameCount`. The frames
  should differ while the outline holds.

## SVG

- Set `outputFormat: "svg"`, prompt only, one image per run; `svgModel` carries `cost_impact`, so
  `dry_run` again after changing it.
- It is drawn from a prompt and cannot vectorize an upload: to trace an existing image, run
  `recommend` with `capability="img2img"` and ask for raster-to-SVG tracing.
- Practitioners report icons faring better than curved lettering (untested on Scenario at authoring
  time: check the first output).

## Scannable QR code

- A code from a prompt alone did not decode on either Sunburst member at authoring time.
- Make the code with a QR library and pass it in `referenceImages` with "place it exactly as given,
  unaltered, centered and large, quiet border kept". That decoded to the same URL on both members.
- Check by decoding the output, for example with OpenCV's `QRCodeDetector`. Retry at other scales
  with a white border before calling a miss.
