/* Playable ad runtime, shared by every game.
 *
 * Sections: config, network adapter, audio, scaling, tweens, input, effects, drawing helpers,
 * end card, main loop, boot. A game calls PA.boot(cfg, game); game provides init(), update(dt, realDt),
 * draw(ctx), and optionally onDown/onMove/onUp(x, y), onTap(x, y) for a second finger's tap, onCancel(x, y) when
 * the browser takes the pointer (pointercancel; without it the game gets onUp), and qa().
 *
 * Coordinates: the game draws in logical units. The play area is at least 720x1280 logical
 * (portrait); wider screens letterbox the play area to 9:16 and draw side panels with the logo and
 * a CTA. No network access, no emoji, sound only after the first touch.
 *
 * Helpers:
 *   PA.idle()                      never-autoplay states: wait (before the first touch), hint (2.5 s idle),
 *                                  timeout (10 s with no input: go to the end card)
 *   PA.idleHold(on)                while on, the 10 s timeout clock stays at zero (the 2.5 s hint clock still runs):
 *                                  for games the player watches on purpose (units marching, a meter filling)
 *   PA.audio.play(...)             a sound never repeats faster than cfg.soundGap s (default 0.3, ~3 a second)
 *   PA.audio.duck(level, sec)      duck the music under a payoff sound, then restore cfg.musicVolume
 *   PA.draw.hintHand(c, from, to)  the hint pointer (assets/web/hand.webp when the project has one, else the
 *                                  v3 mouse-pointer arrow) looping a tap (no `to`) or a drag; it only points;
 *                                  {urgent: true} adds a "tap now" cue for moving or timed targets
 *   PA.draw.banner(c, t, sub, o)   result text on a backing plate
 *   PA.drawEndCard options         logoMaxH, heroH, tagline, art(c, layout)
 *   PA.toClient(x, y)              logical -> client px (for qa() targets)
 *   PA.hasArt / leaveOut / coreArt only what the recording shows: an optional element with no art leaves the
 *                                  level; missing core art is a console error for QA (never a stand-in; the hint
 *                                  pointer's default finger is the one thing drawn in code instead of art)
 *   PA.actor(sheet, o)             a moving sprite from prep_assets "sheets": picks the view from the velocity,
 *                                  mirrors, steps frames by distance or fps, procedural bob/tilt/squash/lean
 * The mute button is always drawn by the runtime (cfg.mute only moves it) and is never the first move.
 *
 * v4 helpers:
 *   PA.t(key, vars) / PA.lang      the viewer's language from cfg.strings
 *   PA.ctaLabel()                  the CTA text: strings[lang].cta, else cfg.ctaLabel
 *   PA.net.cta(source)             source = "pill" | "endcard" | "side" | "ingame": tracked with the CTA
 *   PA.analytics                   the funnel (load, viewable, first_touch, midway, win / near_fail, endcard, cta),
 *                                  sent to the network's logger when it exists
 *   PA.build                       the build stamp from build.py: id, skill, game, variant, network, date
 *   cfg.ctaPolicy                  { pill: false, storeOpenCap: n }
 *   cfg.fallbackFonts              [{ family, data }]: fonts for scripts the HUD font lacks; data is a font
 *                                  token like fontData's, which build.py inlines
 *
 * v7: PA.net.ctaReady(source) says whether a CTA tap would open the store now. On the strict networks (below) the
 * pill, the side panel and any in-game CTA wait for the viewer's first real move (PA.input.plays); the end card
 * keeps the first-tap rule only. The runtime draws its store buttons dimmed and still while ctaReady is false, the
 * storeOpenCap included; a game that draws its own does the same. draw.text takes maxW (fit to width).
 * PA.draw.spotlight(c, shapes, o) dims the screen around the hinted move with soft edges, a hole shaped like the object
 * (rounded rect, ellipse or polygon) and a slowly moving dashed outline; never a hard-edged circle (v7).
 *
 * Network adapter: eleven network targets (v4: ironsource, chartboost) (see its comment). It holds the game until the container says it is
 * viewable (MRAID, Mintegral gameStart), pauses when it stops being viewable, and PA.emit('endcard') /
 * PA.emit('replay') signal gameEnd / gameRetry to the container without a call in game.js.
 */
