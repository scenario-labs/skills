# Style and cast

Settle the style on sample pages first. Sheets come second, page art third. A late style change
reaches every sheet and page.

## Style round

1. Pick two pages from the script: one dialogue page and one establishing or action page.
2. Write a prompt for each page and each direction. The style paragraph changes, and so does the
   staging of the same beat: a different layout, camera height and dominant panel, each chosen for
   that direction. One shared skeleton comes back as one composition in four surfaces. Draw the hero
   from a written description, not from the user's photo.
3. Quick lane: draw three directions (two in clear-first mode) on the page with the most words, all
   at once, one image each. Album and Book: three to five directions on both pages. They come from
   [style-library.md](style-library.md) or the same formula, each with two named influences, hard
   rules and a FORBIDDEN list. Add a plain-prompt stock twin of the same page and run the taste
   review in [art-direction.md](art-direction.md). Run them on the model the book will use, the
   top-ranked one at its highest quality. A different model changes the look, so add a second model
   to the round only when the user asks or the first fails the stock twin twice.
4. Show every direction side by side on a contact sheet and let the user pick. Unattended, pick and
   log two reasons in the brief card.
5. Record the winning pages' asset IDs. That page set is the style anchor, and it is reference 1 on
   every later page. Each page prompt says it sets line, color, paper and lettering only, never its
   characters, poses or compositions. An anchor page that is also a story page repeats its staging
   only on purpose: the page script says whether to keep it or restage, and the prompt says the
   same. Before keeping it, inspect the anchor page's cells like a final: kept staging copies its
   defects (a doubled prop, a gray panel ground) into the proof and the final.
   - The anchor's lettering travels with it: its sound effects and balloon words reappear in later
     pages, sheets and edits. Its words belong to its own story page only. Every other page, sheet
     and edit says the anchor's words are never repeated. Sheets carry no name labels.
   - A user who gives sample pages for the look ("match this style"): skip the options and draw one
     direction. Draw it on a page the samples do not show, describe their look in words (line,
     color, paper, lettering), and attach them as style references. A style page drawn on the same
     script page copies their layout. Their staging and words are never copied.
   - A style page drawn before the sheets is redrawn from the sheets before it ships as a story
     page.
6. Never reference a page from a rejected direction.

A direction is written in concrete terms, never as a genre name:

- Line: weight, continuity, ink or pencil or none.
- Tone: flat color, painted, screentone, watercolor, grain.
- Palette: named colors, or "black and white with purposeful blacks".
- Light: soft, hard, time of day.
- Lettering: capitals or mixed case, hand-lettered feel, balloon shape.

## Character sheets

A single standalone image (one 4-koma strip, one post) draws no character sheet: its prompt
describes each figure, and the cast gate is read on that image.

One sheet per recurring character, one row, left to right:

1. Full body, front.
2. Full body, back.
3. Full body, side (profile), only when the character is not simple: a costume, hair or prop that
   reads differently from the side. A simple character gets front and back only.
4. On the right, a larger head-and-shoulders close-up with a calm face, taller than half the body
   height, so the face reads at full detail.

The bodies stand at the same scale on a plain ground, with no text, no name labels and no action
pose. Acting goes on the expression board.

A character with accessories, clothing details, tattoos, a signature prop or a costume closure also
gets a detail sheet. It holds the items only, each drawn large on its own, with its colors and how
it is worn (which wrist, which ear, how it fastens). No full bodies and no headshots: those are on
the sheet. Quick lane: one detail sheet at most per character, only for items the pages show.

