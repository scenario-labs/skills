import { afterEach, describe, expect, it, vi } from "vitest";
import {
  boot,
  loadRuntime,
  makeGame,
  STORE,
  restoreGlobals,
} from "./runtime-harness";

afterEach(() => {
  restoreGlobals();
  vi.restoreAllMocks();
});

function fakeMraid(state = "default", viewable = true) {
  const l: Record<string, ((v?: unknown) => void)[]> = {};
  return {
    l,
    open: vi.fn(),
    getState: () => state,
    isViewable: () => viewable,
    addEventListener(t: string, f: (v?: unknown) => void) {
      (l[t] ||= []).push(f);
    },
    fire(t: string, v?: unknown) {
      for (const f of l[t] || []) f(v);
    },
  };
}

// loads the runtime for one network with the store links set, without booting a game
async function net(
  network: string,
  win: Record<string, unknown> = {},
  ua?: string,
) {
  const env = await loadRuntime({ network, win, ua });
  env.PA.cfg = { store: STORE };
  return env;
}

// lifecycle events only: "track" repeats them as the analytics funnel and has its own tests below
const names = (env: any) =>
  env
    .events()
    .map((e: any) => e.name)
    .filter((n: string) => n !== "track");

describe("store link", () => {
  it.each([
    ["Mozilla/5.0 (Linux; Android 14)", 5, STORE.android],
    ["Mozilla/5.0 (iPhone; CPU iPhone OS 18_0)", 5, STORE.ios],
    ["Mozilla/5.0 (iPad; CPU OS 18_0)", 5, STORE.ios],
    ["Mozilla/5.0 (Macintosh; Intel Mac OS X)", 5, STORE.ios], // iPadOS desktop mode
    ["Mozilla/5.0 (Macintosh; Intel Mac OS X)", 1, STORE.android],
    ["Mozilla/5.0 (Macintosh; Intel Mac OS X)", 0, STORE.android],
  ])("%s with %i touch points", async (ua, touchPoints, want) => {
    const env = await loadRuntime({ ua, touchPoints });
    env.PA.cfg = { store: STORE };
    expect(env.PA.net.store()).toBe(want);
  });

  it("defaults to the web network", async () => {
    const env = await loadRuntime();
    expect(env.PA.net.name).toBe("web");
  });
});

