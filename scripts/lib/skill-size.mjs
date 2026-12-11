// Skill size limits and the pull request report built from them.
// Dependency-free: the CI job that posts the report checks out this file alone,
// installs nothing, and so never runs the measuring job's dependencies with a
// write token. That job's artifact is still read as untrusted data.
//
// The limits restate what `pnpm style` fails on (scripts/check-style.sh);
// scripts/skill-size-report.test.mjs fails when the two drift apart.

export const REPORT_VERSION = 1;
export const MARKER = "<!-- skills-size-report -->";

// A body fails past WORD_CAP words. WORD_NOTICE is where `pnpm style` starts
// its near-cap notice, and where the report lists an unchanged skill.
export const WORD_CAP = 2500;
export const WORD_NOTICE = 2400;
// The longest description that passes: a core one stays under 500 code points.
export const DESCRIPTION_CAP = { core: 499, expert: 1024 };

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

// [{ name, problem }] for every skill `pnpm style` fails on size.
export function overBudget(report) {
  const { current } = readReport(report);
  const problems = [];
  for (const skill of current.values()) {
    if (skill.words > WORD_CAP) {
      problems.push({
        name: skill.name,
        problem: `body is ${skill.words} words, over the ${WORD_CAP}-word cap`,
      });
    }
    if (skill.description > descriptionCap(skill)) {
      problems.push({
        name: skill.name,
        problem: `description is ${skill.description} characters, over the ${descriptionCap(skill)} allowed`,
      });
    }
  }
  return problems;
}

const signed = (value) => (value > 0 ? `+${value}` : String(value));

function withDelta(value, before, compared) {
  if (!compared) return String(value);
  return before === undefined
    ? `${value} (new)`
    : `${value} (${signed(value - before)})`;
}

function totals(skills, expert) {
  const rows = [...skills.values()].filter((skill) => skill.expert === expert);
  return {
    skills: rows.length,
    words: rows.reduce((sum, skill) => sum + skill.words, 0),
    description: rows.reduce((sum, skill) => sum + skill.description, 0),
  };
}

// The comment body, or the job summary when headSha is the commit measured.
export function renderReport(report, { headSha, runUrl } = {}) {
  const { baseRef, current, baseline } = readReport(report);
  const compared = baseline !== null;
  if (headSha !== undefined && !SHA.test(headSha)) {
    throw new Error("Invalid head SHA");
  }
  if (
    runUrl !== undefined &&
    !/^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/actions\/runs\/\d+$/.test(
      runUrl,
    )
  ) {
    throw new Error("Invalid run URL");
  }
  const short = (sha) => `\`${sha.slice(0, 7)}\``;
  const lines = [MARKER, "### Skill size", ""];
  if (headSha && compared) {
    lines.push(
      `Tested merge for ${short(headSha)} against base ${short(baseRef)}. Deltas in parentheses.`,
    );
  } else if (compared) {
    lines.push(
      `Measured against base ${short(baseRef)}. Deltas in parentheses.`,
    );
  } else if (headSha) {
    lines.push(`Measured ${short(headSha)}.`);
  }
  lines.push(
    "",
    "| Surface | Skills | Body words | Description chars |",
    "| --- | ---: | ---: | ---: |",
  );
  for (const [label, expert] of [
    ["core", false],
    ["expert", true],
  ]) {
    const now = totals(current, expert);
    const before = compared ? totals(baseline, expert) : {};
    const cells = ["skills", "words", "description"].map((key) =>
      withDelta(now[key], before[key], compared),
    );
    lines.push(`| ${label} | ${cells.join(" | ")} |`);
  }
  lines.push(
    "",
    `Body words: the SKILL.md body after its frontmatter, counted as \`pnpm style\` counts it. Each body enters context when its skill triggers, and fails CI past ${WORD_CAP.toLocaleString("en-US")} words. Description chars: code points of every description an agent loads at startup. A core description stays under 500, an expert one at ${DESCRIPTION_CAP.expert.toLocaleString("en-US")} or less.`,
  );

  const header = [
    "| Skill | Words | Word headroom | Description | Description headroom |",
    "| --- | ---: | ---: | ---: | ---: |",
  ];
  const row = (skill, deltas) => {
    const before = baseline?.get(skill.name);
    return `| ${skill.name} | ${withDelta(skill.words, before?.words, deltas)} | ${WORD_CAP - skill.words} | ${withDelta(skill.description, before?.description, deltas)} | ${descriptionCap(skill) - skill.description} |`;
  };
  const byHeadroom = (a, b) =>
    b.words - a.words || a.name.localeCompare(b.name);
  const isChanged = (skill) => {
    if (!compared) return false;
    const before = baseline.get(skill.name);
    return (
      before === undefined ||
      before.words !== skill.words ||
      before.description !== skill.description
    );
  };
  const changed = [...current.values()].filter(isChanged).sort(byHeadroom);
  // Most core descriptions sit within a few characters of their cap by design,
  // so only the word count decides what counts as near a cap.
  const nearCap = [...current.values()]
    .filter((skill) => !isChanged(skill) && skill.words >= WORD_NOTICE)
    .sort(byHeadroom);
  if (changed.length > 0) {
    lines.push(
      "",
      "**Skills changed by this PR**",
      "",
      ...header,
      ...changed.map((skill) => row(skill, true)),
    );
  }
  if (nearCap.length > 0) {
    lines.push(
      "",
      "<details>",
      `<summary>${nearCap.length}${compared ? " unchanged" : ""} skill${nearCap.length === 1 ? "" : "s"} within ${WORD_CAP - WORD_NOTICE} words of the ${WORD_CAP.toLocaleString("en-US")}-word cap</summary>`,
      "",
      ...header,
      ...nearCap.map((skill) => row(skill, false)),
      "",
      "</details>",
    );
  }
  if (changed.length > 0 || nearCap.length > 0) {
    lines.push(
      "",
      "Negative headroom fails `pnpm style` and the skill size check.",
    );
  }
  if (compared) {
    const removed = [...baseline.keys()]
      .filter((name) => !current.has(name))
      .sort();
    if (removed.length > 0) {
      lines.push("", `Removed: ${removed.join(", ")}.`);
    }
  }
  const problems = overBudget(report);
  if (problems.length > 0) {
    lines.push(
      "",
      `**Over budget, failing CI:** ${problems.map((entry) => `${entry.name} (${entry.problem})`).join("; ")}.`,
    );
  }
  if (runUrl) {
    lines.push("", `[JSON artifact and run](${runUrl})`);
  }
  return `${lines.join("\n")}\n`;
}
