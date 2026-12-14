import { afterEach, describe, expect, it, vi } from "vitest";
import { boot, loadRuntime, makeGame, restoreGlobals } from "./runtime-harness";

afterEach(() => {
  restoreGlobals();
  vi.restoreAllMocks();
});

const STRINGS = {
  en: {
    cta: "PLAY NOW",
    hook: "POP {goal} IN {secs}S!",
    only_en: "English only",
  },
  fr: { cta: "JOUER", hook: "ÉCLATE-EN {goal} EN {secs} S !" },
};
const tracked = (env: any) => env.events("track").map((e: any) => e.data.event);

describe("languages", () => {
  it("has no language without string tables and returns the key", async () => {
    const env = await loadRuntime();
    await boot(env);
    expect(env.PA.lang).toBeNull();
    expect(env.PA.t("hook")).toBe("hook");
    expect(env.events("missingString")).toEqual([]);
  });

  it("falls back to the default language when the viewer's is not in the tables", async () => {
    const env = await loadRuntime();
    await boot(env, { strings: STRINGS, defaultLang: "en" });
    expect(env.PA.lang).toBe("en");
    expect(env.PA.t("hook", { goal: 40, secs: 30 })).toBe("POP 40 IN 30S!");
  });

  it("takes cfg.lang, and QA.lang over it, matching a region code to its base language", async () => {
    const fixed = await loadRuntime();
    await boot(fixed, { strings: STRINGS, defaultLang: "en", lang: "fr-CA" });
    expect(fixed.PA.lang).toBe("fr");
    expect(fixed.PA.t("hook", { goal: 5, secs: 9 })).toBe(
      "ÉCLATE-EN 5 EN 9 S !",
    );
    const forced = await loadRuntime({ qa: { lang: "en" } });
    await boot(forced, { strings: STRINGS, defaultLang: "en", lang: "fr" });
    expect(forced.PA.lang).toBe("en");
  });

  it("reports a missing key once and shows the default language's text", async () => {
    const env = await loadRuntime();
    await boot(env, { strings: STRINGS, defaultLang: "en", lang: "fr" });
    expect(env.PA.t("only_en")).toBe("English only");
    expect(env.PA.t("only_en")).toBe("English only");
    expect(env.events("missingString").map((e: any) => e.data)).toEqual([
      { key: "only_en", lang: "fr" },
    ]);
  });

  it("sets right-to-left text from the base language of a regional table", async () => {
    const env = await loadRuntime();
    await boot(env, {
      strings: { en: STRINGS.en, "ar-eg": { cta: "العب" } },
      lang: "ar-EG",
    });
    expect(env.PA.lang).toBe("ar-eg");
    expect(env.PA.rtl).toBe(true);
  });

  it("words the CTA and Replay in the viewer's language", async () => {
    const env = await loadRuntime();
    await boot(env, {
      strings: STRINGS,
      defaultLang: "en",
      lang: "fr",
      ctaLabel: "GET IT",
    });
    expect(env.PA.ctaLabel()).toBe("JOUER"); // the game's own table wins
    expect(env.PA.ui("replay")).toBe("Rejouer"); // the runtime's built-in word
    expect(env.doc.documentElement.lang).toBe("fr");
    const plain = await loadRuntime();
    await boot(plain, { ctaLabel: "GET IT" });
    expect(plain.PA.ctaLabel()).toBe("GET IT");
    expect(plain.PA.ui("replay")).toBe("Replay");
  });
});

describe("analytics funnel and build stamp", () => {
  it("names a dev build when the page carries no stamp, and the stamp when it does", async () => {
    const dev = await loadRuntime();
    expect(dev.PA.build.id).toBe("dev");
    const stamp = { id: "g-control-meta", network: "meta", variant: "control" };
    const built = await loadRuntime({ win: { PA_BUILD: stamp } });
    expect(built.PA.build).toEqual(stamp);
  });

  it("tracks load and viewable at boot, then the first real move once", async () => {
    const env = await loadRuntime();
    await boot(env, {}, makeGame());
    env.frame(16);
    expect(tracked(env)).toEqual(["load", "viewable"]);
    env.tap(100, 400);
    env.tap(120, 420);
    expect(
      tracked(env).filter((n: string) => n === "first_touch"),
    ).toHaveLength(1);
  });

  it("tracks a replayed round's first touch, so its end card is not an idle timeout", async () => {
    const env = await loadRuntime();
    await boot(env, {}, makeGame());
    env.frame(16);
    env.tap(100, 400);
    env.PA.emit("endcard");
    env.PA.emit("replay");
    env.tap(100, 400);
    env.PA.emit("endcard");
    expect(
      tracked(env).filter((n: string) => n === "first_touch"),
    ).toHaveLength(2);
    expect(tracked(env)).not.toContain("idle_timeout");
  });

  it("tracks only a round's first result, and the next round's after Replay", async () => {
    const env = await loadRuntime();
    await boot(env, {}, makeGame());
    env.PA.emit("result", { result: "win" });
    env.PA.emit("result", { result: "close" });
    env.PA.emit("result", { result: "win" });
    expect(
      tracked(env).filter((n: string) => n === "win" || n === "near_fail"),
    ).toEqual(["win"]);
    env.PA.emit("replay");
    env.PA.emit("result", { result: "close" });
    expect(
      tracked(env).filter((n: string) => n === "win" || n === "near_fail"),
    ).toEqual(["win", "near_fail"]);
  });

  it("still hands the event to the other sinks when one throws", async () => {
    const hook = vi.fn();
    const env = await loadRuntime({
      network: "meta",
      win: {
        FbPlayableAd: {
          logGameLoad: () => {
            throw new Error("sdk");
          },
        },
        PA_ANALYTICS: hook,
      },
    });
    await boot(env, {}, makeGame());
    expect(hook.mock.calls.map((c) => c[0])).toContain("load");
  });

  it("tracks the end card and a CTA tap with its source", async () => {
    const env = await loadRuntime();
    await boot(env, {}, makeGame());
    env.PA.emit("endcard");
    env.PA.net.cta("endcard");
    expect(tracked(env)).toContain("endcard");
    const cta = env.events("track").find((e: any) => e.data.event === "cta");
    expect(cta.data.source).toBe("endcard");
  });

  it("posts every step to the parent as source playable, a CTA's button beside it", async () => {
    const posted: any[] = [];
    const parent = { postMessage: (m: any) => void posted.push(m) };
    const env = await loadRuntime({ win: { parent } });
    await boot(env, { analytics: { postMessage: true } }, makeGame());
    env.PA.emit("endcard");
    env.PA.net.cta("endcard");
    expect(posted.map((m) => m.event)).toEqual(
      expect.arrayContaining(["load", "endcard", "cta"]),
    );
    expect(posted.every((m) => m.source === "playable")).toBe(true);
    expect(posted.find((m) => m.event === "cta").button).toBe("endcard");
  });
});

