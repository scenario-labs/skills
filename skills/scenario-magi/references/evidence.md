# Evidence for the MAGI skill

What the claims in [SKILL.md](../SKILL.md) rest on: about 60 MAGI-2 clips made in December 2026, one
sample per prompt, prompt expansion off in nearly all. Read it when a claim needs its source, or for
the structure of a full prompt.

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
- **Counts**: small groups of seven and eight came back exact.
- **Speech**: checked by transcription. Lines were word for word in English, French, and Japanese.
  Two narration lines once ran together, and whispers can get lost.
- **Game ads from references**: a score counter rose by exactly one per tap, and the end card was
  exact.
- **First and last frame**: both landed, with the end frame's text still sharp.

## What did not

- **Sound**, measured on 20 clips: left and right were almost identical (correlation 0.98 or
  higher), highs were weak, and loudness moved by 14 dB between clips.
- **Reference audio**: the result never matched the supplied clip. A supplied song came back as a
  new track that sang its opening line.
- **2D over several cuts**: a character gained a third hand in one film. An ink-drawn chase kept its
  look, but a planned orbit froze into a held drawing.
- **Continuation**: two clips continued from their last 15 seconds plus last frame. Both kept cast,
  voices, and set. Both showed a small reframe or color shift at the join.
- **Identity over time**: faces can age slightly within a clip, and one person became two.
- **Stop motion**: it came out smooth, not stepped.
- **Late scene change**: two 15 to 20 second "one continuous take" clips changed scene midway.

## The structure of a prompt that ran

Reference to Video, 20 seconds, `16:9`, four reference images, two spoken lines. Both lines were
exact, each from the right speaker. The fourth reference, a creature, kept its design but stayed
small and skipped its action: it had no shot of its own. The scene itself is left out. Fill the
angle brackets from the actual references.

```text
[Reference assets]
@Image1: the location. <What it is, its main objects with exact counts>. Keep <what must not change> exactly.
@Image2: <role>, <age, hair, clothes, props>. Keep <face, clothes, props> exactly.
@Image3: <role>, <age, hair, clothes, props>. Keep <face, clothes, props> exactly.
@Image4: <role>, <body, materials, how it moves>. Keep its shape exactly.

[Overall concept]
20 seconds, 16:9, <format and lens>. <The story in two sentences>. Two short spoken lines, one each.

[Shot progression]
0.0-5.0 seconds
The first frame already shows @Image1: <one camera move>. <One action>.
5.0-10.0 seconds
<Camera move> beside @Image3 as <one action>. <Name> says, <delivery>: "<line>"
10.0-15.0 seconds
Reverse angle, slow push-in on @Image2. <One action>. <Name> says, <delivery>: "<line>"
15.0-20.0 seconds
<Closing action>. The camera cranes up and back in one smooth move.

[Sound]
Only the two spoken lines, each said once. Ambience: <three or four sounds from the scene>. <Music and when it enters, or "No music">. No other voices.

[Global visuals]
Exactly the look of @Image1: <light, palette, grain, focus>.

[Key constraints]
Three characters only: <names>. Each line is spoken once, by the right character, with matching lip movement. Timecodes are instructions only and must not appear in the image. No text, no subtitles, no logos.
```
