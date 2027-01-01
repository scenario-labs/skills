#!/usr/bin/env node
// playtest.mjs: proves that a game can be started, won, lost, replayed and restarted. Works on a page or on the simulation alone in Node.
//   node playtest.mjs PAGE.html|URL|SIM.mjs [--main finish] [--seeds 20] [--walks 10] [--out DIR] [--root DIR] [--profile desktop|phone] [--param k=v]
// The page exposes window.__GAME (behind ?test=1), the module exports createPlaytest(). Both give the same object:
//   reset( seed, { calm } )     a new game from this seed. calm: no danger and no clock, for the walks
//   state()                     { status: 'playing' | 'won' | 'lost', reason, tick, hash, pos: { x, y, z }, stuck, outside } and, if you have them, colliders
//   run( bot | log, limit )     plays that many ticks at full speed without drawing, returns the inputs it used
//   bots                        { finish: { expect: 'won' }, stand: { expect: 'lost', reason: 'crushed' }, wander: { expect: null }, ... }
//   controls                    { forward: 'KeyW', jump: 'Space' }       page only: keys pressed for real
//   start( seed ), draw(), renderer                                      page only: restarts, memory
//   live( bot | null ), loop                                             page only, if you have them
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const argv = process.argv.slice(2),
  what = argv.find((a, i) => !a.startsWith('--') && !argv[i - 1]?.startsWith('--')),
  opt = (k, d) => {
    const i = argv.indexOf('--' + k);
    return i < 0 ? d : argv[i + 1];
  };
if (!what) {
  console.error(
    'usage: node playtest.mjs PAGE.html|URL|SIM.mjs [--main finish] [--seeds 20] [--walks 10] [--out DIR] [--root DIR] [--profile desktop|phone]',
  );
  process.exit(1);
}
const o = {
  main: opt('main', 'finish'),
  seeds: +opt('seeds', 20),
  walks: +opt('walks', 10),
  limit: +opt('limit', 60 * 240),
  walkTicks: 60 * 40,
};
for (const [k, least] of [
  ['seeds', 1],
  ['walks', 0],
  ['limit', 1],
])
  if (!Number.isSafeInteger(o[k]) || o[k] < least) {
    console.error(`--${k} must be a whole number, ${least} or more: a check that runs zero times proves nothing`);
    process.exit(1);
  }

