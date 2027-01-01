// The only place that decides what a weaker machine gives up.
export const TIERS = {
  high: { maxPixelRatio: 2, shadowMap: 2048, anisotropy: 8 },
  low: { maxPixelRatio: 1.25, shadowMap: 1024, anisotropy: 2 },
};

// a wish from the address wins (?quality=low), then a guess: a touch screen or few cores
export function pickQuality(search = location.search) {
  const asked = new URLSearchParams(search).get('quality');
  const weak = matchMedia('(pointer: coarse)').matches || (navigator.hardwareConcurrency ?? 8) <= 4;
  return Object.hasOwn(TIERS, asked) ? TIERS[asked] : weak ? TIERS.low : TIERS.high;
}
