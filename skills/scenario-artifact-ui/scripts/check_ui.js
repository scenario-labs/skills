// check_ui.js: measures an open Scenario Artifact page against references/ui-spec.md.
// Paste the whole file into the browser console of the Artifact's own frame, or pass it to a
// browser tool that evaluates JavaScript in the page. It reads the page and changes nothing.
// Returns { verdict, misses, lines }: one line per check, "OK" or "MISS" with what it found.
// It checks only what is on screen: open each step, fold and dialog, then run it again.
(() => {
  const PANEL_WIDTH = 375;
  const PRIMARY = "#0088cc";
  const PALETTE = [
    "#000000",
    "#121212",
    "#1a1a1a",
    "#202020",
    "#262626",
    "#333333",
    "#343434",
    "#737373",
    "#a3a3a3",
    "#b3b3b3",
    "#ffffff",
    "#0088cc",
    "#0099e6",
    "#002233",
  ];
  const CORNERS = [0, 6, 8, 12];
  const BANNED = [
    "demo",
    "beta",
    "coming soon",
    "placeholder",
    "sample data",
    "prototype",
    "lorem ipsum",
  ];
  const W = window.innerWidth;
  const H = window.innerHeight;
  const lines = [];
  let misses = 0;

  const style = (el) => window.getComputedStyle(el);
  const rect = (el) => el.getBoundingClientRect();
  const visible = (el) => {
    const s = style(el);
    const r = rect(el);
    return (
      s.display !== "none" &&
      s.visibility !== "hidden" &&
      Number(s.opacity || 1) > 0.05 &&
      r.width > 0 &&
      r.height > 0
    );
  };
  // "rgb(26, 26, 26)" or "#1A1A1A" to "#1a1a1a"; fully transparent to "transparent".
  const hex = (color) => {
    const value = String(color || "")
      .trim()
      .toLowerCase();
    if (!value || value === "transparent") return "transparent";
    if (value.startsWith("#")) {
      const body = value.slice(1);
      const full =
        body.length === 3 ? [...body].map((c) => c + c).join("") : body;
      return "#" + full.slice(0, 6);
    }
    const parts = value.match(/[\d.]+/g);
    if (!parts || parts.length < 3) return value;
    if (parts.length > 3 && Number(parts[3]) === 0) return "transparent";
    return (
      "#" +
      parts
        .slice(0, 3)
        .map((v) => Math.round(Number(v)).toString(16).padStart(2, "0"))
        .join("")
    );
  };
  const px = (value) => parseFloat(value) || 0;
  const ownText = (el) =>
    [...el.childNodes]
      .filter((node) => node.nodeType === 3)
      .map((node) => node.textContent)
      .join("")
      .trim();
  const name = (el) => {
    const label = (el.textContent || "").trim().replace(/\s+/g, " ");
    return `<${el.tagName.toLowerCase()}>${label ? ` "${label.slice(0, 30)}"` : ""}`;
  };
  const report = (ok, part, found) => {
    if (!ok) misses += 1;
    lines.push(`${ok ? "OK  " : "MISS"} ${part}${found ? `: ${found}` : ""}`);
  };
  // Lists at most five offenders, so one broken rule cannot flood the report.
  const none = (part, offenders, describe) => {
    const shown = offenders.slice(0, 5).map(describe).join("; ");
    const more = offenders.length > 5 ? ` (+${offenders.length - 5} more)` : "";
    report(offenders.length === 0, part, offenders.length ? shown + more : "");
  };

  const all = [...document.querySelectorAll("body *")].filter(visible);
  const withText = all.filter((el) => ownText(el));

  const scroller = document.scrollingElement || document.documentElement;
  report(
    scroller.scrollWidth <= W + 1,
    "no sideways scroll",
    `page is ${scroller.scrollWidth} px wide in a ${W} px window`,
  );

  const panel = all
    .filter((el) => {
      const r = rect(el);
      return r.left < 2 && r.height > H * 0.8 && r.width > 250 && r.width < 500;
    })
    .sort(
      (a, b) =>
        Math.abs(rect(a).width - PANEL_WIDTH) -
        Math.abs(rect(b).width - PANEL_WIDTH),
    )[0];
  if (panel) {
    const width = Math.round(rect(panel).width);
    report(
      Math.abs(width - PANEL_WIDTH) <= 2,
      "left panel 375 px wide",
      `${width} px`,
    );
    const background = hex(style(panel).backgroundColor);
    report(
      background === "#1a1a1a",
      "left panel background #1a1a1a",
      background,
    );
  } else {
    report(false, "left panel", "no full-height panel at the left edge");
  }

  const buttons = all.filter(
    (el) => el.tagName === "BUTTON" || el.getAttribute("role") === "button",
  );
  const primaries = buttons.filter(
    (el) => hex(style(el).backgroundColor) === PRIMARY,
  );
  report(
    primaries.length === 1,
    "one blue main button on screen",
    `${primaries.length} found`,
  );
  if (panel) {
    const main = primaries.find((el) => panel.contains(el));
    if (main) {
      const height = Math.round(rect(main).height);
      report(
        Math.abs(height - 48) <= 2,
        "main button 48 px tall",
        `${height} px`,
      );
    }
  }
  none(
    "icon-only buttons are named",
    buttons.filter(
      (el) =>
        !(el.textContent || "").trim() &&
        !el.getAttribute("aria-label") &&
        !el.getAttribute("title"),
    ),
    (el) =>
      `unnamed button at ${Math.round(rect(el).left)},${Math.round(rect(el).top)}`,
  );
  none(
    'no "Delete" action',
    buttons.filter((el) => /\bdelete\b/i.test(el.textContent || "")),
    name,
  );

  none(
    "font is Poppins",
    withText.filter((el) => !/^["']?poppins/i.test(style(el).fontFamily || "")),
    (el) => `${name(el)} uses ${style(el).fontFamily || "no font"}`,
  );
  none(
    "text is 12 px or more",
    withText.filter((el) => {
      const size = px(style(el).fontSize);
      return size > 0 && size < 12;
    }),
    (el) => `${name(el)} is ${px(style(el).fontSize)} px`,
  );
  none(
    "weights 400, 500 or 600",
    withText.filter((el) => {
      const weight = style(el).fontWeight;
      return weight === "bold" || Number(weight) > 600;
    }),
    (el) => `${name(el)} is ${style(el).fontWeight}`,
  );

  const media = (el) =>
    ["IMG", "VIDEO", "CANVAS", "SVG"].includes(el.tagName.toUpperCase()) ||
    Boolean(el.closest("svg"));
  const offPalette = [];
  for (const el of all) {
    if (media(el)) continue;
    const background = hex(style(el).backgroundColor);
    if (background !== "transparent" && !PALETTE.includes(background)) {
      offPalette.push(`${name(el)} background ${background}`);
    }
    const color = hex(style(el).color);
    if (ownText(el) && color !== "transparent" && !PALETTE.includes(color)) {
      offPalette.push(`${name(el)} text ${color}`);
    }
  }
  none("colors from the app's palette", offPalette, (item) => item);

  none(
    "corners 6, 8 or 12 px",
    all.filter((el) => {
      const radius = px(style(el).borderTopLeftRadius);
      if (CORNERS.includes(radius)) return false;
      const r = rect(el);
      // A circle or a pill: the radius is at least half the short side.
      return radius < Math.min(r.width, r.height) / 2;
    }),
    (el) => `${name(el)} has ${px(style(el).borderTopLeftRadius)} px`,
  );

  none(
    "dropdowns draw their own chevron",
    all.filter((el) => {
      if (el.tagName !== "SELECT") return false;
      const s = style(el);
      return (s.appearance || s.webkitAppearance || "auto") !== "none";
    }),
    (el) =>
      `<select> "${el.getAttribute("aria-label") || el.name || ""}" keeps the browser arrow`,
  );

  none(
    "media shown whole",
    all.filter((el) => {
      if (el.tagName !== "IMG" && el.tagName !== "VIDEO") return false;
      const r = rect(el);
      const fit = style(el).objectFit;
      return (
        r.width >= 100 &&
        r.height >= 100 &&
        fit !== "contain" &&
        fit !== "scale-down" &&
        fit
      );
    }),
    (el) =>
      `<${el.tagName.toLowerCase()}> uses object-fit ${style(el).objectFit}`,
  );

  const copy = withText.map(ownText).join("\n");
  const words = BANNED.filter((word) =>
    new RegExp(`\\b${word}\\b`, "i").test(copy),
  );
  if (copy.includes("!")) words.push("an exclamation mark");
  if (copy.includes("\u2014")) words.push("an em dash");
  report(words.length === 0, "wording", words.join(", "));

  none(
    "bottom right corner free",
    buttons.filter((el) => {
      const r = rect(el);
      return r.right > W - 80 && r.bottom > H - 80;
    }),
    name,
  );

  return {
    verdict: misses === 0 ? "MATCH" : `${misses} MISS`,
    misses,
    lines,
  };
})();
