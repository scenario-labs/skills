import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import {
  appendFileSync,
  copyFileSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  renameSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "vitest";

const scripts = dirname(fileURLToPath(import.meta.url));
const MANIFEST = ".claude-plugin/marketplace.json";
const EXPERT = "scenario-zbrush-automation";
const CORE = "scenario-other";
const MOVED = `./skills/dcc/zbrush-tools/${EXPERT}`;

// Under a git hook, GIT_DIR and friends would point every call at this repo.
const env = Object.fromEntries(
  Object.entries(process.env).filter(([key]) => !key.startsWith("GIT_")),
);

function repo(t) {
  const root = mkdtempSync(join(tmpdir(), "skills-manifest-"));
  t.onTestFinished(() => rmSync(root, { recursive: true, force: true }));
  for (const file of ["generate-plugin-manifest.mjs", "lib/skills.mjs"]) {
    mkdirSync(dirname(join(root, "scripts", file)), { recursive: true });
    copyFileSync(join(scripts, file), join(root, "scripts", file));
  }
  for (const dir of [
    `skills/dcc/zbrush/${EXPERT}`,
    `skills/${CORE}`,
    "skills/scenario",
  ]) {
    mkdirSync(join(root, dir), { recursive: true });
    writeFileSync(join(root, dir, "SKILL.md"), "");
  }
  const write = (groupings) =>
    writeFileSync(join(root, "skills.sh.json"), JSON.stringify({ groupings }));
  const groupings = (title) => write([{ title, skills: [EXPERT, CORE] }]);
  groupings("Expert tools: ZBrush");
  const run = (file, args) =>
    execFileSync(file, args, {
      cwd: root,
      env,
      encoding: "utf8",
      stdio: "pipe",
    });
  const git = (...args) =>
    run("git", [
      "-c",
      "user.name=test",
      "-c",
      "user.email=test@example.com",
      ...args,
    ]);
  const manifest = (...args) =>
    run(process.execPath, [
      join(root, "scripts/generate-plugin-manifest.mjs"),
      ...args,
    ]);
  const staged = () =>
    git("diff", "--cached", "--name-only").trim().split("\n");
  const stagedManifest = () => JSON.parse(git("show", `:${MANIFEST}`));
  git("-c", "init.defaultBranch=main", "init", "-q");
  manifest();
  git("add", "-A");
  git("commit", "-q", "-m", "init");
  mkdirSync(join(root, "skills/dcc/zbrush-tools"));
  return { root, git, groupings, manifest, staged, stagedManifest, write };
}

test("a staged skill move re-stages the manifest it changes", (t) => {
  const { git, manifest, staged, stagedManifest } = repo(t);
  git("mv", `skills/dcc/zbrush/${EXPERT}`, `skills/dcc/zbrush-tools/${EXPERT}`);
  manifest();
  assert.ok(staged().includes(MANIFEST));
  assert.ok(stagedManifest().plugins[0].skills.includes(MOVED));
  assert.equal(git("diff", "--name-only", "--", MANIFEST), "");
});

test("an unstaged skill move stays out of the staged manifest", (t) => {
  const { root, git, manifest, staged } = repo(t);
  renameSync(
    join(root, `skills/dcc/zbrush/${EXPERT}`),
    join(root, `skills/dcc/zbrush-tools/${EXPERT}`),
  );
  appendFileSync(join(root, `skills/${CORE}/SKILL.md`), "edit\n");
  git("add", `skills/${CORE}/SKILL.md`);
  manifest();
  assert.deepEqual(staged(), [`skills/${CORE}/SKILL.md`]);
  assert.match(git("diff", "--name-only", "--", MANIFEST), /marketplace/);
});

test("an unstaged skills.sh.json edit stays out of the staged manifest", (t) => {
  const { git, groupings, manifest, stagedManifest } = repo(t);
  git("mv", `skills/dcc/zbrush/${EXPERT}`, `skills/dcc/zbrush-tools/${EXPERT}`);
  groupings("Expert tools: ZBrush 2");
  manifest();
  const [plugin] = stagedManifest().plugins;
  assert.equal(plugin.name, "01-expert-tools-zbrush");
  assert.ok(plugin.skills.includes(MOVED));
});

test("a core plugin carries scenario once and the connector", (t) => {
  const { root, git, manifest, stagedManifest, write } = repo(t);
  write([
    { title: "Getting started", skills: ["scenario"] },
    { title: "3D & Art (2.0)", skills: [CORE] },
    { title: "Expert tools: ZBrush", skills: [EXPERT] },
  ]);
  git("add", "skills.sh.json");
  manifest();
  const { plugins } = JSON.parse(readFileSync(join(root, MANIFEST), "utf8"));
  assert.deepEqual(stagedManifest().plugins, plugins);
  const [start, art, expert] = plugins;
  assert.deepEqual(start.skills, ["./skills/scenario"]);
  assert.deepEqual(art.skills, [`./skills/${CORE}`, "./skills/scenario"]);
  for (const plugin of [start, art]) {
    assert.deepEqual(plugin.mcpServers, {
      scenario: { type: "http", url: "https://mcp.scenario.com/mcp" },
    });
  }
  assert.deepEqual(expert.skills, [`./skills/dcc/zbrush/${EXPERT}`]);
  assert.ok(!("mcpServers" in expert));
  // claude.ai refuses the whole marketplace over one other character.
  for (const { name } of plugins) {
    assert.match(name, /^[a-z0-9]+(?:-[a-z0-9]+)*$/);
  }
});

test("a former plugin name points to the current one, whatever its number", (t) => {
  const { git, manifest, stagedManifest, write } = repo(t);
  write([
    { title: "Images", skills: [CORE] },
    { title: "Getting started", skills: ["scenario"] },
  ]);
  git("add", "skills.sh.json");
  manifest();
  assert.deepEqual(stagedManifest().renames, {
    "01.-getting-started": "02-getting-started",
    "03.-images": "01-images",
  });
});

test("--check fails on a former name whose grouping is gone", (t) => {
  const { manifest, write } = repo(t);
  write([{ title: "Pictures", skills: [CORE] }]);
  manifest();
  assert.throws(() => manifest("--check"), /no grouping matches .*03\.-images/);
});
