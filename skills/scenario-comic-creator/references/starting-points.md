# Starting points: an idea, a script, images or a video

Every start ends in the same place: a brief card, a script with every printable word, and cast
sheets. Only the route to them changes. Ask the user's rights once in the intake round: they own the
script, the images or the clip, and the people in them agreed to appear. For a child, the person
asking is the parent or guardian. Unattended, when the task gives no rights information, stop before
adapting anything and report what is missing. A published work can be adapted only when it is in the
public domain or its license allows adaptations (CC BY, CC BY-SA): carry the credit the license asks
into the brief card, the manifest and the CBZ. A non-commercial license (NC) rules out commercial
use, and a no-derivatives license (ND) rules out adapting at all. Otherwise never adapt pages,
frames or characters of a published comic, film or show: offer the same story with an original cast
instead.

| Start                  | First output                    | Then                                |
| ---------------------- | ------------------------------- | ----------------------------------- |
| One line               | Loglines, then a short story    | Story bible, staged scenes, pages   |
| An idea, starring you  | Refined idea, cast, photo roles | Sheets from the photos, then pages  |
| A finished script      | Page breakdown, words untouched | Flag overlong balloons, then pages  |
| A half-written story   | Its pages kept, the gaps marked | New beats in its voice, approved    |
| One image or a set     | A panel or splash per image     | Cast from the people, then the gaps |
| A video clip           | Frames and a timed transcript   | Key moments to panels, lines to art |
| The user's own comic   | Its script and manifest         | Recast or restyle (revisions.md)    |
| A text to adapt (Book) | A coverage plan                 | [book-scale.md](book-scale.md)      |

## An idea, starring real people

The user brings a one-line idea and wants to be in it: a manga of themselves and their partner, an
anime with their friends, a comic for a child. Run it as one question round with options:

1. **Refine the idea.** Restate it as three loglines with a title each (hero, want, obstacle). Keep
   every fact the user gave; add no biography, health or family facts about real people.
