import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import {
  copyFileSync,
  mkdirSync,
  mkdtempSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "vitest";
import {
  DESCRIPTION_CAP,
  DESCRIPTION_WARNING,
  MARKER,
  WORD_CAP,
  WORD_NOTICE,
  bodyOf,
  changedSkills,
  countWords,
  readReport,
  renderComment,
  renderSummary,
} from "./lib/skill-size.mjs";
import { descriptionChars } from "./skill-size-report.mjs";

const scripts = dirname(fileURLToPath(import.meta.url));
const BASE = "a".repeat(40);
const HEAD = "b".repeat(40);

// Under a git hook, GIT_DIR and friends would point every call at this repo.
const env = Object.fromEntries(
  Object.entries(process.env).filter(([key]) => !key.startsWith("GIT_")),
);

const skillText = (words, description = "Use when testing.") =>
  `---\nname: x\ndescription: ${description}\nlicense: MIT\n---\n\n${"word ".repeat(words)}\n`;

function repo(t) {
  const root = mkdtempSync(join(tmpdir(), "skills-size-"));
  t.onTestFinished(() => rmSync(root, { recursive: true, force: true }));
  symlinkSync(join(scripts, "../node_modules"), join(root, "node_modules"));
  for (const file of [
    "skill-size-report.mjs",
    "lib/skill-size.mjs",
    "lib/skills.mjs",
  ]) {
    mkdirSync(dirname(join(root, "scripts", file)), { recursive: true });
    copyFileSync(join(scripts, file), join(root, "scripts", file));
  }
  const write = (file, text) => {
    mkdirSync(dirname(join(root, file)), { recursive: true });
    writeFileSync(join(root, file), text);
  };
  const git = (...args) =>
    execFileSync("git", args, { cwd: root, env, encoding: "utf8" }).trim();
  git("init", "-q");
  git("config", "user.email", "test@example.com");
  git("config", "user.name", "Test");
  const run = (...args) =>
    spawnSync("node", [join(root, "scripts/skill-size-report.mjs"), ...args], {
      cwd: root,
      env,
      encoding: "utf8",
    });
  return { root, write, git, run };
}

const skill = (name, words, description = 100, expert = false) => ({
  name,
  expert,
  words,
  description_chars: description,
});

test("the body and its count are what AGENTS.md's awk and wc print", () => {
  const text =
    "---\nname: x\n---\n\nintro\n\n---\n\nafter a rule → here a\u2060b\n";
  const awk = execFileSync(
    "awk",
    ["BEGIN { fm = 0 } /^---$/ { fm++; next } fm >= 2 { print }"],
    { input: text, encoding: "utf8" },
  );
  assert.equal(bodyOf(text).trimEnd(), awk.trimEnd());
  // Under C.UTF-8 a lone arrow is a word, and a word joiner splits one.
  const wc = execFileSync("wc", ["-w"], {
    input: awk,
    env: { ...env, LC_ALL: "C.UTF-8" },
    encoding: "utf8",
  });
  assert.equal(countWords(bodyOf(text)), 8);
  assert.equal(Number(wc), 8);
});

test("descriptions count code points, and an unreadable one counts 0", () => {
  assert.equal(
    descriptionChars('---\ndescription: "Use when é → ok."\n---\n'),
    16,
  );
  assert.equal(descriptionChars("---\ndescription: [unclosed\n---\n"), 0);
  assert.equal(descriptionChars("no frontmatter\n"), 0);
});

test("the CLI measures core and expert skills against a base commit", (t) => {
  const { root, write, git, run } = repo(t);
  write("skills/scenario-a/SKILL.md", skillText(10));
  write("skills/scenario-gone/SKILL.md", skillText(3));
  write("skills/dcc/tool/README.md", "family\n");
  write("skills/dcc/tool/scenario-tool-expert/SKILL.md", skillText(7));
  git("add", ".");
  git("commit", "-qm", "base");
  const base = git("rev-parse", "HEAD");
  write("skills/scenario-a/SKILL.md", skillText(12));
  rmSync(join(root, "skills/scenario-gone"), { recursive: true });
  write("skills/scenario-new/SKILL.md", skillText(4));

  const result = run("--base-ref", "HEAD");
  assert.equal(result.status, 0, result.stderr);
  const report = JSON.parse(result.stdout);
  assert.equal(report.base_ref, base);
  const byName = (list) =>
    Object.fromEntries(list.map((row) => [row.name, row]));
  assert.deepEqual(
    byName(report.current)["scenario-a"],
    skill("scenario-a", 12, 17),
  );
  assert.deepEqual(
    byName(report.current)["scenario-tool-expert"],
    skill("scenario-tool-expert", 7, 17, true),
  );
  assert.ok(byName(report.current)["scenario-new"]);
  assert.equal(byName(report.baseline)["scenario-a"].words, 10);
  assert.ok(byName(report.baseline)["scenario-gone"]);

  const markdown = renderSummary(report, { headSha: HEAD });
  assert.match(markdown, /\| core \| 2 \| 16 \(\+3\) \| 34 \|/);
  assert.match(markdown, /\| ✅ \| scenario-a \| 12 \(\+2\) \|/);
  assert.match(markdown, /\| ✅ \| scenario-new \| 4 \(new\) \|/);
  assert.match(markdown, /Removed: scenario-gone\./);
});

const RUN = "https://github.com/scenario-labs/skills/actions/runs/1";
// One edited skill, as most PRs are: [words, description] before and after.
const oneEdit = (
  [words, description],
  [wordsAfter, descriptionAfter],
  expert = false,
) => ({
  version: 1,
  base_ref: BASE,
  current: [
    skill("scenario-edited", wordsAfter, descriptionAfter, expert),
    skill("scenario-untouched", WORD_CAP - 1),
  ],
  baseline: [
    skill("scenario-edited", words, description, expert),
    skill("scenario-untouched", WORD_CAP - 1),
  ],
});

test("an edit with room left gets one green row and no advice", () => {
  const comment = renderComment(oneEdit([1461, 477], [1491, 477]), {
    headSha: HEAD,
    runUrl: RUN,
  });
  assert.ok(comment.startsWith(`${MARKER}\n### Skill size: 1 skill changed\n`));
  assert.match(
    comment,
    /\| ✅ \| scenario-edited \| 1,491 \(\+30\) \| 1,009 \| 477 \| 22 \|/,
  );
  assert.doesNotMatch(comment, /scenario-untouched|⚠️|❌/);
  assert.match(
    comment,
    /<sub>Merge of `bbbbbbb` into `aaaaaaa` · \[run\]\(https:/,
  );
});

test("an edit within 100 words of the cap warns and says what to do", () => {
  const comment = renderComment(oneEdit([2460, 484], [2490, 484]));
  assert.match(comment, /### Skill size: 1 skill changed, 1 near a cap/);
  assert.match(
    comment,
    /\| ⚠️ \| scenario-edited \| 2,490 \(\+30\) \| 10 \| 484 \| 15 \|/,
  );
  assert.match(
    comment,
    /⚠️ \*\*scenario-edited\*\* has 10 words left before the 2,500-word cap\. Trim it in this PR: another PR adding 11 words would fail/,
  );
  // The near-cap notice starts where pnpm style's does.
  assert.equal(
    changedSkills(oneEdit([1, 1], [WORD_NOTICE - 1, 1]))[0].status,
    "ok",
  );
  assert.equal(
    changedSkills(oneEdit([1, 1], [WORD_NOTICE, 1]))[0].status,
    "near",
  );
  assert.equal(changedSkills(oneEdit([1, 1], [WORD_CAP, 1]))[0].status, "near");
});

test("an edit over a cap fails, row and advice both", () => {
  const comment = renderComment(oneEdit([2460, 484], [2530, 484]));
  assert.match(comment, /### Skill size: 1 skill over a cap/);
  assert.match(comment, /\| ❌ \| scenario-edited \| 2,530 \(\+70\) \| -30 \|/);
  assert.match(
    comment,
    /❌ \*\*scenario-edited\*\* is 30 words over the 2,500-word cap\. `pnpm style` fails until it is trimmed\./,
  );
  const core = DESCRIPTION_CAP.core;
  assert.equal(changedSkills(oneEdit([1, core], [2, core]))[0].status, "ok");
  assert.equal(changedSkills(oneEdit([1, 1], [1, core + 1]))[0].status, "over");
  const expert = DESCRIPTION_CAP.expert;
  assert.equal(
    changedSkills(oneEdit([1, 1], [1, expert], true))[0].status,
    "near",
  );
  assert.equal(
    changedSkills(oneEdit([1, 1], [1, expert + 1], true))[0].status,
    "over",
  );
  assert.match(
    renderComment(oneEdit([1, 1], [1, core + 2])),
    /description 2 characters too long \(core descriptions stay under 500\)/,
  );
});

test("a skill moved from expert to core is checked against the core cap", () => {
  const report = oneEdit([1, 800], [1, 800]);
  report.baseline[0].expert = true;
  const [moved] = changedSkills(report);
  assert.equal(moved.skill.name, "scenario-edited");
  assert.equal(moved.status, "over");
});

test("a description warns only when the PR grew it near its cap", () => {
  const near = DESCRIPTION_CAP.core - DESCRIPTION_WARNING;
  assert.equal(
    changedSkills(oneEdit([1, near - 1], [1, near]))[0].status,
    "near",
  );
  assert.equal(
    changedSkills(oneEdit([1, near - 2], [1, near - 1]))[0].status,
    "ok",
  );
  // Already near and untouched, or shortened: a body edit stays green.
  assert.equal(changedSkills(oneEdit([1, 495], [2, 495]))[0].status, "ok");
  assert.equal(changedSkills(oneEdit([1, 498], [1, 497]))[0].status, "ok");
});

test("several changes put the worst first", () => {
  const report = {
    version: 1,
    base_ref: BASE,
    current: [
      skill("scenario-fine", 100),
      skill("scenario-over", WORD_CAP + 1),
      skill("scenario-near", WORD_NOTICE),
    ],
    baseline: [
      skill("scenario-fine", 90),
      skill("scenario-over", 10),
      skill("scenario-near", 10),
    ],
  };
  assert.deepEqual(
    changedSkills(report).map((entry) => entry.skill.name),
    ["scenario-over", "scenario-near", "scenario-fine"],
  );
  assert.match(
    renderComment(report),
    /### Skill size: 3 skills changed, 1 over a cap, 1 near a cap/,
  );
});

test("a PR that changes no skill gets no comment, and a summary still", () => {
  const report = oneEdit([10, 10], [10, 10]);
  assert.equal(renderComment(report, { headSha: HEAD }), null);
  const summary = renderSummary(report, { headSha: HEAD });
  assert.match(summary, /No skill changed\./);
  assert.match(summary, /1 other skill within 100 words of the 2,500-word cap/);
  assert.match(summary, /\| scenario-untouched \| 2,499 \| 1 \|/);
  assert.ok(!summary.includes(MARKER));
});

test("without a base, the summary shows totals and no deltas", () => {
  const markdown = renderSummary(
    {
      version: 1,
      base_ref: null,
      current: [skill("scenario-near", WORD_NOTICE)],
    },
    { headSha: HEAD },
  );
  assert.match(markdown, /Measured `bbbbbbb`\./);
  assert.match(markdown, /\| core \| 1 \| 2,400 \| 100 \|/);
  assert.match(markdown, /\| scenario-near \| 2,400 \| 100 \|/);
  assert.doesNotMatch(markdown, /\(|Skill size:/);
});

test("a malformed report never reaches the comment", () => {
  const ok = { version: 1, base_ref: BASE, current: [], baseline: [] };
  assert.doesNotThrow(() => readReport(ok, { expectedBase: BASE }));
  for (const [what, report, options] of [
    ["version", { ...ok, version: 2 }],
    ["base", ok, { expectedBase: HEAD }],
    ["base grammar", { ...ok, base_ref: "main" }],
    ["markdown in a name", { ...ok, current: [skill("a | [x](y)", 1)] }],
    ["upper case name", { ...ok, current: [skill("Scenario", 1)] }],
    ["duplicate", { ...ok, current: [skill("a", 1), skill("a", 2)] }],
    ["fraction", { ...ok, current: [skill("a", 1.5)] }],
    ["negative", { ...ok, current: [skill("a", 1, -1)] }],
    ["string count", { ...ok, current: [skill("a", "9")] }],
    ["missing baseline", { ...ok, baseline: undefined }],
  ]) {
    assert.throws(
      () => readReport(report, options),
      /Invalid skill size report/,
      what,
    );
  }
  assert.throws(
    () => renderComment(ok, { headSha: "<b>" }),
    /Invalid head SHA/,
  );
  assert.throws(
    () => renderSummary(ok, { headSha: "<b>" }),
    /Invalid head SHA/,
  );
  assert.throws(
    () => renderComment(ok, { runUrl: "https://example.com/x" }),
    /Invalid run URL/,
  );
});
