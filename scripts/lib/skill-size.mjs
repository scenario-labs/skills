// Skill size limits and the pull request report built from them.
// Dependency-free: the CI job that posts the report checks out this file alone,
// installs nothing, and so never runs the measuring job's dependencies with a
// write token. That job's artifact is still read as untrusted data.
//
// The limits are the ones `pnpm style` fails on: scripts/check-style.mjs reads
// them from here, so this file is their only source.

export const REPORT_VERSION = 1;
export const MARKER = "<!-- skills-size-report -->";

// A body fails past WORD_CAP words. WORD_NOTICE is where `pnpm style` starts
// its near-cap notice, and where the report lists an unchanged skill.
export const WORD_CAP = 2500;
export const WORD_NOTICE = 2400;
// The longest description that passes: a core one stays under 500 code points.
export const DESCRIPTION_CAP = { core: 499, expert: 1024 };

// Everything after the closing frontmatter `---`, without any later `---` line.
export function bodyOf(text) {
  let fences = 0;
  const body = [];
  for (const line of text.split("\n")) {
    if (line === "---") {
      fences++;
      continue;
    }
    if (fences >= 2) body.push(line);
  }
  return `${body.join("\n")}\n`;
}

// What `LC_ALL=C.UTF-8 wc -w` counts, the command AGENTS.md gives authors. A
// word made only of non-ASCII characters, such as a lone arrow, counts. GNU and
// uutils wc disagree on rare separators such as U+2060, so no count matches both.
export const countWords = (text) => text.split(/\s+/).filter(Boolean).length;

const NAME = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const SHA = /^[0-9a-f]{40}$/;
const MAX_SKILLS = 2000;

function count(value, max, what) {
  if (!Number.isSafeInteger(value) || value < 0 || value > max) {
    throw new Error(`Invalid skill size report: ${what}`);
  }
  return value;
}

// Every field that reaches the comment is checked here: names against the
// skill name grammar, numbers against bounds, so the artifact cannot inject text.
function skillsOf(list, what) {
  if (!Array.isArray(list) || list.length > MAX_SKILLS) {
    throw new Error(`Invalid skill size report: ${what} is not a skill list`);
  }
  const skills = new Map();
  for (const row of list) {
    if (
      typeof row?.name !== "string" ||
      row.name.length > 64 ||
      !NAME.test(row.name)
    ) {
      throw new Error(`Invalid skill size report: a skill name in ${what}`);
    }
    if (skills.has(row.name)) {
      throw new Error(
        `Invalid skill size report: ${row.name} twice in ${what}`,
      );
    }
    if (typeof row.expert !== "boolean") {
      throw new Error(
        `Invalid skill size report: ${row.name} has no expert flag`,
      );
    }
    skills.set(row.name, {
      name: row.name,
      expert: row.expert,
      words: count(row.words, 10_000_000, `${row.name} words`),
      description: count(
        row.description_chars,
        1_000_000,
        `${row.name} description`,
      ),
    });
  }
  return skills;
}

// Throws unless the report is well formed. expectedBase, when given, must be
// the base the report was measured against.
export function readReport(report, { expectedBase } = {}) {
  if (report?.version !== REPORT_VERSION) {
    throw new Error("Invalid skill size report: unknown version");
  }
  const baseRef = report.base_ref ?? null;
  if (baseRef !== null && !SHA.test(baseRef)) {
    throw new Error("Invalid skill size report: base_ref is not a commit SHA");
  }
  if (expectedBase !== undefined && baseRef !== expectedBase) {
    throw new Error("Invalid skill size report: measured against another base");
  }
  const current = skillsOf(report.current, "current");
  const baseline =
    baseRef === null ? null : skillsOf(report.baseline, "baseline");
  return { baseRef, current, baseline };
}

const descriptionCap = (skill) =>
  DESCRIPTION_CAP[skill.expert ? "expert" : "core"];

// A description warns only when the PR grew it this close to its cap: most core
// descriptions sit within a few characters of 499 by design.
export const DESCRIPTION_WARNING = 10;

