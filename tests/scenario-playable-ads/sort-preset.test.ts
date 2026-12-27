import { readFileSync } from "node:fs";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  loadRuntime,
  restoreGlobals,
  setGlobal,
  STORE,
} from "./runtime-harness";

// The sort preset's game.js on the real runtime: a classic script that reads window.PA, window.GAME_CFG and
// window.PRESET_CONFIG, so it runs here as the page runs it. Taps go through the runtime's pointer handlers at the
// client points game.qa() reports for each container.
const PRESET = "../../skills/scenario-playable-ads/assets/presets/sort/";
const GAME = readFileSync(
  new URL(PRESET + "src/game.js", import.meta.url),
  "utf8",
);
const VARIANT = JSON.parse(
  readFileSync(
    new URL(PRESET + "variants/nuts-bolts-hidden-moves.json", import.meta.url),
    "utf8",
  ),
);

afterEach(() => {
  restoreGlobals();
  vi.restoreAllMocks();
});

async function sort(config: Record<string, any>, parts?: Record<string, any>) {
  vi.spyOn(console, "error").mockImplementation(() => {}); // placeholder-free: no art, so coreArt reports it
  vi.spyOn(console, "warn").mockImplementation(() => {});
  const env = await loadRuntime();
  env.win.GAME_CFG = { store: STORE, images: {}, sounds: {} };
  env.win.PRESET_CONFIG = config;
  if (parts) env.win.PRESET_PARTS = parts;
  setGlobal("PA", env.PA);
  const realBoot = env.PA.boot;
  let game: any = null;
  let error: Error | null = null;
  let replay: (() => void) | null = null;
  env.PA.boot = (cfg: any, g: any) => {
    game = g;
    const init = g.init;
    g.init = () => {
      try {
        init.call(g);
      } catch (e) {
        error = e as Error;
      }
    };
    realBoot.call(env.PA, cfg, g);
  };
  const drawEndCard = env.PA.drawEndCard;
  env.PA.drawEndCard = (c: any, o: any) => {
    replay = o.replay;
    return drawEndCard.call(env.PA, c, o);
  };
  new Function(GAME)();
  await new Promise((r) => setTimeout(r, 0));
  if (!error) env.frame(16);
  const qa = () => game.qa();
  const at = (i: number) => qa().containers[i] as { x: number; y: number };
  const s = {
    env,
    qa,
    error: () => error,
    replay: () => replay,
    tap(i: number) {
      const p = at(i);
      env.tap(p.x, p.y);
      env.frame(16);
    },
    // a move by two taps, then frames until it has landed
    move(i: number, j: number) {
      s.tap(i);
      s.tap(j);
      for (let k = 0; k < 120 && qa().busy && !qa().result; k++) env.frame(20);
    },
    booster(k: number, n: number) {
      const v = env.PA.view;
      const p = env.PA.toClient(v.w / 2 + (k - (n - 1) / 2) * 144, v.h - 96);
      env.tap(p.x, p.y);
      env.frame(16);
    },
    at,
  };
  return s;
}

const level = (board: string[], extra: Record<string, any> = {}) => ({
  levels: [{ board, ending: "sorted", ...extra }],
  boosters: [],
});

describe("the sort preset's solver and levels", () => {
  it("never prunes a move a rule part's own legal() makes necessary", async () => {
    const gate = {
      count: () => 1,
      legal: (st: string[], i: number, j: number) =>
        (i === 0 && j === 2) || (i === 2 && j === 1),
    };
    const s = await sort(
      { ...level(["R", "RRR", ""]), parts: { rule: "gate" } },
      { rule: { gate } },
    );
    expect(s.error()).toBeNull();
    expect(s.qa().dist).toBe(2);
    expect(s.qa().hint).toEqual({ from: 0, to: 2 });
  });

  it("refuses a fixed board the solver cannot solve, naming the level", async () => {
    const s = await sort(
      level(["RRYY", "YYRR"], { ending: "moves", label: "LEVEL 3" }),
    );
    expect(s.error()?.message).toMatch(
      /level 0 \(LEVEL 3\): the solver found no solution/,
    );
  });

  it("refuses a generated board outside the requested optimum", async () => {
    const s = await sort({
      levels: [
        {
          generate: {
            colors: 5,
            empty: 2,
            optimal: [1, 1],
            seed: 11,
            tries: 3,
          },
          ending: "sorted",
        },
      ],
      boosters: [],
    });
    expect(s.error()?.message).toMatch(/no board with an optimum in \[1,1\]/);
  });

  it("generates the variant's main level from its own five colors, inside its range", async () => {
    const boards: any[] = [];
    const probe = (L: any, api: any) => {
      const b = L.board
        ? { board: L.board.slice(), frozen: [], locked: [] }
        : api.generate(L.generate, L);
      boards.push(b);
      return b;
    };
    const s = await sort(
      {
        ...VARIANT,
        parts: { ...VARIANT.parts, level: "probe" },
        levels: [VARIANT.levels[1]],
      },
      { level: { probe } },
    );
    expect(s.error()).toBeNull();
    const letters = new Set(boards[0].board.join("").toUpperCase().split(""));
    expect([...letters].sort()).toEqual(["B", "G", "O", "R", "Y"]);
    const [lo, hi] = VARIANT.levels[1].generate.optimal;
    expect(boards[0].optimal).toBeGreaterThanOrEqual(lo);
    expect(boards[0].optimal).toBeLessThanOrEqual(hi);
  });

  it("counts a container that starts complete as progress, not as a player's completion", async () => {
    const s = await sort(level(["RRRR", "YY", "YY", ""]));
    expect(s.error()).toBeNull();
    expect(s.qa()).toMatchObject({ levelDone: 1, completed: 0 });
  });
});