describe("a variant's config", () => {
  it("merges into the game's config key by key", async () => {
    const env = await loadRuntime({
      win: {
        PA_VARIANT: {
          name: "b",
          cfg: { ctaLabel: "TRY IT", ctaPolicy: { pill: false } },
        },
      },
    });
    await boot(env, { ctaLabel: "GET IT", ctaPolicy: { storeOpenCap: 2 } });
    expect(env.PA.cfg.ctaLabel).toBe("TRY IT");
    expect(env.PA.cfg.ctaPolicy).toEqual({ storeOpenCap: 2, pill: false });
  });

  it("never copies a prototype key onto the page's objects", async () => {
    const cfg = JSON.parse(
      '{"__proto__": {"polluted": 1}, "constructor": {"prototype": {"polluted": 2}}}',
    );
    const env = await loadRuntime({
      win: { PA_VARIANT: { name: "bad", cfg } },
    });
    await boot(env, { nested: {} });
    expect(({} as any).polluted).toBeUndefined();
    expect(Object.prototype.hasOwnProperty.call(env.PA.cfg, "polluted")).toBe(
      false,
    );
  });
});

describe("actors from a prepared sheet", () => {
  // the shape prep_assets.py writes to sheets.js for a "sheets" entry of two rows of four frames
  const SHEET = {
    src: "img:400x200",
    w: 100,
    h: 100,
    ax: 50,
    ay: 90,
    anchor: "base",
    anims: { walk: { views: { dr: 0, ur: 1 }, frames: 4 } },
  };

  it("refuses a name with no sheet", async () => {
    const env = await loadRuntime();
    await boot(env);
    expect(() => env.PA.actor("ghost")).toThrow(/no sheet ghost/);
  });

  it("picks the row nearest the heading and mirrors it for the other side", async () => {
    const env = await loadRuntime({ win: { PA_SHEETS: { walker: SHEET } } });
    await boot(env);
    const a = env.PA.actor("walker", { size: 100, step: 20 });
    a.update(0.1, 100, 100); // down and right
    expect([a.view.row, a.view.flip]).toEqual([0, false]);
    a.update(0.1, -100, 100); // down and left: the same row, mirrored
    expect([a.view.row, a.view.flip]).toEqual([0, true]);
    a.update(0.1, 100, -100); // up and right
    expect([a.view.row, a.view.flip]).toEqual([1, false]);
  });

  it("cycles each view through its own row's frame count", async () => {
    // a sheet whose "ur" row holds 2 frames where "dr" holds 4
    const sheet = { ...SHEET, counts: [4, 2] };
    const env = await loadRuntime({ win: { PA_SHEETS: { walker: sheet } } });
    await boot(env);
    const a = env.PA.actor("walker", { size: 100, step: 20 });
    const seen = new Set<number>();
    for (let i = 0; i < 40; i++) {
      a.update(0.05, 200, -200); // up and right: row 1
      seen.add(a.frame);
    }
    expect(a.view.row).toBe(1);
    expect([...seen].sort()).toEqual([0, 1]);
  });

  it("steps the walk frame by distance, so a standing walker does not animate", async () => {
    const env = await loadRuntime({ win: { PA_SHEETS: { walker: SHEET } } });
    await boot(env);
    const a = env.PA.actor("walker", { size: 100, step: 20 });
    a.update(1, 0, 0);
    const still = a.frame;
    a.update(1, 0, 0);
    expect(a.frame).toBe(still);
    const seen = new Set<number>();
    for (let i = 0; i < 40; i++) {
      a.update(0.05, 200, 0);
      seen.add(a.frame);
    }
    expect(seen.size).toBeGreaterThan(1);
  });
});
