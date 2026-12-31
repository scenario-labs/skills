# HappyWan limits, evidence, and a review checklist

All figures and behaviors are from authoring time, the family's first days on Scenario; prices and
limits were refreshed later. Read caps off `model_schema_get` and prices off `dry_run` before
relying on any number here.

## Contents

1. Contract at authoring time
2. What the eleven films showed
3. Limits to plan around
4. Review checklist
5. Not tested

## 1. Contract at authoring time

Both members share these fields, except where Prime is named.

| Parameter         | Limit                                                                                |
| ----------------- | ------------------------------------------------------------------------------------ |
| `prompt`          | 25,000 characters                                                                    |
| `image`           | first frame, 30 MB; not with any reference input                                     |
| `endImage`        | last frame, 30 MB; not with any reference input                                      |
| `referenceImages` | 50, 30 MB each; not with `extend`                                                    |
| `referenceVideos` | 10, 200 MB each, 2 to 45 s each, 45 s combined; billed                               |
| `referenceAudios` | 10, 15 MB each, 2 to 45 s each, 45 s combined; not with `extend`                     |
| `taskType`        | `auto` (default), `reference`, `edit`, `extend`                                      |
| `resolution`      | `480P`, `720P` (default), `1080P`; Prime adds `4K`                                   |
| `aspectRatio`     | `adaptive` (default), 21:9, 16:9, 4:3, 1:1, 3:4, 9:16; Prime at 4K adds `UHD`, `DCI` |
| `dynamicRange`    | Prime at 4K only: `sdr` (default), `hdr` at extra cost                               |
| `duration`        | 2 to 45 whole seconds, or `-1` for Smart; default 5                                  |
| `audio`           | default `true`; the price was the same on or off                                     |

- Billed seconds were output seconds plus the seconds of every reference or source video.
- On the standard member, 1080P cost four times 480P and twice 720P per second. Prime cost about 1.6
  times the standard member at the same resolution. A 10 second 480P clip with two images was quoted
  80 CU on the standard member and 125 CU on Prime.
- A Smart duration was quoted as a 10 second clip. The real bill is unknown.
- `dry_run` quoted a payload that mixed `image` with `referenceImages`, so it does not validate.
- Outputs were H.264 at 24 fps with stereo AAC. "1080P" meant about the pixel count of 1920 by 1080:
  1440 by 1440 for 1:1, 1664 by 1248 for 4:3, 2206 by 946 for 21:9.
- `edit` output followed the `resolution` setting, not the source size.

Render times, several jobs overlapping, so a range and not a benchmark:

| Job                               | Member   | Minutes         |
| --------------------------------- | -------- | --------------- |
| 20 s, 1 to 3 images               | standard | 18 to 60        |
| 20 s edit at 720P                 | standard | 30              |
| 45 s, 4 to 8 images               | standard | 47 to 59        |
| 30 s, 10 images and a song        | standard | 64              |
| 35 s, 10 images, a video, 3 audio | standard | failed after 83 |
| 35 s, the same inputs             | Prime    | 22              |
| 45 s, first frame only            | Prime    | 11              |
| 30 s, 7 images                    | Prime    | 10              |
| 10 s at 480P, 2 images            | Prime    | 3               |

Progress reached about 85% in the first quarter of a render and stayed there, on jobs that finished
and on jobs that failed.

## 2. What the eleven films showed

Each was checked from one frame per second against its prompt. That catches missing beats, wrong
counts, and drift. It does not catch flicker, motion quality, or anything about sound.

- **Live-action scene, 3 images, 20 s.** Three shots in order and on time, two speakers, characters
  on model to the last frame. A "solid yellow sky" came back as a sunset with a sun.
- **Edit of that scene, 1 image, 20 s.** Source and result match frame for frame: same set-ups, cut
  points, props, and background action. Only the woman changed. The sound was regenerated to the
  same timing, not copied.
- **Watercolor picture book, 3 images, 20 s.** The style held for the whole clip, with white paper
  left empty as asked. One early beat was nearly skipped.
- **Ink animation, 2 images, 20 s.** Every beat, black and white only. The girl stayed a shaded,
  dimensional figure inside the flat ink world, and the tiger was more detailed than asked.
- **Photoreal robot in a forest, 1 image, 20 s.** All beats, but the arm appears raised in a wide
  shot before the insert of it lifting.
- **Stop-motion miniature, 4 images, 45 s.** About fourteen beats in order. A cutaway opening
  vanished and came back, puppets changed places, a felt cat became a real cat.
- **One heroine through four art styles, 8 images, 45 s.** The worlds changed on time and each was
  in its own medium. The heroine stayed a paper figure in the ink and watercolor worlds, and five or
  six copies of her appeared near the end.
- **Side-scrolling game capture, 2 images, 20 s.** One take in a print-like illustrated style. The
  interface stayed fixed and a counter rose. Lives never dropped, and the progress bar filled only
  in the last second.
- **Handheld phone footage, 3 images, 20 s.** One take, convincing phone look, a logo sticker
  legible. A screen showed two hearts where three were asked.
