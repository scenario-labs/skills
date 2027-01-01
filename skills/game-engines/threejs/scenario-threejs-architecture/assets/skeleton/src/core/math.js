// Small functions without three.js.
export const mix = ([a, b], k) => a + (b - a) * k;

// smooth approach that does not depend on the frame rate; it lands on the target, so a page drawn on demand can stop
export const damp = (x, target, rate, dt) => (Math.abs(target - x) < 0.0005 ? target : x + (target - x) * (1 - Math.exp(-rate * dt)));

// repeatable random numbers. One generator per system: adding a star does not move the dust
export function rng(seed) {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