(function () {
  "use strict";
  const PA = (window.PA = {});

  // ---------- config ----------
  const QA = window.__QA || {};
  PA.cfg = null;
  PA.game = null;
  PA.time = 0; // game time, scaled by timeScale
  PA.realTime = 0;
  PA.timeScale = 1;
  PA.img = {};
  PA.events = window.__events = [];
  // v4: build stamp (build.py writes window.PA_BUILD: id, skill, game, variant, network, date) and the variant
  // overrides (window.PA_VARIANT.cfg, merged into the game's cfg at boot)
  PA.build = window.PA_BUILD || { id: "dev", skill: "4.0.0", variant: "base" };
  PA.emit = function (name, data) {
    PA.events.push({
      name: name,
      t: Math.round(PA.realTime * 100) / 100,
      data: data || null,
    });
    // the end card and Replay tell the network container by themselves, so a game needs no extra call
    if (PA.net) {
      if (name === "endcard") PA.net.gameEnd();
      else if (name === "replay") PA.net.gameRetry();
    }
    if (name === "replay" && PA.input) PA.input.roundTouched = false; // the next tap is this round's first touch
    if (name === "replay") armed = {}; // a finger still down on the old end card opens nothing in the new round
    if (PA.analytics) PA.analytics.observe(name, data);
  };

  // ---------- network adapter ----------
  // The game never talks to a network directly. PA.net.cta() is its only exit and the lifecycle hooks below are
  // its only signals. build.py puts window.NETWORK in the head. Per network (contracts and what is still
  // unconfirmed: the skill's references/networks.md):
  //   meta, moloco            CTA FbPlayableAd.onCTAClick()
  //   google                  CTA ExitApi.exit()                (exitapi.js is loaded by the head)
  //   applovin, unity, mraid  CTA mraid.open(store); wait for ready, hold until viewable, pause on
  //                           viewableChange(false) / exposureChange(0)
  //   mintegral               CTA install(); gameReady() once loaded, start on gameStart(), gameEnd() at the end
  //                           card, gameRetry() on Replay, pause on gameClose()
  //   liftoff                 CTA postMessage('download'); postMessage('complete') at the end card
  //   pangle                  CTA openAppStore()                (the playable SDK is loaded by the head)
  //   ironsource (v4)         CTA dapi.openStoreUrl(); wait for dapi ready, hold until viewable, pause on
  //                           viewableChange({isViewable:false}); start muted when dapi.getAudioVolume() is 0
  //   chartboost (v4)         the MRAID contract (Chartboost serves playables through MRAID 2.0)
  //   web                     local preview: a tap opens the store link in a new tab
  // A tap on a store button opens the store on release (pointerup), on every network.
  const NET = window.NETWORK || "web";
  // containers that speak MRAID: wait for ready, hold until viewable, mraid.open for the CTA
  const MRAID_NETS = {
    applovin: true,
    unity: true,
    mraid: true,
    chartboost: true,
  };
  // AppLovin and Unity publish "the first tap must not open the store"; the generic MRAID file follows them, and
  // so do the v4 targets whose policy is not confirmed (ironsource, chartboost): the strict rule is the safe default
  const FIRST_TAP_NO_STORE = {
    applovin: true,
    unity: true,
    mraid: true,
    ironsource: true,
    chartboost: true,
  };
  // v7: Unity's specification also says the store opens only after gameplay, and a gameplay element that opens it
  // is a deceptive redirect. On the same networks every CTA except the end card's waits for one real move: a tap
  // that reached the game (PA.input.plays), not the pill, the mute button or the side panel. The end card's
  // exception holds only while the end card is up (netEnded), whatever source a caller names.
  // taps counts the tap being judged.
  function ctaReady(source, taps) {
    if (!FIRST_TAP_NO_STORE[NET]) return true;
    if (taps < 2) return false;
    return (source === "endcard" && netEnded) || PA.input.plays > 0;
  }
  // v4 CTA policy, from cfg.ctaPolicy (all optional): { storeOpenCap: n } stops store opens after n (0 = no cap);
  // { pill: false } hides the in-play pill (the end card always keeps its button). Defaults keep the earlier behavior.
  let storeOpens = 0;
  // A touch grants user activation on pointerup, not on pointerdown, and a popup blocker refuses a store tab
  // opened without it. So a cta() called while a pointerdown is handled (a button, onDown, onTap) waits in
  // `armed` until that pointer is released. A hide or a Replay in between drops it.
  let press = null, // the pointerdown being handled: { id, box }, box = the pressed button in client px
    armed = {}; // by pointer id: { box, source }
  const SLIDE_OFF = 16; // client px a finger may roll past the button's edge and still count
  function ctaPolicy() {
    return (PA.cfg && PA.cfg.ctaPolicy) || {};
  }
  function capReached() {
    const cap = ctaPolicy().storeOpenCap || 0;
    return !!cap && storeOpens >= cap;
  }
  // What a store button shows: would a tap on it open the store? Between taps this judges the next one, which
  // PA.input.taps does not count yet; while a pointerdown is handled, it judges that one.
  function ctaOpens(source) {
    return !capReached() && ctaReady(source, PA.input.taps + (press ? 0 : 1));
  }
  let netEnded = false,
    netHold = false;
  function netPause(on) {
    if (netHold === on) return;
    netHold = on;
    armed = {};
    PA.emit(on ? "netHold" : "netResume");
    syncAudio();
  }
  PA.net = {
    name: NET,
    ctaReady: function (source) {
      return ctaOpens(source || "ingame");
    },
    store: function () {
      const ua = navigator.userAgent;
      const ios =
        /iPhone|iPad|iPod/.test(ua) ||
        (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
      return ios ? PA.cfg.store.ios : PA.cfg.store.android;
    },
    // source: "pill" (in-play pill), "endcard", "side" (letterbox panel) or a game's own name ("ingame")
    cta: function (source) {
      source = source || "ingame";
      if (!ctaReady(source, PA.input.taps)) {
        PA.emit("ctaHeld", {
          network: NET,
          source: source,
          played: PA.input.plays > 0,
        });
        return;
      }
      if (capReached()) {
        PA.emit("ctaCapped", {
          network: NET,
          source: source,
          opens: storeOpens,
        });
        return;
      }
      if (press) {
        armed[press.id] = { box: press.box, source: source };
        return;
      }
      storeOpens++;
      PA.emit("cta", { network: NET, source: source });
      try {
        if ((NET === "meta" || NET === "moloco") && window.FbPlayableAd)
          return window.FbPlayableAd.onCTAClick();
        if (NET === "google" && window.ExitApi) return window.ExitApi.exit();
        if (NET === "ironsource" && window.dapi && window.dapi.openStoreUrl)
          return window.dapi.openStoreUrl();
        if (NET === "mintegral" && typeof window.install === "function")
          return window.install();
        if (NET === "pangle" && typeof window.openAppStore === "function")
          return window.openAppStore();
        if (NET === "liftoff") {
          window.parent.postMessage("download", "*");
          if (window.parent !== window) return; // top level = local preview: also open the store link below
        }
        if (window.mraid && window.mraid.open)
          return window.mraid.open(PA.net.store());
      } catch (e) {
        /* fall through to the plain link */
      }
      // outside an ad container (local preview) a user tap opens the store in a new tab. A blocked
      // popup returns null: give its slot back so the next tap can try again
      if (!window.open(PA.net.store(), "_blank")) storeOpens--;
    },
    // end card shown: once per round (PA.emit('endcard') calls it, so a game does not have to)
    gameEnd: function () {
      if (netEnded) return;
      netEnded = true;
      PA.emit("gameEnd");
      try {
        if (typeof window.gameEnd === "function") window.gameEnd(); // Mintegral
        if (NET === "liftoff") window.parent.postMessage("complete", "*"); // Liftoff
      } catch (e) {
        /* optional hook */
      }
    },
    // Replay tapped (PA.emit('replay') calls it)
    gameRetry: function () {
      if (!netEnded) return;
      netEnded = false;
      PA.emit("gameRetry");
      try {
        if (typeof window.gameRetry === "function") window.gameRetry();
      } catch (e) {
        /* optional hook */
      }
    },
    // Calls go() when the container says the ad may run: nothing moves, no hook tween, no music clock before that.
    // Networks without a start signal (Meta, Google, Moloco, Pangle, Liftoff, local preview) start at once.
    whenViewable: function (go) {
      let started = false;
      const begin = function () {
        if (!started) {
          started = true;
          PA.emit("viewable");
          go();
        }
      };
      if (NET === "mintegral" && typeof window.gameReady === "function") {
        window.gameStart = function () {
          if (started) netPause(false);
          else begin();
        };
        window.gameClose = function () {
          if (started) netPause(true);
        };
        try {
          window.gameReady();
        } catch (e) {
          begin();
        }
        return;
      }
      // v4: ironSource DAPI. The calls match what 20+ shipped ads in the teardown use (isReady / "ready",
      // isViewable / "viewableChange" with {isViewable}, getAudioVolume / "audioVolumeChange"); not yet run in
      // ironSource's own preview tool (references/networks.md)
      const dp = window.dapi;
      if (
        NET === "ironsource" &&
        dp &&
        typeof dp.addEventListener === "function"
      ) {
        const onView = function (e) {
          const v = e && typeof e === "object" ? !!e.isViewable : !!e;
          if (v) {
            if (started) netPause(false);
            else begin();
          } else if (started) netPause(true);
        };
        const ready = function () {
          try {
            dp.removeEventListener("ready", ready);
          } catch (e) {
            /* optional */
          }
          // a silent device mutes the ad; sound comes back with the volume only if the viewer had not
          // muted it before, and a mute or unmute the viewer makes meanwhile stands
          let devMuted = false;
          let viewerMuted = false;
          const onVolume = function (vol) {
            const d = Number(vol) === 0;
            if (d === devMuted) return;
            devMuted = d;
            if (d) {
              viewerMuted = audio.muted;
              audio.setMuted(true);
            } else if (audio.muted && !viewerMuted) audio.setMuted(false);
          };
          try {
            onVolume(dp.getAudioVolume());
            dp.addEventListener("audioVolumeChange", onVolume);
          } catch (e) {
            /* volume API optional */
          }
          dp.addEventListener("viewableChange", onView);
          let v = true;
          try {
            v = dp.isViewable();
          } catch (e) {
            /* assume viewable */
          }
          if (v) begin();
        };
        let isReady = false;
        try {
          isReady = dp.isReady();
        } catch (e) {
          isReady = true;
        }
        if (isReady) ready();
        else dp.addEventListener("ready", ready);
        return;
      }
      const m = window.mraid;
      if (MRAID_NETS[NET] && m && typeof m.addEventListener === "function") {
        const on = function (v) {
          if (v) {
            if (started) netPause(false);
            else begin();
          } else if (started) netPause(true);
        };
        const watch = function () {
          try {
            m.addEventListener("viewableChange", on);
          } catch (e) {
            /* MRAID 2 only */
          }
          try {
            m.addEventListener("exposureChange", function (p) {
              on(Number(p) > 0);
            });
          } catch (e) {
            /* MRAID 3 only */
          }
          let v = true;
          try {
            v = m.isViewable();
          } catch (e) {
            /* assume viewable */
          }
          if (v) begin();
        };
        let st = "default";
        try {
          st = m.getState();
        } catch (e) {
          /* assume ready */
        }
        if (st === "loading") m.addEventListener("ready", watch);
        else watch();
        return;
      }
      begin();
    },
  };

  // ---------- analytics (v4) ----------
  // One funnel per round, sent once per step, from the events the runtime and the game already emit:
  //   load (boot) -> viewable -> first_touch -> midway -> win | near_fail -> endcard -> cta (with its source)
  //   plus replay, mute and idle_timeout. midway fires cfg.analytics.midwayAt s after the first touch (default 18).
  // Sinks, each called only when the container defines it (no network request of our own):
  //   meta, moloco  FbPlayableAd.logGameLoad() at load, logLevelComplete(result) at the result,
  //                 logButtonClick(source, x, y) on a CTA
  //   applovin      ALPlayableAnalytics.trackEvent(STARTED | CHALLENGE_SOLVED | CHALLENGE_FAILED | COMPLETED |
  //                 REDIRECT), the names AppLovin's own templates send; the script itself is loaded only with
  //                 build.py --applovin-analytics (an AppLovin-hosted file)
  //   every network window.PA_ANALYTICS(event, payload) when the page defines it (a studio's own hook), and
  //                 parent.postMessage({source:'playable', event, ...}) when cfg.analytics.postMessage is true
  // Each step is also pushed to PA.events as {name:'track', data:{event, ...}} for QA.
  const AL_NAMES = {
    first_touch: "STARTED",
    win: "CHALLENGE_SOLVED",
    near_fail: "CHALLENGE_FAILED",
    endcard: "COMPLETED",
    cta: "REDIRECT",
  };
  PA.analytics = (function () {
    let sent = {},
      firstTouchAt = null,
      midwayTimer = 0;
    function opts() {
      return (PA.cfg && PA.cfg.analytics) || {};
    }
    function send(event, extra, repeatable) {
      if (!repeatable && sent[event]) return;
      sent[event] = true;
      const payload = Object.assign(
        {
          event: event,
          t: Math.round(PA.realTime * 100) / 100,
          network: NET,
          build: PA.build.id,
          variant: PA.build.variant,
          lang: PA.lang || null,
        },
        extra || {},
      );
      PA.events.push({ name: "track", t: payload.t, data: payload });
      // each sink in its own try, so one that throws never keeps the event from the others
      try {
        const fb = window.FbPlayableAd;
        if ((NET === "meta" || NET === "moloco") && fb) {
          if (event === "load" && fb.logGameLoad) fb.logGameLoad();
          if ((event === "win" || event === "near_fail") && fb.logLevelComplete)
            fb.logLevelComplete(event);
          if (event === "cta" && fb.logButtonClick)
            fb.logButtonClick(payload.source || "cta", 0, 0);
        }
      } catch (e) {
        /* analytics never breaks the ad */
      }
      try {
        const al = window.ALPlayableAnalytics;
        if (NET === "applovin" && al && al.trackEvent && AL_NAMES[event])
          al.trackEvent(AL_NAMES[event]);
      } catch (e) {
        /* nor does one sink stop the next */
      }
      try {
        if (typeof window.PA_ANALYTICS === "function")
          window.PA_ANALYTICS(event, payload);
      } catch (e) {
        /* a studio hook that throws */
      }
      try {
        if (opts().postMessage && window.parent && window.parent !== window) {
          // source stays "playable" so a listener can filter on it; a CTA's own source (pill, endcard...)
          // moves to button (it overwrote "playable" on every cta message before)
          const msg = Object.assign({}, payload, { source: "playable" });
          if (payload.source != null) msg.button = payload.source;
          window.parent.postMessage(msg, "*");
        }
      } catch (e) {
        /* a parent that rejects the message */
      }
    }
    return {
      send: send,
      // called by PA.emit for every runtime and game event
      observe: function (name, data) {
        if (name === "start") send("load");
        else if (name === "viewable") send("viewable");
        else if (name === "firstTouch") {
          firstTouchAt = PA.realTime;
          send("first_touch");
        } else if (name === "result") {
          // one outcome a round: the first result counts, a later one of either kind is not a second step
          if (sent.win || sent.near_fail) return;
          const r = data && data.result;
          send(r === "win" ? "win" : "near_fail", { result: r || null });
        } else if (name === "endcard") {
          send("endcard", { result: (data && data.result) || null });
          if (firstTouchAt === null) send("idle_timeout");
        } else if (name === "cta")
          send("cta", { source: (data && data.source) || null }, true);
        else if (name === "mute")
          send("mute", { muted: data && data.muted }, true);
        else if (name === "replay") {
          send("replay", null, true);
          sent = { load: true, viewable: true }; // a new round: the funnel starts again from the first touch
          firstTouchAt = null;
        }
      },
      // the main loop calls this every step: midway is a time mark after the first touch, while the round plays
      tick: function () {
        if (firstTouchAt === null || sent.midway || sent.endcard) return;
        midwayTimer = PA.realTime - firstTouchAt;
        if (midwayTimer >= (opts().midwayAt || 18)) send("midway");
      },
    };
  })();

  // ---------- languages (v4) ----------
  // cfg.strings = { en: {key: "text"}, fr: {...} }; cfg.lang = "auto" (default) | "en" | ...; cfg.defaultLang
  // (else the first table). PA.t(key, vars) returns the text with {name} filled from vars; a missing key returns
  // the default language's text, or the key itself, and emits "missingString" (QA fails on it).
  PA.lang = null;
  const missingSeen = {};
  // v5: the runtime's own words (end-card Replay, the default CTA) in the common ad languages, so a game's
  // string table never has to carry them and a French cell never shows "Replay". A game's table wins.
  const UI = {
    replay: {
      en: "Replay",
      fr: "Rejouer",
      es: "Otra vez",
      de: "Nochmal",
      it: "Rigioca",
      pt: "Jogar de novo",
      nl: "Opnieuw",
      tr: "Tekrar",
      ru: "Ещё раз",
      pl: "Jeszcze raz",
      ar: "أعد اللعب",
      he: "שחק שוב",
      ja: "もう一度",
      ko: "다시 하기",
      zh: "再玩一次",
      "zh-tw": "再玩一次",
      id: "Main lagi",
      th: "เล่นอีกครั้ง",
      vi: "Chơi lại",
      hi: "फिर से खेलें",
    },
    cta: {
      en: "PLAY FREE",
      fr: "JOUER GRATUIT",
      es: "JUGAR GRATIS",
      de: "GRATIS SPIELEN",
      it: "GIOCA GRATIS",
      pt: "JOGAR GRÁTIS",
      nl: "GRATIS SPELEN",
      tr: "ÜCRETSİZ OYNA",
      ru: "ИГРАТЬ БЕСПЛАТНО",
      pl: "GRAJ ZA DARMO",
      ar: "العب مجاناً",
      he: "שחק בחינם",
      ja: "無料でプレイ",
      ko: "무료 플레이",
      zh: "免费玩",
      "zh-tw": "免費玩",
      id: "MAIN GRATIS",
      th: "เล่นฟรี",
      vi: "CHƠI MIỄN PHÍ",
      hi: "मुफ़्त खेलें",
    },
  };
  PA.UI_STRINGS = UI;
  // a runtime word in the viewer's language: the game's table first, then the built-in list, then English
  PA.ui = function (key) {
    const tables = (PA.cfg && PA.cfg.strings) || {};
    const L = PA.lang || "en";
    if (tables[L] && tables[L][key] !== undefined) return tables[L][key];
    const b = UI[key] || {};
    return b[L] || b[L.split("-")[0]] || b.en || key;
  };
  // the CTA text: the game's table (cta) in the viewer's language; else cfg.ctaLabel in the default language;
  // else the built-in CTA in the viewer's language; else cfg.ctaLabel, else "PLAY FREE"
  PA.ctaLabel = function () {
    const cfg = PA.cfg || {};
    const tables = cfg.strings || {};
    const t = tables[PA.lang] || null;
    if (t && t.cta) return t.cta;
    const keys = Object.keys(tables);
    const def =
      cfg.defaultLang && tables[cfg.defaultLang] ? cfg.defaultLang : keys[0];
    if (cfg.ctaLabel && (!PA.lang || PA.lang === def)) return cfg.ctaLabel;
    if (PA.lang && (UI.cta[PA.lang] || UI.cta[PA.lang.split("-")[0]]))
      return UI.cta[PA.lang] || UI.cta[PA.lang.split("-")[0]];
    return cfg.ctaLabel || "PLAY FREE";
  };
  function pickLang(cfg) {
    const tables = cfg.strings || {};
    const keys = Object.keys(tables);
    if (!keys.length) return null;
    const def =
      cfg.defaultLang && tables[cfg.defaultLang] ? cfg.defaultLang : keys[0];
    let want = QA.lang || (cfg.lang && cfg.lang !== "auto" ? cfg.lang : null);
    const cands = want
      ? [want]
      : (navigator.languages || [navigator.language || ""]).map(String);
    for (let i = 0; i < cands.length; i++) {
      const c = cands[i].toLowerCase();
      if (tables[c]) return c;
      const base = c.split("-")[0];
      if (tables[base]) return base;
    }
    return def;
  }
  PA.t = function (key, vars) {
    const cfg = PA.cfg || {};
    const tables = cfg.strings || {};
    const def =
      cfg.defaultLang && tables[cfg.defaultLang]
        ? cfg.defaultLang
        : Object.keys(tables)[0];
    let s = tables[PA.lang] && tables[PA.lang][key];
    if (s === undefined) {
      const mk = PA.lang + ":" + key;
      if (Object.keys(tables).length && !missingSeen[mk]) {
        missingSeen[mk] = true;
        PA.emit("missingString", { key: key, lang: PA.lang });
      }
      s = (tables[def] && tables[def][key]) || key;
    }
    if (vars)
      s = String(s).replace(/\{(\w+)\}/g, function (m, k) {
        return vars[k] !== undefined ? vars[k] : m;
      });
    return s;
  };

  // ---------- audio ----------
  function b64ToBuffer(uri) {
    const bin = atob(uri.slice(uri.indexOf(",") + 1));
    const arr = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    return arr.buffer;
  }
  const audio = (PA.audio = {
    ctx: null,
    master: null,
    bufs: {},
    last: {},
    // sounds asked for before their clip decoded: the first tap creates the context, so its own sound
    // (a pop, a jump) would be silent. They play when the clip is ready, if that is within 0.25 s of wall
    // time: PA.realTime moves at most 0.05 s a frame, so a stalled frame would let a stale sound through.
    early: {},
    music: null,
    musicGain: null,
    wantMusic: false,
    muted: false,
    // the shared mute button flips this; the master gain carries it so every sound and the music follow
    setMuted: function (m) {
      audio.muted = m;
      if (audio.master)
        audio.master.gain.setTargetAtTime(
          m ? 0 : 1,
          audio.ctx.currentTime,
          0.02,
        );
      PA.emit("mute", { muted: m });
    },
    unlock: function () {
      if (audio.ctx) {
        if (audio.ctx.state === "suspended") audio.ctx.resume();
        return;
      }
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      audio.ctx = new AC();
      audio.master = audio.ctx.createGain();
      audio.master.connect(audio.ctx.destination);
      audio.master.gain.value = audio.muted ? 0 : 1;
      const sounds = PA.cfg.sounds || {};
      Object.keys(sounds).forEach(function (k) {
        audio.ctx.decodeAudioData(
          b64ToBuffer(sounds[k]),
          function (b) {
            audio.bufs[k] = b;
            if (k === PA.cfg.music && audio.wantMusic) audio.startMusic();
            const e = audio.early[k];
            delete audio.early[k];
            if (e && Date.now() / 1000 - e.t <= 0.25)
              audio.play(k, e.vol, e.rate);
          },
          function () {
            /* a bad clip only loses its sound */
          },
        );
      });
    },
    play: function (name, vol, rate, minGap) {
      if (!audio.ctx) return;
      const b = audio.bufs[name];
      if (!b) {
        if ((PA.cfg.sounds || {})[name])
          audio.early[name] = { t: Date.now() / 1000, vol: vol, rate: rate };
        return;
      }
      if (audio.ctx.state !== "running") return;
      const now = audio.ctx.currentTime;
      // no sound repeats faster than about 3 times a second (cfg.soundGap, default 0.3 s): rapid repeats grate
      const gap = Math.max(
        minGap || 0,
        PA.cfg.soundGap == null ? 0.3 : PA.cfg.soundGap,
      );
      if (gap && audio.last[name] != null && now - audio.last[name] < gap)
        return;
      audio.last[name] = now;
      const src = audio.ctx.createBufferSource();
      src.buffer = b;
      src.playbackRate.value = rate || 1;
      const g = audio.ctx.createGain();
      g.gain.value = vol == null ? 1 : vol;
      src.connect(g);
      g.connect(audio.master);
      src.start();
    },
    startMusic: function () {
      audio.wantMusic = true;
      const b = audio.ctx && audio.bufs[PA.cfg.music];
      if (!b || audio.music) return;
      audio.music = audio.ctx.createBufferSource();
      audio.music.buffer = b;
      audio.music.loop = true;
      audio.musicGain = audio.ctx.createGain();
      audio.musicGain.gain.value = PA.cfg.musicVolume || 0.4;
      audio.music.connect(audio.musicGain);
      audio.musicGain.connect(audio.master);
      audio.music.start();
    },
    musicTo: function (v, sec) {
      if (!audio.musicGain) return;
      const t = audio.ctx.currentTime;
      audio.musicGain.gain.cancelScheduledValues(t);
      audio.musicGain.gain.setValueAtTime(audio.musicGain.gain.value, t);
      audio.musicGain.gain.linearRampToValueAtTime(v, t + (sec || 0.3));
    },
    // duck the music under a payoff sound, then bring it back to cfg.musicVolume; overlapping ducks extend
    duckUntil: 0,
    duck: function (level, sec) {
      if (!audio.musicGain) return;
      audio.musicTo(level == null ? 0.12 : level, 0.08);
      const until = PA.realTime + (sec || 1);
      if (until <= audio.duckUntil) return;
      audio.duckUntil = until;
      PA.after(
        sec || 1,
        function () {
          if (PA.realTime + 1e-3 >= audio.duckUntil)
            audio.musicTo(PA.cfg.musicVolume || 0.4, 0.4);
        },
        true,
      );
    },
  });

  // ---------- scaling ----------
  let canvas, ctx;
  const view = (PA.view = {
    W: 0,
    H: 0,
    dpr: 1,
    s: 1,
    gx: 0,
    gy: 0,
    gw: 0,
    gh: 0,
    w: 720,
    h: 1280,
    letterbox: false,
  });
  let sideCache = null;
  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const W = window.innerWidth,
      H = window.innerHeight;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    canvas.style.width = W + "px";
    canvas.style.height = H + "px";
    let gw = W,
      gh = H;
    view.letterbox = W / H > 0.75;
    if (view.letterbox) gw = Math.round((H * 9) / 16);
    const s = gw / gh < 720 / 1280 ? gw / 720 : gh / 1280;
    Object.assign(view, {
      W: W,
      H: H,
      dpr: dpr,
      s: s,
      gx: Math.round((W - gw) / 2),
      gy: 0,
      gw: gw,
      gh: gh,
      w: gw / s,
      h: gh / s,
    });
    sideCache = null;
    if (PA.game && PA.game.resize) PA.game.resize();
  }
  PA.toLogical = function (cx, cy) {
    return { x: (cx - view.gx) / view.s, y: (cy - view.gy) / view.s };
  };
  PA.toClient = function (x, y) {
    return { x: view.gx + x * view.s, y: view.gy + y * view.s };
  };

  // ---------- tweens and timers ----------
  const tweens = [];
  PA.ease = {
    linear: function (t) {
      return t;
    },
    outQuad: function (t) {
      return t * (2 - t);
    },
    inQuad: function (t) {
      return t * t;
    },
    inOutQuad: function (t) {
      return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
    },
    outCubic: function (t) {
      return 1 - Math.pow(1 - t, 3);
    },
    outBack: function (t) {
      const c = 1.70158;
      return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2);
    },
    outElastic: function (t) {
      return t === 0 || t === 1
        ? t
        : Math.pow(2, -10 * t) *
            Math.sin((t * 10 - 0.75) * ((2 * Math.PI) / 3)) +
            1;
    },
  };
  // real: run on unscaled time (UI during slow-mo)
  PA.tween = function (obj, to, dur, opts) {
    opts = opts || {};
    const tw = {
      obj: obj,
      to: to,
      from: {},
      dur: dur,
      t: -(opts.delay || 0),
      ease: PA.ease[opts.ease || "outQuad"],
      done: opts.done,
      real: !!opts.real,
    };
    tweens.push(tw);
    return tw;
  };
  PA.after = function (sec, fn, real) {
    return PA.tween({}, {}, sec, { done: fn, real: real });
  };
  // stop running tweens on obj (optionally only those touching prop), so a newer change wins
  // drop every pending tween and PA.after timer: call it when a game restarts (Replay)
  PA.clearTweens = function () {
    tweens.length = 0;
    PA.setTimeScale(1);
    audio.musicTo(PA.cfg.musicVolume || 0.4, 0.2); // undo any ducking left by the last round
  };
  PA.killTweens = function (obj, prop) {
    for (let i = tweens.length - 1; i >= 0; i--)
      if (tweens[i].obj === obj && (!prop || prop in tweens[i].to))
        tweens.splice(i, 1);
  };
  // slow-mo helper: always use this instead of tweening PA.timeScale directly
  PA.setTimeScale = function (v, dur) {
    PA.killTweens(PA, "timeScale");
    if (dur) PA.tween(PA, { timeScale: v }, dur, { real: true });
    else PA.timeScale = v;
  };
  function updateTweens(gd, rd) {
    for (let i = tweens.length - 1; i >= 0; i--) {
      const tw = tweens[i];
      tw.t += tw.real ? rd : gd;
      if (tw.t < 0) continue;
      for (const k in tw.to) if (!(k in tw.from)) tw.from[k] = tw.obj[k]; // start values are read when the delay ends
      const p = Math.min(1, tw.t / tw.dur),
        e = tw.ease(p);
      for (const k in tw.to)
        tw.obj[k] = tw.from[k] + (tw.to[k] - tw.from[k]) * e;
      if (p >= 1) {
        tweens.splice(i, 1);
        if (tw.done) tw.done();
      }
    }
  }

  // ---------- input ----------
  const input = (PA.input = {
    down: false,
    x: 0,
    y: 0,
    sx: 0,
    sy: 0,
    idle: 0, // seconds since the last input: the 2.5 s hint
    idleT: 0, // the same, for the 10 s timeout; held at zero while the game says the player is not the hold-up
    hold: false,
    touched: false, // stays true after the first round: it drives the wait and hint states
    roundTouched: false, // reset by Replay, so each round sends its own firstTouch
    taps: 0,
    plays: 0, // v7: taps that reached the game (not a CTA, a control such as Replay, the mute button or the side panel)
    id: null,
  });
  let hits = [],
    hitsNext = [];
  // games register clickable rects while drawing; hit-testing uses the last drawn frame
  // o.cta marks a store button (the pill, the end card) and o.control a button outside the gameplay
  // (Replay, a menu): a tap on either is not a move, so it never unlocks the store on a strict network
  PA.hit = function (x, y, w, h, fn, o) {
    hitsNext.push({
      x: x,
      y: y,
      w: w,
      h: h,
      fn: fn,
      cta: !!(o && o.cta),
      control: !!(o && o.control),
    });
  };
  function onDown(e) {
    dropCta(e); // its release never came
    press = { id: e.pointerId, box: null };
    try {
      handleDown(e);
    } finally {
      press = null;
    }
  }
  // the release of a press on a store button: every store rule is checked again, at this moment
  function releaseCta(e) {
    const a = armed[e.pointerId];
    if (!a) return;
    dropCta(e);
    const b = a.box;
    if (
      b &&
      (e.clientX < b.x - SLIDE_OFF ||
        e.clientX > b.x + b.w + SLIDE_OFF ||
        e.clientY < b.y - SLIDE_OFF ||
        e.clientY > b.y + b.h + SLIDE_OFF)
    )
      return;
    PA.net.cta(a.source);
  }
  function dropCta(e) {
    delete armed[e.pointerId];
  }
  function handleDown(e) {
    e.preventDefault();
    // before the container shows the ad, or while it hides it, a tap must not start sound or play
    if (!live || netHold || paused) return;
    audio.unlock();
    // the mute button is a control, not a move: it neither starts the game nor the music
    if (
      muteHit &&
      !(
        view.letterbox &&
        (e.clientX < view.gx || e.clientX > view.gx + view.gw)
      )
    ) {
      const q = PA.toLogical(e.clientX, e.clientY);
      if (
        q.x >= muteHit.x &&
        q.x <= muteHit.x + muteHit.w &&
        q.y >= muteHit.y &&
        q.y <= muteHit.y + muteHit.h
      ) {
        input.idle = input.idleT = 0;
        muteHit.fn();
        return;
      }
    }
    countTap();
    if (
      view.letterbox &&
      (e.clientX < view.gx || e.clientX > view.gx + view.gw)
    ) {
      if (sideCtaHit(e.clientX, e.clientY)) {
        press.box = sideBtn;
        PA.net.cta("side");
      }
      return;
    }
    const p = PA.toLogical(e.clientX, e.clientY);
    for (let i = hits.length - 1; i >= 0; i--) {
      const h = hits[i];
      if (p.x >= h.x && p.x <= h.x + h.w && p.y >= h.y && p.y <= h.y + h.h) {
        if (!h.cta && !h.control) credit();
        const o = PA.toClient(h.x, h.y);
        press.box = { x: o.x, y: o.y, w: h.w * view.s, h: h.h * view.s };
        h.fn(p.x, p.y);
        return;
      }
    }
    if (input.id !== null) {
      // PA.input tracks one pointer, so a drag never jumps fingers. A second finger's tap still reaches a game
      // whose verb is a tap (onTap); a game without one ignores it, and it is not a move.
      if (PA.game.onTap) {
        credit();
        PA.game.onTap(p.x, p.y);
      }
      return;
    }
    credit();
    input.id = e.pointerId;
    input.down = true;
    input.x = input.sx = p.x;
    input.y = input.sy = p.y;
    if (PA.game.onDown) PA.game.onDown(p.x, p.y);
  }
  function countTap() {
    if (PA.cfg.music) audio.startMusic(); // any first tap starts the music, buttons included
    input.taps++; // the mute button never counts
    input.touched = true;
    if (!input.roundTouched) {
      input.roundTouched = true;
      PA.emit("firstTouch");
    }
    input.idle = input.idleT = 0;
  }
  // a tap counts as a move only in play: one on the end card, outside its buttons, reaches no game
  function credit() {
    if (!netEnded) input.plays++;
  }
  function onMove(e) {
    if (e.pointerId !== input.id) return;
    const p = PA.toLogical(e.clientX, e.clientY);
    input.x = p.x;
    input.y = p.y;
    input.idle = input.idleT = 0;
    if (PA.game.onMove) PA.game.onMove(p.x, p.y);
  }
  function onUp(e) {
    if (e.pointerId !== input.id) return;
    input.id = null;
    input.down = false;
    input.idle = input.idleT = 0;
    if (PA.game.onUp) PA.game.onUp(input.x, input.y);
  }
  // a cancelled pointer is not a release: a game that can tell them apart gets onCancel, never a drop
  function onCancel(e) {
    if (e.pointerId !== input.id) return;
    if (!PA.game.onCancel) return onUp(e);
    input.id = null;
    input.down = false;
    input.idle = input.idleT = 0;
    PA.game.onCancel(input.x, input.y);
  }

  // never-autoplay states, the same for every game:
  //   wait:    no touch yet. Hold the gameplay clock, keep the screen alive, loop the hand on a real good move
  //   hint:    touched, finger up, 2.5 s without input: the hand points at the next good move (it never moves it)
  //   timeout: 10 s without any input (before or after the first touch): go to the end card
  // Nothing ever plays a move for the player.
  PA.HINT_AFTER = 2.5;
  PA.IDLE_TIMEOUT = 10;
  PA.idle = function () {
    const i = input,
      free = !i.down;
    return {
      wait: !i.touched,
      hint: free && (!i.touched || i.idle >= PA.HINT_AFTER),
      timeout: free && i.idleT >= PA.IDLE_TIMEOUT,
    };
  };
  // a game calls this every frame with whether the player is busy (watching a push, waiting on a meter);
  // games that never call it keep the plain 10 s timeout
  PA.idleHold = function (on) {
    input.hold = !!on;
    if (input.hold) input.idleT = 0;
  };
  // a preset draws only what the recording shows, and never a code stand-in for missing art (a game's own
  // code may still draw what the recording shows, such as a scrolling level). At init a preset:
  //   PA.hasArt(slot)               the image is there
  //   PA.leaveOut(what, slot)       an optional element with no art leaves the level, and the game works without it
  //                                 (a console warning and a 'leftOut' event say so; never a stand-in)
  //   PA.coreArt([[slot, what]])    the art the preset cannot work without. A missing one means the recording does not
  //                                 show it, so the preset does not match the game: reported as a console error, which
  //                                 fails QA; the game itself keeps running (another genre, a full build, or a part)
  PA.hasArt = function (slot) {
    const im = slot && PA.img[slot];
    return !!(im && im.width);
  };
  PA.leaveOut = function (what, slot) {
    console.warn(
      "left out of the level: " +
        what +
        " (no art in slot '" +
        slot +
        "'; the recording does not show it)",
    );
    PA.emit("leftOut", { what: what, slot: slot });
  };
  PA.coreArt = function (list) {
    const miss = (list || []).filter(function (r) {
      return !PA.hasArt(r[0]);
    });
    if (miss.length)
      console.error(
        "this preset does not match the game: no art for " +
          miss
            .map(function (r) {
              return r[1] + " (slot '" + r[0] + "')";
            })
            .join("; ") +
          ". If the recording shows it, make it from that frame; if not, pick another genre, build from the template, or" +
          " give the preset a part that works without it",
      );
    return miss;
  };

  // ---------- effects ----------
  PA.makeFx = function () {
    const fx = { parts: [], texts: [] };
    fx.burst = function (x, y, o) {
      o = o || {};
      const n = o.n || 12;
      for (let i = 0; i < n && fx.parts.length < 900; i++) {
        const a = Math.random() * Math.PI * 2,
          sp = (o.speed || 300) * (0.35 + Math.random() * 0.75);
        fx.parts.push({
          x: x,
          y: y,
          vx: Math.cos(a) * sp,
          vy: Math.sin(a) * sp - (o.lift || 0),
          g: o.gravity || 0,
          life: (o.life || 0.6) * (0.7 + Math.random() * 0.6),
          t: 0,
          size: (o.size || 9) * (0.6 + Math.random() * 0.8),
          color: o.colors
            ? o.colors[(Math.random() * o.colors.length) | 0]
            : "#fff",
          rot: Math.random() * 6,
          vr: (Math.random() - 0.5) * 14,
          shape: o.shape || "rect",
          drag: o.drag || 2.5,
          add: !!o.additive,
        });
      }
    };
    fx.text = function (x, y, str, o) {
      o = o || {};
      fx.texts.push({
        x: x + (Math.random() - 0.5) * 20,
        y: y,
        str: str,
        t: 0,
        life: o.life || 0.7,
        size: o.size || 30,
        color: o.color || "#fff",
        rise: o.rise || 70,
      });
      if (fx.texts.length > 60) fx.texts.shift();
    };
    fx.update = function (dt) {
      for (let i = fx.parts.length - 1; i >= 0; i--) {
        const p = fx.parts[i];
        p.t += dt;
        if (p.t >= p.life) {
          fx.parts.splice(i, 1);
          continue;
        }
        const k = Math.exp(-p.drag * dt);
        p.vx *= k;
        p.vy = p.vy * k + p.g * dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.rot += p.vr * dt;
      }
      for (let i = fx.texts.length - 1; i >= 0; i--) {
        const t = fx.texts[i];
        t.t += dt;
        if (t.t >= t.life) fx.texts.splice(i, 1);
      }
    };
    fx.draw = function (c) {
      for (const p of fx.parts) {
        const a = 1 - p.t / p.life;
        c.globalAlpha = Math.min(1, a * 1.6);
        c.globalCompositeOperation = p.add ? "lighter" : "source-over";
        c.fillStyle = p.color;
        if (p.shape === "circle") {
          c.beginPath();
          c.arc(p.x, p.y, p.size * (0.4 + a * 0.6), 0, 7);
          c.fill();
        } else if (p.shape === "spark") {
          // four-point star
          const s = p.size * (0.5 + a * 0.5);
          c.beginPath();
          c.moveTo(p.x, p.y - s);
          c.lineTo(p.x + s * 0.25, p.y - s * 0.25);
          c.lineTo(p.x + s, p.y);
          c.lineTo(p.x + s * 0.25, p.y + s * 0.25);
          c.lineTo(p.x, p.y + s);
          c.lineTo(p.x - s * 0.25, p.y + s * 0.25);
          c.lineTo(p.x - s, p.y);
          c.lineTo(p.x - s * 0.25, p.y - s * 0.25);
          c.closePath();
          c.fill();
        } else {
          c.save();
          c.translate(p.x, p.y);
          c.rotate(p.rot);
          c.fillRect(-p.size / 2, -p.size / 4, p.size, p.size / 2);
          c.restore();
        }
      }
      c.globalAlpha = 1;
      c.globalCompositeOperation = "source-over";
      for (const t of fx.texts) {
        const p = t.t / t.life,
          pop =
            p < 0.15 ? 0.6 + (p / 0.15) * 0.6 : 1.2 - Math.min(0.2, p - 0.15);
        c.globalAlpha = p > 0.7 ? (1 - p) / 0.3 : 1;
        PA.draw.text(c, t.str, t.x, t.y - t.rise * PA.ease.outQuad(p), {
          size: t.size * pop,
          color: t.color,
        });
      }
      c.globalAlpha = 1;
    };
    return fx;
  };
  // ---------- ambient layer (v7.3) ----------
  // A skin's weather: GAME_CFG.ambient = { kind: "snow" | "rain" | "leaves" | "petals" | "embers" | "fireflies" |
  // "confetti", density: 1, colors: [...], alpha: 1 }. The runtime updates it and draws it over the game each frame;
  // a game that wants it under its HUD calls PA.ambient.draw(c) itself at that point of its own draw (in view
  // units, outside any world transform), and the runtime then skips its own pass for that frame.
  const AMBIENT = {
    snow: {
      n: 70,
      vy: [60, 150],
      vx: [-25, 25],
      size: [3, 8],
      sway: 26,
      shape: "dot",
      colors: ["#ffffff", "#e8f3ff"],
      a: 0.85,
    },
    rain: {
      n: 90,
      vy: [900, 1300],
      vx: [-140, -90],
      size: [14, 26],
      sway: 0,
      shape: "streak",
      colors: ["#cfe4ff"],
      a: 0.4,
    },
    leaves: {
      n: 26,
      vy: [70, 150],
      vx: [-70, 30],
      size: [9, 16],
      sway: 50,
      shape: "leaf",
      colors: ["#e8792a", "#c9471d", "#f2b632", "#8f3b1b"],
      a: 0.95,
    },
    petals: {
      n: 30,
      vy: [50, 110],
      vx: [-40, 40],
      size: [7, 12],
      sway: 44,
      shape: "leaf",
      colors: ["#ffc2dd", "#ff9cc6", "#ffffff"],
      a: 0.9,
    },
    embers: {
      n: 36,
      vy: [-150, -60],
      vx: [-25, 25],
      size: [3, 6],
      sway: 22,
      shape: "glow",
      colors: ["#ffb040", "#ff7a2a", "#ffe08a"],
      a: 0.9,
    },
    fireflies: {
      n: 22,
      vy: [-14, 14],
      vx: [-14, 14],
      size: [3, 5],
      sway: 40,
      shape: "glow",
      colors: ["#eaff8a", "#b8ff6a"],
      a: 0.9,
      blink: true,
    },
    confetti: {
      n: 40,
      vy: [110, 220],
      vx: [-40, 40],
      size: [8, 13],
      sway: 34,
      shape: "leaf",
      colors: ["#ff4a6a", "#ffd23a", "#4ad0ff", "#7cff6b", "#ffffff"],
      a: 0.95,
    },
  };
  PA.ambient = (function () {
    const A = { parts: [], spec: null, drawn: false };
    function rnd(r) {
      return r[0] + Math.random() * (r[1] - r[0]);
    }
    function spawn(p, anywhere) {
      const s = A.spec,
        v = PA.view,
        up = s.vy[1] <= 0;
      p.x = Math.random() * (v.w + 120) - 60;
      p.y =
        anywhere || s.blink
          ? Math.random() * v.h
          : up
            ? v.h + 20
            : -20 - Math.random() * 60;
      p.vx = rnd(s.vx);
      p.vy = rnd(s.vy);
      p.size = rnd(s.size);
      p.ph = Math.random() * 6.28;
      p.sp = 0.8 + Math.random() * 1.6;
      p.color = s.colors[(Math.random() * s.colors.length) | 0];
      return p;
    }
    A.set = function (o) {
      A.parts = [];
      A.spec = null;
      if (!o) return;
      if (typeof o === "string") o = { kind: o };
      const base = AMBIENT[o.kind];
      if (!base) return;
      const s = (A.spec = Object.assign({}, base, { kind: o.kind }));
      if (o.colors) s.colors = o.colors;
      if (o.alpha != null) s.a = o.alpha;
      const n = Math.min(
        160,
        Math.round(s.n * (o.density == null ? 1 : o.density)),
      );
      for (let i = 0; i < n; i++) A.parts.push(spawn({}, true));
    };
    A.update = function (dt) {
      const s = A.spec,
        v = PA.view;
      if (!s) return;
      for (const p of A.parts) {
        p.ph += p.sp * dt;
        p.x += (p.vx + Math.cos(p.ph) * s.sway) * dt;
        p.y += (p.vy + (s.blink ? Math.sin(p.ph * 0.7) * s.sway : 0)) * dt;
        if (p.y > v.h + 30 || p.y < -90 || p.x < -90 || p.x > v.w + 90)
          spawn(p, false);
      }
    };
    A.draw = function (c) {
      const s = A.spec;
      A.drawn = true;
      if (!s) return;
      c.save();
      for (const p of A.parts) {
        const tw = s.blink ? 0.5 + 0.5 * Math.sin(p.ph * 2.2) : 1;
        c.globalAlpha =
          s.a *
          (0.55 +
            (0.45 * (p.size - s.size[0])) / (s.size[1] - s.size[0] || 1)) *
          tw;
        c.fillStyle = c.strokeStyle = p.color;
        if (s.shape === "streak") {
          c.lineWidth = 2;
          c.beginPath();
          c.moveTo(p.x, p.y);
          c.lineTo(p.x - (p.vx / p.vy) * p.size, p.y - p.size);
          c.stroke();
        } else if (s.shape === "leaf") {
          c.save();
          c.translate(p.x, p.y);
          c.rotate(p.ph);
          c.scale(1, 0.45 + 0.4 * Math.sin(p.ph * 1.7));
          c.beginPath();
          c.ellipse(0, 0, p.size, p.size * 0.55, 0, 0, 7);
          c.fill();
          c.restore();
        } else if (s.shape === "glow") {
          c.globalCompositeOperation = "lighter";
          c.globalAlpha *= 0.35;
          c.beginPath();
          c.arc(p.x, p.y, p.size * 2.6, 0, 7);
          c.fill();
          c.globalAlpha /= 0.35;
          c.beginPath();
          c.arc(p.x, p.y, p.size * 0.8, 0, 7);
          c.fill();
          c.globalCompositeOperation = "source-over";
        } else {
          c.beginPath();
          c.arc(p.x, p.y, p.size / 2, 0, 7);
          c.fill();
        }
      }
      c.restore();
    };
    return A;
  })();
  const shake = { mag: 0, t: 0, dur: 0 },
    flash = { a: 0, color: "#fff" };
  PA.shake = function (mag, dur) {
    if (mag >= shake.mag * (1 - shake.t / (shake.dur || 1))) {
      shake.mag = mag;
      shake.t = 0;
      shake.dur = dur;
    }
  };
  PA.flash = function (color, a, dur) {
    flash.color = color;
    flash.a = a;
    PA.tween(flash, { a: 0 }, dur, { real: true });
  };
  PA.shakeOffset = function () {
    if (shake.t >= shake.dur) return { x: 0, y: 0 };
    const m = shake.mag * (1 - shake.t / shake.dur);
    return {
      x: (Math.random() - 0.5) * 2 * m,
      y: (Math.random() - 0.5) * 2 * m,
    };
  };

  // ---------- drawing helpers ----------
  const draw = (PA.draw = {});
  // cfg.fallbackFonts: [{family, data}] after the HUD font, so a script it has no glyphs for (Arabic, Thai, CJK)
  // draws in its own embedded font, character by character, before the device font. Only one embedded base64 font
  // counts: a URL, or a second source appended after the data, would be a network request the ad may not make.
  PA.fallbackFonts = function () {
    return (PA.cfg.fallbackFonts || []).filter(function (f) {
      return (
        f &&
        f.family &&
        /^data:font\/[\w.+-]+;base64,[A-Za-z0-9+/]+={0,2}$/.test(
          String(f.data || ""),
        )
      );
    });
  };
  draw.font = function (size) {
    const families = [PA.cfg.font || "sans-serif"];
    PA.fallbackFonts().forEach(function (f) {
      families.push(f.family);
    });
    return (
      "700 " + Math.round(size) + "px " + families.join(", ") + ", sans-serif"
    );
  };
  draw.rrect = function (c, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  };
  // bold text with a dark outline, the house style of mobile game HUDs
  // o.maxW (v7): shrink the size until the text fits that width, for titles and headlines in any language
  // o.fixed (v7): a number that never changes by design (a price, a cost): hud_numbers_move_in_play skips it
  // returns the size drawn: a second pass over the same text with another o.sw passes it as o.size, or the two differ
  draw.text = function (c, str, x, y, o) {
    o = o || {};
    let size = o.size || 32;
    const outline = () =>
      o.stroke === false ? 0 : o.sw || Math.max(3, size * 0.18);
    c.font = draw.font(size);
    // measured again after each shrink: hinted text (QA's headless Chromium on Linux) does not scale evenly. Each
    // pass drops at least one whole pixel: draw.font rounds, so a smaller fraction would draw the same size again
    for (let i = 0; o.maxW && i < 5; i++) {
      const wd = c.measureText(str).width + outline();
      if (wd <= o.maxW || size <= 8) break;
      size = Math.max(
        8,
        Math.min(Math.round(size) - 1, Math.round((size * o.maxW) / wd)),
      );
      c.font = draw.font(size);
    }
    c.textAlign = o.align || "center";
    c.textBaseline = o.baseline || "middle";
    c.lineJoin = "round";
    if (o.stroke !== false) {
      c.strokeStyle = o.stroke || PA.cfg.ink || "#13244d";
      c.lineWidth = outline();
      c.strokeText(str, x, y);
    }
    c.fillStyle = o.color || "#fff";
    c.fillText(str, x, y);
    if (QA.track && c.globalAlpha > 0.3)
      trackText(c, String(str), x, y, size, o.fixed);
    return size;
  };
  // v5, QA only: where each text landed this frame, in CSS pixels, for the text-overlap check
  let textNow = [];
  PA.textRects = [];
  function trackText(c, str, x, y, size, fixed) {
    const m = c.getTransform(),
      wd = c.measureText(str).width,
      al = c.textAlign,
      bl = c.textBaseline;
    const x0 =
      al === "center"
        ? x - wd / 2
        : al === "right" || al === "end"
          ? x - wd
          : x;
    const y0 =
      bl === "middle" ? y - size * 0.45 : bl === "top" ? y : y - size * 0.8;
    const pts = [
      [x0, y0],
      [x0 + wd, y0],
      [x0, y0 + size * 0.9],
      [x0 + wd, y0 + size * 0.9],
    ].map(function (q) {
      return [m.a * q[0] + m.c * q[1] + m.e, m.b * q[0] + m.d * q[1] + m.f];
    });
    const xs = pts.map(function (q) {
        return q[0];
      }),
      ys = pts.map(function (q) {
        return q[1];
      });
    const d = view.dpr || 1;
    textNow.push({
      s: str,
      x: Math.min.apply(0, xs) / d,
      y: Math.min.apply(0, ys) / d,
      w: (Math.max.apply(0, xs) - Math.min.apply(0, xs)) / d,
      h: (Math.max.apply(0, ys) - Math.min.apply(0, ys)) / d,
      n: drawSeq++,
      f: fixed ? 1 : 0,
    });
  }
  // v6, QA only: every sprite drawn this frame (CSS pixels, draw order), to see a label buried under units
  let drawSeq = 0,
    imagesNow = [],
    bannersNow = [];
  PA.imageRects = [];
  PA.bannerRects = [];
  function rectOf(c, x, y, w, h) {
    const m = c.getTransform(),
      d = view.dpr || 1;
    const pts = [
      [x, y],
      [x + w, y],
      [x, y + h],
      [x + w, y + h],
    ].map(function (q) {
      return [m.a * q[0] + m.c * q[1] + m.e, m.b * q[0] + m.d * q[1] + m.f];
    });
    const xs = pts.map(function (q) {
        return q[0];
      }),
      ys = pts.map(function (q) {
        return q[1];
      });
    return {
      x: Math.min.apply(0, xs) / d,
      y: Math.min.apply(0, ys) / d,
      w: (Math.max.apply(0, xs) - Math.min.apply(0, xs)) / d,
      h: (Math.max.apply(0, ys) - Math.min.apply(0, ys)) / d,
    };
  }
  function trackImages(c) {
    const raw = c.drawImage;
    c.drawImage = function (img) {
      raw.apply(c, arguments);
      if (!QA.track || c.globalAlpha < 0.5) return;
      const a = arguments;
      let x, y, w, h;
      if (a.length >= 9) {
        x = a[5];
        y = a[6];
        w = a[7];
        h = a[8];
      } else if (a.length >= 5) {
        x = a[1];
        y = a[2];
        w = a[3];
        h = a[4];
      } else {
        x = a[1];
        y = a[2];
        w = img.width;
        h = img.height;
      }
      const r = rectOf(c, x, y, w, h);
      r.n = drawSeq++;
      imagesNow.push(r);
    };
  }
  // texts more than 35% covered by sprites drawn after them in the last frame (a gate value under the crowd)
  PA.labelCovers = function () {
    const vw = innerWidth,
      vh = innerHeight,
      out = [];
    const imgs = PA.imageRects.filter(function (r) {
      return r.w * r.h < 0.4 * vw * vh;
    });
    PA.textRects.forEach(function (t) {
      let hit = 0,
        all = 0;
      for (let i = 0; i < 6; i++)
        for (let j = 0; j < 3; j++) {
          const px = t.x + (t.w * (i + 0.5)) / 6,
            py = t.y + (t.h * (j + 0.5)) / 3;
          all++;
          for (let k = 0; k < imgs.length; k++) {
            const r = imgs[k];
            if (
              r.n > t.n &&
              px >= r.x &&
              px <= r.x + r.w &&
              py >= r.y &&
              py <= r.y + r.h
            ) {
              hit++;
              break;
            }
          }
        }
      if (hit / all > 0.35)
        out.push({
          s: t.s,
          x: Math.round(t.x),
          y: Math.round(t.y),
          cover: Math.round((100 * hit) / all),
        });
    });
    return out;
  };
  // v7: texts that run past an edge of the screen in the last frame (a headline cut off at the sides, a
  // label cut by the top or bottom)
  PA.textOffView = function () {
    const vw = innerWidth,
      vh = innerHeight,
      out = [];
    PA.textRects.forEach(function (t) {
      if (t.w < 4 || t.x + t.w < 0 || t.x > vw || t.y + t.h < 0 || t.y > vh)
        return; // fully off: animating in or out
      const cut = Math.max(0, -t.x) + Math.max(0, t.x + t.w - vw);
      const cutY = Math.max(0, -t.y) + Math.max(0, t.y + t.h - vh);
      if ((cut > 4 && cut / t.w > 0.03) || (cutY > 4 && cutY / t.h > 0.03))
        out.push({
          s: t.s,
          x: Math.round(t.x),
          y: Math.round(t.y),
          w: Math.round(t.w),
          h: Math.round(t.h),
          cut: Math.round(cut),
          cutY: Math.round(cutY),
        });
    });
    return out;
  };
  // pairs of texts drawn on top of each other in the last frame (more than 30% of the smaller one covered)
  PA.textOverlaps = function () {
    const r = PA.textRects,
      out = [];
    for (let i = 0; i < r.length; i++)
      for (let j = i + 1; j < r.length; j++) {
        const a = r[i],
          b = r[j];
        const ix = Math.max(
            0,
            Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x),
          ),
          iy = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
        const inter = ix * iy,
          small = Math.min(a.w * a.h, b.w * b.h);
        if (!small || inter / small < 0.3) continue;
        // the same text drawn twice in one place (a shadow pass) is not an overlap
        const union = a.w * a.h + b.w * b.h - inter;
        if (a.s === b.s && inter / union > 0.85) continue;
        out.push({
          a: a.s,
          b: b.s,
          x: Math.round(Math.min(a.x, b.x)),
          y: Math.round(Math.min(a.y, b.y)),
          cover: Math.round((100 * inter) / small),
        });
      }
    return out;
  };
  // v5: draw a plate fitted at f = {x, y, s} (or {x, y, w, h}) and fill the bands a tall or wide screen leaves
  // around it with the plate's own edge, mirrored and stretched, fading to dark. No copy of the plate shows in the
  // bands and there is no hard seam (v4's pattern, a dimmed cover-fit copy behind, read as a repeated strip).
  draw.plate = function (c, img, f, o) {
    o = o || {};
    if (!img) return;
    const W = f.w || img.width * f.s,
      H = f.h || img.height * f.s,
      vw = view.w,
      vh = view.h,
      e = o.edge || 0.035,
      dark = o.dark === undefined ? 0.5 : o.dark,
      ink = o.color || "0,0,0";
    const sh = Math.max(2, img.height * e),
      sw = Math.max(2, img.width * e);
    function fade(x0, y0, x1, y1, bx, by, bw, bh) {
      const g = c.createLinearGradient(x0, y0, x1, y1);
      g.addColorStop(0, "rgba(" + ink + "," + dark + ")");
      g.addColorStop(1, "rgba(" + ink + ",0)");
      c.fillStyle = g;
      c.fillRect(bx, by, bw, bh);
    }
    if (f.y > 0.5) {
      c.save();
      c.translate(0, f.y);
      c.scale(1, -1);
      c.drawImage(img, 0, 0, img.width, sh, f.x, 0, W, f.y + 1);
      c.restore();
      fade(0, 0, 0, f.y, f.x, 0, W, f.y);
    }
    const bot = f.y + H;
    if (bot < vh - 0.5) {
      c.save();
      c.translate(0, bot);
      c.scale(1, -1);
      c.drawImage(
        img,
        0,
        img.height - sh,
        img.width,
        sh,
        f.x,
        -(vh - bot),
        W,
        vh - bot + 1,
      );
      c.restore();
      fade(0, vh, 0, bot, f.x, bot, W, vh - bot);
    }
    if (f.x > 0.5) {
      c.save();
      c.translate(f.x, 0);
      c.scale(-1, 1);
      c.drawImage(img, 0, 0, sw, img.height, 0, f.y, f.x + 1, H);
      c.restore();
      c.fillStyle = "rgba(" + ink + "," + dark + ")";
      c.fillRect(0, 0, f.x, f.y > 0 ? f.y : 0);
      fade(0, 0, f.x, 0, 0, f.y, f.x, H);
    }
    const right = f.x + W;
    if (right < vw - 0.5) {
      c.save();
      c.translate(right, 0);
      c.scale(-1, 1);
      c.drawImage(
        img,
        img.width - sw,
        0,
        sw,
        img.height,
        -(vw - right),
        f.y,
        vw - right + 1,
        H,
      );
      c.restore();
      fade(vw, 0, right, 0, right, f.y, vw - right, H);
    }
    c.drawImage(img, f.x, f.y, W, H);
  };
  // chunky game button; returns nothing, registers its hit area
  draw.button = function (c, x, y, w, h, label, fn, o) {
    o = o || {};
    // v7.3: a skin recolours every button with GAME_CFG.theme.button: [top, bottom]
    const th = (PA.cfg.theme || {}).button || [],
      top = o.top || th[0] || "#ffe066",
      bot = o.bot || th[1] || "#ff8a1f",
      ink = PA.cfg.ink || "#13244d";
    c.save();
    c.translate(x + w / 2, y + h / 2);
    c.scale(o.scale || 1, o.scale || 1);
    c.translate(-w / 2, -h / 2);
    draw.rrect(c, 0, 6, w, h, h * 0.32);
    c.fillStyle = "rgba(10,20,50,0.35)";
    c.fill();
    draw.rrect(c, 0, 0, w, h, h * 0.32);
    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, top);
    g.addColorStop(1, bot);
    c.fillStyle = g;
    c.fill();
    c.lineWidth = Math.max(3, h * 0.07);
    c.strokeStyle = ink;
    c.stroke();
    draw.rrect(c, h * 0.18, h * 0.1, w - h * 0.36, h * 0.3, h * 0.15);
    c.fillStyle = "rgba(255,255,255,0.35)";
    c.fill();
    // a long label (often a translation) shrinks to fit inside the rounded ends
    draw.text(c, label, w / 2, h * 0.53, {
      size: o.size || h * 0.46,
      color: "#fff",
      stroke: ink,
      maxW: w - h * 0.36,
    });
    c.restore();
    if (fn) PA.hit(x, y, w, h, fn, { cta: o.cta });
  };
  // hint pointer, tip at (x, y): the project's assets/web/hand.webp when it has one, else the mouse-pointer arrow
  const HAND = { src: "{{hand.webp}}", tipX: 0.276, tipY: 0.007, h: 118 };
  draw.hand = function (c, x, y, scale, press) {
    const im = PA.img.__hand;
    if (press) {
      c.save();
      c.globalAlpha = 0.55;
      c.strokeStyle = "#fff";
      c.lineWidth = 5;
      c.beginPath();
      c.arc(x, y, 24, 0, 7);
      c.stroke();
      c.restore();
    }
    c.save();
    c.translate(x, y);
    c.scale(scale || 1, scale || 1);
    c.rotate(-0.25);
    if (press) {
      c.translate(0, 4);
      c.scale(0.92, 0.92);
    }
    if (im && im.width) {
      const h = HAND.h,
        w = (h * im.width) / im.height;
      c.shadowColor = "rgba(10,20,50,0.35)";
      c.shadowBlur = 10;
      c.shadowOffsetX = 3;
      c.shadowOffsetY = 6;
      c.drawImage(im, -w * HAND.tipX, -h * HAND.tipY, w, h);
    } else {
      // no hand image: a mouse-pointer arrow, its tip on (x, y). A drawn finger read as off-model in review
      c.rotate(0.25);
      c.scale(1.3, 1.3);
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(0, 52);
      c.lineTo(13, 40);
      c.lineTo(22, 60);
      c.lineTo(31, 56);
      c.lineTo(22, 37);
      c.lineTo(39, 37);
      c.closePath();
      c.shadowColor = "rgba(10,20,50,0.35)";
      c.shadowBlur = 8;
      c.shadowOffsetX = 2;
      c.shadowOffsetY = 4;
      c.fillStyle = "#fff";
      c.fill();
      c.shadowColor = "transparent";
      c.lineJoin = "round";
      c.lineWidth = 3.5;
      c.strokeStyle = PA.cfg.ink || "#13244d";
      c.stroke();
    }
    c.restore();
  };
  // hint hand on a loop: a tap at `from`, or a drag from `from` to `to` ({x, y} logical). It only points.
  // o.urgent: a "tap now" cue for a moving or timed target (an air jump, a closing gap): faster loop, bigger hand,
  // and an expanding ring at the spot
  draw.hintHand = function (c, from, to, o) {
    o = o || {};
    const per = o.period || (o.urgent ? 0.6 : 1.4),
      p = (PA.realTime % per) / per,
      sc = (o.scale || 1) * (o.urgent ? 1.15 : 1);
    if (o.urgent) {
      const at = to || from,
        k = (PA.realTime * 2.2) % 1;
      c.save();
      c.globalAlpha = 0.8 * (1 - k);
      c.strokeStyle = o.ringColor || "#fff36a";
      c.lineWidth = 6;
      c.beginPath();
      c.arc(at.x, at.y, 26 + k * 46, 0, 7);
      c.stroke();
      c.restore();
    }
    if (!to) {
      const press = p > 0.55 && p < 0.85;
      draw.hand(
        c,
        from.x,
        from.y - (press ? 0 : Math.sin(p * Math.PI) * 16),
        sc,
        press,
      );
      return;
    }
    // press (0-0.2), travel (0.2-0.75), hold at the target (0.75-1)
    const k = p < 0.2 ? 0 : p > 0.75 ? 1 : PA.ease.inOutQuad((p - 0.2) / 0.55);
    c.save();
    c.globalAlpha = 0.35;
    c.strokeStyle = "#fff";
    c.lineWidth = 6;
    c.setLineDash([14, 12]);
    c.beginPath();
    c.moveTo(from.x, from.y);
    c.lineTo(to.x, to.y);
    c.stroke();
    c.restore();
    draw.hand(
      c,
      from.x + (to.x - from.x) * k,
      from.y + (to.y - from.y) * k,
      sc,
      p > 0.1 && p < 0.8,
    );
  };
  // result text on a backing plate, so it reads over any busy board. o: { y, color, subColor, w, plate, size }
  draw.banner = function (c, title, sub, o) {
    o = o || {};
    const w = o.w || Math.min(view.w - 60, 640),
      h = sub ? 190 : 130,
      x = view.w / 2 - w / 2,
      y = (o.y || view.h * 0.2) - h / 2;
    c.save();
    draw.rrect(c, x, y + 8, w, h, 34);
    c.fillStyle = "rgba(10,20,50,0.35)";
    c.fill();
    if (QA.track) bannersNow.push(rectOf(c, x, y, w, h));
    draw.rrect(c, x, y, w, h, 34);
    c.fillStyle =
      o.plate || (PA.cfg.theme || {}).bannerPlate || "rgba(19,36,77,0.86)"; // v7.3: theme
    c.fill();
    c.lineWidth = 5;
    c.strokeStyle = "rgba(255,255,255,0.55)";
    c.stroke();
    draw.text(c, title, view.w / 2, y + (sub ? 70 : h / 2), {
      size: o.size || 68,
      color: o.color || "#ffd23a",
      maxW: w - 48,
    });
    if (sub)
      draw.text(c, sub, view.w / 2, y + 140, {
        size: 38,
        color: o.subColor || "#fff",
        maxW: w - 48,
      });
    c.restore();
  };
  // v7: spotlight on the hinted move while the ad waits. shapes: [{x, y, w, h, r, rot} (a rounded rect centered on x, y),
  // {x, y, w, h, ellipse: true, rot}, or {points: [[x, y], ...]} (a hex, a tile's top face)], in the current logical
  // coordinates, sized to the object itself (its outline and perspective, not a circle around it).
  // o: dim (0.45), color ("11,16,40"), feather (soft edge, px, 26), pad (px around the object, 8), steps (8),
  //    outline (true): a dashed line that travels around the shape, with a soft glow and a slight breathe;
  //    outlineColor ("#ffffff"), alpha (fade the whole effect, 1). Draw the object first, then this.
  function spotPath(c, s, g) {
    if (s.points) {
      let cx = 0,
        cy = 0;
      s.points.forEach(function (q) {
        cx += q[0];
        cy += q[1];
      });
      cx /= s.points.length;
      cy /= s.points.length;
      const rad =
        s.points.reduce(function (m, q) {
          return m + Math.hypot(q[0] - cx, q[1] - cy);
        }, 0) / s.points.length || 1;
      const k = (rad + g) / rad;
      s.points.forEach(function (q, i) {
        const x = cx + (q[0] - cx) * k,
          y = cy + (q[1] - cy) * k;
        if (i) c.lineTo(x, y);
        else c.moveTo(x, y);
      });
      c.closePath();
      return;
    }
    c.save();
    c.translate(s.x, s.y);
    if (s.rot) c.rotate(s.rot);
    const w = s.w / 2 + g,
      h = s.h / 2 + g;
    if (s.ellipse) {
      c.moveTo(w, 0);
      c.ellipse(0, 0, Math.max(1, w), Math.max(1, h), 0, 0, Math.PI * 2);
    } else {
      const r = Math.max(0, Math.min((s.r || 0) + g, w, h));
      c.moveTo(-w + r, -h);
      c.arcTo(w, -h, w, h, r);
      c.arcTo(w, h, -w, h, r);
      c.arcTo(-w, h, -w, -h, r);
      c.arcTo(-w, -h, w, -h, r);
      c.closePath();
    }
    c.restore();
  }
  draw.spotlight = function (c, shapes, o) {
    o = o || {};
    shapes = Array.isArray(shapes) ? shapes : [shapes];
    const dim = o.dim === undefined ? 0.45 : o.dim,
      col = o.color || "11,16,40",
      fe = o.feather === undefined ? 26 : o.feather,
      pad = o.pad === undefined ? 8 : o.pad,
      n = Math.max(1, o.steps || 8),
      alpha = o.alpha === undefined ? 1 : o.alpha,
      // n stacked layers, each a little wider: together they reach `dim`, with a soft ramp at the hole's edge
      a = 1 - Math.pow(1 - dim, 1 / n),
      W = view.w,
      H = view.h;
    if (alpha <= 0.01) return;
    c.save();
    c.globalAlpha *= alpha;
    c.fillStyle = "rgba(" + col + "," + a + ")";
    // each layer is clipped to the outside of every hole in turn, so overlapping holes stay clear
    // (one even-odd path would dim their intersection again)
    for (let i = 0; i < n; i++) {
      c.save();
      shapes.forEach(function (s) {
        c.beginPath();
        c.rect(-W, -H, W * 3, H * 3);
        spotPath(c, s, pad + (fe * i) / n);
        c.clip("evenodd");
      });
      c.beginPath();
      c.rect(-W, -H, W * 3, H * 3);
      c.fill();
      c.restore();
    }
    if (o.outline !== false) {
      const t = PA.realTime,
        g = pad + 2 + Math.sin(t * 3) * 2;
      c.beginPath();
      shapes.forEach(function (s) {
        spotPath(c, s, g);
      });
      c.lineJoin = "round";
      c.lineCap = "round";
      c.setLineDash([16, 12]);
      c.lineDashOffset = -t * 36;
      c.shadowColor = "rgba(255,255,255,0.75)";
      c.shadowBlur = 10;
      c.lineWidth = 4;
      c.strokeStyle = o.outlineColor || "#ffffff";
      c.globalAlpha *= 0.9;
      c.stroke();
      c.setLineDash([]);
    }
    c.restore();
  };
  // small always-visible CTA pill
  draw.ctaPill = function (c, x, y, w, h, label) {
    if ((PA.cfg.ctaPolicy || {}).pill === false) {
      PA.pillRect = null; // v4 CTA policy: no in-play pill (the end card keeps its button)
      return;
    }
    PA.pillRect = {
      x: view.gx + (x + w / 2) * view.s,
      y: view.gy + (y + h / 2) * view.s,
    };
    storeButton(c, "pill", x, y, w, h, label || PA.ctaLabel(), {
      scale: 1 + Math.sin(PA.realTime * 5) * 0.04,
      size: h * 0.5,
    });
  };
  // every store button the runtime draws: dimmed and still while a tap on it would not open the store
  let storeShown = {}; // the ones drawn in this frame, by source, for assistive technology
  function storeButton(c, source, x, y, w, h, label, o) {
    const ready = ctaOpens(source);
    storeShown[source] = { label: label, ready: ready };
    c.save();
    if (!ready) c.globalAlpha *= 0.55;
    draw.button(
      c,
      x,
      y,
      w,
      h,
      label,
      // the side panel lies outside the play area, so it is hit-tested on its own (sideCtaHit)
      source === "side"
        ? null
        : function () {
            PA.net.cta(source);
          },
      { scale: ready ? o.scale : 1, size: o.size, cta: true },
    );
    c.restore();
  }

  // ---------- end card ----------
  // o: { logo, hero, title, titleColor, tagline, stats: [{label, value}], replay: fn,
  //      logoMaxH (logical px, default 0.2 * height: square logos no longer run into the title),
  //      heroH (logical px, default 250, 220 with a tagline),
  //      art: function (c, layout) drawn instead of the hero, layout = { x, y, w, h } of the hero slot }
  const endFx = { t: 0 };
  PA.drawEndCard = function (c, o) {
    const w = view.w,
      h = view.h,
      t = (endFx.t += 1 / 60);
    // a skin recolors the backdrop with GAME_CFG.theme.endCard: [top, bottom]
    const ec = (PA.cfg.theme || {}).endCard || [];
    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, ec[0] || "rgba(20,50,120,0.78)");
    g.addColorStop(1, ec[1] || "rgba(10,25,70,0.9)");
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
    // rotating light rays behind the hero keep the card alive
    c.save();
    c.translate(w / 2, h * 0.47);
    c.rotate(t * 0.25);
    c.globalAlpha = 0.16;
    c.fillStyle = "#fff";
    for (let i = 0; i < 12; i++) {
      c.rotate(Math.PI / 6);
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(-60, -700);
      c.lineTo(60, -700);
      c.closePath();
      c.fill();
    }
    c.restore();
    const logo = PA.img[o.logo];
    if (logo) {
      let lw = Math.min(w * 0.68, 480),
        lh = (lw * logo.height) / logo.width;
      const maxH = o.logoMaxH || h * 0.2;
      if (lh > maxH) {
        lw *= maxH / lh;
        lh = maxH;
      }
      c.drawImage(logo, w / 2 - lw / 2, h * 0.05 + Math.sin(t * 2) * 6, lw, lh);
    }
    const slot = {
      x: w / 2 - 200,
      y: h * (o.tagline ? 0.44 : 0.41),
      w: 400,
      h: o.heroH || (o.tagline ? 220 : 250),
    };
    // v5: the hero never runs into the stats panel or the button, whatever its shape
    const statsTop = (o.stats || []).length ? h * 0.625 : h * 0.76;
    slot.h = Math.max(80, Math.min(slot.h, statsTop - 22 - slot.y));
    const hero = PA.img[o.hero];
    let heroBox = null;
    if (o.art) {
      o.art(c, slot);
      heroBox = { x: slot.x, y: slot.y, w: slot.w, h: slot.h }; // a game's own art gets the clamped slot
    } else if (hero) {
      let hh = slot.h,
        hw = (hh * hero.width) / hero.height;
      const maxW = Math.min(w - 80, 520);
      if (hw > maxW) {
        hh *= maxW / hw;
        hw = maxW;
      }
      const hy = slot.y + (slot.h - hh) / 2;
      c.drawImage(hero, w / 2 - hw / 2, hy + Math.sin(t * 3) * 8, hw, hh);
      heroBox = { x: w / 2 - hw / 2, y: hy - 8, w: hw, h: hh + 16 };
    }
    PA.endLayout = {
      hero: heroBox,
      stats: (o.stats || []).length
        ? { x: 40, y: h * 0.625, w: w - 80, h: 120 }
        : null,
      button: { x: w / 2 - 210, y: h * 0.76, w: 420, h: 116 },
      view: { w: w, h: h },
    };
    if (o.title)
      draw.text(c, o.title, w / 2, h * 0.375, {
        size: 56,
        color: o.titleColor || "#ffd23a",
        maxW: w - 60,
      });
    if (o.tagline)
      draw.text(c, o.tagline, w / 2, h * 0.375 + 52, {
        size: 30,
        color: "#fff",
        maxW: w - 60,
      });
    const stats = o.stats || [];
    const bw = Math.min(w - 80, 600),
      bx = w / 2 - bw / 2,
      by = h * 0.625;
    if (stats.length) {
      draw.rrect(c, bx, by, bw, 120, 26);
      c.fillStyle = "rgba(255,255,255,0.14)";
      c.fill();
      c.strokeStyle = "rgba(255,255,255,0.4)";
      c.lineWidth = 3;
      c.stroke();
      stats.forEach(function (s, i) {
        const cx = bx + (bw * (i + 0.5)) / stats.length;
        draw.text(c, s.value, cx, by + 50, {
          size: 46,
          color: "#fff",
          maxW: bw / stats.length - 16,
        });
        draw.text(c, s.label, cx, by + 92, {
          size: 22,
          maxW: bw / stats.length - 16,
          color: "#9fe6ff",
          stroke: false,
        });
      });
    }
    storeButton(c, "endcard", w / 2 - 210, h * 0.76, 420, 116, PA.ctaLabel(), {
      scale: 1 + Math.sin(t * 6) * 0.05,
      size: 52,
    });
    // the logo and hero are part of the CTA too: most taps on an end card are meant as installs
    PA.hit(
      0,
      0,
      w,
      h * 0.6,
      function () {
        PA.net.cta("endcard");
      },
      { cta: true },
    );
    if (o.replay) {
      draw.text(c, PA.ui("replay"), w / 2, h * 0.9, {
        size: 30,
        color: "rgba(255,255,255,0.85)",
        stroke: false,
      });
      PA.hit(w / 2 - 90, h * 0.9 - 30, 180, 60, o.replay, { control: true });
      PA.replayRect = {
        x: view.gx + (w / 2) * view.s,
        y: view.gy + h * 0.9 * view.s,
      }; // for QA
    }
  };
  PA.resetEndCard = function () {
    endFx.t = 0;
  };

  // ---------- mute button (every game) ----------
  // a small round speaker button that every playable has (it cannot be turned off), bottom-left by default;
  // cfg.mute moves it: 'bl' | 'br' | 'tl' | 'tr' | {x, y} (logical center, negative = from the right/bottom edge)
  let muteHit = null;
  function drawMute(c) {
    const pos = PA.cfg.mute || "bl";
    muteHit = null;
    const r = 26,
      m = 16;
    let x, y;
    if (typeof pos === "object") {
      x = pos.x < 0 ? view.w + pos.x : pos.x;
      y = pos.y < 0 ? view.h + pos.y : pos.y;
    } else {
      x = pos[1] === "l" ? m + r : view.w - m - r;
      y = pos[0] === "t" ? m + r + 70 : view.h - m - r;
    }
    c.save();
    c.globalAlpha = 0.92;
    c.fillStyle = "rgba(15,30,70,0.55)";
    c.beginPath();
    c.arc(x, y, r, 0, 7);
    c.fill();
    c.strokeStyle = "rgba(255,255,255,0.85)";
    c.lineWidth = 3;
    c.stroke();
    c.fillStyle = "#fff";
    c.beginPath(); // speaker body
    c.moveTo(x - 13, y - 6);
    c.lineTo(x - 6, y - 6);
    c.lineTo(x + 3, y - 13);
    c.lineTo(x + 3, y + 13);
    c.lineTo(x - 6, y + 6);
    c.lineTo(x - 13, y + 6);
    c.closePath();
    c.fill();
    c.strokeStyle = "#fff";
    c.lineWidth = 3;
    c.lineCap = "round";
    if (audio.muted) {
      c.beginPath();
      c.moveTo(x + 8, y - 7);
      c.lineTo(x + 16, y + 7);
      c.moveTo(x + 16, y - 7);
      c.lineTo(x + 8, y + 7);
      c.stroke();
    } else {
      c.beginPath();
      c.arc(x + 4, y, 8, -0.8, 0.8);
      c.stroke();
      c.beginPath();
      c.arc(x + 4, y, 14, -0.8, 0.8);
      c.stroke();
    }
    c.restore();
    PA.muteRect = { x: view.gx + x * view.s, y: view.gy + y * view.s }; // for QA
    muteHit = {
      x: x - r - 6,
      y: y - r - 6,
      w: (r + 6) * 2,
      h: (r + 6) * 2,
      fn: function () {
        audio.setMuted(!audio.muted);
      },
    };
  }

  // ---------- side panels (letterbox) ----------
  let sideBtn = null;
  function sideCtaHit(x, y) {
    return (
      sideBtn &&
      x >= sideBtn.x &&
      x <= sideBtn.x + sideBtn.w &&
      y >= sideBtn.y &&
      y <= sideBtn.y + sideBtn.h
    );
  }
  function drawSides() {
    if (!view.letterbox) {
      sideBtn = null;
      return;
    }
    const W = view.W,
      H = view.H,
      d = view.dpr;
    if (!sideCache) {
      sideCache = document.createElement("canvas");
      sideCache.width = canvas.width;
      sideCache.height = canvas.height;
      const c = sideCache.getContext("2d");
      const bg = PA.img[PA.cfg.sideBg];
      if (bg) {
        // blur by drawing tiny and scaling up: works everywhere, unlike ctx.filter
        const sc = Math.max(W / bg.width, H / bg.height) * d;
        const tiny = document.createElement("canvas");
        tiny.width = Math.max(8, Math.round(canvas.width / 24));
        tiny.height = Math.max(8, Math.round(canvas.height / 24));
        tiny
          .getContext("2d")
          .drawImage(
            bg,
            (tiny.width - (bg.width * sc) / 24) / 2,
            (tiny.height - (bg.height * sc) / 24) / 2,
            (bg.width * sc) / 24,
            (bg.height * sc) / 24,
          );
        c.imageSmoothingQuality = "high";
        c.drawImage(tiny, 0, 0, canvas.width, canvas.height);
      }
      c.fillStyle = PA.cfg.sideTint || "rgba(20,50,120,0.3)";
      c.fillRect(0, 0, canvas.width, canvas.height);
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(sideCache, 0, 0);
    const pw = view.gx; // panel width in css px
    ctx.setTransform(d, 0, 0, d, 0, 0);
    const logo = PA.img[PA.cfg.logo];
    if (logo && pw > 120) {
      const lw = Math.min(pw * 0.8, 420),
        lh = (lw * logo.height) / logo.width;
      ctx.drawImage(
        logo,
        pw / 2 - lw / 2,
        H / 2 - lh / 2 + Math.sin(PA.realTime * 2) * 5,
        lw,
        lh,
      );
    }
    if (pw > 120) {
      const bw = Math.min(pw * 0.7, 320),
        bh = bw * 0.3,
        bx = W - pw / 2 - bw / 2,
        by = H / 2 - bh / 2;
      sideBtn = { x: bx, y: by, w: bw, h: bh };
      storeButton(ctx, "side", bx, by, bw, bh, PA.ctaLabel(), {
        scale: 1 + Math.sin(PA.realTime * 5) * 0.04,
      });
    }
  }

  // ---------- assistive technology ----------
  // A screen reader sees nothing of a canvas but its fallback content, which is never painted. A <button> there,
  // one per store button on screen, carries its label and state. aria-disabled, not disabled: on a strict network
  // the viewer's first press must still count as a tap. tabIndex -1: a keyboard's focus would land on it unseen.
  const storeEls = {}; // by source: { el, said }
  function announceStore() {
    for (const source in storeShown)
      if (!storeEls[source]) {
        const el = document.createElement("button");
        el.type = "button";
        el.tabIndex = -1;
        el.addEventListener("click", function () {
          pressStore(source);
        });
        canvas.appendChild(el);
        storeEls[source] = { el: el, said: null };
      }
    for (const source in storeEls) {
      const b = storeEls[source],
        s = storeShown[source],
        say = s ? s.ready + s.label : "";
      if (say === b.said) continue; // the page changes only when the button does
      b.said = say;
      b.el.hidden = !s;
      if (!s) continue;
      b.el.textContent = s.label;
      b.el.setAttribute("aria-disabled", String(!s.ready));
    }
  }
  // a press sends a click and no pointer event: it is a tap on that store button, under every store rule
  function pressStore(source) {
    if (!live || netHold || paused || !storeShown[source]) return;
    audio.unlock();
    countTap();
    PA.net.cta(source);
  }

  // ---------- main loop ----------
  let last = 0,
    paused = false,
    live = false; // set once the container says the ad is viewable
  function frame(now) {
    requestAnimationFrame(frame);
    if (paused || netHold || QA.pause) {
      last = now;
      return;
    } // QA.pause freezes the game while a screenshot is taken
    let dt = last ? Math.min((now - last) / 1000, 0.05) : 1 / 60;
    last = now;
    dt *= QA.speed || 1;
    // fixed small steps keep fast-forwarded QA runs identical to real play
    while (dt > 1e-6) {
      const d = Math.min(1 / 60, dt);
      dt -= d;
      PA.realTime += d;
      const gd = d * PA.timeScale;
      PA.time += gd;
      input.idle += d;
      input.idleT = input.hold ? 0 : input.idleT + d;
      shake.t += d;
      updateTweens(gd, d);
      PA.game.update(gd, d);
      PA.ambient.update(d);
      PA.analytics.tick();
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.direction = PA.rtl ? "rtl" : "ltr";
    ctx.fillStyle = PA.cfg.clearColor || "#000";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    storeShown = {};
    drawSides();
    ctx.save();
    const d = view.dpr;
    ctx.setTransform(d, 0, 0, d, 0, 0);
    ctx.beginPath();
    ctx.rect(view.gx, view.gy, view.gw, view.gh);
    ctx.clip();
    ctx.setTransform(d * view.s, 0, 0, d * view.s, d * view.gx, d * view.gy);
    hitsNext = [];
    PA.textRects = textNow;
    textNow = [];
    PA.imageRects = imagesNow;
    imagesNow = [];
    PA.bannerRects = bannersNow;
    bannersNow = [];
    drawSeq = 0;
    PA.ambient.drawn = false;
    PA.game.draw(ctx);
    if (!PA.ambient.drawn) PA.ambient.draw(ctx);
    drawMute(ctx);
    if (flash.a > 0.01) {
      ctx.globalAlpha = flash.a;
      ctx.fillStyle = flash.color;
      ctx.fillRect(0, 0, view.w, view.h);
      ctx.globalAlpha = 1;
    }
    hits = hitsNext;
    ctx.restore();
    announceStore();
  }
  // a hidden page and a container hold are separate flags: sound resumes only when both are clear
  function syncAudio() {
    if (!audio.ctx) return;
    if (paused || netHold) audio.ctx.suspend();
    else audio.ctx.resume();
  }
  document.addEventListener("visibilitychange", function () {
    paused = document.hidden;
    armed = {};
    syncAudio();
  });

  // ---------- boot ----------
  // ---------- actors: one sprite sheet, any body, any direction ----------
  // A sheet from prep_assets "sheets" (window.PA_SHEETS: one atlas, frames aligned on a shared anchor) drawn
  // as a moving thing. Views are compass codes (r, dr, d, dl, l, ul, u, ur; screen y points down) and the
  // actor shows the nearest one to its heading, mirroring a view for the opposite side unless mirror: false.
  //   const a = PA.actor('hero', { size: 120, step: 26 });     in update: a.update(dt, vx, vy)   in draw: a.draw(c, x, y)
  // Options:
  //   anim        animation name from the sheet (default: its first)
  //   size        drawn height of one cell, logical units
  //   step        logical px travelled per frame, so feet never slide (walkers); or fps: frames per second
  //               (flyers, swimmers, idle loops), which runs even when it stands still
  //   rotate      true: one view turned to face the heading (top-down cars, boats, bugs, projectiles)
  //   mirror      default true; turnSlack: degrees of hysteresis before switching view (default 25)
  //   minSpeed    below this (logical px/s) it stands: frame 0, or idle: 'animName'
  //   bob, tilt, squash, lean, breathe: procedural motion on top of the frames, for sheets with few or one
  //   frame: bob px per footstep, tilt deg waddle, squash 0..0.3 on landing, lean deg into horizontal
  //   speed, breathe 0..0.05 scale while standing. stride: px per footstep (default 2 per cycle).
  //   phase       start offset in frames (desync a crowd), shadow: true for a soft ground ellipse
  PA.actor = function (name, o) {
    o = o || {};
    const S = (window.PA_SHEETS || {})[name];
    if (!S) throw new Error("no sheet " + name + " (prep_assets 'sheets')");
    const VIEW = {
      r: 0,
      dr: 45,
      d: 90,
      dl: 135,
      l: 180,
      ul: 225,
      u: 270,
      ur: 315,
    };
    const animNames = Object.keys(S.anims);
    // each view cycles through its own row: prep_assets writes every row's count in S.counts
    function rowFrames(A, row) {
      return (S.counts && S.counts[row]) || A.frames;
    }
    function views(an) {
      const out = [];
      Object.keys(S.anims[an].views).forEach(function (v) {
        const deg = VIEW[v] == null ? 0 : VIEW[v];
        out.push({ row: S.anims[an].views[v], deg: deg, flip: false });
        if (o.mirror !== false && !o.rotate) {
          const m = (540 - deg) % 360; // reflect across the vertical axis
          if (
            !Object.keys(S.anims[an].views).some(function (k) {
              return VIEW[k] === m;
            })
          )
            out.push({ row: S.anims[an].views[v], deg: m, flip: true });
        }
      });
      return out;
    }
    function diff(a, b) {
      const d = Math.abs(a - b) % 360;
      return d > 180 ? 360 - d : d;
    }
    const a = {
      anim: o.anim || animNames[0],
      heading: o.heading == null ? 90 : o.heading,
      speed: 0,
      dist: 0,
      t: 0,
      vx: 0,
      view: null,
      frame: 0,
      setAnim: function (n) {
        if (n !== a.anim && S.anims[n]) {
          a.anim = n;
          a.view = null;
        }
      },
      update: function (dt, vx, vy) {
        const sp = Math.hypot(vx || 0, vy || 0);
        a.speed = sp;
        a.vx = vx || 0;
        a.t += dt;
        const moving = sp > (o.minSpeed == null ? 8 : o.minSpeed);
        if (moving) {
          a.heading = ((Math.atan2(vy, vx) * 180) / Math.PI + 360) % 360;
          a.dist += sp * dt;
        }
        const an = !moving && o.idle && S.anims[o.idle] ? o.idle : a.anim;
        const A = S.anims[an];
        if (!o.rotate) {
          const vs = views(an);
          let best = vs[0];
          vs.forEach(function (v) {
            if (diff(v.deg, a.heading) < diff(best.deg, a.heading)) best = v;
          });
          const cur =
            a.view && a.view.an === an
              ? vs.find(function (v) {
                  return v.row === a.view.row && v.flip === a.view.flip;
                })
              : null;
          const slack = o.turnSlack == null ? 25 : o.turnSlack;
          a.view =
            cur && diff(cur.deg, a.heading) <= diff(best.deg, a.heading) + slack
              ? { row: cur.row, flip: cur.flip, deg: cur.deg, an: an }
              : { row: best.row, flip: best.flip, deg: best.deg, an: an };
        } else {
          const v = views(an)[0];
          a.view = { row: v.row, flip: false, deg: v.deg, an: an };
        }
        const n = rowFrames(A, a.view.row);
        const fps = o.fps || A.fps;
        // walkers step with distance; flyers (fps) and an idle animation step with time; a still walker shows frame 0
        const ph =
          (o.phase || 0) +
          (fps
            ? a.t * fps
            : moving
              ? a.dist / (o.step || 24)
              : an !== a.anim
                ? a.t * 6
                : 0);
        a.frame = n > 1 ? Math.floor(ph) % n : 0;
      },
      draw: function (c, x, y, d) {
        d = d || {};
        if (!a.view) a.update(0, 0, 0);
        const im = PA.img[name];
        const size = d.size || o.size || S.h;
        const k = size / S.h;
        const A = S.anims[a.view.an];
        const nf = rowFrames(A, a.view.row);
        const stride =
          o.stride || (nf > 1 ? ((o.step || 24) * nf) / 2 : o.step || 24);
        const moving = a.speed > (o.minSpeed == null ? 8 : o.minSpeed);
        const w = Math.abs(Math.sin((a.dist / stride) * Math.PI));
        const ws = Math.sin((a.dist / stride) * Math.PI);
        let sx = 1,
          sy = 1,
          rot = 0,
          lift = 0;
        if (moving) {
          lift = (o.bob || 0) * w;
          rot += (o.tilt || 0) * ws;
          if (o.squash) {
            sy = 1 - o.squash * (1 - w);
            sx = 1 + o.squash * 0.6 * (1 - w);
          }
          if (o.lean) rot += o.lean * Math.max(-1, Math.min(1, a.vx / 300));
        } else if (o.breathe) {
          const b = Math.sin(PA.realTime * 2.4 + (o.phase || 0)) * o.breathe;
          sy = 1 + b;
          sx = 1 - b * 0.5;
        }
        c.save();
        if (o.shadow) {
          c.globalAlpha = (d.alpha == null ? 1 : d.alpha) * 0.22;
          c.fillStyle = "#000";
          c.beginPath();
          c.ellipse(x, y, S.w * k * 0.32, S.w * k * 0.1, 0, 0, Math.PI * 2);
          c.fill();
        }
        c.globalAlpha = d.alpha == null ? 1 : d.alpha;
        c.translate(x, y - lift);
        if (o.rotate) c.rotate(((a.heading - a.view.deg) * Math.PI) / 180);
        if (rot) c.rotate((rot * Math.PI) / 180);
        c.scale(
          (a.view.flip ? -1 : 1) * sx * k * (d.scale || 1),
          sy * k * (d.scale || 1),
        );
        c.drawImage(
          im,
          a.frame * S.w,
          a.view.row * S.h,
          S.w,
          S.h,
          -S.ax,
          -S.ay,
          S.w,
          S.h,
        );
        c.restore();
      },
    };
    return a;
  };

  // v4: a variant's cfg overrides (window.PA_VARIANT.cfg, written by build.py --variant) merge into the game's
  // cfg; objects merge key by key, everything else is replaced
  function deepMerge(base, over) {
    Object.keys(over || {}).forEach(function (k) {
      // a config never sets these: copying them would change every object on the page
      if (k === "__proto__" || k === "constructor" || k === "prototype") return;
      const v = over[k];
      if (
        v &&
        typeof v === "object" &&
        !Array.isArray(v) &&
        base[k] &&
        typeof base[k] === "object"
      )
        deepMerge(base[k], v);
      else base[k] = v;
    });
    return base;
  }
  PA.boot = function (cfg, game) {
    // build.py merges the variant the moment the page assigns window.GAME_CFG (v5), so game code that reads the
    // config at load already sees it; this merge covers a cfg object passed in some other way
    if (window.PA_VARIANT && window.PA_VARIANT.cfg && !cfg.__paVariant)
      deepMerge(cfg, window.PA_VARIANT.cfg);
    PA.cfg = cfg;
    PA.lang = pickLang(cfg);
    PA.game = game;
    canvas = document.getElementById("c");
    ctx = canvas.getContext("2d");
    if (QA.track) trackImages(ctx); // v6: QA only; a shipped ad never wraps drawImage
    if (PA.lang) {
      document.documentElement.lang = PA.lang;
      // right-to-left scripts: canvas text runs right to left (shaping is the browser's)
      // the base language decides (ar-eg is Arabic); the main loop sets ctx.direction each frame (a resize resets it)
      PA.rtl = /^(ar|he|fa|ur)$/.test(PA.lang.split("-")[0].toLowerCase());
    }
    if (HAND.src.indexOf("data:") === 0) {
      const hi = new Image();
      hi.src = HAND.src;
      PA.img.__hand = hi;
    }
    // sprite sheets (prep_assets "sheets") load like images, under the sheet's name
    const srcs = Object.assign({}, cfg.images || {});
    Object.keys(window.PA_SHEETS || {}).forEach(function (k) {
      if (!srcs[k]) srcs[k] = window.PA_SHEETS[k].src;
    });
    const jobs = Object.keys(srcs).map(function (k) {
      return new Promise(function (res) {
        const im = new Image();
        im.onload = im.onerror = function () {
          PA.img[k] = im;
          res();
        };
        im.src = srcs[k];
      });
    });
    const faces = (
      cfg.fontData ? [{ family: cfg.font, data: cfg.fontData }] : []
    ).concat(PA.fallbackFonts());
    if (window.FontFace)
      faces.forEach(function (face) {
        const ff = new FontFace(face.family, "url(" + face.data + ")", {
          weight: "700",
        });
        jobs.push(
          ff.load().then(
            function (f) {
              document.fonts.add(f);
            },
            function () {
              /* fall back to sans-serif */
            },
          ),
        );
      });
    Promise.all(jobs).then(function () {
      resize();
      PA.ambient.set(cfg.ambient); // v7.3: a skin's weather layer
      window.addEventListener("resize", resize);
      canvas.addEventListener("pointerdown", onDown);
      window.addEventListener("pointermove", onMove);
      window.addEventListener("pointerup", onUp);
      window.addEventListener("pointerup", releaseCta);
      window.addEventListener("pointercancel", onCancel);
      window.addEventListener("pointercancel", dropCta);
      game.init();
      window.__qa = function () {
        return game.qa ? game.qa() : {};
      };
      PA.emit("start");
      PA.net.whenViewable(function () {
        live = true;
        requestAnimationFrame(frame);
      });
    });
  };
})();
