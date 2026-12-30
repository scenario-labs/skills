# Intake: the guided interview

Ask once, at the start, as one numbered message. Give a default for every question so the user can
answer "go". Then run without further questions. An unattended run takes the defaults and writes
each assumption into the brief card. The exception is a comic from a film with the user present: its
choices come one at a time ([starting-points.md](starting-points.md), A video clip).

## The questions

1. **Story and reader**: a premise in one sentence, or a source text. Who reads it, and what should
   they know, do or feel afterwards? Employees, customers, students or a board make it clear-first
   mode, with at most three takeaways in the client's words ([clear-first.md](clear-first.md)).
   Default: write five loglines, cut the ones the average would write, and offer the best three.
2. **Length**: story pages, plus cover and extras. Default: Quick lane, 8 story pages.
3. **Format**: trim and panels per page. Color and reading direction follow the chosen style (a
   manga style reads right to left in black and white; a webtoon scrolls in color); ask about them
   only to let the user override the style. Default: portrait, four to six panels. A PDF-only book
   with no trim keeps the proportions of the art, and both PDFs get the same page size.
4. **Look**: a preset from the [style menu](style-menu.md), one comic, film or painting they love
   and one they dislike, or "show me options" (a preview of their story in three or four presets).
   Default: a style round with three directions that differ by concept. Unattended with none given,
   take a loved and a disliked reference from the story's place, period and audience, and record
   them as assumptions.
5. **Cast**: who appears, and for each a photo (the user, a partner, a friend, a child:
   [starting-points.md](starting-points.md)), character art the user already has, a description, or
   "you design them". Default: invent the cast from the premise.
6. **Language**: the language of the printed words, and whether other languages follow. Default: the
   user's language, one edition.
7. **Deliverable**: reading PDF, print file, web strip. Default: reading PDF.
8. **Budget and time**: a ceiling on spend and on duration. Default: price the plan, state the
   number and the expected duration (Quick lane about 60 minutes,
   [budget-and-gates.md](budget-and-gates.md)). With the user present, wait for a yes. Unattended,
   proceed when the instructions give a ceiling the estimate fits or say to spend, and otherwise
   stop at the brief card with the estimate.

A number the user gave beats every default. A dedication, cover or back cover is an extra: offer it,
and add it only when the user asks or the page budget allows. Unattended, where the user would pick
(a style, a likeness), pick and log the choice with two reasons.

Album and Book lanes add:

- The recurring cast and how each character changes over the story.
- The chapter plan.
- The source edition and what may be cut.
- Who reviews pages, and how often.
- How sessions hand over to each other.

## Propose options, never a blank page

- No story: write three loglines of one line each. Each names the hero, the want and the obstacle,
  and they differ in genre or tone.
- No look: name four directions in concrete terms (line, tone, palette, lighting, lettering), never
  "make it nice".
- A story that is only a mood: restate it as a five-line beat sketch and ask for corrections once.

## Style references from the user

- Images the user supplies steer the style round only. The approved style anchor replaces them from
  then on.
- A named comic, film or era: name the artists in the look bible and add the traits and one hard
  rule ([art-direction.md](art-direction.md)). The name sets the family and the traits do the work.
  If a team has IP detection on artist styles, or a model refuses a name, keep the traits and drop
  the name (`scenario-moderation`). For a commercial deliverable, the buyer decides whether to name
  living artists. Movements and long-published masters give the same families.
- For published or commercial work, the user confirms they hold the rights to any art they upload as
  a reference.

## Characters from photos

- Confirm the photo rights first ([starting-points.md](starting-points.md)): the people shown agreed
  to appear, and for a child the user is the parent or guardian.
- Ask for one clear front photo in good light with the face unobstructed. A three-quarter photo
  helps. Add a full-body photo when the outfit matters.
- Ask how faithful the likeness should be: recognizable but stylized (default: the character is
  redesigned in the book's drawing language from the photo's signature traits, with the photo left
  out of the request) or near photographic (the photo is attached, for styles that render real faces
  only). See Photos as identity in [style-and-cast.md](style-and-cast.md).
- Judge likeness on the hero sheet, after the style is chosen. The style round draws a provisional
  hero from words, because a photo as the only identity reference pulls every direction toward
  photographic rendering.
- No photo: write the hero's age, hair, build and outfit, and draw the sheet from that.
- Resize a phone photo to about 2,000 px on the long side before uploading.
- The photo's traits set face, hair and build. They never set clothes, pose or background unless the
  user says so.

