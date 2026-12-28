import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "vitest";
import { affected, dependencies, runners } from "./test-plan.mjs";

const skill = (name) => ({ name, dir: `skills/${name}`, expert: false });
const expert = (family, name) => ({
  name,
  dir: `skills/dcc/${family}/${name}`,
  expert: true,
  family,
});
const skills = [
  skill("scenario-a"),
  skill("scenario-b"),
  skill("scenario-c"),
  skill("scenario-prose"),
  expert("maya", "scenario-maya-expert"),
  expert("maya", "scenario-maya-rigging"),
];
const suites = [
  "scenario-a",
  "scenario-b",
  "scenario-c",
  "scenario-maya-expert",
];
// b's tests use a's script, c's script uses b's, and a's prose names c.
const sources = {
  "tests/scenario-b/test_b.py": 'SCRIPT = "skills/scenario-a/scripts/a.py"',
  "skills/scenario-c/scripts/c.py": "# see scenario-b.",
  "skills/scenario-a/SKILL.md": "Then load scenario-c.",
  "skills/scenario-a/scripts/a.py": "",
};
const reach = dependencies(
  skills,
  Object.keys(sources),
  (file) => sources[file],
);
const pick = (...changes) =>
  affected(
    changes.map((change) =>
      typeof change === "string" ? ["M", change] : change,
    ),
    { skills, suites, reach },
  );

test("a skill or its tests select its suite and those that name it", () => {
  const all = ["scenario-a", "scenario-b", "scenario-c"];
  assert.deepEqual(pick("skills/scenario-a/scripts/a.py"), all);
  assert.deepEqual(pick("tests/scenario-a/test_a.py"), all);
  assert.deepEqual(pick("skills/scenario-a/references/x.md"), all);
  assert.deepEqual(pick("skills/scenario-c/scripts/c.py"), ["scenario-c"]);
});

test("any file of a family selects the family's suite", () => {
  for (const file of [
    "skills/dcc/maya/scenario-maya-rigging/scripts/rig.py",
    "skills/dcc/maya/README.md",
    "tests/scenario-maya-expert/test_x.py",
  ])
    assert.deepEqual(pick(file), ["scenario-maya-expert"], file);
});

test("a skill without a suite, docs and release files select nothing", () => {
  assert.deepEqual(
    pick(
      "skills/scenario-prose/SKILL.md",
      "README.md",
      "docs/ci-and-releases.md",
      "CHANGELOG.md",
      "version.txt",
      ".release-please-manifest.json",
      ".github/workflows/links.yml",
    ),
    [],
  );
});

test("shared and unknown files, and an added or removed skill, select everything", () => {
  for (const change of [
    "scripts/test-skill-scripts.sh",
    ".github/workflows/ci.yml",
    ".claude/hooks/guard-commit.mjs",
    "package.json",
    "pnpm-lock.yaml",
    "tests/requirements-ci.txt",
    "tests/scenario-unknown/test_x.py",
    "skills/dcc/newapp/README.md",
    "something-new.toml",
    ["A", "skills/scenario-prose/SKILL.md"],
    ["D", "skills/scenario-gone/SKILL.md"],
  ])
    assert.equal(pick(change), "all", String(change));
});

test("the full suite takes every runner, a small one takes one, none takes none", () => {
  const count = (matrix, os) => matrix.filter((entry) => entry.os === os);
  const full = runners("all", []);
  assert.equal(count(full, "ubuntu-26.04").length, 4);
  assert.equal(count(full, "ubuntu-24.04").length, 2);
  assert.deepEqual(full[1], { os: "ubuntu-26.04", shard: 2, shards: 4 });

  const plain = { path: "tests/scenario-a/test_a.py", ffmpeg: false };
  const media = { path: "tests/scenario-a/test_m.py", ffmpeg: true };
  assert.deepEqual(runners(["scenario-a"], [plain]), [
    { os: "ubuntu-26.04", shard: 1, shards: 1 },
  ]);
  assert.equal(runners(["scenario-a"], [plain, media]).length, 2);
  assert.deepEqual(runners([], []), []);

  const times = { "ubuntu-26.04": { [plain.path]: 600, [media.path]: 200 } };
  assert.equal(
    count(runners(["scenario-a"], [plain, media], times), "ubuntu-26.04")
      .length,
    2,
  );
});

test("the command reads a change from git and prints the job outputs", (t) => {
  const scripts = dirname(fileURLToPath(import.meta.url));
  const root = mkdtempSync(join(tmpdir(), "skills-test-plan-"));
  t.onTestFinished(() => rmSync(root, { recursive: true, force: true }));
  // Under a git hook, GIT_DIR and friends would point every call at this repo.
  const env = Object.fromEntries(
    Object.entries(process.env).filter(([key]) => !key.startsWith("GIT_")),
  );
  const git = (...args) =>
    execFileSync(
      "git",
      ["-c", "user.name=t", "-c", "user.email=t@example.com", ...args],
      { cwd: root, env },
    );
  const write = (file, body) => {
    mkdirSync(dirname(join(root, file)), { recursive: true });
    writeFileSync(join(root, file), body);
  };
  for (const file of ["test-plan.mjs", "lib/skills.mjs"])
    cpSync(join(scripts, file), join(root, "scripts", file));
  write("skills/dcc/maya/README.md", "");
  write("skills/game-engines/unity/README.md", "");
  for (const name of ["scenario-a", "scenario-b"]) {
    write(`skills/${name}/SKILL.md`, "");
    write(`tests/${name}/test_it.py`, "");
  }
  const plan = (...args) =>
    execFileSync(process.execPath, ["scripts/test-plan.mjs", ...args], {
      cwd: root,
      env: { ...env, SKILLS_TEST_TIMINGS: "" },
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
    });
  const commit = () => {
    git("add", "-A");
    git("-c", "commit.gpgsign=false", "commit", "-qm", "x");
  };
  git("init", "-q");
  commit();
  assert.match(plan(), /^suites=all\nmatrix=\[/);

  write("skills/scenario-b/SKILL.md", "changed");
  commit();
  assert.equal(
    plan("HEAD^1"),
    'suites=scenario-b\nmatrix=[{"os":"ubuntu-26.04","shard":1,"shards":1}]\n',
  );

  write("README.md", "changed");
  commit();
  assert.equal(plan("HEAD^1"), "suites=none\nmatrix=[]\n");
  assert.throws(() => plan("no-such-ref"));
});