describe("cta", () => {
  it("opens the store in a new tab on the web preview", async () => {
    const env = await net("web");
    env.PA.net.cta();
    expect(env.win.open).toHaveBeenCalledWith(STORE.android, "_blank");
    expect(env.events("cta")[0].data).toEqual({
      network: "web",
      source: "ingame",
    });
  });

  it.each([
    ["meta", "FbPlayableAd", "onCTAClick"],
    ["moloco", "FbPlayableAd", "onCTAClick"],
    ["google", "ExitApi", "exit"],
  ])("%s calls %s.%s and nothing else", async (network, obj, fn) => {
    const hook = { [fn]: vi.fn() };
    const env = await net(network, { [obj]: hook });
    env.PA.net.cta();
    expect(hook[fn]).toHaveBeenCalledTimes(1);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it.each([
    ["mintegral", "install"],
    ["pangle", "openAppStore"],
  ])("%s calls window.%s", async (network, fn) => {
    const hook = vi.fn();
    const env = await net(network, { [fn]: hook });
    env.PA.net.cta();
    expect(hook).toHaveBeenCalledTimes(1);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it.each(["meta", "google", "mintegral", "pangle"])(
    "%s falls back to the store link when its SDK is missing",
    async (network) => {
      const env = await net(network);
      env.PA.net.cta();
      expect(env.win.open).toHaveBeenCalledWith(STORE.android, "_blank");
    },
  );

  it("falls back to the store link when the SDK call throws", async () => {
    const env = await net("meta", {
      FbPlayableAd: {
        onCTAClick: () => {
          throw new Error("sdk");
        },
      },
    });
    env.PA.net.cta();
    expect(env.win.open).toHaveBeenCalledTimes(1);
  });

  it("liftoff posts download to its container frame", async () => {
    const parent = { postMessage: vi.fn() };
    const env = await net("liftoff", { parent });
    env.PA.net.cta();
    expect(parent.postMessage).toHaveBeenCalledWith("download", "*");
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it("liftoff at top level also opens the store link", async () => {
    const env = await net("liftoff", { postMessage: vi.fn() });
    env.PA.net.cta();
    expect(env.win.postMessage).toHaveBeenCalledWith("download", "*");
    expect(env.win.open).toHaveBeenCalledWith(STORE.android, "_blank");
  });

  it.each(["applovin", "unity", "mraid", "chartboost"])(
    "%s holds the store until the second tap and one real move",
    async (network) => {
      const mraid = fakeMraid();
      const env = await net(network, { mraid });
      env.PA.input.taps = 1;
      env.PA.net.cta();
      expect(mraid.open).not.toHaveBeenCalled();
      expect(env.events("ctaHeld")[0].data).toEqual({
        network,
        source: "ingame",
        played: false,
      });
      // a second tap with no move on the play area still opens nothing, from the game or from the pill
      env.PA.input.taps = 2;
      env.PA.net.cta();
      env.PA.net.cta("pill");
      expect(env.PA.net.ctaReady("pill")).toBe(false);
      expect(mraid.open).not.toHaveBeenCalled();
      expect(env.events("ctaHeld")).toHaveLength(3);
      env.PA.input.plays = 1;
      expect(env.PA.net.ctaReady("pill")).toBe(true);
      env.PA.net.cta("pill");
      expect(mraid.open).toHaveBeenCalledWith(STORE.android);
      expect(env.events("cta")[0].data).toEqual({ network, source: "pill" });
      expect(env.win.open).not.toHaveBeenCalled();
    },
  );

  it("the end card opens the store on a strict network without a move", async () => {
    const mraid = fakeMraid();
    const env = await net("unity", { mraid });
    env.PA.emit("endcard");
    env.PA.input.taps = 1;
    env.PA.net.cta("endcard");
    expect(mraid.open).not.toHaveBeenCalled();
    env.PA.input.taps = 2;
    env.PA.net.cta("endcard");
    expect(mraid.open).toHaveBeenCalledTimes(1);
  });

  it("an endcard source opens nothing early while no end card is up", async () => {
    const mraid = fakeMraid();
    const env = await net("unity", { mraid });
    env.PA.input.taps = 2;
    env.PA.net.cta("endcard");
    expect(mraid.open).not.toHaveBeenCalled();
    env.PA.emit("endcard");
    env.PA.emit("replay"); // the next round: the end card is down again
    env.PA.net.cta("endcard");
    expect(mraid.open).not.toHaveBeenCalled();
  });

  it("a tap on the end card outside its buttons earns no move for the next round", async () => {
    const env = await loadRuntime({
      network: "applovin",
      win: { mraid: fakeMraid() },
    });
    await boot(env, {}, makeGame());
    env.frame(16);
    env.PA.emit("endcard");
    env.tap(100, 400);
    env.tap(120, 420);
    expect(env.PA.input.plays).toBe(0);
    env.PA.emit("replay");
    env.tap(100, 400);
    expect(env.PA.input.plays).toBe(1);
  });

  it("networks without the first-tap rule are always ready", async () => {
    const env = await net("meta");
    expect(env.PA.net.ctaReady()).toBe(true);
    expect(env.PA.net.ctaReady("pill")).toBe(true);
  });

  it("ironsource opens the store through dapi", async () => {
    const dapi = { openStoreUrl: vi.fn() };
    const env = await net("ironsource", { dapi });
    env.PA.input.taps = 2;
    env.PA.input.plays = 1;
    env.PA.net.cta();
    expect(dapi.openStoreUrl).toHaveBeenCalledTimes(1);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it("stops opening the store at cfg.ctaPolicy.storeOpenCap", async () => {
    const env = await loadRuntime({ network: "web" });
    await boot(env, { ctaPolicy: { storeOpenCap: 1 } });
    env.win.open.mockReturnValue({}); // the tab opened
    env.PA.net.cta();
    env.PA.net.cta();
    expect(env.win.open).toHaveBeenCalledTimes(1);
    expect(env.events("ctaCapped")[0].data).toEqual({
      network: "web",
      source: "ingame",
      opens: 1,
    });
  });

  it("gives a blocked popup's slot back, so the next tap tries again", async () => {
    const env = await loadRuntime({ network: "web" });
    await boot(env, { ctaPolicy: { storeOpenCap: 1 } });
    env.win.open.mockReturnValueOnce(null).mockReturnValue({});
    env.PA.net.cta();
    env.PA.net.cta();
    expect(env.win.open).toHaveBeenCalledTimes(2);
    expect(env.events("ctaCapped")).toEqual([]);
    env.PA.net.cta();
    expect(env.win.open).toHaveBeenCalledTimes(2);
    expect(env.events("ctaCapped")).toHaveLength(1);
  });

  it("a Replay tap is not a move: the next round's pill still waits for one", async () => {
    const mraid = fakeMraid();
    const env = await loadRuntime({ network: "applovin", win: { mraid } });
    let phase = "end";
    await boot(
      env,
      {},
      makeGame({
        draw: (c: unknown) =>
          phase === "end"
            ? env.PA.drawEndCard(c, { replay: () => (phase = "play") })
            : env.PA.draw.ctaPill(c, 200, 100, 320, 100),
      }),
    );
    env.frame(16);
    env.tap(env.PA.replayRect.x, env.PA.replayRect.y);
    expect(phase).toBe("play");
    expect(env.PA.input.plays).toBe(0);
    env.frame(16);
    env.tap(180, 75); // the pill: the second tap, but no move yet
    expect(mraid.open).not.toHaveBeenCalled();
    env.tap(100, 400); // a real move
    env.tap(180, 75);
    expect(mraid.open).toHaveBeenCalledTimes(1);
  });

  it("the pill waits for a real move on a strict network", async () => {
    const mraid = fakeMraid();
    const env = await loadRuntime({ network: "applovin", win: { mraid } });
    await boot(
      env,
      { ctaLabel: "GET IT" },
      makeGame({
        draw: (c: unknown) => env.PA.draw.ctaPill(c, 200, 100, 320, 100),
      }),
    );
    env.frame(16);
    expect(env.PA.pillRect).toEqual({ x: 180, y: 75 });
    expect(env.rec.of("fillText")[0][0]).toBe("GET IT");
    env.tap(180, 75);
    env.tap(180, 75);
    expect(mraid.open).not.toHaveBeenCalled();
    expect(env.PA.input.plays).toBe(0);
    env.tap(100, 400); // the play area: a real move
    expect(env.PA.input.plays).toBe(1);
    expect(mraid.open).not.toHaveBeenCalled();
    env.tap(180, 75);
    expect(mraid.open).toHaveBeenCalledTimes(1);
  });
});

// A touch grants user activation on release, not on press: a store opened on pointerdown can be
// refused by the browser's popup blocker.
describe("store button on release", () => {
  const PILL: [number, number] = [180, 75];
  const PLAY: [number, number] = [100, 400];

  // the pill at client 100..260 x 50..100, and a game that records its own input
  async function withPill(
    network: string,
    win: Record<string, unknown> = {},
    cfg: Record<string, unknown> = {},
    extra: Record<string, unknown> = {},
  ) {
    const env = await loadRuntime({ network, win });
    const game = await boot(
      env,
      cfg,
      makeGame({
        draw: (c: unknown) => env.PA.draw.ctaPill(c, 200, 100, 320, 100),
        ...extra,
      }),
    );
    env.win.open.mockReturnValue({}); // the tab opened
    env.frame(16);
    return { env, game };
  }

  it("opens the store on pointerup, never on pointerdown", async () => {
    const { env, game } = await withPill("web");
    env.pointer("pointerdown", ...PILL);
    expect(env.win.open).not.toHaveBeenCalled();
    expect(env.events("cta")).toEqual([]);
    env.pointer("pointerup", ...PILL);
    expect(env.win.open).toHaveBeenCalledTimes(1);
    expect(env.win.open).toHaveBeenCalledWith(STORE.android, "_blank");
    expect(env.events("cta")[0].data).toEqual({
      network: "web",
      source: "pill",
    });
    env.pointer("pointerup", ...PILL); // one press opens the store once
    expect(env.win.open).toHaveBeenCalledTimes(1);
    expect(game.onDown).not.toHaveBeenCalled();
    expect(game.onUp).not.toHaveBeenCalled();
  });

  it("gameplay still gets pointerdown at once", async () => {
    const { env, game } = await withPill("web");
    env.pointer("pointerdown", ...PLAY);
    expect(game.onDown).toHaveBeenCalledTimes(1);
    env.pointer("pointerup", ...PILL); // a drag that ends on the pill is not a tap on it
    expect(game.onUp).toHaveBeenCalledTimes(1);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it.each([
    ["meta", "FbPlayableAd", "onCTAClick"],
    ["moloco", "FbPlayableAd", "onCTAClick"],
    ["google", "ExitApi", "exit"],
    ["mintegral", "", "install"],
    ["pangle", "", "openAppStore"],
    ["liftoff", "parent", "postMessage"],
    ["applovin", "mraid", "open"],
    ["unity", "mraid", "open"],
    ["mraid", "mraid", "open"],
    ["chartboost", "mraid", "open"],
    ["ironsource", "dapi", "openStoreUrl"],
  ])("%s calls its own bridge on release", async (network, obj, fn) => {
    const call = vi.fn();
    const base = obj === "mraid" ? fakeMraid() : {};
    const win = obj ? { [obj]: { ...base, [fn]: call } } : { [fn]: call };
    const { env } = await withPill(network, win);
    env.tap(...PLAY); // strict networks: the first tap, and a real move
    env.pointer("pointerdown", ...PILL);
    expect(call).not.toHaveBeenCalled();
    env.pointer("pointerup", ...PILL);
    expect(call).toHaveBeenCalledTimes(1);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it("a press the strict rules hold opens nothing on release", async () => {
    const mraid = fakeMraid();
    const { env } = await withPill("applovin", { mraid });
    env.pointer("pointerdown", ...PILL, 1); // the first tap
    env.tap(...PLAY, 2); // a move by another finger does not unlock a press made before it
    env.pointer("pointerup", ...PILL, 1);
    expect(mraid.open).not.toHaveBeenCalled();
    expect(env.events("ctaHeld")).toHaveLength(1);
    env.tap(...PILL);
    expect(mraid.open).toHaveBeenCalledTimes(1);
  });

  it("keeps the store-open cap, and gives a blocked popup's slot back", async () => {
    const { env } = await withPill(
      "web",
      {},
      { ctaPolicy: { storeOpenCap: 1 } },
    );
    env.win.open.mockReturnValueOnce(null);
    env.tap(...PILL); // blocked
    env.tap(...PILL); // opens
    env.tap(...PILL); // capped
    expect(env.win.open).toHaveBeenCalledTimes(2);
    expect(env.events("ctaCapped")).toHaveLength(1);
  });

  it("opens nothing when the finger slides off or the browser takes the pointer", async () => {
    const { env } = await withPill("web");
    env.pointer("pointerdown", ...PILL);
    env.pointer("pointerup", ...PLAY);
    env.pointer("pointerdown", ...PILL);
    env.pointer("pointercancel", ...PILL);
    env.pointer("pointerup", ...PILL);
    expect(env.win.open).not.toHaveBeenCalled();
    env.pointer("pointerdown", 258, 75); // near the edge: a fingertip rolls a little
    env.pointer("pointerup", 266, 75);
    expect(env.win.open).toHaveBeenCalledTimes(1);
  });

  it("forgets a press whose release never came", async () => {
    const { env } = await withPill("web");
    env.pointer("pointerdown", ...PILL);
    env.pointer("pointerdown", ...PLAY); // the same pointer again: its release was lost
    env.pointer("pointerup", ...PILL);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it("opens nothing on release while the container or the browser hides the ad", async () => {
    const mraid = fakeMraid();
    const { env } = await withPill("mraid", { mraid });
    env.tap(...PLAY);
    env.pointer("pointerdown", ...PILL);
    mraid.fire("viewableChange", false);
    env.pointer("pointerup", ...PILL);
    mraid.fire("viewableChange", true);
    env.pointer("pointerdown", ...PILL);
    env.doc.hidden = true;
    env.doc.fire("visibilitychange");
    env.pointer("pointerup", ...PILL);
    expect(mraid.open).not.toHaveBeenCalled();
    env.doc.hidden = false;
    env.doc.fire("visibilitychange");
    env.tap(...PILL);
    expect(mraid.open).toHaveBeenCalledTimes(1);
  });

  it("a second finger opens the store while the first one plays", async () => {
    const { env, game } = await withPill("web");
    env.pointer("pointerdown", ...PLAY, 7);
    env.pointer("pointerdown", ...PILL, 8);
    env.pointer("pointerup", ...PLAY, 7); // the playing finger's release is not the button's
    expect(env.win.open).not.toHaveBeenCalled();
    expect(game.onUp).toHaveBeenCalledTimes(1);
    env.pointer("pointerup", ...PILL, 8);
    expect(env.win.open).toHaveBeenCalledTimes(1);
  });

  it("a second finger that slides off the button leaves the first one's press alone", async () => {
    const { env } = await withPill("web");
    env.pointer("pointerdown", ...PILL, 7);
    env.pointer("pointerdown", ...PILL, 8);
    env.pointer("pointerup", ...PLAY, 8);
    expect(env.win.open).not.toHaveBeenCalled();
    env.pointer("pointerup", ...PILL, 7);
    expect(env.win.open).toHaveBeenCalledTimes(1);
  });

  it("a hide between press and release drops the press, even when the ad shows again", async () => {
    const mraid = fakeMraid();
    const { env } = await withPill("mraid", { mraid });
    env.tap(...PLAY);
    env.pointer("pointerdown", ...PILL);
    mraid.fire("viewableChange", false);
    mraid.fire("viewableChange", true);
    env.pointer("pointerup", ...PILL);
    env.pointer("pointerdown", ...PILL);
    for (const hidden of [true, false]) {
      env.doc.hidden = hidden;
      env.doc.fire("visibilitychange");
    }
    env.pointer("pointerup", ...PILL);
    expect(mraid.open).not.toHaveBeenCalled();
    env.tap(...PILL);
    expect(mraid.open).toHaveBeenCalledTimes(1);
  });

  it("Replay drops a press held on the old end card", async () => {
    const { env } = await withPill("web");
    env.PA.emit("endcard");
    env.pointer("pointerdown", ...PILL, 7);
    env.PA.emit("replay"); // another finger's tap on Replay
    env.pointer("pointerup", ...PILL, 7);
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it("the end card and a game's own CTA wait for the release too", async () => {
    const env = await loadRuntime({ network: "web" });
    env.win.open.mockReturnValue({});
    let own = false;
    await boot(
      env,
      {},
      makeGame({
        draw: (c: unknown) => env.PA.drawEndCard(c, {}),
        onDown: () => own && env.PA.net.cta("mine"),
      }),
    );
    env.frame(16);
    env.pointer("pointerdown", 180, 100); // the hero area
    expect(env.win.open).not.toHaveBeenCalled();
    env.pointer("pointerup", 180, 100);
    expect(env.win.open).toHaveBeenCalledTimes(1);
    own = true;
    env.pointer("pointerdown", 20, 600); // below the buttons: the game's onDown
    expect(env.win.open).toHaveBeenCalledTimes(1);
    env.pointer("pointerup", 20, 600);
    expect(env.win.open).toHaveBeenCalledTimes(2);
    expect(env.events("cta").map((e: any) => e.data.source)).toEqual([
      "endcard",
      "mine",
    ]);
  });
});

// A store button looks live exactly when a tap on it would open the store.
describe("store button state", () => {
  const PILL: [number, number] = [180, 75];
  const PLAY: [number, number] = [100, 400];
  const CARD: [number, number] = [180, 515]; // the end card's button
  const STRICT = ["applovin", "unity", "mraid", "ironsource", "chartboost"];

  // a game that shows the pill in play and the runtime's end card after it
  async function game(
    network: string,
    cfg: Record<string, unknown> = {},
    size: Record<string, number> = {},
  ) {
    const mraid = { ...fakeMraid(), open: vi.fn() };
    const dapi = {
      isReady: () => true,
      isViewable: () => true,
      addEventListener: vi.fn(),
      openStoreUrl: vi.fn(),
    };
    const env = await loadRuntime({
      network,
      ...size,
      win: network === "web" ? {} : { mraid, dapi },
    });
    let ended = false;
    await boot(
      env,
      { ctaLabel: "GET IT", ...cfg },
      makeGame({
        draw: (c: unknown) =>
          ended
            ? env.PA.drawEndCard(c, { replay: () => (ended = false) })
            : env.PA.draw.ctaPill(c, 200, 100, 320, 100),
      }),
    );
    env.win.open.mockReturnValue({}); // the tab opened
    const opens = () =>
      env.win.open.mock.calls.length +
      mraid.open.mock.calls.length +
      dapi.openStoreUrl.mock.calls.length;
    // draws one frame and says how each store button looks: "live" or "dimmed"
    const looks = () => {
      env.rec.calls.length = 0;
      env.frame(16);
      return env.rec.calls
        .filter((c) => c.k === "fillText" && c.a[0] === "GET IT")
        .map((c) => (c.alpha === 1 ? "live" : "dimmed"));
    };
    const end = () => {
      ended = true;
      env.PA.emit("endcard");
    };
    looks();
    // the buttons assistive technology finds now, in the order they first appeared
    const buttons = () => env.canvas.children.filter((b: any) => !b.hidden);
    const says = () =>
      buttons().map((b: any) =>
        b.textContent === "GET IT" && b.attrs["aria-disabled"] === "false"
          ? "live"
          : "dimmed",
      );
    return { env, opens, looks, end, buttons, says };
  }

  it.each(STRICT)(
    "%s lights the pill right after the first drag, when a tap on it opens the store",
    async (network) => {
      const { env, opens, looks } = await game(network);
      expect(looks()).toEqual(["dimmed"]);
      expect(env.PA.net.ctaReady("pill")).toBe(false);
      env.pointer("pointerdown", ...PLAY);
      env.pointer("pointermove", 140, 430);
      env.pointer("pointerup", 140, 430);
      expect(looks()).toEqual(["live"]);
      expect(env.PA.net.ctaReady("pill")).toBe(true);
      env.tap(...PILL);
      expect(opens()).toBe(1);
    },
  );

  it("taps on the pill alone never light it on a strict network", async () => {
    const { env, opens, looks } = await game("applovin");
    for (let i = 0; i < 3; i++) {
      env.tap(...PILL);
      expect(looks()).toEqual(["dimmed"]);
    }
    expect(opens()).toBe(0);
  });

  it("a game asking from inside the first tap is told that this tap opens nothing", async () => {
    const env = await loadRuntime({
      network: "applovin",
      win: { mraid: fakeMraid() },
    });
    const seen: boolean[] = [];
    await boot(
      env,
      {},
      makeGame({ onDown: () => seen.push(env.PA.net.ctaReady()) }),
    );
    env.frame(16);
    env.tap(...PLAY);
    env.tap(...PLAY);
    expect(seen).toEqual([false, true]);
  });

  it.each(["web", "applovin"])(
    "%s dims the end card button and the pill once storeOpenCap is reached",
    async (network) => {
      const { env, opens, looks, end } = await game(network, {
        ctaPolicy: { storeOpenCap: 2 },
      });
      env.tap(...PLAY);
      end();
      for (const n of [1, 2]) {
        expect(looks()).toEqual(["live"]);
        env.tap(...CARD);
        expect(opens()).toBe(n);
      }
      expect(looks()).toEqual(["dimmed"]);
      expect(env.PA.net.ctaReady("endcard")).toBe(false);
      env.tap(...CARD);
      expect(opens()).toBe(2);
      env.tap(180, 576); // Replay still works
      expect(looks()).toEqual(["dimmed"]); // the pill of the next round
      env.tap(...PILL);
      expect(opens()).toBe(2);
    },
  );

  it("stays live after a blocked popup, which gives its slot back", async () => {
    const { env, looks, end } = await game("web", {
      ctaPolicy: { storeOpenCap: 1 },
    });
    end();
    looks();
    env.win.open.mockReturnValueOnce(null);
    env.tap(...CARD);
    expect(looks()).toEqual(["live"]);
    env.tap(...CARD);
    expect(looks()).toEqual(["dimmed"]);
  });

  it("the end card of an untouched viewer lights on the first tap, which opens nothing", async () => {
    const { env, opens, looks, end } = await game("unity");
    end();
    expect(looks()).toEqual(["dimmed"]);
    env.tap(...CARD);
    expect(opens()).toBe(0);
    expect(looks()).toEqual(["live"]);
    env.tap(...CARD);
    expect(opens()).toBe(1);
  });

  it("the side panel button follows the same rules", async () => {
    const { env, opens, looks } = await game(
      "applovin",
      { ctaPolicy: { storeOpenCap: 1 } },
      { width: 1280, height: 720 },
    );
    const side: [number, number] = [1111, 360];
    expect(looks()).toEqual(["dimmed", "dimmed"]); // the panel, then the pill
    env.tap(640, 500);
    expect(looks()).toEqual(["live", "live"]);
    env.tap(...side);
    expect(opens()).toBe(1);
    expect(looks()).toEqual(["dimmed", "dimmed"]);
  });

  it("a network without rules shows live buttons from the first frame", async () => {
    const { looks, end } = await game("web");
    expect(looks()).toEqual(["live"]);
    end();
    expect(looks()).toEqual(["live"]);
  });

  it("tells assistive technology the label, and disabled exactly while dimmed", async () => {
    const { env, looks, end, buttons } = await game("applovin", {
      ctaPolicy: { storeOpenCap: 1 },
    });
    const says = () =>
      buttons().map((b: any) => [b.textContent, b.attrs["aria-disabled"]]);
    expect(says()).toEqual([["GET IT", "true"]]);
    env.tap(...PLAY);
    looks();
    expect(says()).toEqual([["GET IT", "false"]]);
    end();
    looks();
    env.tap(...CARD);
    looks();
    expect(says()).toEqual([["GET IT", "true"]]);
  });

  it("announces each store button on screen with its own state", async () => {
    const { env, opens, looks, end, buttons, says } = await game(
      "unity",
      {},
      { width: 1280, height: 720 },
    );
    end();
    env.tap(640, 700); // the first tap, on no button: the end card is live, the panel still waits for a move
    expect(looks()).toEqual(["dimmed", "live"]); // the panel, then the end card
    expect(says()).toEqual(looks());
    const [panel, card] = buttons();
    panel.fire("click");
    expect(opens()).toBe(0);
    card.fire("click");
    expect(opens()).toBe(1);
    expect(env.events("cta")[0].data.source).toBe("endcard");
  });

  it("announces nothing while no store button is on screen", async () => {
    const { looks, end, says } = await game("web", {
      ctaPolicy: { pill: false },
    });
    expect(says()).toEqual([]);
    end();
    looks();
    expect(says()).toEqual(["live"]);
  });

  it("drops the end card's button from the announcement after Replay", async () => {
    const { env, looks, end, buttons } = await game("web");
    const [pill] = buttons();
    end();
    looks();
    const [card] = buttons();
    expect(card).not.toBe(pill);
    env.tap(180, 576); // Replay
    looks();
    expect(buttons()).toEqual([pill]);
    card.fire("click"); // a late press on a button that is gone
    expect(env.win.open).not.toHaveBeenCalled();
  });

  it("a press through assistive technology is a tap under the same store rules", async () => {
    const { env, opens, looks, end, buttons } = await game("applovin", {
      ctaPolicy: { storeOpenCap: 1 },
    });
    buttons()[0].fire("click"); // the first tap, and no move
    buttons()[0].fire("click");
    expect(opens()).toBe(0);
    expect(env.events("firstTouch")).toHaveLength(1);
    expect(env.PA.input.plays).toBe(0);
    end();
    looks();
    buttons()[0].fire("click");
    expect(opens()).toBe(1);
    buttons()[0].fire("click");
    expect(opens()).toBe(1);
    expect(env.events("ctaCapped")).toHaveLength(1);
  });

  it("a press through assistive technology does nothing while the ad is hidden", async () => {
    const { env, opens, buttons } = await game("web");
    env.doc.hidden = true;
    env.doc.fire("visibilitychange");
    buttons()[0].fire("click");
    expect(opens()).toBe(0);
    expect(env.PA.input.taps).toBe(0);
  });
});

describe("end and retry signals", () => {
  it("signals gameEnd once per round and gameRetry only after an end", async () => {
    const gameEnd = vi.fn(),
      gameRetry = vi.fn();
    const env = await net("mintegral", { gameEnd, gameRetry });
    env.PA.emit("replay");
    expect(gameRetry).not.toHaveBeenCalled();
    env.PA.emit("endcard");
    env.PA.emit("endcard");
    expect(gameEnd).toHaveBeenCalledTimes(1);
    env.PA.emit("replay");
    env.PA.emit("replay");
    expect(gameRetry).toHaveBeenCalledTimes(1);
    env.PA.emit("endcard");
    expect(gameEnd).toHaveBeenCalledTimes(2);
    expect(names(env)).toEqual([
      "replay",
      "endcard",
      "gameEnd",
      "endcard",
      "replay",
      "gameRetry",
      "replay",
      "endcard",
      "gameEnd",
    ]);
  });

  it("liftoff posts complete at the end card", async () => {
    const parent = { postMessage: vi.fn() };
    const env = await net("liftoff", { parent });
    env.PA.emit("endcard");
    expect(parent.postMessage).toHaveBeenCalledWith("complete", "*");
  });

  it("survives container hooks that throw", async () => {
    const boom = () => {
      throw new Error("hook");
    };
    const env = await net("mintegral", { gameEnd: boom, gameRetry: boom });
    env.PA.emit("endcard");
    env.PA.emit("replay");
    expect(names(env)).toEqual(["endcard", "gameEnd", "replay", "gameRetry"]);
  });
});

describe("ironSource device volume", () => {
  function fakeDapi(volume: number) {
    const l: Record<string, ((v?: unknown) => void)[]> = {};
    return {
      isReady: () => true,
      isViewable: () => true,
      getAudioVolume: () => volume,
      addEventListener(t: string, f: (v?: unknown) => void) {
        (l[t] ||= []).push(f);
      },
      removeEventListener() {},
      fire(t: string, v?: unknown) {
        for (const f of l[t] || []) f(v);
      },
    };
  }

  it("a silent device mutes the ad, and raising the volume brings the sound back", async () => {
    const dapi = fakeDapi(0);
    const env = await net("ironsource", { dapi });
    env.PA.net.whenViewable(vi.fn());
    expect(env.PA.audio.muted).toBe(true);
    dapi.fire("audioVolumeChange", 0.6);
    expect(env.PA.audio.muted).toBe(false);
  });

  it("keeps the viewer's own mute when the device volume comes back", async () => {
    const dapi = fakeDapi(0.5);
    const env = await net("ironsource", { dapi });
    env.PA.net.whenViewable(vi.fn());
    env.PA.audio.setMuted(true); // the viewer's mute button
    dapi.fire("audioVolumeChange", 0);
    dapi.fire("audioVolumeChange", 0.5);
    expect(env.PA.audio.muted).toBe(true);
  });
});

describe("whenViewable", () => {
  it("starts at once on networks without a start signal", async () => {
    for (const n of [
      "web",
      "meta",
      "google",
      "liftoff",
      "pangle",
      "mintegral",
    ]) {
      const env = await net(n);
      const go = vi.fn();
      env.PA.net.whenViewable(go);
      expect(go).toHaveBeenCalledTimes(1);
      expect(names(env)).toEqual(["viewable"]);
    }
  });

  it("mintegral waits for gameStart, then pauses on gameClose", async () => {
    const gameReady = vi.fn();
    const env = await net("mintegral", { gameReady });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(gameReady).toHaveBeenCalledTimes(1);
    expect(go).not.toHaveBeenCalled();
    env.win.gameClose(); // before the start: nothing to pause
    env.win.gameStart();
    expect(go).toHaveBeenCalledTimes(1);
    env.win.gameClose();
    env.win.gameClose();
    env.win.gameStart();
    expect(go).toHaveBeenCalledTimes(1);
    expect(names(env)).toEqual(["viewable", "netHold", "netResume"]);
  });

  it("mintegral starts at once when gameReady throws", async () => {
    const env = await net("mintegral", {
      gameReady: () => {
        throw new Error("x");
      },
    });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(go).toHaveBeenCalledTimes(1);
  });

  it("MRAID waits for ready, then starts when viewable", async () => {
    const mraid = fakeMraid("loading");
    const env = await net("applovin", { mraid });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(go).not.toHaveBeenCalled();
    mraid.fire("ready");
    expect(go).toHaveBeenCalledTimes(1);
  });

  it("MRAID holds until viewableChange(true) and pauses on viewableChange(false)", async () => {
    const mraid = fakeMraid("default", false);
    const env = await net("unity", { mraid });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(go).not.toHaveBeenCalled();
    mraid.fire("viewableChange", false); // not started yet: nothing to pause
    mraid.fire("viewableChange", true);
    mraid.fire("viewableChange", false);
    mraid.fire("viewableChange", true);
    expect(go).toHaveBeenCalledTimes(1);
    expect(names(env)).toEqual(["viewable", "netHold", "netResume"]);
  });

  it("MRAID 3 exposureChange pauses at 0 % and resumes above it", async () => {
    const mraid = fakeMraid();
    const env = await net("mraid", { mraid });
    env.PA.net.whenViewable(vi.fn());
    mraid.fire("exposureChange", 0);
    mraid.fire("exposureChange", 37.5);
    expect(names(env)).toEqual(["viewable", "netHold", "netResume"]);
  });

  it("assumes ready and viewable when the MRAID getters throw", async () => {
    const mraid: any = fakeMraid();
    mraid.getState = () => {
      throw new Error("x");
    };
    mraid.isViewable = () => {
      throw new Error("x");
    };
    const env = await net("applovin", { mraid });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(go).toHaveBeenCalledTimes(1);
  });

  it("survives an MRAID that rejects both change listeners", async () => {
    const mraid: any = fakeMraid("default", false);
    const add = mraid.addEventListener;
    mraid.addEventListener = (t: string, f: (v?: unknown) => void) => {
      if (t === "viewableChange") throw new Error("MRAID 3 only");
      if (t === "exposureChange") throw new Error("MRAID 2 only");
      add(t, f);
    };
    const env = await net("applovin", { mraid });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(go).not.toHaveBeenCalled();
    expect(mraid.l).toEqual({});
  });

  it("starts at once when the MRAID object has no addEventListener", async () => {
    const env = await net("applovin", { mraid: { open: vi.fn() } });
    const go = vi.fn();
    env.PA.net.whenViewable(go);
    expect(go).toHaveBeenCalledTimes(1);
  });

  it("a container hold freezes the loop and ignores taps until resumed", async () => {
    const mraid = fakeMraid("default", false);
    const env = await loadRuntime({ network: "mraid", win: { mraid } });
    const game = await boot(env);
    expect(env.raf).toHaveLength(0);
    mraid.fire("viewableChange", true);
    env.frame(16);
    const t = env.PA.realTime;
    expect(t).toBeGreaterThan(0);
    mraid.fire("viewableChange", false);
    env.run(0.5);
    env.tap(50, 50);
    expect(env.PA.realTime).toBe(t);
    expect(game.onDown).not.toHaveBeenCalled();
    mraid.fire("viewableChange", true);
    env.frame(16);
    expect(env.PA.realTime).toBeCloseTo(t + 0.016, 9);
    env.tap(50, 50);
    expect(game.onDown).toHaveBeenCalledTimes(1);
  });
});
