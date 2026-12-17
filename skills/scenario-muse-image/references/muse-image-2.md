# Muse Image 2: findings, checks and tested prompts

From about 60 runs of Muse Image 2 and Muse Image 2 Edit at authoring time. Results are observed
behavior, not guarantees: check the first output.

## Pick it for

- Any image whose words must be right: posters, covers, menus with prices, packaging, infographics,
  UI screens, banners, brand boards.
- Non-Latin scripts: Japanese, Arabic and Hindi signs, and accented Portuguese, were all correct in
  one image.
- Exact counts and layouts: seven objects in stated places, twelve jars numbered 1 to 12 with their
  names.
- Group scenes: eight diners with varied faces, each doing the action asked.
- Craft looks that hold their material: claymation, felt, embroidery, pixel art, wicker.
- Extreme ratios: 1:4 scrolls and 4:1 banners without a stretched subject.
- Composites: ten references in one poster, every subject recognizable.

Speed at authoring time: about 10 s for a simple image, up to about 25 s for a dense one.

## Check the result, or route elsewhere

- **Reflections and physics.** A mirror showed another view of the room, not the reflection. "The
  torus is behind the sphere" came back beside it. Write one sentence per spatial relation and check
  it.
- **Small body text.** Headlines and short lines were perfect. Rare or invented words in small
  newspaper columns scrambled. Keep body copy short or real.
- **Invented extras.** Empty space filled with plausible things nobody asked for: a weather box, an
  index, seals, a repeated subline. Say what must not appear: "no extra badges, no other text".
- **Font swaps.** A masthead came back in blackletter unasked. Name the type style.
- **Loose reading of an ambiguous pose.** Spell out pose and framing.
- **Edit: 2D to 3D drift.** A flat 2D character sheet restaged in a new pose came back looking like
  a 3D render, and turned to a side view where a back view was asked. Restate the medium: "flat 2D
  illustration, same line art and colors as the sheet".
- **Edit: skipped items.** A menu translated to Japanese kept layout and prices but left one item in
  English. List every string that changes.
- **Edit: small lettering.** On a packaging edit one letter read as another and a badge kept its old
  text. Zoom into every changed string.

## Tested prompts

Text member, `aspectRatio` "1:4" (came back 1024 by 4096, every string exact):

> A tall vertical 1:4 illustrated infographic scroll titled "FROM CHERRY TO CUP" explaining how
> espresso is made, in a modern flat vector style with soft grain and a warm coffee palette. Five
> stacked stages flow from top to bottom, connected by a winding dotted path, each with a numbered
> circle, a small illustration and a short caption: "1 HARVEST: ripe red cherries picked by hand",
> "2 PROCESS: washed, fermented, sun-dried", "3 ROAST: 12 minutes at 220°C", "4 GRIND: fine as table
> salt", "5 EXTRACT: 18 g in, 36 g out, 28 seconds". At the very bottom, an illustrated espresso cup
> with crema and the line "Enjoy it while it's hot." Clean sans-serif typography, consistent icon
> style, plenty of breathing room.

Edit member, one reference, `aspectRatio` "3:4" matching the source (season, pose and two text swaps
in one pass, all held):

> Keep the exact same storefront, framing, capybara and yarn shelves, but turn it into a snowy
> winter night: soft snow falling and piled on the window ledges and flower pots, warm glowing
> lamps, frost on the glass edges, string lights along the sign. The capybara is now fast asleep
> behind the counter, head resting on a pile of yarn, spectacles askew, a half-knitted scarf draped
> over it. Replace the chalkboard text with "Closed for naps" and change the doormat text to "COME
> BACK IN SPRING". Same pastel pink and mint palette.

Edit member, ten references, `aspectRatio` "2:3" (every subject kept, title exact). The shape: one
style for the whole poster, then each image by number with its role and place.

> Combine all ten references into one theatrical movie poster for an adventure film called "THE
> CLOUD EXPEDITION", rendered in one consistent stylized 3D animated-feature style. Image 1, the
> cloud botanist (copper bob, goggles, olive jacket, fern backpack), in the center front as the
> hero; Image 2, the elderly tailor with her glasses and measuring tape, as the quartermaster; [...]
> Image 7, the six-wheeled rover parked below them with solar wings open; [...] Image 10, the
> floating city with waterfalls fills the sky behind them at golden hour. Title "THE CLOUD
> EXPEDITION" in large gold letters at the bottom, tagline above it "Some maps are drawn in the
> sky.", and a small credits block below.