const SHA_OR_NONE = (sha) => {
  if (sha !== undefined && !SHA.test(sha)) throw new Error("Invalid head SHA");
};
const RUN_URL = /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/actions\/runs\/\d+$/;

const number = (value) => value.toLocaleString("en-US");
const signed = (value) => (value > 0 ? `+${number(value)}` : number(value));
const plural = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
const short = (sha) => `\`${sha.slice(0, 7)}\``;

// "2,490 (+30)", "484" when unchanged, "4 (new)" for a new skill.
function withDelta(value, before) {
  if (before === undefined) return `${number(value)} (new)`;
  return value === before
    ? number(value)
    : `${number(value)} (${signed(value - before)})`;
}

// Each skill the PR adds or edits, with what it means for its caps: "over"
// fails `pnpm style`, "near" leaves another PR room to break main.
export function changedSkills(report) {
  const { current, baseline } = readReport(report);
  if (baseline === null) return [];
  const changed = [];
  for (const skill of current.values()) {
    const before = baseline.get(skill.name);
    if (
      before !== undefined &&
      before.words === skill.words &&
      before.description === skill.description &&
      before.expert === skill.expert
    ) {
      continue;
    }
    const wordsLeft = WORD_CAP - skill.words;
    const descriptionLeft = descriptionCap(skill) - skill.description;
    const descriptionGrew =
      before === undefined || skill.description > before.description;
    const notes = [];
    if (wordsLeft < 0) {
      notes.push({
        status: "over",
        text: `is ${number(-wordsLeft)} words over the ${number(WORD_CAP)}-word cap. \`pnpm style\` fails until it is trimmed.`,
      });
    } else if (skill.words >= WORD_NOTICE) {
      notes.push({
        status: "near",
        text: `has ${plural(wordsLeft, "word")} left before the ${number(WORD_CAP)}-word cap. Trim it in this PR: another PR adding ${number(wordsLeft + 1)} words would fail \`pnpm style\`, even if each passes alone.`,
      });
    }
    const limit = skill.expert
      ? `expert descriptions stay at ${number(DESCRIPTION_CAP.expert)} or less`
      : `core descriptions stay under ${number(DESCRIPTION_CAP.core + 1)}`;
    if (descriptionLeft < 0) {
      notes.push({
        status: "over",
        text: `has a description ${plural(-descriptionLeft, "character")} too long (${limit}). \`pnpm style\` fails until it is shortened.`,
      });
    } else if (descriptionGrew && descriptionLeft <= DESCRIPTION_WARNING) {
      notes.push({
        status: "near",
        text: `has a description ${plural(descriptionLeft, "character")} short of its cap (${limit}).`,
      });
    }
    const status = notes.some((note) => note.status === "over")
      ? "over"
      : notes.length > 0
        ? "near"
        : "ok";
    changed.push({ skill, before, wordsLeft, descriptionLeft, status, notes });
  }
  const rank = { over: 0, near: 1, ok: 2 };
  return changed.sort(
    (a, b) =>
      rank[a.status] - rank[b.status] ||
      a.wordsLeft - b.wordsLeft ||
      a.skill.name.localeCompare(b.skill.name),
  );
}

const ICON = { over: "❌", near: "⚠️", ok: "✅" };

export const NO_CHANGE = `${MARKER}\n### Skill size\n\nNo skill changed.\n`;