// Runs in Node or in the page: no outside names in here. `part` keeps each call short.
function suite(G, o, part) {
  const out = {},
    fail = [],
    bad = (check, text) => fail.push(`${check}: ${text}`);
  if (part === 'contract') {
    for (const k of ['reset', 'state', 'run']) if (typeof G?.[k] !== 'function') bad('contract', `${k}() is missing`);
    if (!G?.bots?.[o.main]) bad('contract', `no bot named ${o.main}`);
    if (fail.length) return { out, fail };
    G.reset(1);
    const s = G.state();
    for (const k of ['status', 'tick', 'hash', 'pos']) if (s[k] === undefined) bad('contract', `state().${k} is missing`);
    if (s.status !== 'playing') bad('contract', `a new game says ${s.status}`);
    if (!Object.values(G.bots).some((b) => b.expect === 'lost'))
      bad('contract', 'no bot that loses: a game that cannot be lost is not tested');
  }
  if (part === 'endings') {
    out.endings = {};
    for (const [name, b] of Object.entries(G.bots)) {
      if (!b.expect) continue;
      const got = {};
      for (let s = 1; s <= Math.min(5, o.seeds); s++) {
        G.reset(s);
        G.run(name, o.limit);
        const e = G.state(),
          k = `${e.status}${e.reason ? ' ' + e.reason : ''}`;
        got[k] = (got[k] ?? 0) + 1;
        if (e.status !== b.expect || (b.reason && e.reason !== b.reason))
          bad(
            e.status === 'playing' ? 'no end' : 'ending',
            `bot ${name}, seed ${s}: ${k} instead of ${b.expect} ${b.reason ?? ''} at ${Object.values(e.pos)
              .map((v) => v.toFixed(1))
              .join(' ')}`,
          );
      }
      out.endings[name] = got;
    }
  }
  if (part === 'replay') {
    G.reset(3);
    const log = [...G.run(o.main, o.limit)],
      a = G.state().hash;
    G.reset(8);
    G.run(o.main, 600);
    G.reset(3);
    G.run(log, o.limit);
    const b = G.state().hash;
    out.replay = { ticks: log.length, hash: a, same: a === b };
    if (a !== b) bad('replay', 'the same inputs gave another game: Math.random, a clock, or something kept from the game before');
  }
  if (part === 'seeds') {
    const t = { won: 0 },
      time = [];
    for (let s = 1; s <= o.seeds; s++) {
      G.reset(s);
      G.run(o.main, o.limit);
      const e = G.state();
      if (e.status === 'won') {
        t.won++;
        time.push(e.tick / 60);
      } else (t.lostSeeds ??= []).push(`${s} ${e.status} ${e.reason ?? ''}`);
      if (e.stuck) (t.stuck ??= []).push(s);
    }
    time.sort((a, b) => a - b);
    t.of = o.seeds;
    t.medianSeconds = time.length ? +time[time.length >> 1].toFixed(1) : null;
    out.seeds = t;
    if (t.won < o.seeds * 0.9)
      bad('unreachable', `the bot ${o.main} wins ${t.won} of ${o.seeds} seeds: ${t.lostSeeds.slice(0, 5).join(', ')}`);
    if (t.stuck) bad('stuck', `held in place on seeds ${t.stuck.slice(0, 8).join(' ')}`);
  }
  if (part === 'walks' && G.bots.wander) {
    const w = { walks: o.walks, outside: 0, stuck: 0, locked: [] };
    for (let s = 1; s <= o.walks; s++) {
      G.reset(s, { calm: true });
      G.run('wander', o.walkTicks);
      const e = G.state();
      if (e.outside || !Object.values(e.pos).every(Number.isFinite)) w.outside++;
      if (e.stuck) w.stuck++;
      if (e.status === 'playing') {
        G.run(o.main, o.limit);
        const f = G.state();
        if (f.status !== 'won')
          w.locked.push(
            `seed ${s} from ${Object.values(e.pos)
              .map((v) => v.toFixed(1))
              .join(' ')}`,
          );
      }
    }
    out.walks = w;
    if (w.outside) bad('fall', `${w.outside} of ${o.walks} random walks left the world`);
    if (w.locked.length) bad('softlock', `after a random walk the bot can no longer win: ${w.locked.slice(0, 4).join(', ')}`);
  }
  return { out, fail };
}
const PARTS = ['contract', 'endings', 'replay', 'seeds', 'walks'],
  result = { target: what, checks: {}, failed: [] },
  take = (r) => {
    Object.assign(result.checks, r.out);
    result.failed.push(...r.fail);
    return r.fail.length === 0;
  };

