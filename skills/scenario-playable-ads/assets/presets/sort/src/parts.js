/* Optional: this project's own parts for the sort preset engine (tier 2: preset plus one swapped part).
 * Register a part here and name it in config.json "parts"; the rest of the engine is untouched.
 * Each part gets `api` (api.G is the live state: G.st = one string per container, bottom first; api.solve,
 * api.legal, api.apply, api.count, api.move, api.select, api.finish, api.contAt, api.world, api.fx ...).
 * Endings and boosters extend the same way: window.PRESET_PARTS.endings / .boosters.
 *
 * window.PRESET_PARTS = {
 *   rule: {
 *     // the recording moves two pieces at most per move
 *     twoAtMost: {
 *       count: function (st, i) {
 *         const a = st[i];
 *         let n = 1;
 *         while (n < 2 && n < a.length && a[a.length - 1 - n] === a[a.length - 1]) n++;
 *         return n;
 *       },
 *     },
 *   },
 *   win: {
 *     // the level is won once three containers are complete (the recording's goal), not when all are sorted
 *     threeDone: function (api) {
 *       if (api.doneCount(api.G.st, api.G.ctx) >= 3) return { result: "win" };
 *       return api.ENDINGS[api.G.ending].check(api) ? { result: "close", why: api.G.ending } : null;
 *     },
 *   },
 * };
 */
window.PRESET_PARTS = window.PRESET_PARTS || {};