describe("the sort preset's moves", () => {
  it("moves the last-move highlight when another legal move leaves a different winning move", async () => {
    const s = await sort(level(["RR", "R", "R", ""]));
    s.move(1, 0);
    expect(s.qa().lastMove).toMatchObject({ from: 2, to: 0 });
    s.move(2, 3);
    const q = s.qa();
    expect(q.dist).toBe(1);
    expect(q.st[q.hint.from]).not.toBe("");
    expect(q.st[3]).toBe("R");
  });

  it("reports a win landed after the level clock ran out with no negative margin", async () => {
    const s = await sort(level(["RRR", "R", ""], { ending: "timer", time: 1 }));
    s.tap(1); // the first touch starts the clock
    s.env.run(0.9);
    s.tap(0); // accepted in time; the piece lands after 1 s
    s.env.run(2);
    const res = s.env.events("result")[0].data;
    expect(res.result).toBe("win");
    expect(res.margin).toBe(0);
  });

  it("pays nothing for a completion Undo takes back before its reward", async () => {
    const s = await sort({
      ...level(["RRR", "R", "YY", "YY", ""]),
      boosters: [{ kind: "undo", charges: 3 }],
    });
    s.move(1, 0); // completes the red jar; the lid's reward follows 0.18 s later
    s.booster(0, 1);
    s.env.run(2);
    expect(s.env.events("complete")).toHaveLength(0);
    expect(s.qa()).toMatchObject({ coins: 1250, earned: 0, completed: 0 });
  });

  it("takes back landed coins on Undo, so a redone completion pays once", async () => {
    const s = await sort({
      ...level(["RRR", "R", "YY", "YY", ""]),
      boosters: [{ kind: "undo", charges: 3 }],
    });
    s.move(1, 0);
    s.env.run(2);
    expect(s.qa().earned).toBeCloseTo(80);
    s.booster(0, 1);
    expect(s.qa().coins).toBeCloseTo(1250);
    expect(s.qa().earned).toBeCloseTo(0);
    s.move(1, 0);
    s.env.run(2);
    expect(s.qa().coins).toBeCloseTo(1330);
    expect(s.qa().earned).toBeCloseTo(80);
    expect(s.qa().completed).toBe(1);
  });

  it("waits for the new round's first touch after Replay", async () => {
    const s = await sort(level(["RRR", "R", "YY", "YY", ""]));
    s.tap(1); // touched, then no move: the idle timeout ends the round
    s.env.run(14);
    expect(s.qa().phase).toBe("end");
    s.env.tap(5, 5); // the viewer's tap on Replay: input, outside the game
    s.replay()!();
    s.env.run(2);
    expect(s.qa()).toMatchObject({ phase: "play", clock: 0 });
  });

  it("puts a dragged run back when the browser cancels the pointer", async () => {
    const s = await sort({
      ...level(["RRR", "R", ""]),
      parts: { input: "drag" },
    });
    const a = s.at(1),
      b = s.at(0);
    s.env.pointer("pointerdown", a.x, a.y);
    s.env.frame(16);
    s.env.pointer("pointermove", b.x, b.y);
    s.env.frame(16);
    s.env.pointer("pointercancel", b.x, b.y);
    s.env.run(1);
    expect(s.qa()).toMatchObject({
      progress: 0,
      sel: -1,
      st: ["RRR", "R", ""],
    });
  });

  it("draws a callout's white halo and its ink outline at one size, though it shrinks to fit", async () => {
    const s = await sort({
      ...level(["R", "YGYG", "GYGY", "", "RRR"]),
      text: { callouts: ["LOCKED IN!"] },
    });
    const c = s.env.canvas.getContext();
    const px = () => Number(/ (\d+)px /.exec(c.font)?.[1]);
    c.measureText = (t: string) => ({ width: t.length * px() * 0.55 });
    const drawn: Record<string, Set<number>> = {
      "5": new Set(),
      "12": new Set(),
    };
    const off: number[][] = [];
    let halo = 0;
    c.strokeText = (t: string) => {
      if (t !== "LOCKED IN!") return;
      drawn[c.lineWidth].add(px());
      if (c.lineWidth === 12) halo = px();
      else if (px() !== halo) off.push([halo, px()]);
    };
    s.move(0, 4);
    for (let k = 0; k < 60; k++) s.env.frame(16);
    expect(Math.min(...drawn["12"])).toBeLessThan(64); // by the edge, so it had to shrink
    expect(off).toEqual([]);
  });
});