2. **Write the short story and the bible.** From the chosen logline, the whole story in 150 to 350
   words, then the cast, places and staged scenes
   ([story-and-script.md](story-and-script.md#from-one-line-to-a-short-story)).
3. **Propose the cast.** One line per role from the bible: name, role in the story, age band, one
   visual trait. Mark which roles a real person could play.
4. **Offer a photo for each role.** For each one: "upload a photo of the person who plays them, or I
   design them". Roles can mix. One photo per person; a group photo is cropped to each face.

Then for each photo:

- Upload it (`upload_asset`, then `upload_asset_complete`) at about 2,000 px on the long side.
- Write its **likeness list** from the photo as signature traits: skin tone, hair (shape, color,
  length, parting), facial hair, glasses and their tint, piercings, freckles or marks, build,
  apparent age. These traits survive the style change; never lighten skin, slim, age or de-age, or
  swap ethnicity to fit a genre.
- Redesign the character from scratch in the book's drawing language: the traits as words, a
  character sheet from the style anchor as the only image, and the photo left out of the request
  (Photos as identity in [style-and-cast.md](style-and-cast.md)). Attached, the photo makes every
  style return the same realistic face. The costume comes from the story.
- Check the sheet beside the book's own cast at thumbnail size, then each trait against the photo,
  and show it to the user before any page. Unattended, log the check and continue.
- Pages use the approved sheet, never the photo.
- Real adults stay adult in a manga or anime style; no idealized or sexualized redesign.

## A finished script

- Keep every printed word as written. Fix only typos, and list each fix for the user.
- Split it into pages by beats, then panels, in the page script format
  ([story-and-script.md](story-and-script.md)). A script that already has pages keeps its breaks.
- Flag each balloon past 25 words and each page past 120 printed words in one message, with a
  proposed split. Unattended, split at the sentence break and log it.
- An excerpt numbers its pages from 1 and records each one's script page in the manifest
  (`script_page`).
- Comics introduce names through what people say and do, not through name captions: a name caption
  at first appearance is an edge case, not common practice, and is never offered in showpiece mode.
  When a name, code name or relation stays unclear on the page (a cold reader cannot tell who "Oz"
  is), list it for the user with a suggested fix in their own scene (a line where someone uses the
  name). Clear-first mode keeps its labels ([clear-first.md](clear-first.md)).
- Write the `IMAGE` lines the script lacks. The user's words are the contract; the pictures are
  yours.
- A script rarely settles the look or the faces. Ask both in the one question round, and always
  offer to make them up:
  - **Look**: a named style or format, sample images, or "you choose". On "you choose", run the
    style round, show the directions, and pick one (unattended: pick and log two reasons).
  - **Cast**: for each role, character art the user already has (a sheet, a drawing, a render), a
    photo, a description, or "you design them". On "you design them", draw each sheet from the
    script's descriptions. Roles can mix: art for one, invented for another.
- User character art is an identity reference: face, hair, build, costume, colors. Upload it and
  record which role each file is.
  - In the book's chosen style, with the angles the pages need: it passes the cast gate as the
    sheet. Draw only the missing views from it.
  - In another style: redesign it in the book's drawing language from its traits, as with a photo,
    and leave the art out of the request. Attached, it pulls the book toward its own look.
  - It becomes the style anchor only when the user says its look is the book's look.
- Where the user's art and the script disagree (hair color, age, an outfit), the art wins for looks
  and the script wins for words. List each conflict in the brief card.
- **Photos into a script or book that already has its cast.** When the user brings photos of people
  for a story whose characters already exist, ask before redrawing anyone:
  - which role each photo plays (offer the roles by name, one choice per photo), or replace the
    whole cast;
  - roles nobody takes keep their original design, redrawn in the book's chosen style;
  - the clothes: the person's own clothes from the photo, or the role's costume from the story.
    Default to the role's costume; "their own clothes" puts the photo's outfit on the sheet and the
    kit list. Unattended: match photos to roles by the script's age and gender cues, keep the role's
    costume, and log both.

## A half-written story

The user brings part of a story: some pages scripted, an outline with a few scenes written out, or a
story that stops before its ending.

- Keep every page and line the user wrote, word for word, in their order. Fix only typos and list
  them.
- Fill in the story card ([story-and-script.md](story-and-script.md)) from what they wrote, and list
  the gaps: missing beats, a missing ending, a setup with no payoff.
- Write the missing beats in their voice: their sentence length, their characters' voice cards,
  their tone. Never rewrite their lines to fit yours.
- Mark every new line and beat as new (a tag in the script, a highlight in `story.md`), so the user
  approves exactly what was added at the story review.
- Then run the story check and the sense and consistency check on the whole story, theirs and yours
  together.

## One image or a set

- Upload each image (`upload_asset`, then `upload_asset_complete`). Resize to about 2,000 px on the
  long side first.
- Order the set into a story and write one beat per image: a single image becomes a splash page or
  one panel, a set becomes a sequence.
- Each person who recurs gets a sheet redesigned in the chosen style from the image's signature
  traits, as with a photo ([style-and-cast.md](style-and-cast.md)). Pages use the sheet, never the
  image: a photo in every page drags the rendering toward photography.
- Describe each image's framing in the panel clause (shot size, angle, who stands left and right).
  Attach an image itself only when words fail, by role: "sets the camera angle and the pose only,
  never line, color or faces".
- Write suggested balloons from what the images show, and offer them for rewriting in the one
  question round.

## A video clip

**With the user present, choices come one at a time.** A comic from a film has too many choices for
one message. First list the steps and the points where the user will choose, then ask each choice on
its own, with two or three concrete options and a recommendation, and wait for the answer before the
next:

1. **Style**: two or three directions for this film (a preview of one key moment in each), and color
   and reading direction follow the chosen style.
2. **The leads**: two design options for each of the main characters (at most two leads), in the
   chosen style; the user picks one per lead, then the other sheets follow.
3. **The words**: the film's exact words, or a shortened version (below, step 7).

Unattended, take the recommended option at each point and log it.

0. A clip given as a link: ask before downloading it, and confirm the rights (public domain, an open
   license that allows adaptation, or the user's own clip). Download only the part the book needs.
1. Upload the clip (`upload_asset`, then `upload_asset_complete`). Ask for one under two minutes; a
   longer clip becomes several chapters.
2. Pull frames with `model_run` on `model_scenario-video-to-image-seq`, Scenario's one frame
   extractor (a platform utility, so its id is fixed). Set `frameInterval` to the clip's frame rate
   for one frame a second; halve it for fast action. `jobs_wait` until it completes, then
   `asset_download` the frames.
3. Lay the frames out in order with `scripts/build_book.py sheet` and read the contact sheet once.
   List the shots: start time, who is in frame, the action.
4. Transcribe the speech: `recommend` with `capability="audio2txt"` and the need in the user's words
   ("speaker turns and timestamps for speech balloons"). Prefer the pick whose explanation names
   speaker diarization when two or more people talk. Read its schema: a member that takes audio only
   needs the track pulled first with `model_scenario-audio-extract` (a platform utility).
5. Map moments to panels. Ask the density in the intake round: sparse (three or four panels a page),
   normal (five or six), dense (seven or eight). One beat is a panel, a scene is a page. A clip of
   about ten seconds holds one page of moments. A longer book from a short clip adds scripted beats
   before and after it: say so in the brief card.
6. Cast and places: one sheet per recurring person from the clearest frame, one place sheet from the
   widest frame, in the chosen style. The frames never go into page prompts. Write the scene's
   blocking from the frames: who sits or stands where, screen sides, and each move with its
   timestamp ([style-and-cast.md](style-and-cast.md#blocking)).
7. Lines to balloons, as the user chose:
   - **Shortened** (the default): keep each speaker's words, cut fillers and repeats, and split long
     turns at the sentence break (25 words at most).
   - **Exact**: keep whole exchanges word for word, and choose which exchanges the pages hold
     instead of trimming inside them; a turn past 25 words splits across balloons, never loses
     words.

   Put the timestamp beside each line in the script, so the reviewer can check it against the clip.

8. Restage with words, never by flipping frames. For a right-to-left manga, a chase that runs left
   to right on screen keeps its direction only when the story allows it; otherwise rewrite the panel
   clause (`scenario-mangaka`).

From here the book runs the normal phases: style round, sheets, proofs, finals, review.

## Common mistakes

- Tracing the clip: frames in every page prompt return a photo filter, not a comic.
- One panel per extracted frame: the page reads like a storyboard. Pick the moments that carry the
  story.
- Trusting the transcript's speaker labels: check each turn against the frames before lettering.
- Rewriting the user's script "for flow": their words ship as written unless they say otherwise.
