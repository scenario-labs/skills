# Prompting HappyWan for long clips

The prompt is a shooting script, not a caption. Long prompts are read: at authoring time, prompts of
1,700 to 7,600 characters were followed beat by beat, and stated times were hit to about a second.

## The pattern that worked

1. **Format line.** Length, genre or medium, lens and stock or drawing technique, aspect in words.
2. **References block.** One line per input, saying what it is and what to take from it. Inputs are
   numbered per type in list order: Image 1, Video 1, Audio 1. Describe what the image shows as
   well: the words and the image reinforce each other.
3. **Timed beats.** `0-3s:` or `Shot 2 [6-8s]:`, one action and one camera idea each. Start with "it
   opens on" an action already under way, so the first frame is never empty or black.
4. **Dialogue.** `Name says, in a dry voice: "..."`. Short lines, one per shot. Describe the voice
   in words (age, accent, tone): that is what the model uses. Lines of four to seven words were
   scripted for shots of 1.5 to 2.5 seconds, and the film kept those cuts.
5. **Light and grade.** Palette, one accent color, and what to avoid ("no bloom, no lens flares").
6. **Sound.** The effects in order, then the music and its instruments, or "No music". Add "No
   dialogue" when none is wanted.
7. **Continuity line.** Who is in the film, exact counts, that nobody doubles, merges, or changes
   costume, and what is gone after which shot.

Skeleton:

```text
[Length]-second [genre or medium], [lens, stock, or drawing technique], [aspect in words].

REFERENCES
Image 1: [who or what it is]. [What to take from it.] Match Image 1 exactly in every shot.
Image 2: ...
Video 1: [blockout]. [What to copy, what each stand-in is, which wins.]
Audio 1: [the song to keep exactly as it is].

[Cast rule: who is in the film, exact counts, nobody doubles or changes costume.]
[Front rule: what the subject's front is; it always travels front first.]
[SETUP, with a rider or vehicle: seat, hands, open or enclosed, how it moves.]

0-3s: it opens on [an action already under way]. [Facing, travel direction, camera side.]
3-7s: ...
[Name] says, [voice in words]: "[short line]"

Light and grade: [palette, one accent, what to avoid].
Sound: [effects in order]. [Music and instruments, or "No music".]
```

## Per input type

- **Style images**: describe the medium as a physical process ("watercolor wash and grainy colored
  pencil on white paper, animated on twos") and end the palette with what to leave out.
- **Sheets**: several views or several objects on one image work, and the prompt can point inside
  them ("the bottom-left view", "the brass tool on the left of Image 9"). For a sheet with two views
  of one character, say so: "it shows the same single fox twice; one character, not two". With that
  line and a cast rule, a 10 second test kept one fox.
- **Opening on a still while keeping references**: `image` cannot ride with reference inputs. Open
  beat one on "the full view of Image N, composed exactly like Image N". That gave a close match of
  the composition, with the character already in it. For the exact still, make a separate clip from
  `image` with no references and join the two (`scenario-video`).
- **Readable text**: put it in a reference image and repeat it in the prompt in quotes. A logo on a
  sticker, a word on a radio, and a tag with five words all came out legible.
- **Blockout video**: say it is a rough rehearsal, list every stand-in and what it stands for, say
  the stand-ins must never appear, and end "If the text and Video 1 disagree about motion or camera,
  Video 1 wins." A smooth blockout gives a smooth film; a busy one reads as chaos.
- **Song**: "Use Audio 1 as the soundtrack exactly as it is, from its first beat to its last hit,
  with no other music, no dialogue and no added sound effects." Keep the singer's mouth out of long
  close-ups: wide shots, profile, hair or props across the face.
- **Edit**: one sentence for the change, a description of the new subject, then everything that must
  stay: cuts, camera, framing, performance, lip movement, light, grade, props, sound. Repeat the
  dialogue lines.

## Three lock rules (tested once)

Two failure modes recur: the model adds things the reference does not have, and it breaks scene
logic and orientation. These rules aim to prevent both. Use them, check the result against the
matching checklist items in [limitations.md](limitations.md), and keep what helps.

One 10 second test used rules 1 and 2. The cast count, the set, and facing held. The design lock
lost wherever the script asked for an action the design could not perform. A fox with no mouth was
told to speak and gained a mouth. With no legs, she was told to run and gained legs and arms.

### 1. Lock the design to the reference

After each character, creature, vehicle, or prop line:

```text
Match Image N exactly in every shot: same shape, parts, proportions, colors and markings. Add no new elements, parts, accessories, logos or text, and remove none. If something is not visible in Image N, it does not exist.
```

- When a beat changes the surface (frost, mud, damage), bound it: how much, and when it is gone. "A
  thin film of frost, no spikes or ice growths; it has melted by the next door."
- When a location image contains a person or animal, say whether they are in the film and how many.
- Give every story element its own image. A door the location image lacked, described as "a plain
  gray rectangle, no handle", gained a knob from the middle of the clip.
- Match the action to the design. A character that speaks needs a mouth in its image, and one that
  runs needs legs. Otherwise rewrite the action: a voice off screen, a slide, a hop of the whole
  shape.

Seen without it: "frost forming on its shell" became a full coat of ice spikes that carried into the
next world; one woman in a location image became two or three; a vehicle gained struts and a nose
its sheet does not have.

### 2. State facing and direction in every shot

Say once what the subject's front is, then give the short form in each beat:

```text
[0-4s] PIP flies away from the camera toward the door. Its eye is on its front and faces the door, in its direction of travel. The camera follows from behind, so we see the back of its shell.
```

If the face must be seen, give that its own beat: the camera in front and the subject coming toward
it, or the subject stopping and turning round.

Seen without it: "the camera follows" a one-eyed robot through six doors, and the eye stayed toward
the lens almost throughout, so the robot went through each door backwards.

### 3. Describe the rider and vehicle setup once, then repeat it

Write one sentence and paste it into every beat that shows the vehicle, close-ups included:

```text
SETUP (the same in every shot, wide or close): the pilot sits astride the open leather saddle on top of the serpent, just behind its head, hands on the handlebars, fully in the open air. There is no cockpit, no canopy, no windscreen, no steering wheel and no dashboard anywhere in the film.
```

In an edit, find the source shots that contradict the new setup (interiors, dashboards, another
seat) and say what each becomes. An edit keeps what it is not told to change.

Seen without it: an edit turned powerboats into serpent racers. Exterior shots showed the pilot on
an open saddle, and two close-ups kept the source's closed cockpit with a steering wheel.

## Things to write differently

- Do not hang the story on a number or icon changing on screen.
- Keep each body part or prop to one continuous action. A robot's arm was shown raised before the
  insert of it lifting.
- Material notes ("black felt", "one sweeping stroke") hold for the world but can lose to a
  reference image or to the model's taste for detail.
- A requested aspect in the prompt does not override the `aspectRatio` parameter.
