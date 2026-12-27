# Kling V4.5 Preview: what holds, what slips, prompts that ran

From about 40 test clips at authoring time, mostly one per prompt. Read these as tendencies, and
check the 480p draft for the weak spots: Draft Complete keeps the draft's mistakes.

## Reliable

- **Single takes**: most clips asked for one shot had no cut, up to 45 s. Still check the first
  seconds: one 45 s clip cut twice early.
- **Timed cuts**: hard cuts written with seconds ("cut at 8 s") landed on them.
- **Camera paths**: a route with a viewpoint per beat is followed.
- **Looks from text alone**: photoreal, macro, manga ink, flat vector, pixel art, and watercolor
  each held for a whole clip.
- **Speech**: short quoted lines in English, Spanish, Portuguese, and Japanese matched the script.
- **Game interfaces**: icons and bars from a start frame stay fixed while the camera moves.

## Start plus end frame

Both frames are reproduced almost exactly, so the clip is only as good as the weaker one.

- Use two strong stills of the same aspect. Edit the end frame from the start frame, so characters,
  props, and background match.
- If the end frame stays doubtful, pass `startImage` alone and describe the ending.
- The end must be reachable in one believable move within `duration`.
- Whatever the end frame omits fades out on screen. Keep it in both frames, or write how it leaves.
- In the end frame, show a hand with its arm, or leave both out and write when the hand goes. A hand
  alone leaves loose fingers while the arm fades.
- A gradual change can finish all at once near the end frame.
- For one simple action, write a few plain sentences. A long script over the same two frames added
  errors.
- If only the opening jumps, rerun with a clean frame from just after the jump as `startImage`.

## Weak

- Exact counts drift by one or two.
- An object that passes behind something can return in the wrong place.
- Unusual shapes and materials drift to familiar ones from text. Give a `startImage`.
- A large moving object flips when the prompt asks for a view its motion rules out.
- Small acting details, such as a tear forming, barely show.
- Fast feet and long loose fabric smear or split for a few frames.
- Harmless scenes can fail with a generic internal error whose hint names content safety. Reword
  once, within the budget. If that fails too, propose another scene; unattended, report and stop.

## Writing the prompt

- One action and one camera move per timed beat: crowded prompts caused odd motion.
- Describe the action through to its end. A key action missing from a draft either never happened
  (trim earlier action to make time) or fell off camera (change the angle). Rewrite only that shot.
- With a start image, begin from its pose and do not restate the clothing, style, and light it
  shows. A new subject enters from a named side.
- Give each reference image its job: "@Image1 is the courier, @Image2 her scooter, @Image3 the
  watercolor style."
- To fix the opening shot and carry several references, `referenceImages` cannot help: use one
  composed `startImage` that shows them all.

## Prompts that ran

Two prompts, word for word, each run once at 480p with the settings shown. Copy the structure, not
the content: one sentence of story, timed beats with one action and one camera move each, then look,
sound, and rules. A new run gives a new take.

### A. Two speakers in one take

`duration: 10`, `resolution: "480p"`, `aspectRatio: "16:9"`, text only. No cuts. Both lines matched
the script in a transcript, each from the right speaker, and both people stayed the same through the
turn.

```text
Two hikers outside a mountain hut decide to leave before the rain.

0-4s: Medium two-shot at eye level, the camera pushing in slowly. The older hiker looks up at the clouds and says in English, in a calm, low voice: "Rain in an hour."
4-7s: The younger hiker looks at him, smiles and says in English, in a bright voice: "Then we walk fast."
7-10s: They turn and walk away along the path. The camera follows behind them.

The older hiker: a man of about sixty, gray beard, blue jacket. The younger hiker: a woman of about thirty, dark ponytail, gray jacket. Both already wear their backpacks.

Look: live-action film, soft overcast daylight, natural skin, mountains in the background.

Sound: two clear voices, light wind, boots on gravel. No music.

Rules: one continuous shot, no cuts. One speaker at a time with matching lips. Avoid: subtitles, text, other people.
```

Each line names its speaker, language, and tone, and the beats give every speaker a separate window.

### B. Hard cuts at set seconds

`duration: 10`, `resolution: "480p"`, `aspectRatio: "16:9"`, text only. The cuts landed at 3.0 and
6.0 seconds, with no extra ones. The baker and the loaf match across the shots. One addition nobody
asked for: a hand comes in and touches the finished loaf.

```text
A baker makes one loaf of bread, from dough to finished loaf.

0-3s: Close-up of two hands shaping a round ball of dough on a floured table. The camera slides slowly sideways.
3-6s: Hard cut to a medium shot. The baker slides the round loaf into a brick oven on a long wooden peel. The camera pushes in slowly.
6-10s: Hard cut to a close-up of the finished round loaf on a wooden board, golden brown and steaming. The camera moves in slowly.

The baker: a man of about forty, short dark hair, white apron, rolled-up sleeves.

Look: live-action film, warm morning light from a window on the left, shallow focus, flour dust in the air.

Sound: dough on wood, the fire in the oven, the crust crackling. No voices, no music.

Rules: hard cuts only at 3 and 6 seconds. The same baker and the same round loaf throughout. Avoid: text, extra hands.
```

The cut times appear twice, in the beats and in the rules, and the rules name what must stay the
same.
