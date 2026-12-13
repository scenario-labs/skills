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
