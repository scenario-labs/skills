# Design: what makes a 3D page worth reading

The judgments below come from building and correcting one launch page (a music box in seven screens)
and from reading the pages listed in [sources.md](sources.md). Values are starting points for a page
1440 wide, to be changed by the subject.

Contents: [Write it first](#write-it-first) · [One idea per screen](#one-idea-per-screen) ·
[Rhythm and silence](#rhythm-and-silence) · [Color](#color) · [Type](#type) · [Copy](#copy) ·
[Phone](#phone) · [What makes a page look generated](#what-makes-a-page-look-generated) ·
[Looking](#looking)

## Write it first

1. Write one sentence for the whole page: what the visitor will know at the end that a photo could
   not tell. "Your hand turns the cylinder, and you write the tune."
2. Write the screens as a list: the sentence each one says, and the single thing the object does
   there. If the object does nothing, use a photo or no picture.
3. Find the **one gesture** that ties the scroll to the subject. Here the scroll turns the crank. A
   watch: the scroll is time. A house: the scroll is the sun. A camera that only circles the object
   is a sign that this step was skipped.
4. Decide where the visitor acts. One real interaction is enough: write a tune, choose a wood, open
   a lid. It must change something they keep: the address, the order, the rest of the page.
5. Walk it in gray boxes with the real text before any material. Lengths cannot be judged on a
   finished set.

## One idea per screen

| Screen                  | Its job                                        | Common fault                                |
| ----------------------- | ---------------------------------------------- | ------------------------------------------- |
| First                   | Name, what it is, the object whole, one action | A slogan that fits any product              |
| Second                  | The gesture that ties scroll and object        | A row of three cards                        |
| Close views, one or two | A detail only 3D can bring near                | A close-up with no information              |
| The turning point       | Apart, inside, open, in use                    | Exploding an object that has nothing inside |
| The act                 | The visitor changes it                         | Controls over the text, or a dead demo      |
| The end                 | The object at rest, price, action              | A second hero with the same words           |

Five to seven screens. Every text block is read on a picture that does not move.

## Rhythm and silence

- **Alternate the distance**: whole, near, very near, whole. Two views at the same distance in a row
  feel like one.
- **Alternate the side** of the text, but only when the object has a reason to cross. It crosses
  while no text is at the center: sections stop about 1.4 screens apart on desktop. On a phone the
  text slides over the picture and 1.15 is enough.
- **Leave the page empty** around the object. Half of the first screen without anything is normal.
- **Rest, then move, then rest.** The object holds for 22% of the way on both sides of a section.
- **One long moment.** Give one section two or three screens, pinned, and slow the subject there.
  Here one tooth bends and slips off its pin while the cylinder turns about ten times slower.
- **Vary the background once.** Where the picture fills the screen, the text stands on an opaque
  sheet. It gives a second surface without a second style.

## Color

- Take the page color from the subject's world: the wall behind it in the reference photo, the
  complement of its main material at low chroma. Here a gray blue sets off walnut and brass.
- Paper white and near black are choices too, but they are the default of every template. A dark
  page needs a dark subject: a lamp, a theater, a nightspot.
- One accent, taken from the object, used for actions and for the state "now", and nowhere else.
  Here the crimson of the felt lining is the button and the note being played.
- Text is a very dark version of the page hue. Pure black on a tint looks pasted on.
- The canvas is transparent, so the page, the shadow and the object share one background.

## Type

- One family. A flared or humanist sans, a serif with character, or the brand's own. A variable font
  cut to the letters of the page weighs about 30 KB.
- Large and light for titles: weight 330, line height 1.02, tracking -0.018 em,
  `text-wrap: balance`. Size with `clamp(min, min(5.9vw, 12.5vh), max)`: the height matters on a
  laptop and on a phone held sideways.
- Two text sizes under the titles, no more. Body around 19 px on desktop, 33 em wide at most.
- `font-display: swap` with a fallback whose metrics are adjusted (`size-adjust`,
  `ascent-override`), or the title moves when the font arrives.

## Copy

- Say what it is, what it does, what it costs, how long it takes. Facts are the style.
- A detail that only the maker knows is worth ten adjectives: "If a pin breaks in thirty years, you
  can mail us the cylinder in an envelope."
- Titles are sentences with a verb, not labels.
- Tell the visitor what the scroll does only if it is not obvious, once, in the first screen, as
  part of the text. No mouse icon.
- Read it aloud with the picture hidden. It must still make sense, because for some visitors the
  picture is hidden.

## Phone

It is another layout, with the same keys. The slot is first, the text follows on an opaque sheet
that slides over the picture. Text and object never share a place. The menu keeps the name and at
most one action. Controls are 44 px. Labels lose their second half. Try 390 x 844, 360 x 640, and
844 x 390: the last one breaks most pages.

## What makes a page look generated

| Sign                                                                      | Instead                                                                         |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Near-black page, violet or cyan glow, gradient on the title               | A background color taken from the subject                                       |
| Object floating and turning forever in the middle                         | It stands on something, casts a shadow, and moves when the visitor does         |
| Particles, stars or a grid floor with no link to the subject              | Nothing                                                                         |
| Three cards with icons under the hero                                     | One screen per idea, or a plain list                                            |
| Small label in capitals above each title, numbered sections 01, 02, 03    | The title alone                                                                 |
| Pills, glass panels and blur over the canvas                              | Text on the page, or on an opaque sheet                                         |
| Every element fades up when it enters                                     | Text is simply there. The object is what moves                                  |
| "Redefine", "elevate", "seamless", "crafted for", "experience the future" | A fact with a number or a verb                                                  |
| Bloom, chromatic aberration and grain at once                             | The light of a real product photo                                               |
| Fake figures: 10k users, 99.9%                                            | Real ones, or none                                                              |
| Same radius, same shadow, same gap everywhere                             | Space that follows the content                                                  |
| Hero with "Scroll to explore" and an arrow                                | Something cut off by the lower edge                                             |
| Default glossy plastic, flat metal                                        | A light setup with cards, real maps at the right scale: `scenario-threejs-look` |

Count the signs on your page. Two or more, and visitors feel it before they read.

## Looking

Read `walk.jpg` for the rhythm, then open every resting screen at full size, desktop and phone. Two
passes, with a list of defects at the end of each:

1. **As an art director.** Where does the eye go first? Is anything cut off by accident? Is the
   object lit from the side the page suggests? Do two screens say the same thing? Is a surface flat,
   a highlight blown out, an edge faceted?
2. **As a first-time visitor on a phone.** What is it? What can I do? What does it cost? Did I miss
   something by scrolling fast? Can I get back?

Correct in one or two rounds, keep the best version, and write down what stays weak. Defects found
this way on the test page, all invisible to a script: metal that read as plastic because its brushed
map repeated every millimeter, pins with ten visible sides, a shadow under the controls, a button
whose changing word moved its neighbors.
