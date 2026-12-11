import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import {
  copyFileSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import {
  DESCRIPTION_CAP,
  MARKER,
  WORD_CAP,
  WORD_NOTICE,
  overBudget,
  readReport,
  renderReport,
} from "./lib/skill-size.mjs";
import { bodyOf, countWords, descriptionChars } from "./skill-size-report.mjs";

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
  t.after(() => rmSync(root, { recursive: true, force: true }));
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

test("the body is what check-style.sh's awk prints", () => {
  const text = "---\nname: x\n---\n\nintro\n\n---\n\nafter a rule → here\n";
  const awk = execFileSync(
    "awk",
    ["BEGIN { fm = 0 } /^---$/ { fm++; next } fm >= 2 { print }"],
    { input: text, encoding: "utf8" },
  );
  assert.equal(bodyOf(text).trimEnd(), awk.trimEnd());
  // A lone arrow is a word under C.UTF-8, as `pnpm style` counts it.
  assert.equal(countWords(bodyOf(text)), 6);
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

  const markdown = renderReport(report, { headSha: HEAD });
  assert.match(markdown, /\| core \| 2 \(0\) \| 16 \(\+3\) \| 34 \(0\) \|/);
  assert.match(markdown, /\| scenario-a \| 12 \(\+2\) \|/);
  assert.match(markdown, /\| scenario-new \| 4 \(new\) \|/);
  assert.match(markdown, /Removed: scenario-gone\./);
});

test("--check fails only past a cap, as pnpm style does", (t) => {
  const { root, run } = repo(t);
  const check = (rows) => {
    const file = join(root, "report.json");
    writeFileSync(
      file,
      JSON.stringify({ version: 1, base_ref: null, current: rows }),
    );
    return run("--check", file);
  };
  assert.equal(
    check([
      skill("scenario-a", WORD_CAP, DESCRIPTION_CAP.core),
      skill("scenario-b", 1, DESCRIPTION_CAP.expert, true),
    ]).status,
    0,
  );
  const words = check([skill("scenario-a", WORD_CAP + 1)]);
  assert.equal(words.status, 1);
  assert.match(words.stderr, /scenario-a: body is 2501 words/);
  assert.equal(
    check([skill("scenario-a", 1, DESCRIPTION_CAP.core + 1)]).status,
    1,
  );
  assert.equal(
    check([skill("scenario-a", 1, DESCRIPTION_CAP.expert + 1, true)]).status,
    1,
  );
});

test("the report lists changed skills, and folds unchanged near-cap ones", () => {
  const report = {
    version: 1,
    base_ref: BASE,
    current: [
      skill("scenario-near", WORD_NOTICE),
      skill("scenario-quiet", WORD_NOTICE - 1),
      skill("scenario-edited", 50, 120),
      skill("scenario-over", WORD_CAP + 3),
    ],
    baseline: [
      skill("scenario-near", WORD_NOTICE),
      skill("scenario-quiet", WORD_NOTICE - 1),
      skill("scenario-edited", 50, 100),
      skill("scenario-over", WORD_CAP),
    ],
  };
  const markdown = renderReport(report, {
    headSha: HEAD,
    runUrl: "https://github.com/scenario-labs/skills/actions/runs/1",
  });
  assert.ok(markdown.startsWith(`${MARKER}\n`));
  assert.match(markdown, /Tested merge for `bbbbbbb` against base `aaaaaaa`/);
  assert.match(
    markdown,
    /\| scenario-edited \| 50 \(0\) \| 2450 \| 120 \(\+20\) \| 379 \|/,
  );
  assert.match(markdown, /\| scenario-over \| 2503 \(\+3\) \| -3 \|/);
  assert.match(markdown, /1 unchanged skill within 100 words/);
  assert.match(markdown, /\| scenario-near \| 2400 \| 100 \|/);
  assert.doesNotMatch(markdown, /scenario-quiet/);
  assert.match(markdown, /Over budget, failing CI:\*\* scenario-over/);
  assert.match(markdown, /\[JSON artifact and run\]\(https:\/\/github\.com\//);
});

test("without a base, the report shows no deltas", () => {
  const markdown = renderReport(
    {
      version: 1,
      base_ref: null,
      current: [skill("scenario-near", WORD_NOTICE)],
    },
    { headSha: HEAD },
  );
  assert.match(markdown, /Measured `bbbbbbb`\./);
  assert.match(markdown, /\| core \| 1 \| 2400 \| 100 \|/);
  assert.doesNotMatch(markdown, /\(0\)|changed by this PR/);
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
  assert.throws(() => renderReport(ok, { headSha: "<b>" }), /Invalid head SHA/);
  assert.throws(
    () => renderReport(ok, { runUrl: "https://example.com/x" }),
    /Invalid run URL/,
  );
  assert.deepEqual(overBudget(ok), []);
});

test("the limits match the ones pnpm style fails on", () => {
  const style = readFileSync(join(scripts, "check-style.sh"), "utf8");
  assert.match(style, new RegExp(`^word_cap=${WORD_CAP}$`, "m"));
  assert.match(style, new RegExp(`^word_notice_at=${WORD_NOTICE}$`, "m"));
  assert.match(style, new RegExp(`length > ${DESCRIPTION_CAP.expert}\\)`));
  assert.match(style, new RegExp(`length >= ${DESCRIPTION_CAP.core + 1}\\)`));
});