if (what.endsWith('.mjs')) {
  const m = await import(pathToFileURL(path.resolve(what)).href),
    G = await m.createPlaytest();
  for (const p of PARTS) if (!take(suite(G, o, p)) && p === 'contract') break;
} else {
  const lib = process.env.TJ_LIB
      ? pathToFileURL(process.env.TJ_LIB)
      : new URL('../../scenario-threejs-expert/scripts/tj_lib.mjs', import.meta.url),
    L = await import(lib.href);
  const profile = opt('profile', 'desktop'),
    params = { test: 1 };
  argv.forEach((a, i) => {
    if (a === '--param') {
      const [k, ...v] = argv[i + 1].split('=');
      params[k] = v.join('=');
    }
  });
  const b = await L.browser({}),
    t = await L.target(what, { root: opt('root') }),
    pg = await L.openPage(b, t.url, { profile, params }),
    page = pg.page;
  try {
    await page
      .waitForFunction(() => window.__GAME, null, { timeout: 60000 })
      .catch(() =>
        result.failed.push('contract: window.__GAME never appeared. ' + (pg.log?.errors ?? []).slice(0, 2).join(' | ')),
      );
    if (!result.failed.length) {
      await page.evaluate(() => {
        window.__GAME.live?.(null);
      });
      for (const p of PARTS) {
        const r = await page.evaluate(
          ([src, o, p]) => {
            const G = window.__GAME;
            G.renderer?.setAnimationLoop(null);
            return (0, eval)('(' + src + ')')(G, o, p);
          },
          [suite.toString(), o, p],
        );
        if (!take(r) && p === 'contract') break;
      }
      // what only a page can prove: restarts that leave nothing behind, real keys, real time, a long stall. A hook that is missing is a check that did not run
      result.failed.push(
        ...(
          await page.evaluate((phone) => {
            const G = window.__GAME,
              hooks = {
                'start()': typeof G.start === 'function',
                'draw()': typeof G.draw === 'function',
                renderer: !!G.renderer?.info?.memory,
                controls: !!G.controls && (phone || typeof G.controls.forward === 'string'),
              };
            return Object.keys(hooks).filter((k) => !hooks[k]);
          }, profile === 'phone')
        ).map((k) => `contract: ${k} is missing on the page`),
      );
      const leak = await page.evaluate(() => {
        const G = window.__GAME,
          m = () => ({ ...(G.renderer?.info.memory ?? {}), colliders: G.state().colliders });
        if (!G.start || !G.draw) return null;
        for (let i = 1; i < 4; i++) {
          G.start(i);
          G.run('finish' in G.bots ? 'finish' : Object.keys(G.bots)[0], 120);
          G.draw();
        }
        const a = m();
        for (let i = 1; i < 21; i++) {
          G.start(i);
          G.draw();
        }
        return { before: a, after: m() };
      });
      if (leak) {
        result.checks.restarts = leak;
        for (const k in leak.before)
          if (leak.after[k] > leak.before[k])
            result.failed.push(`restart: ${k} went from ${leak.before[k]} to ${leak.after[k]} in 20 restarts`);
      }
      const c = await page.evaluate(() => {
        const G = window.__GAME;
        G.start?.(1);
        G.loop?.start();
        return G.controls ?? null;
      });
      if (c && (c.forward || profile === 'phone')) {
        const at = () => page.evaluate(() => ({ ...window.__GAME.state().pos, tick: window.__GAME.state().tick }));
        let p0 = await at();
        if (profile !== 'phone') {
          await page.keyboard.down(c.forward);
          await page.waitForTimeout(900);
          await page.keyboard.up(c.forward);
        } else {
          const cdp = await page.context().newCDPSession(page),
            v = page.viewportSize(),
            T = (type, x, y) =>
              cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y, id: 1 }] });
          await T('touchStart', v.width * 0.25, v.height * 0.75);
          await T('touchMove', v.width * 0.25, v.height * 0.75 - 60);
          await page.waitForTimeout(900);
          await T('touchEnd');
        }
        let p1 = await at();
        const moved = Math.hypot(p1.x - p0.x, p1.z - p0.z);
        result.checks.controls = { moved: +moved.toFixed(2) };
        if (moved < 0.5)
          result.failed.push(`controls: ${profile === 'phone' ? 'the thumb' : c.forward} moved the hero ${moved.toFixed(2)} m`);
        if (profile !== 'phone' && c.jump) {
          await page.waitForTimeout(600);
          p0 = await at();
          await page.keyboard.press(c.jump, { delay: 5 });
          let top = p0.y;
          for (let i = 0; i < 12; i++) {
            await page.waitForTimeout(30);
            top = Math.max(top, (await at()).y);
          }
          result.checks.controls.tapJump = +(top - p0.y).toFixed(2);
          if (top - p0.y < 0.1)
            result.failed.push('controls: a 5 ms tap on jump was lost. Latch presses until a tick reads them');
        }
        p0 = await at();
        await page.evaluate(() => {
          const t = performance.now();
          while (performance.now() - t < 1200);
        });
        await page.waitForTimeout(60);
        p1 = await at();
        result.checks.stall = { blockedMs: 1200, ticks: p1.tick - p0.tick };
        if (p1.tick - p0.tick > 30)
          result.failed.push(`stall: ${p1.tick - p0.tick} ticks after a 1.2 s freeze. Cap the time that enters the accumulator`);
      }
      if (opt('out')) {
        const dir = path.resolve(opt('out'));
        fs.mkdirSync(dir, { recursive: true });
        let f = path.join(dir, `playtest-${profile}.png`),
          i = 2;
        while (fs.existsSync(f)) f = path.join(dir, `playtest-${profile}-${i++}.png`);
        await page.screenshot({ path: f });
        result.capture = f;
      }
      for (const e of (pg.log?.errors ?? []).slice(0, 5)) result.failed.push('console: ' + e.slice(0, 200));
    }
  } finally {
    await b.close();
    t.close?.();
  }
}
result.pass = result.failed.length === 0;
console.log(JSON.stringify(result, null, 1));
process.exit(result.pass ? 0 : 2);
