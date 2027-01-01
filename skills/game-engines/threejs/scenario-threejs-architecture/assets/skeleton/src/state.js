// What changes while the page runs, apart from the scene: plain numbers. Systems read it, only this file moves it.
export const createState = ({ crank }) => ({ t: 0, angle: crank.start, since: 0 }); // since: seconds since the last winding

const force = (state, { crank }) => (crank.run > 0 ? Math.max(0, 1 - state.since / crank.run) : 0); // a winding of 0 seconds does not turn

export function advance(state, params, dt) {
  const left = force(state, params);
  if (left === 0) return false; // the spring is down: a page that draws on demand stops here
  state.t += dt;
  state.since += dt;
  state.angle += params.crank.speed * params.wind * left * dt;
  return true;
}

export function wind(state) { state.since = 0; }

// the same second always gives the same picture: tests, films, a shared link
export function seek(state, { crank, wind: strength }, t) {
  const s = Math.min(t, crank.run), turn = crank.run > 0 ? s - (s * s) / (2 * crank.run) : 0;
  Object.assign(state, { t, since: t, angle: crank.start + crank.speed * strength * turn });
}