With the sheets, write each character's **kit list**: every worn or carried item with its count,
side and place, in screen-independent terms ("one ink gourd, left hip, on a chain; the brush in a
holster on the right hip; a white headband with two tails at the back"). The kit list goes into
every panel prompt that shows the character, and the cell inspection checks every panel against it.

Procedure:

1. Settle the outfit details first: hood, gloves, mask, hair, glasses, and every costume state (day
   clothes, disguise). Give each state its own row. Then generate the sheet in the approved style,
   from the brief or from a photo's signature traits (Photos as identity, below).
2. Inspect it beside the style anchor and beside the other sheets. Drop a sheet that changes the
   style. **Count the hands and arms in every view and in the close-up**: two arms, two hands, each
   joined to a shoulder, five fingers each. A sheet with a third hand or a stray forearm never
   reaches the user: fix it first with a masked edit of that view only (the mask covers the bad
   view; the other views stay pixel for pixel), then count again. Run the taste review on the sheet:
   the face on it is the face on every page, so a generic face is redrawn before the book locks it.
3. When two characters look alike, check they stay distinguishable on one page.
4. File each sheet with its asset ID and a name.
5. Show every sheet and detail sheet to the user at the cast gate, and include them in the delivery
   report. Unattended, save them beside the pages.
6. A sheet blocked by moderation is redone once with neutral wording for clothing and body
   ("athletic tank top", not body-part words), following `scenario-moderation`.

Rules:

- A reference pose is not an instruction. Acting is assigned per panel.
- **A sheet is checked before every use, not once.** A sheet that slipped through with a third hand
  passes it to every page and every edit that attaches it. Count the hands again when the sheet is
  first used for pages.
- **Hands on a sheet: one job each, and say the count.** A close-up where the character does two
  things at once (sips a coffee and types on a laptop balanced on a forearm; presses a headset and
  types) comes back with a third hand: in one cast of seven, two close-ups did. Keep the close-up
  calm, or give each hand one named job ("right hand holds the cup to his lips; left hand on the
  keyboard"), rest every object on a surface (the laptop on a desk, never on an arm), and write
  "exactly two arms and two hands, both joined to the shoulders" into the prompt.
- State age with a build cue on the sheet, such as head height against body. A child drawn too young
  reads as a younger character on every page.
- A lasting change (aging, a new outfit) gets a second sheet beside the original, never a
  replacement.
- Count unnamed recurring figures too: the guard captain, the two sailors. If the reader must
  recognize them across pages, they get a sheet.
- One-off extras stay generic and unnamed.
- A trait the story hides and reveals (gills, a scar under the collar, wings) is drawn in its hidden
  state on the main sheet, and its revealed state on a detail sheet. Pages before the reveal attach
  only the main sheet and say "gills closed and flat, not visible". A sheet that shows the secret
  puts it on every page.
- Anything the character carries in or on something has its holder in the design: an umbrella "in
  its sleeve" needs the sleeve on the bag, or it comes back pasted on the flap.

## Height lineup

After the sheets, draw the whole recurring cast side by side on one flat ground, in the book's
style, at one scale, with a plain door or counter for size: the 40-year-old swim teacher, the
8-year-old boy, the old cook, the tall delivery rider. Write each height in heads and in real terms
("Marisol 1.70 m, about 7 heads; Teo 1.28 m, his head at her chest"). Attach the lineup to every
page where two or more of them share a panel, and write the relation into each group panel. Without
it, a close or low camera makes one adult a giant beside a child, or passengers twice the swimmer's
size.

## Cast gate

Before page 1, reconcile the script with the cast list. Every principal and every recurring figure
has an inspected sheet. A gap found after page 20 costs those pages. A sheet passes when its face is
no longer generic and its costume reads as designed. It does not need a Distinctive verdict. Draw
all the sheets at once, one try each and one redo for a sheet that fails. In a comic from a film
with the user present, or whenever the user asks to choose the cast, draw two design options for
each lead (at most two leads) in the chosen style, let the user pick one per lead, then draw the
other sheets. In clear-first mode a sheet also passes only when the character differs from the
others by silhouette and one costume color at thumbnail size.

## Photos as identity: redesign, never restyle

A sheet drawn with the photo attached traces the real face and changes only the rendering: every
style returns the same realistic person under a different filter. A stylized book draws people its
own way (dot eyes, a one-line nose, a head a third of the body), so the character is redesigned from
scratch in that way, and only the person's signature traits carry over.

1. Write the likeness list as **signature traits**, the ones a caricaturist keeps: hair shape and
   color, facial hair, glasses and their tint, piercings, freckles or marks, skin tone, build,
   apparent age, and the outfit when the user keeps it. Describe a logo or emblem exactly (shape,
   fill, count, arrangement): "three filled diamonds stacked like layered cards, gray to white", not
   "a diamond logo", which comes back as an outline or a figure 8.
2. Attach one image: a character sheet from the style anchor, or, with none, the approved style
   page. It sets the **drawing language** only: head-to-body proportion, how eyes, nose, mouth, ears
   and hands are built, line, color and paper. Leave the photo out of the request.
3. Write the prompt as a new design: "Design a NEW character from scratch in the drawing language of
   image 1; copy only how that book draws people, never that character's identity, face, hair, body
   type or clothes." Name what must not carry over when the guide differs from the person: "the
   guide is a stout dwarf with a round nose; she is slim with a narrow nose", "the guide is a small
   child; this is an adult, about 6.5 heads tall". Say the head count and how eyes, nose and mouth
   are drawn in words too.
4. Check the sheet beside the guide's own cast at thumbnail size: it must read as part of that book.
   Then check each signature trait against the photo. In a stylized book the likeness is the traits,
   not the facial geometry.
5. Get the user's approval (unattended, log the check). Pages use the approved sheet as the identity
   reference, never the photo: "sets face, hair and build, never pose, clothes or background".

Attach the photo only when the user chose a near-photographic likeness and the style renders real
faces (a painted superhero book, a realistic shojo, a polished webtoon). Even then it sets face,
hair and build, and the style anchor sets the look.

Common misses: the guide's body type or nose carries over (name it as off limits and state the
person's build); a small tint is lost, such as lavender lenses that come back clear (name the color
in the trait list and again in the drawing-language paragraph); a sheet drawn before the method
changed keeps the photo's face (redraw it, never patch it).

User character art drawn in another style follows the same steps: its traits become words, and the
art is attached only when its look is the book's look.

## Places

Sizes and layouts left to the model were the most frequent defect in a 16-book review: a counter
that stretched to hold three leaves, a sofa that moved to the middle of the room, a kitchen merged
into the bar, a plant that grew from a pot between two people to the glasshouse roof, a five-floor
block drawn with four, a cab smaller than a street lamp. Each place that needs a sheet gets one,
made with the cast sheets and shown at the cast gate.

**Place sheet**, for every location used on two or more pages or where a scene stages two or more
people, and for every vehicle people sit in. A place seen on a screen, in a photo or on a sign
counts as an appearance: the rival's building on the war-room screen must be the building and the
sign the team walks up to two pages later. Draw the place first, then attach that view wherever the
place appears, in any form:

1. **One wide view** in the book's style, at eye level, empty of cast, with the key furniture and
   fixtures in place. Pages set there attach it.
2. **A labeled top-down plan** (a plain diagram is fine): walls, doors and which way they open,
   windows, every piece of furniture with its real size, which side of a counter or table people
   use, where the cook stands and where the customers sit, the stools numbered, the stove, the
   shelf, the photo. A vehicle plan shows the driver's side, every seat, the doors and the cargo
   area. A stairwell shows one flight, the landing and the turn, with the step count.
3. **A size line** for the place and its key props in real units: "counter 3.6 m long, 45 cm deep,
   bar height; six stools 50 cm apart"; "the plant knee-high in a 30 cm clay pot"; "the block five
   floors, the stairwell windows one per landing"; "door handle a lever at the opening edge, 1 m up,
   hinges on the other side".
4. **How people use it**, written as fact: customers sit along the long side, facing the cook across
   the counter; two people at a table sit on opposite sides; a bed seen side-on has its sleeper
   lying along it; the driver is behind the wheel on the driver's side.

Rules:

- Keep one plan per recurring location: named walls and doors, furniture footprints, fixed
  landmarks, scale.
- Every panel's `CAMERA` line names a position on the plan
  ([story-and-script.md](story-and-script.md)). Check the side seen against the plan: a truck facing
  screen left shows its right side.
- Furniture and fixtures never move, grow or appear between panels. A re-establishing shot is drawn
  from the place sheet, so a light switch on one page is on the next.
- A prop's size is fixed against the place and the cast: it fits its container (a cactus root ball
  the size of its pot), and the framing changes to fit the props, never the props to fit the
  framing.
