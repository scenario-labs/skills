# 4-koma: the four-panel strip

## Format

- Four panels of equal size stacked in one column, read top to bottom. Equal gutters.
- A printed page holds two strips side by side. The right strip reads first, top to bottom, then the
  left strip.
- A short title may sit above panel 1 of each strip.
- Each strip stands alone. A collection keeps one cast and one setting across strips.
- One standalone strip is one image, so its cast needs no character sheet: the strip prompt
  describes each figure. A collection, or a cast that will return, draws the sheets first.
- One strip keeps the parent's style round, proof, cell review and cold read; it has no spreads or
  page sides. A PDF or CBZ of it still carries the right-to-left flag.
- Lettering size: the parent's 2%-of-height floor fits a page of two strips. One strip posted alone
  scrolls on a phone like a webtoon, so it takes the webtoon floor: 2% of the strip's width.

## Structure

The four acts of ki-sho-ten-ketsu, one per panel:

1. **Ki**: the situation, in one clear image.
2. **Sho**: it develops along the expected line.
3. **Ten**: the turn, a new angle on the situation.
4. **Ketsu**: the punchline (the ochi), landing on the reader's last look.

In many gag strips panel 3 carries the setup to its peak and the reversal itself lands in panel 4.
Either way the payoff is in panel 4, never earlier. A cold reader who laughs at panel 3 means the
strip ends one panel late.

## Craft

- One framing for panels 1 to 3 where the joke is timing, so the change in panel 4 lands.
- Backgrounds of a few lines or one flat tone. Chibi or simple figures (gag card in
  [style-cards.md](style-cards.md)).
- One or two balloons per panel, a few words each: the panels are small. Lettering stays large
  enough to read at the strip's printed width.
- A straight character reacting to an absurd one is the common engine. The reaction face is often
  the punchline.
- Before the strip is drawn, write its joke in one sentence ("X, which is funny because Y"). A strip
  whose joke needs explaining, or reads two ways, is rewritten, not drawn (`scenario-comic-creator`,
  dialogue.md, Jokes and gags).
- Four panels are few: the moment the joke turns on (the customer looks up and sees the grin) gets a
  panel. When two panels repeat each other (a close-up of the grin, then the grin again beside the
  customer), merge them and give the freed panel to that moment.
- Panel 3 never shows where panel 4 is going: if the reader can call the punch, the brother who
  walks up to make the mirror wish has already told it.
- The punch panel shows one subject and one reaction; nothing from panel 3 is restaged in its
  background to explain the joke.
- Absurd inside the setting's rules (spirits at a shrine), never against plain human physics.
- A counter, a table or a shelf keeps its size from the place sheet in all four panels; when the
  props do not fit the framing, change the camera, never the furniture.

## Generating strips

- One strip per image in the tallest portrait ratio the schema allows, or one page of two strips.
  Never panel by panel: the four panels must share line and tone.
- Clause for a page of two strips:

```
A page of two vertical 4-koma strips side by side, each four equal panels stacked with equal
gutters. Read right to left: the right strip first, top to bottom, then the left strip. A small
title above panel 1 of each strip. Right strip: P1 ..., P2 ..., P3 ..., P4 .... Left strip:
P5 ..., P6 ..., P7 ..., P8 ....
```

## Cells on a two-strip page

`cells.py detect --rtl` numbers across the strips (right 1, left 1, right 2, ...), because the
strips' horizontal gutters line up across the page. It also returns each strip's title as a cell:
delete the title boxes from `cells.json` first, then renumber the boxes, right strip top to bottom,
then the left strip. The command reads the `cells.json` that `detect` writes.

```bash
python3 -c "import json,sys; p=sys.argv[1]; d=json.load(open(p)); mid=d['size'][0]/2
c=sorted(d['cells'], key=lambda e: (e['box'][0]+e['box'][2]/2 < mid, e['box'][1]))
[e.update(cell=i) for i, e in enumerate(c, 1)]; d['cells']=c; json.dump(d, open(sys.argv[2],'x'), indent=2)" cells.json cells.renumbered.json
```

Check the new order against the script's panel numbers, then pass `--cells cells.renumbered.json` to
`cells.py crop`. The hand-corrected `cells.json` stays as it was.

## Review

- The cold read takes each strip alone: one sentence for the joke, and the panel where it landed.
- The taste review reads the strips as a set: the same cast on model, the same tone densities.
