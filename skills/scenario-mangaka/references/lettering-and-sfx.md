# Lettering and sound effects

The parent's lettering test decides integrated or overlay. This file adds the manga containers, the
Japanese and English conventions, and sound effects. Write every container into the page prompt as
its own object, as the parent does, so the model never picks the shape.

## Containers

| Container     | Shape                                                                     | Holds                               |
| ------------- | ------------------------------------------------------------------------- | ----------------------------------- |
| Speech        | Smooth oval, tall for Japanese, wide for English, short tail to the mouth | Spoken words                        |
| Thought       | Soft cloud or a trail of small bubbles; or unboxed text                   | Inner voice; shojo floats it free   |
| Whisper       | Dashed outline, smaller lettering                                         | Quiet or secret speech              |
| Shout         | Spiky burst with sharp points                                             | Yelling, shock                      |
| Off-panel     | Tail to the panel edge, or the balloon crossing it                        | A speaker outside the frame         |
| Device        | Zigzag tail or a squared outline                                          | Phone, radio, screen, speaker       |
| Narration     | Rectangle; Japanese runs vertical, near the panel's right                 | Time, place, a narrator             |
| Hand-lettered | No container, small handwritten words beside a figure                     | Mutters, asides, background chatter |

- Off-panel and device tails point to the speaker's side, never to the listener (parent rule).
- Narration stays rare: manga lets the pictures and silence carry time. A square caption on every
  panel reads as a Western comic.
- Reading order holds in every language: within a panel, the top-right container first.

## Japanese lettering

- Text runs in vertical columns, top to bottom, the right column first. Balloons are tall ovals.
- A one- or two-digit number sits upright inside the column as one unit. The long-vowel mark and
  brackets turn with the column.
- Faces by role: speech in a face with Gothic kanji and Mincho kana, or a bold Gothic; narration and
  thoughts in Mincho; shouts in heavy Gothic.
- Books for young readers print small kana (furigana) beside every kanji.
- Size: the parent's capital-height floor applies to one kana's full height, measured on the ink.
- Drawn glyph by glyph (the Pillow fallback): use the vertical forms of 、。… (U+FE11, U+FE12,
  U+FE19), turn ー and brackets a quarter turn clockwise, and set small kana toward the top right of
  their square.
- Proofread every glyph: a reader of Japanese, or a vision reader that transcribes each balloon
  against the script. One wrong stroke fails the lettering test.

Overlay payload for one vertical balloon, a rich layer for `scenario-text-overlay`. Give the block
an explicit width and height: absolute positioning and flex centering of a vertical block rendered
blank in a test.

```json
{
  "html_template": "<link href=\"https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@600&display=block\" rel=\"stylesheet\"><div class=\"b\">{{line1}}<span class=\"tcy\">{{num}}</span>{{line2}}<br>{{line3}}</div>",
  "css": ".b { writing-mode: vertical-rl; width: 220px; height: 480px; margin: 20px; font-family: 'Noto Serif JP', serif; font-size: 44px; line-height: 1.4; color: #111; } .tcy { text-combine-upright: all; }",
  "variables": [
    { "key": "line1", "value": "もう" },
    { "key": "num", "value": "10" },
    { "key": "line2", "value": "年も" },
    { "key": "line3", "value": "待ったんだ！？" }
  ],
  "canvas_width": 260,
  "canvas_height": 520
}
```

Measure each balloon interior on the page first and set the canvas and the block to it.

## English localization

- Keep the right-to-left page. Letter horizontally and centered. In a tall balloon kept for a
  Japanese edition, break the lines into a diamond that fills the oval: short, longer, longest,
  longer, short.
- Number balloons in the script in right-to-left order and check every tail: the text inside reads
  left to right, the balloons do not.
- One case for the whole book, written in the script as it will print (parent rule).
- Decide once how honorifics and untranslatable words are handled, and record it in the brief card.
- An English-only book uses wide ovals sized for the English word count: a short line in a tall
  balloon leaves most of it empty. Only a book that may also ship in Japanese keeps the tall
  balloons, and fills them with the diamond line breaks above.

## Integrated or overlay

- One language and every word exact on the lettering test: integrated.
- Japanese text (no lettering test needed), several languages, or text that will change: overlay,
  with empty balloons in the art sized for the longest language. Without the overlay scripts, follow
  the parent's Pillow fallback (page production, lettering size): a bold condensed face for English,
  and a Japanese font that carries every kana in the script. Draw Japanese one character at a time
  down each column, the right column first, as above, except a one- or two-digit number, drawn as
  one upright unit; never as horizontal lines.
- Japanese and English editions can share art: localizations letter English into the original tall
  balloons.
- Sound effects stay in the art in every mode, unless a repair removes one
  ([manga-checks.md](manga-checks.md)). The overlay adds only a gloss.

## Sound effects

- **Art, not type.** Drawn into the page, sized to the sound, following the motion's arc. Place one
  behind a figure or in front of it to set it in space; it may cross a border.
- **Letterforms.** Heavy rough brush for impacts. Thin trembling strokes for shivers and dread.
  Outlined white letters over black areas. Small soft strokes for quiet sounds.
- **Kana.** Katakana for hard, loud or mechanical sounds, hiragana for soft or gentle ones. Some
  words name a state with no sound at all: silence, a stare, menace.
- **English edition.** Keep the drawn Japanese SFX and add a small typed gloss beside it, or draw
  English SFX into the art as sound shapes. One choice per book, recorded in the brief.
- **Never invented script.** Every SFX is a real word from the script, with its meaning. The
  inspector transcribes it; any mismatch fails as `lettering`. Repair with a masked edit that names
  the exact characters (parent ladder, at most two rounds), then follow Invented script in
  [manga-checks.md](manga-checks.md).
- A few per page, and none for a silent action.

Common words, each with its meaning and a gloss for an English edition:

| SFX      | Sound or state                       | Gloss   |
| -------- | ------------------------------------ | ------- |
| ドン     | A heavy impact, or a dramatic beat   | BOOM    |
| バン     | A bang, a slam                       | BAM     |
| ガシャン | Something breaking, a crash          | CRASH   |
| キキーッ | Brakes or tires squealing            | SCREECH |
| ビュン   | A fast whoosh past the camera        | WHOOSH  |
| ザーッ   | Pouring rain                         | POUR    |
| ゴゴゴ   | A menacing rumble: threat, tension   | RUMBLE  |
| ザワザワ | A crowd murmuring, unease            | MURMUR  |
| ドキドキ | A pounding heart: nerves, excitement | BA-DUMP |
| ゴクッ   | A gulp                               | GULP    |
| ジー     | A long stare                         | STARE   |
| シーン   | Dead silence                         | SILENCE |
| ピカッ   | A flash of light                     | FLASH   |
| ギュッ   | A tight squeeze or grip              | SQUEEZE |