- Counts the story depends on (floors, steps, stools, chairs) are written as numbers in every prompt
  that shows them, and checked on the image.
- Derive each camera from the plan. A reverse shot flips screen sides and the depth order of
  landmarks. It does not move people through walls.
- Write architecture, not cast, into the shared setting text, once per location. Paste it unchanged
  into every page set there, with the TIME line, and change it only where the script changes the
  place or the hour.
- When prose keeps failing on geometry, use a plain diagram or a simple blockout as a reference, and
  name which parts to take from it.

## Blocking

Characters who jump between seats from one panel to the next break the scene, even when every panel
is well drawn. Block each scene once, before the page scripts:

- Write where each character sits or stands against named furniture ("Mara in her swivel chair
  beside her desk, not behind it; Teo perched on the edge of the side desk") and their screen sides
  in two-shots ("Mara screen left, Teo screen right").
- A character changes place only in a panel that shows the move: stands up, crosses the room, sits
  down beside the other. Write it in that panel's MOVES line. Every other panel repeats the current
  blocking word for word.
- Keep screen sides for the whole scene. Swap them only in a panel that shows the camera crossing to
  the other side.
- Eyelines follow the sides: two characters talking look toward each other. The one at screen left
  looks screen right, the one at screen right looks screen left, also in a single-figure panel where
  the other is off panel. Write the direction into each panel ("looking screen left at Walter, off
  panel"); a model often turns both faces the same way.
- Check the blocking panel by panel and against the previous and next page before any proof runs:
  behind the desk in one panel and on its edge in the next, with no move between, is a continuity
  defect.
- From a video, take the blocking from the frames: who sits where, who stands, and when each one
  moves. Do not invent a new staging for a scene the film already staged.

## Props

- A handled prop needs grip and support views, and its length stated against the body: "blade about
  as long as his leg".
- Track removable items as single objects with states: worn, held, hung.
- A sheet for a prop or mechanism is justified only when text cannot carry the fact.
- Hard cells the script keeps ([page-production.md](page-production.md)) justify a sheet: a
  hand-pose sheet in the book's style (the grip, the handoff, the hand on the oar), or a prop sheet
  showing how it is held and where it pivots. Draw them with the cast sheets, at once.
- A voice card sits beside each speaking character's sheet ([dialogue.md](dialogue.md)).

## Prop and set ledger

Most shipped defects are continuity, not anatomy: a frying pan that becomes a pot, three lids then
five, a wall photo that changes, the wrong boat leaving harbor. Before the pages, list every
recurring prop, vehicle, set piece and fixture:

- One fixed line each, with shape, color, count and facing: "a long-handled steel skillet, one
  handle", "a rack of three lids", "the van, nose to screen right".
- One reference image each, cropped from the first page it appears on, attached to the later pages
  that show it.
- Every panel prompt that shows it copies the line word for word, with its current state and count.
- A handover moves the prop: the giver no longer holds it ("he drops the towel on her head; his own
  neck is bare").
- A prop with a special look keeps it every time: a phantom tower stays an unfilled line drawing.
- A small background vehicle that recurs is a prop: its silhouette stays the same.

## Light, height and bookends

- **Light state per scene**: which lamps are on, the time of day, the weather. It changes only in a
  panel that shows the change.
- **Height in heads** for every character, written into each group panel: "the troll stands a head
  and a half above the goblin, who stands a head above the dwarf".
- **Bookends and callbacks**: a panel scripted "as on page 1" attaches that panel as a reference and
  keeps its left and right. A reverse shot swaps left and right for everything in it.
- **Close-ups** attach the character's headshot every time. A silent reaction close-up drifts off
  model most often.

## State ledger

For every character, one line per page: costume layers, held objects, injuries, location, and a held
pose. Write the state into each panel prompt. Drop references that contradict it.

- A pose holds until the script changes it: "same shot" panels and the next page keep it, in the
  same body description. Ziggy in the Rooster pose on page 5 is still in it at the start of page 6.
- A blur, silhouette or partial figure the script asks for is drawn that way; never sharpen it into
  a full figure.

## Expression board

Useful for leads in a long book: neutral, courtesy, puzzlement, recognition, wonder, enthusiasm,
self-correction, alarm. Compare the faces side by side. Keep adult proportions on adult characters.

## Reference discipline

- About five references per page: the style anchor, the cast on the page, one place or prop.
- Each extra sheet can shift the style. Add one only where text cannot carry the fact, and note why.
- Give every reference a role in the prompt and number them in attachment order.
- Read the reference field's name, limit and array rule from `model_schema_get`. A bare value where
  `array: true` is silently dropped. A model whose schema has no image reference field cannot carry
  the sheets: pick another before the style round.
- Siblings: `scenario-multi-reference` for roles and leaks, `scenario-consistency` for identity and
  trained-model decisions, `scenario-identity-library` for filing a character as a collection.