## Quick settings

Offer these as a short menu beside the look, each with its default, so the user can change one and
say "go". Unattended, take the default for the format and log it.

**Aspect ratio** (width:height of a page or post):

| Ratio           | Fits                                               | Panels per page |
| --------------- | -------------------------------------------------- | --------------- |
| 2:3             | US comic, manga, most print books (default)        | 4 to 7          |
| 5:7             | Manga volume (tankobon)                            | 4 to 7          |
| 3:4             | Franco-Belgian album, A-series print (about 1:1.4) | 4 to 6          |
| 4:5             | Instagram portrait post                            | 1 to 4          |
| 1:1             | Square social post, picture book                   | 1 to 4          |
| 9:16            | Phone screen, stories and reels                    | 1 to 3          |
| 3:2 or 4:3      | Landscape picture book, slides                     | 1 to 3          |
| 16:9            | Widescreen, presentations, video stills            | 1 to 3          |
| Vertical scroll | Webtoon: one tall strip, cut into screens          | 1 per screen    |

**Length**:

| Setting      | Story pages                     | Lane                             |
| ------------ | ------------------------------- | -------------------------------- |
| Single page  | 1                               | Quick                            |
| Short        | 2 to 12 (default: 8)            | Quick                            |
| One chapter  | 13 to 24                        | Album                            |
| Long chapter | 25 to 48                        | Album                            |
| Series       | Several chapters, each 16 to 24 | Album to 120 pages, Book past it |

A series sets the chapter count up front; each chapter ends on a hook and the user can add chapters
later. A long script is split at its scene breaks into chapters, and the user may move a break.

**Language**: "auto" (the language the user wrote the idea in, the default), any language the
lettering fonts cover ([assembly-and-delivery.md](assembly-and-delivery.md)), or two or more
editions. A second language is a lettering pass on the same art, so it needs overlay lettering.

**Reading direction**: follows the style (right to left for manga, vertical for webtoon, left to
right otherwise) unless the user says otherwise.

**Auto-run**: the user can ask to see the brief card, the sheets and the proofs before the finals
(the default with the user present), or to run straight through to the delivered book.

- Pick the closest portrait size the model's schema allows and trim at assembly.
- Size by deliverable: about 1,500 px wide for screen reading, about 2,500 px wide for A4 print at
  300 dpi. Larger sizes cost more and make heavy PDFs.
- Young readers: three to five panels, large lettering, clear shapes. Teens and adults: five to
  seven panels.
- Right-to-left reading: write it into the script and every page prompt. Page files stay in reading
  order, and the printer is told the binding is on the right.

## Estimate before starting

1. Upload the photo and any sheet you already have first. `model_schema_get` on the chosen page
   model, then `model_run` with `dry_run: true` on a representative page payload that uses real
   asset ids: the real size, a placeholder prompt of realistic length, and the uploaded id as the
   reference (repeated up to the real count where the schema allows it). A made-up id fails the dry
   run and prices nothing. With nothing uploaded yet, price the payload without references and price
   it again once the first sheet exists. Real references change the price slightly. Repeat the dry
   run at the proof's quality value ([page-production.md](page-production.md#proof-pass)).
2. Estimate = pages x per-page price x 2, plus pages x proof price, sheets and the style round. The
   ceiling is compared with this total, proofs included.
3. The 2 is the final plus one redraw per page ([budget-and-gates.md](budget-and-gates.md)). A
   mature prompt template spends less of it.
4. Tell the user the number and the page count it buys.

## Brief card

Write it to a file. Every later phase reads it.

```
Title (working):
Lane: Quick | Album | Book
Mode: showpiece | clear-first
Logline:
Reader, and what they know or do afterwards:
Takeaways (clear-first, at most three, in the client's words):
Audience and tone:
Ending feeling:
Pages: story __ + cover __ + extras __
Format: trim __, direction __, color __, panels per page __
Language(s): __ ; lettering mode: integrated | overlay (set after the lettering test)
Look: direction chosen __ ; style anchor asset IDs __
Cast: name, role, photo or description, sheet asset ID
Places:
Source text (Book): edition, chapters in scope, what may be cut
Deliverables:
Budget and estimate:
Clock: started __ ; target __ ; gate log in the project folder
Assumptions made without asking:
```
