// Every number a person may want to turn, in one plain object. No three.js here.
export const defaults = {
  loop: 'demand', // 'demand' draws when something moved, 'always' draws every frame
  wind: 1,
  crank: { start: 0.6, speed: 2.6, run: 16 }, // one winding runs for so many seconds, slower and slower
  view: { fov: 28, position: [0.52, 0.44, 1.36], target: [0.035, 0.19, 0], near: 0.05, far: 20, minDistance: 0.5, maxDistance: 2.4, maxPolarAngle: 1.52 },
  exposure: 1.2,
  environment: { intensity: 0.4, background: 0.45, blur: 0.12, backgroundTurn: 5.6, turn: 2.5 },
  light: { key: 16, side: 1.6, inner: 0.16 },
  glow: { moon: 1.1, stars: 0.5 },
};
