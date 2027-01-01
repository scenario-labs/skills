// @vitest-environment jsdom
import { readFileSync } from "fs";
import path from "path";
import { beforeEach, describe, expect, it } from "vitest";

const source = readFileSync(
  path.join(__dirname, "../../skills/scenario-artifact-ui/scripts/check_ui.js"),
  "utf8",
);

type Result = { verdict: string; misses: number; lines: string[] };

// jsdom lays nothing out, so each fixture element carries its box in data-box="x,y,w,h".
const box = (el: Element) => {
  const [x, y, w, h] = (el.getAttribute("data-box") || "0,0,10,10")
    .split(",")
    .map(Number);
  return {
    x,
    y,
    left: x,
    top: y,
    width: w,
    height: h,
    right: x + w,
    bottom: y + h,
    toJSON: () => ({}),
  } as DOMRect;
};

const TEXT =
  "font-family:Poppins,sans-serif;font-size:14px;font-weight:400;color:#ffffff";
const PANEL = `<div id="panel" data-box="0,0,375,900" style="background-color:#1a1a1a">`;
const MAIN = `<button data-box="24,820,326,48" style="background-color:#0088cc;border-radius:8px;${TEXT}">Generate · 15 CU</button>`;

const run = (body: string, width = 1440): Result => {
  document.body.innerHTML = body;
  Object.defineProperty(window, "innerWidth", {
    value: width,
    configurable: true,
  });
  Object.defineProperty(window, "innerHeight", {
    value: 900,
    configurable: true,
  });
  Object.defineProperty(document.documentElement, "scrollWidth", {
    value: width,
    configurable: true,
  });
  // The script is one expression, the way a browser console evaluates it.
  return window.eval(source) as Result;
};

const line = (result: Result, part: string) =>
  result.lines.find((entry) => entry.includes(part)) || "";

beforeEach(() => {
  Element.prototype.getBoundingClientRect = function () {
    return box(this);
  };
});

