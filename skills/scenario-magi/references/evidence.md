# Evidence for the MAGI skill

What the claims in [SKILL.md](../SKILL.md) rest on: about 60 MAGI-2 clips made in December 2026, one
sample per prompt, prompt expansion off in nearly all. Read it when a claim needs its source, or for
a full prompt that ran.

## Measured output

| Ratio  | Frame size |
| ------ | ---------- |
| `16:9` | 1920x1080  |
| `21:9` | 2206x946   |
| `9:16` | 1080x1920  |
| `1:1`  | 1440x1440  |
| `4:3`  | 1664x1248  |
| `3:4`  | 1248x1664  |

All clips ran at 25 fps. Files run slightly long: 15 seconds asked gave 15.12.

## What held

- **Cuts**: in text to video, every requested hard cut landed within about 0.5 seconds. One planned
  glide came out as a short dissolve, and one 24 second reference clip gained a cut inside a
  continuous take.
- **Blockout to film**: a 30 second playblast, 10 images, and 3 audio clips in one job. Eight cuts
  landed within 0.3 seconds, and three lines were spoken in the right shots. In the chase shot, the
  named stand-ins that the camera passed became faceless figures.
- **Text**: titles, labels, and end cards were exact in 7 of 8 early jobs. The miss was one extra
  letter in a small line.
- **Counts**: seven snails in order, eight dumplings.
- **Speech**: checked by transcription. Lines were word for word in English, French, and Japanese.
  Two narration lines once ran together, and whispers can get lost.
- **Game ads from references**: a shop counter went 124, 125, 126, 127, one step per tap, and the
  end card was exact.
- **First and last frame**: both landed, with the end frame's text still sharp.

## What did not

- **Sound**, measured on 20 clips: left and right were almost identical (correlation 0.98 or
  higher), highs were weak, and loudness moved by 14 dB between clips.
- **Reference audio**: the result never matched the supplied clip. A supplied song came back as a
  new track that sang its opening line.
- **2D over several cuts**: a paper-cut bird gained a third hand in one film. An ink-comic chase
  kept its look, but a planned orbit froze into a held drawing.
- **Continuation**: two clips continued from their last 15 seconds plus last frame. Both kept cast,
  voices, and set. Both showed a small reframe or color shift at the join.
- **Identity over time**: faces can age slightly within a clip, and one juggler became two.
- **Stop motion**: it came out smooth, not stepped.
- **Late scene change**: two 15 to 20 second "one continuous take" clips changed scene midway.

## A full prompt that ran

Reference to Video, 20 seconds, `16:9`, four reference images. The two lines were exact, each from
the right speaker. The heron kept its design but stayed small and skipped its action. Only the
spelling was changed to American.

```text
[Reference assets]
@Image1: the location. A long old wooden barge turned into an umbrella repair workshop, moored in ankle-deep, mirror-flat water on a wide flooded salt plain at blue hour, hundreds of mended umbrellas drying open on ropes above the deck, exactly one vermilion umbrella, a workbench, a tin stove chimney with smoke and three amber paper lanterns. Keep the barge, the umbrellas, the light and the color grade exactly.
@Image2: the umbrella mender, a woman in her late sixties with gray hair in a low knot and a vermilion knitted bonnet, wearing a huge cape stitched from old umbrella canopies in petrol teal, cream and rust, an oatmeal sweater, rust trousers, a leather tool belt, and brass thimbles on four fingers of her right hand. Keep her face, cape and thimbles exactly.
@Image3: the visitor, a thin young man with damp dark hair, a cream oilskin jacket and trousers, shaggy moss-green rope-wool wading boots and a long cobalt knitted scarf, holding a black umbrella blown inside out with a small twig bird's nest caught in its ribs. Keep his face, clothes and the broken umbrella exactly.
@Image4: the barge's helper, a tall heron-like creature with blue-gray feathers, an amber eye and long thin legs, whose folded wings are two closed black umbrellas with curved wooden handles at the shoulders, and whose tail is a fan of bare umbrella ribs. It carries a small brass lantern by its ring in its beak. Keep its shape exactly; it moves like a real heron, slow and precise.

[Overall concept]
20 seconds, 16:9, live action, shot on 35mm anamorphic like a quiet, strange arthouse film. Played completely straight. At blue hour a young man wades out to the umbrella mender's barge with a broken umbrella that has a bird's nest in it. Two short spoken lines, one each.

[Shot progression]
0.0-5.0 seconds
The first frame already shows @Image1: a low camera skims fast over the mirror-flat water toward the barge, the umbrellas and lanterns reflected below. The camera slows as it reaches the bow. @Image4 wades slowly along the side of the barge in the shallow water, the brass lantern swinging gently from its beak, leaving soft ripples.
5.0-10.0 seconds
The camera tracks sideways at knee height beside @Image3 as he wades the last steps to the barge in his shaggy boots, water sliding off them. He stops at the edge of the deck and holds up the broken umbrella with the nest in it. Medium shot over the mender's shoulder, slow push-in on his face. The young man says, a little embarrassed: "It flew off the bridge this morning. It came back like this."
10.0-15.0 seconds
Reverse angle, slow push-in on @Image2. She takes the umbrella in her thimbled hands, turns it, looks at the nest, and a faint smile appears. Close-up of her face, warm lantern light on one side and blue hour on the other. She says, calm and dry: "Then it wanted to be a nest. Leave it with me."
15.0-20.0 seconds
She lifts the inside-out umbrella and hooks it onto the drying rope, nest and all, among the hundreds of mended umbrellas. @Image4 raises its head and nudges the rope along with its beak, so the umbrella slides into place. The camera cranes up and back in one smooth move, the barge growing small on the endless still water, the vermilion umbrella and the three lanterns the only warm colors, the young man standing in the water looking up.

[Sound]
Only the two spoken lines, in natural, quiet voices, each said once. Ambience: very soft lapping water, the creak of the barge and the ropes, cloth flapping lightly, the heron's careful steps in the water, the tick of the stove. A low, sparse cello and soft piano motif enters at 15 seconds under the crane shot. No other voices.

[Global visuals]
Exactly the look of @Image1: petrol-teal blue hour with a thin amber horizon, soft natural light, long clean reflections, muted cream, rust, teal and ochre with one vermilion accent and warm amber lantern light. Real people with real skin, real fabric and real feathers, gentle film grain, shallow focus. No bloom, no haze, no oversaturation, no exaggerated texture.

[Key constraints]
Three characters only: the mender, the young man and the umbrella heron. Each line is spoken once, by the right character, with matching lip movement. The heron never speaks. The camera never stops moving. Timecodes are instructions only and must not appear in the image. No text, no subtitles, no logos.
```