// The PR comment: only the skills the PR changes, each with what to do. null
// when it changes none, so the job posts nothing.
export function renderComment(report, { headSha, runUrl } = {}) {
  const { baseRef } = readReport(report);
  SHA_OR_NONE(headSha);
  if (runUrl !== undefined && !RUN_URL.test(runUrl)) {
    throw new Error("Invalid run URL");
  }
  const changed = changedSkills(report);
  if (changed.length === 0) return null;
  const over = changed.filter((entry) => entry.status === "over").length;
  const near = changed.filter((entry) => entry.status === "near").length;
  const title =
    over === changed.length
      ? `${plural(over, "skill")} over a cap`
      : [
          `${plural(changed.length, "skill")} changed`,
          ...(over > 0 ? [`${over} over a cap`] : []),
          ...(near > 0 ? [`${near} near a cap`] : []),
        ].join(", ");
  const lines = [
    MARKER,
    `### Skill size: ${title}`,
    "",
    "| | Skill | Words | Left | Description | Left |",
    "| --- | --- | ---: | ---: | ---: | ---: |",
  ];
  for (const { skill, before, wordsLeft, descriptionLeft, status } of changed) {
    lines.push(
      `| ${ICON[status]} | ${skill.name} | ${withDelta(skill.words, before?.words)} | ${number(wordsLeft)} | ${withDelta(skill.description, before?.description)} | ${number(descriptionLeft)} |`,
    );
  }
  const notes = changed.flatMap(({ skill, notes }) =>
    notes.map((note) => `${ICON[note.status]} **${skill.name}** ${note.text}`),
  );
  if (notes.length > 0) lines.push("", ...notes);
  const footer = [];
  if (headSha) footer.push(`Merge of ${short(headSha)} into ${short(baseRef)}`);
  if (runUrl) footer.push(`[run](${runUrl})`);
  if (footer.length > 0) lines.push("", `<sub>${footer.join(" · ")}</sub>`);
  return `${lines.join("\n")}\n`;
}

function totals(skills, expert) {
  const rows = [...skills.values()].filter((skill) => skill.expert === expert);
  return {
    skills: rows.length,
    words: rows.reduce((sum, skill) => sum + skill.words, 0),
    description: rows.reduce((sum, skill) => sum + skill.description, 0),
  };
}

// The job summary: the comment, then every skill's totals and the unchanged
// skills near the word cap, for anyone who wants the whole picture.
export function renderSummary(report, { headSha } = {}) {
  const { current, baseline } = readReport(report);
  SHA_OR_NONE(headSha);
  const compared = baseline !== null;
  const lines = [];
  if (compared) {
    const comment = renderComment(report, { headSha });
    lines.push((comment ?? NO_CHANGE).replace(`${MARKER}\n`, "").trimEnd(), "");
  } else if (headSha) {
    lines.push(`### Skill size`, "", `Measured ${short(headSha)}.`, "");
  }
  lines.push(
    "#### All skills",
    "",
    "| Surface | Skills | Body words | Description chars |",
    "| --- | ---: | ---: | ---: |",
  );
  for (const [label, expert] of [
    ["core", false],
    ["expert", true],
  ]) {
    const now = totals(current, expert);
    const before = compared ? totals(baseline, expert) : null;
    const cells = ["skills", "words", "description"].map((key) =>
      before ? withDelta(now[key], before[key]) : number(now[key]),
    );
    lines.push(`| ${label} | ${cells.join(" | ")} |`);
  }
  const changedNames = new Set(changedSkills(report).map((e) => e.skill.name));
  const nearCap = [...current.values()]
    .filter(
      (skill) => !changedNames.has(skill.name) && skill.words >= WORD_NOTICE,
    )
    .sort((a, b) => b.words - a.words || a.name.localeCompare(b.name));
  if (nearCap.length > 0) {
    lines.push(
      "",
      `#### ${plural(nearCap.length, "other skill")} within ${WORD_CAP - WORD_NOTICE} words of the ${number(WORD_CAP)}-word cap`,
      "",
      "| Skill | Words | Left |",
      "| --- | ---: | ---: |",
      ...nearCap.map(
        (skill) =>
          `| ${skill.name} | ${number(skill.words)} | ${number(WORD_CAP - skill.words)} |`,
      ),
    );
  }
  if (compared) {
    const removed = [...baseline.keys()]
      .filter((name) => !current.has(name))
      .sort();
    if (removed.length > 0) lines.push("", `Removed: ${removed.join(", ")}.`);
  }
  return `${lines.join("\n")}\n`;
}
