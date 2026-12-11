#!/usr/bin/env node
// Measures every skill's body words and description length, for the skill size
// report CI posts on pull requests (docs/ci-and-releases.md, "CI").
//
//   node scripts/skill-size-report.mjs [--base-ref <sha>]       JSON report on stdout
//   node scripts/skill-size-report.mjs --markdown <report.json> [--head <sha>]
//   node scripts/skill-size-report.mjs --check <report.json>    exit 1 when over a cap
//
// --base-ref measures that commit's skills too, for the deltas. It reads the
// commit through git, so the commit must be fetched first.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, realpathSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parse } from "yaml";
import {
  REPORT_VERSION,
  overBudget,
  readReport,
  renderReport,
} from "./lib/skill-size.mjs";
import { listSkills } from "./lib/skills.mjs";

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");

// The body as check-style.sh's awk reads it: every line after the second
// `---`, skipping each later `---` line too.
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

// wc itself, under the locale `pnpm style` pins, so the two never disagree on
// what a word is.
export function countWords(text) {
  const out = execFileSync("wc", ["-w"], {
    input: text,
    env: { ...process.env, LC_ALL: "C.UTF-8" },
    encoding: "utf8",
  });
  return Number.parseInt(out.trim(), 10);
}

// Code points, as `pnpm style` counts them. A description `pnpm style` cannot
// read counts 0 here: that check reports it.
export function descriptionChars(text) {
  const block = text.match(/^---\n([\s\S]*?)\n---(?:\n|$)/);
  if (!block) return 0;
  try {
    const description = parse(block[1])?.description;
    return typeof description === "string" ? [...description].length : 0;
  } catch {
    return 0;
  }
}

export function measure(skillsRoot) {
  const rows = [];
  for (const skill of listSkills(skillsRoot)) {
    let text;
    try {
      text = readFileSync(path.join(skill.dir, "SKILL.md"), "utf8");
    } catch {
      continue;
    }
    rows.push({
      name: skill.name,
      expert: skill.expert,
      words: countWords(bodyOf(text)),
      description_chars: descriptionChars(text),
    });
  }
  return rows;
}

// The skills/ tree of another commit, extracted to a temporary folder.
function measureCommit(sha) {
  const dir = mkdtempSync(path.join(tmpdir(), "skill-size-"));
  try {
    const archive = path.join(dir, "base.tar");
    execFileSync(
      "git",
      ["archive", "--format=tar", `--output=${archive}`, sha, "skills"],
      {
        cwd: ROOT,
      },
    );
    execFileSync("tar", ["-xf", archive, "-C", dir]);
    return measure(path.join(dir, "skills"));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

function option(args, name) {
  const index = args.indexOf(name);
  if (index === -1) return undefined;
  const value = args[index + 1];
  if (value === undefined || value.startsWith("--")) {
    throw new Error(`${name} needs a value`);
  }
  return value;
}

function main(args) {
  const markdown = option(args, "--markdown");
  const check = option(args, "--check");
  if (markdown !== undefined) {
    const report = JSON.parse(readFileSync(markdown, "utf8"));
    process.stdout.write(
      renderReport(report, { headSha: option(args, "--head") }),
    );
    return 0;
  }
  if (check !== undefined) {
    const problems = overBudget(JSON.parse(readFileSync(check, "utf8")));
    for (const { name, problem } of problems) {
      console.error(`${name}: ${problem}`);
    }
    return problems.length > 0 ? 1 : 0;
  }
  const base = option(args, "--base-ref");
  if (base !== undefined) {
    // Resolved to a full SHA: the report carries it, and the job posting the
    // comment checks it against the pull request's base.
    const sha = execFileSync(
      "git",
      ["rev-parse", "--verify", `${base}^{commit}`],
      {
        cwd: ROOT,
        encoding: "utf8",
      },
    ).trim();
    const report = {
      version: REPORT_VERSION,
      base_ref: sha,
      current: measure(path.join(ROOT, "skills")),
      baseline: measureCommit(sha),
    };
    readReport(report);
    process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
    return 0;
  }
  const report = {
    version: REPORT_VERSION,
    base_ref: null,
    current: measure(path.join(ROOT, "skills")),
  };
  readReport(report);
  process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
  return 0;
}

// Real paths: a temporary folder on macOS is reached through a symlink.
if (
  process.argv[1] &&
  realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  try {
    process.exitCode = main(process.argv.slice(2));
  } catch (error) {
    console.error(`skill-size-report: ${error.message}`);
    process.exitCode = 2;
  }
}