- **Music video, 10 images and a song, 30 s.** The soundtrack is the supplied song, sample-aligned
  for the full length and about twice as loud. Seven people stayed on model. A listener judged the
  lip-sync "not very good", though the prompt asked for perfect sync.
- **Science-fiction short, 10 images, a blockout video, 3 voice clips, 35 s, Prime.** The film
  follows the blockout shot for shot and no stand-in shape is visible. Three people and two
  creatures stay whole to the last shot. A five-word tag is legible. A listener heard new voices,
  not the three supplied ones.

Two more Prime films, reviewed the same way, supplied the facing, setup, and added-parts findings in
[prompting.md](prompting.md).

- **Paper-cut test, Prime, 480P, 2 images, 10 s.** Exactly one fox from a two-view sheet, every beat
  in order, the lamp switched on, flat shapes sharp at 480P. Each beat landed 1 to 2 seconds early,
  leaving a 2.5 second hold. The fox gained a mouth, nose, arms, and legs for the actions it was
  given, and a door described only in words gained a knob.

- **45 second comedy, Prime, 1080P, 3:4, one photo as `image`, no references.** It opened on the
  photo. Ten timed beats and nine short lines of Japanese came back in order, and a transcription
  matched the script. One man, one giant statue, and a small statue added at second 38 kept their
  count and design to the last frame. One prop slip: a bag hung on the man's chest while both hands
  were up.

## 3. Limits to plan around

- **Continuity past 30 seconds may slip.** The first two 45 second stories lost or doubled a
  character or a prop, and followed every beat. That is two films, one take each, on the standard
  member, reviewed at one frame per second. One 45 second film on Prime kept its cast to the end.
  Treat it as a risk to check, not a confirmed limit. No missing or doubled characters in the clips
  of 20 and 30 seconds. The body's IF and THEN list says what to do when it happens.
- **Short clips run fast.** At 10 seconds, beats came early and left a hold at the end.
- **Actions win over the design lock.** A part the action needs is added, however the prompt forbids
  it.
- **Medium follows the reference image**, not the world the character is in.
- **Added parts and multiplied people.** The model embellishes a reference design.
- **Facing and direction of travel** are not inferred from the action.
- **Rider and vehicle setup** can differ between wide shots and close-ups.
- **On-screen counts and state changes** are mostly ignored.
- **Lip-sync to a supplied song** is weak.
- **Voices from audio references** did not transfer in the one test.
- **Beat order** can slip when two beats share a subject.
- **Long jobs on the standard member** failed on release day; Prime finished.

## 4. Review checklist

Make a sheet of one frame per second and read it against the prompt:

```bash
ffmpeg -i out.mp4 -vf "fps=1,scale=-2:300,tile=5x4:padding=4" -q:v 5 sheet-%02d.jpg
```

Size the grid to the clip: `tile=5x2` for 10 seconds, `5x4` for 20. One frame per second at 300
pixels misses small added parts (a mouth, a knob). For those, sheet the subject's region at 4 frames
per second and full height, and put a frame beside its reference image:

```bash
ffmpeg -i out.mp4 -vf "fps=4,crop=iw/2:ih:iw/4:0,scale=-2:480,tile=5x4:padding=4" -q:v 3 dense-%02d.jpg
ffmpeg -i ref.png -i out.mp4 -filter_complex "[1:v]trim=start=9,scale=-2:480[f];[0:v]scale=-2:480[r];[r][f]hstack" -frames:v 1 side.png
```

- [ ] The first frame shows real content, not black, white, or an empty set.
- [ ] Every timed beat is present and in order.
- [ ] Cast count per shot: nobody missing, doubled, or merged, most of all after second 30.
- [ ] Each character still matches its reference in the last shot.
- [ ] Added parts: put a frame next to its reference image and list anything the reference lacks,
      and any person from a location image that was multiplied.
- [ ] Characters are in the medium of their world, not of their reference.
- [ ] Facing against travel: the subject's front points the way it moves in every shot.
- [ ] Rider and vehicle setup is the same in wide shots, close-ups, and interiors.
- [ ] Props keep their shape and state across cuts. Materials are the ones asked for.
- [ ] Readable text and logos are spelled right, with no extra marks on clothes or walls.
- [ ] Interface numbers and icons show each state the script asked for.
- [ ] With a blockout: no stand-in shape is visible, and cuts land where the blockout cuts.
- [ ] For an edit: compare source and result sheets side by side.
- [ ] With a supplied song: a person watches every shot where a mouth is visible.
- [ ] Sound needs a listener. From files alone, only the track's presence, its length, and whether a
      supplied song survived can be checked. Report voice, accent, and lip-sync as unverified
      otherwise.

## 5. Not tested

- Text-only generation, a last frame, `extend`, Smart duration.
- 480P beyond flat shapes, 4K and HDR on Prime, more than ten images, more than one reference video.
- Voice references with one speaker, on either member. A song on Prime.
- Rule 3 of [prompting.md](prompting.md); rules 1 and 2 ran once, in the paper-cut test.
- The same prompt on both members, or against another video family.
