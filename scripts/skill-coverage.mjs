#!/usr/bin/env node
// Line coverage per core skill, for the comment CI posts on a pull request that
// runs some suites only (docs/ci-and-releases.md, "CI"). GitHub's own comment
// compares the whole repository, so there every skipped suite would count as 0%.
//
//   node scripts/skill-coverage.mjs --suites "<name> <name>" <now> [<main>]
//       JSON report on stdout, from two folders of Cobertura reports
//   node scripts/skill-coverage.mjs --markdown <report.json>    job summary
//
// Dependency-free: the CI job that posts the comment checks out this file and
// installs nothing. It reads the report as untrusted data.
import { existsSync, readFileSync, realpathSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const REPORT_VERSION = 1;
export const MARKER = "<!-- skills-coverage-report -->";
export const NOT_MEASURED = `${MARKER}\n### Skill coverage\n\nThe latest push ran every suite, so GitHub's code coverage comment has its figures, or no core skill's.\n`;

const LANGUAGES = {
  python: { title: "Python", file: "python.xml" },
  javascript: { title: "JavaScript", file: "vitest/cobertura-coverage.xml" },
};
const NAME = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const SHA = /^[0-9a-f]{40}$/;
const RUN_URL = /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/actions\/runs\/\d+$/;

// skill name -> { covered, total } lines, from one Cobertura report. coverage.py
// names files from skills/, vitest from the repository root.
export function readCobertura(xml) {
  const skills = new Map();
  let covered = 0;
  let total = 0;
  for (const [, attributes, body] of xml.matchAll(
    /<class\s([^>]*[^/])>([\s\S]*?)<\/class>/g,
  )) {
    const file = attributes.match(/\bfilename="(?:skills\/)?([^"/]+)\//);
    if (!file) throw new Error(`Unexpected Cobertura class: ${attributes}`);
    // vitest lists each function's line again under <methods>.
    const lines = [
      ...body
        .replace(/<methods>[\s\S]*?<\/methods>/g, "")
        .matchAll(/<line\s[^>]*\bhits="(\d+)"/g),
    ];
    const hit = lines.filter(([, hits]) => hits !== "0").length;
    const skill = skills.get(file[1]) ?? { covered: 0, total: 0 };
    skill.covered += hit;
    skill.total += lines.length;
    skills.set(file[1], skill);
    covered += hit;
    total += lines.length;
  }
  // The report's own totals prove that this reader missed no line.
  const header = (name) =>
    Number(xml.match(new RegExp(`<coverage\\s[^>]*\\b${name}="(\\d+)"`))?.[1]);
  if (header("lines-valid") !== total || header("lines-covered") !== covered) {
    throw new Error("Cobertura totals do not match its lines");
  }
  return skills;
}

function readFolder(dir) {
  return Object.fromEntries(
    Object.entries(LANGUAGES).map(([language, { file }]) => {
      const report = path.join(dir, file);
      return [
        language,
        existsSync(report)
          ? readCobertura(readFileSync(report, "utf8"))
          : new Map(),
      ];
    }),
  );
}

// Only the skills whose suites ran: the plan runs every suite that can reach
// them, so their figures are complete. Any other skill's would be partial.
export function buildReport(suites, now, main) {
  const figures = (from, name) =>
    Object.fromEntries(
      Object.keys(LANGUAGES).map((language) => [
        language,
        from[language].get(name) ?? null,
      ]),
    );
  const skills = suites
    .map((name) => ({
      name,
      now: figures(now, name),
      main: main ? figures(main, name) : null,
    }))
    .filter(({ now, main }) =>
      [now, main].some((side) => side && Object.values(side).some(Boolean)),
    );
  return { version: REPORT_VERSION, compared: Boolean(main), skills };
}

function checkFigures(side, name) {
  for (const language of Object.keys(LANGUAGES)) {
    const lines = side?.[language];
    if (lines === null) continue;
    const valid =
      Number.isSafeInteger(lines?.covered) &&
      Number.isSafeInteger(lines.total) &&
      lines.covered >= 0 &&
      lines.covered <= lines.total &&
      lines.total <= 10_000_000;
    if (!valid) throw new Error(`Invalid coverage report: ${name} ${language}`);
  }
}

// Every field that reaches the comment is checked here, so the artifact cannot
// inject text.
export function readReport(report) {
  if (report?.version !== REPORT_VERSION) {
    throw new Error("Invalid coverage report: unknown version");
  }
  if (typeof report.compared !== "boolean" || !Array.isArray(report.skills)) {
    throw new Error("Invalid coverage report: unknown shape");
  }
  for (const skill of report.skills) {
    if (
      typeof skill?.name !== "string" ||
      skill.name.length > 64 ||
      !NAME.test(skill.name)
    ) {
      throw new Error("Invalid coverage report: a skill name");
    }
    checkFigures(skill.now, skill.name);
    if (report.compared) checkFigures(skill.main, skill.name);
  }
  return report;
}

// Rounded down, so only a fully covered skill reads 100%.
function percent(lines) {
  if (lines === null || lines.total === 0) return "none";
  return `${(Math.floor((lines.covered / lines.total) * 1000) / 10).toFixed(1)}%`;
}

function cell(skill, language, compared) {
  const now = skill.now[language];
  const main = compared ? skill.main[language] : null;
  if (now === null && main === null) return "-";
  return compared ? `${percent(now)} (main ${percent(main)})` : percent(now);
}

// null when no core skill's suite ran, so the job posts nothing.
export function renderComment(report, { headSha, runUrl } = {}) {
  const { compared, skills } = readReport(report);
  if (headSha !== undefined && !SHA.test(headSha)) {
    throw new Error("Invalid head SHA");
  }
  if (runUrl !== undefined && !RUN_URL.test(runUrl)) {
    throw new Error("Invalid run URL");
  }
  if (skills.length === 0) return null;
  const languages = Object.keys(LANGUAGES).filter((language) =>
    skills.some(({ now, main }) => now[language] || main?.[language]),
  );
  const titles = languages.map((language) => LANGUAGES[language].title);
  const footer = [
    "Lines covered, for the core skills whose suites this PR ran",
    ...(compared ? [] : ["main's figures were not available"]),
    ...(headSha ? [`\`${headSha.slice(0, 7)}\``] : []),
    ...(runUrl ? [`[run](${runUrl})`] : []),
  ];
  return `${[
    MARKER,
    "### Skill coverage",
    "",
    `| Skill | ${titles.join(" | ")} |`,
    `| --- |${" ---: |".repeat(titles.length)}`,
    ...skills.map(
      (skill) =>
        `| ${skill.name} | ${languages.map((language) => cell(skill, language, compared)).join(" | ")} |`,
    ),
    "",
    `<sub>${footer.join(" · ")}</sub>`,
  ].join("\n")}\n`;
}

function main(args) {
  if (args[0] === "--markdown") {
    const report = JSON.parse(readFileSync(args[1], "utf8"));
    const comment = renderComment(report);
    if (comment) process.stdout.write(comment.replace(`${MARKER}\n`, ""));
    return;
  }
  if (args[0] !== "--suites" || !args[1] || !args[2]) {
    throw new Error('usage: --suites "<names>" <now> [<main>]');
  }
  const base = args[3] && existsSync(args[3]) ? readFolder(args[3]) : null;
  const report = buildReport(args[1].split(" "), readFolder(args[2]), base);
  process.stdout.write(`${JSON.stringify(readReport(report), null, 2)}\n`);
}

if (
  process.argv[1] &&
  realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  main(process.argv.slice(2));
}
