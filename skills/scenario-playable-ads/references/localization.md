# Languages

A playable can carry every line the viewer reads in several languages and pick one at load.

## How it works

Put every line in `cfg.strings`, one table per language, the same keys in each:

```js
lang: "auto",          // or a code to force one; QA sets it per run
defaultLang: "en",     // used when the device language has no table (else the first table)
strings: {
  en: { cta: "PLAY FREE", hook: "POP {goal} IN {secs}S!", close: "SO CLOSE!", toGo: "{n} to go!" },
  fr: { cta: "JOUER",     hook: "ÉCLATE-EN {goal} EN {secs} S !", close: "PRESQUE !", toGo: "Encore {n} !" }
}
```

- `PA.t(key, vars)` returns the text in `PA.lang`, with `{name}` filled from `vars`. Draw every word
  with it.
- `PA.lang` is picked at boot from `navigator.languages` (`fr-CA` falls back to `fr`), else
  `defaultLang`.
- `cta` sets the CTA label everywhere: the pill, the end card and the side panel. Without it,
  `cfg.ctaLabel` is used in the default language and the runtime's own CTA in another.
- The runtime's own words (the end card's Replay, the default CTA) come in 20 languages through
  `PA.ui(key)`. A game's table overrides them with the same key (`replay`, `cta`).
- A key missing in the viewer's language draws the default language's text and emits
  `missingString`.
- Arabic, Hebrew, Farsi and Urdu draw right to left; the browser shapes the letters.
- Numbers stay live: pass them as `vars`, never bake them into a string.

The template game shows the pattern with English, French, Spanish and Arabic.

## Fonts

- `prep_assets.py` keeps every non-ASCII character the game's text uses (from `src/`, `config.json`
  and `variants.json`) when it subsets the HUD font, so accents stay in the font.
- It prints a note for characters the font has no glyph for. Those draw in the device font.
- For a script the HUD font does not cover (Arabic, Thai, CJK in a Latin display face), embed a
  second font, or accept the device font and check the screenshot. The OFL faces in `assets/fonts/`
  are Latin only. A second font takes two steps:
  1. Add it to the manifest's `fonts` with its own `name` and `text` (the characters it must keep):
     `prep_assets.py` writes `assets/web/<name>.woff2`.
  2. List it in `GAME_CFG`: `fallbackFonts: [{ family: "HudArabic", data: "{{arabic.woff2}}" }]`.
     The runtime loads it, and canvas text falls back to it for each character the HUD font lacks.

## Writing the strings

- Keep each line as short as the English one or shorter: German and French run 20 to 35% longer.
- Write the hook and the honest result lines per language. Never translate a near-fail line into
  something that is no longer true.
- A campaign usually wants one language per file: make a cell per language with `"lang": "fr"`
  ([variants.md](variants.md)). `"auto"` stays for a single multi-market file.

## QA

`qa.py` forces each table in turn, with `--only lang` to run that part alone:

- `lang_<code>_picked`: the page opened with that language forced picks it;
- `no_missing_strings`: no run emits `missingString`;
- `lang_<code>_no_default_language_text`: the idle, active (win), and fail end cards draw no word of
  the default table or of the runtime's English;
- `lang_<code>_text_inside_view`: no text runs past the screen edge on the opening frame or on the
  idle, active, and fail end cards.

Read each `qa/lang_<code>.png`, `qa/lang_<code>_end.png`, `qa/lang_<code>_active_end.png`, and
`qa/lang_<code>_fail_end.png` once: the checks see overflow, not an awkward line break.