describe("check_ui.js", () => {
  it("returns MATCH on a page that follows the spec", () => {
    const result = run(
      `${PANEL}<span data-box="24,20,200,20" style="${TEXT};color:#b3b3b3">Turn one image into views</span>${MAIN}</div>` +
        `<img data-box="407,100,494,300" style="object-fit:contain" alt="">`,
    );
    expect(result.lines.filter((entry) => entry.startsWith("MISS"))).toEqual(
      [],
    );
    expect(result.verdict).toBe("MATCH");
    expect(result.misses).toBe(0);
  });

  it("reports a missing left panel", () => {
    const result = run(`<main data-box="0,0,1440,900">${MAIN}</main>`);
    expect(line(result, "left panel")).toMatch(/^MISS/);
  });

  it("reports the panel's width and background", () => {
    const result = run(
      `<div data-box="0,0,320,900" style="background-color:#121212">${MAIN}</div>`,
    );
    expect(line(result, "375 px wide")).toBe(
      "MISS left panel 375 px wide: 320 px",
    );
    expect(line(result, "background #1a1a1a")).toContain("#121212");
  });

  it("wants exactly one blue main button, 48 px tall", () => {
    const second = MAIN.replace("24,820,326,48", "500,100,120,36").replace(
      "Generate · 15 CU",
      "Next",
    );
    const two = run(`${PANEL}${MAIN}</div>${second}`);
    expect(line(two, "one blue main button")).toBe(
      "MISS one blue main button on screen: 2 found",
    );
    const short = run(`${PANEL}${MAIN.replace("326,48", "326,36")}</div>`);
    expect(line(short, "48 px tall")).toBe(
      "MISS main button 48 px tall: 36 px",
    );
  });

  it("flags text that is too small, too bold, or in another font", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<span data-box="24,20,90,12" style="font-family:Arial;font-size:10px;font-weight:700;color:#ffffff">Tiny</span></div>`,
    );
    expect(line(result, "font is Poppins")).toMatch(/^MISS.*Arial/);
    expect(line(result, "12 px or more")).toMatch(/^MISS.*10 px/);
    expect(line(result, "weights 400")).toMatch(/^MISS.*700/);
  });

  it("flags colors outside the palette and odd corners", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<div data-box="24,100,326,60" style="background-color:#ff00aa;border-radius:20px"></div></div>`,
    );
    expect(line(result, "palette")).toMatch(/^MISS.*#ff00aa/);
    expect(line(result, "corners")).toMatch(/^MISS.*20 px/);
  });

  it("accepts circles and pills, and skips the colors of media", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<div data-box="24,100,24,24" style="background-color:#262626;border-radius:12px"></div>` +
        `<div data-box="24,140,60,20" style="background-color:#262626;border-radius:999px"></div></div>` +
        `<canvas data-box="407,100,400,300" style="background-color:#ff00aa"></canvas>`,
    );
    expect(line(result, "corners")).toMatch(/^OK/);
    expect(line(result, "palette")).toMatch(/^OK/);
  });

  it("flags a native select arrow, a cropped picture and an unnamed icon button", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<select data-box="24,100,326,36" aria-label="Preset" style="${TEXT}"></select>` +
        `<button data-box="320,20,28,28" style="background-color:#262626;border-radius:8px"></button></div>` +
        `<img data-box="407,100,494,300" style="object-fit:cover" alt="">`,
    );
    expect(line(result, "chevron")).toMatch(/^MISS.*Preset/);
    expect(line(result, "media shown whole")).toMatch(/^MISS.*cover/);
    expect(line(result, "icon-only")).toMatch(/^MISS/);
  });

  it("accepts a select that hides the browser arrow, and a named icon button", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<select data-box="24,100,326,36" style="appearance:none;${TEXT}"></select>` +
        `<button data-box="320,20,28,28" aria-label="Start over" style="background-color:#262626;border-radius:8px"></button></div>`,
    );
    expect(line(result, "chevron")).toMatch(/^OK/);
    expect(line(result, "icon-only")).toMatch(/^OK/);
  });

  it("flags banned words, exclamation marks, em dashes and a Delete action", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<p data-box="24,100,326,20" style="${TEXT}">Beta \u2014 try the demo!</p>` +
        `<button data-box="24,140,100,36" style="background-color:#262626;border-radius:8px;${TEXT}">Delete World</button></div>`,
    );
    const wording = line(result, "wording");
    expect(wording).toMatch(/^MISS/);
    for (const word of ["demo", "beta", "exclamation mark", "em dash"]) {
      expect(wording).toContain(word);
    }
    expect(line(result, '"Delete"')).toMatch(/^MISS.*Delete World/);
  });

  it("does not flag a word that only contains a banned one", () => {
    const result = run(
      `${PANEL}${MAIN}<p data-box="24,100,326,20" style="${TEXT}">Alphabetagram</p></div>`,
    );
    expect(line(result, "wording")).toMatch(/^OK/);
  });

  it("keeps the bottom right corner free and catches sideways scroll", () => {
    const result = run(
      `${PANEL}${MAIN}</div>` +
        `<button data-box="1380,840,40,40" aria-label="Help" style="background-color:#262626;border-radius:20px"></button>`,
    );
    expect(line(result, "bottom right")).toMatch(/^MISS/);
    Object.defineProperty(document.documentElement, "scrollWidth", {
      value: 1700,
      configurable: true,
    });
    const wide = window.eval(source) as Result;
    expect(line(wide, "sideways")).toBe(
      "MISS no sideways scroll: page is 1700 px wide in a 1440 px window",
    );
  });

  it("ignores hidden elements", () => {
    const result = run(
      `${PANEL}${MAIN}` +
        `<p data-box="24,100,326,20" style="display:none;font-family:Arial;font-size:9px">Demo!</p></div>`,
    );
    expect(result.verdict).toBe("MATCH");
  });

  it("caps a long list of offenders at five", () => {
    const tiny = Array.from(
      { length: 8 },
      (_, i) =>
        `<span data-box="24,${100 + i * 20},90,12" style="${TEXT};font-size:9px">Label ${i}</span>`,
    ).join("");
    const result = run(`${PANEL}${MAIN}${tiny}</div>`);
    expect(line(result, "12 px or more")).toContain("(+3 more)");
  });
});
