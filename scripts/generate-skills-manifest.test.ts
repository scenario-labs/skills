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
import { fileURLToPath } from "node:url";
import { test } from "vitest";

const scripts = dirname(fileURLToPath(import.meta.url));
const MANIFEST = "skills-manifest.json";
const EXPERT = "scenario-zbrush-automation";
const EXPERT_DIR = `skills/dcc/zbrush/${EXPERT}`;
const CORE = "scenario-other";
const EXCLUDED = "scenario-excluded";

// Under a git hook, GIT_DIR and friends would point every call at this repo.
const env = Object.fromEntries(
  Object.entries(process.env).filter(([key]) => !key.startsWith("GIT_")),
);

function repo(t) {
  const root = mkdtempSync(join(tmpdir(), "skills-manifest-"));
  t.onTestFinished(() => rmSync(root, { recursive: true, force: true }));
  // The generator imports `yaml` from the repository root.
  symlinkSync(join(scripts, "../node_modules"), join(root, "node_modules"));
  for (const file of ["generate-skills-manifest.mjs", "lib/skills.mjs"]) {
    mkdirSync(dirname(join(root, "scripts", file)), { recursive: true });
    copyFileSync(join(scripts, file), join(root, "scripts", file));
  }
  const skill = (dir, description, name = dir.split("/").at(-1)) => {
    mkdirSync(join(root, dir), { recursive: true });
    writeFileSync(
      join(root, dir, "SKILL.md"),
      `---\nname: ${name}\ndescription: ${description}\nlicense: MIT\n---\n\n# Body\n`,
    );
  };
  skill(EXPERT_DIR, "Use when ZBrush is the task → sculpt.");
  skill(`skills/${CORE}`, '"Use when a quoted: description applies."');
  skill(`skills/${EXCLUDED}`, "Use when the Scenario agent cannot run it.");
  const groupings = (core = [CORE, EXCLUDED]) =>
    writeFileSync(
      join(root, "skills.sh.json"),
      JSON.stringify({
        groupings: [
          { title: "Core", description: "Core skills.", skills: core },
          { title: "Expert tools: ZBrush", skills: [EXPERT] },
        ],
      }),
    );
  groupings();
  const agent = (
    excludedSkills = [EXCLUDED],
    excludedFolders = ["skills/dcc"],
  ) =>
    writeFileSync(
      join(root, "scenario-agent.json"),
      JSON.stringify({ excludedFolders, excludedSkills }),
    );
  agent();
  const families = (groupings = []) =>
    writeFileSync(
      join(root, "model-families.json"),
      JSON.stringify({ groupings }),
    );
  families();
  const git = (...args) =>
    execFileSync(
      "git",
      ["-c", "user.name=test", "-c", "user.email=test@example.com", ...args],
      { cwd: root, env, encoding: "utf8", stdio: "pipe" },
    );
  const generate = (...args) =>
    spawnSync(
      process.execPath,
      [join(root, "scripts/generate-skills-manifest.mjs"), ...args],
      { cwd: root, env, encoding: "utf8" },
    );
  const manifest = () => JSON.parse(readFileSync(join(root, MANIFEST), "utf8"));
  const stagedManifest = () => JSON.parse(git("show", `:${MANIFEST}`));
  git("-c", "init.defaultBranch=main", "init", "-q");
  git(
    "add",
    "-A",
    "--",
    "skills",
    "skills.sh.json",
    "scenario-agent.json",
    "model-families.json",
    "scripts",
  );
  assert.equal(generate().status, 0);
  git("commit", "-q", "-m", "init");
  return {
    root,
    skill,
    groupings,
    agent,
    families,
    git,
    generate,
    manifest,
    stagedManifest,
  };
}

// The expert description holds a multi-byte character ahead of the other
// staged blobs, so a batch reader counting characters would misread them.
const failsWith = (result, pattern) => {
  assert.equal(result.status, 1, result.stdout);
  assert.match(result.stderr, pattern);
};

test("every skill appears once, in grouping order, with its frontmatter", (t) => {
  const { manifest } = repo(t);
  assert.deepEqual(manifest(), {
    schemaVersion: 1,
    groups: [
      { title: "Core", description: "Core skills." },
      { title: "Expert tools: ZBrush" },
    ],
    skills: [
      {
        name: CORE,
        description: "Use when a quoted: description applies.",
        group: "Core",
        path: `skills/${CORE}`,
        expert: false,
        scenarioAgent: true,
        modelFamily: false,
      },
      {
        name: EXCLUDED,
        description: "Use when the Scenario agent cannot run it.",
        group: "Core",
        path: `skills/${EXCLUDED}`,
        expert: false,
        scenarioAgent: false,
        modelFamily: false,
      },
      {
        name: EXPERT,
        description: "Use when ZBrush is the task → sculpt.",
        group: "Expert tools: ZBrush",
        path: EXPERT_DIR,
        expert: true,
        scenarioAgent: false,
        modelFamily: false,
      },
    ],
  });
});

test("the first run stages the manifest it creates", (t) => {
  const { git, stagedManifest } = repo(t);
  assert.equal(git("status", "--porcelain", "--", MANIFEST), "");
  assert.equal(stagedManifest().skills.length, 3);
});

test("--check fails on a stale manifest and rewrites nothing", (t) => {
  const { root, skill, generate } = repo(t);
  assert.equal(generate("--check").status, 0);
  const before = readFileSync(join(root, MANIFEST), "utf8");
  skill(`skills/${CORE}`, "Use when the description changed.");
  failsWith(generate("--check"), /out of date; run pnpm skills-manifest/);
  assert.equal(readFileSync(join(root, MANIFEST), "utf8"), before);
});

test("a staged description edit re-stages the manifest", (t) => {
  const { skill, git, generate, stagedManifest } = repo(t);
  skill(`skills/${CORE}`, "Use when the description changed.");
  git("add", `skills/${CORE}/SKILL.md`);
  assert.equal(generate().status, 0);
  assert.equal(
    stagedManifest().skills[0].description,
    "Use when the description changed.",
  );
  assert.equal(git("diff", "--name-only", "--", MANIFEST), "");
});

test("an unstaged edit stays out of the staged manifest", (t) => {
  const { skill, agent, git, generate, manifest, stagedManifest } = repo(t);
  skill(`skills/${CORE}`, "Use when the description changed.");
  agent([]);
  assert.equal(generate().status, 0);
  assert.equal(git("diff", "--cached", "--name-only"), "");
  assert.equal(stagedManifest().skills[1].scenarioAgent, false);
  assert.equal(manifest().skills[1].scenarioAgent, true);
  assert.equal(
    manifest().skills[0].description,
    "Use when the description changed.",
  );
});

test("scenario-agent.json holds the whole rule: no folder excluded, no expert tool out", (t) => {
  const { agent, generate, manifest } = repo(t);
  agent([EXCLUDED], []);
  assert.equal(generate().status, 0);
  assert.deepEqual(
    manifest().skills.map((skill) => [
      skill.name,
      skill.expert,
      skill.scenarioAgent,
    ]),
    [
      [CORE, false, true],
      [EXCLUDED, false, false],
      [EXPERT, true, true],
    ],
  );
});

test("scenario-agent.json names real folders and skills, once each", (t) => {
  const { root, agent, generate } = repo(t);
  agent(["scenario-gone"]);
  failsWith(
    generate(),
    /scenario-agent\.json: "scenario-gone" has no skill directory/,
  );
  agent([EXPERT]);
  failsWith(
    generate(),
    /scenario-agent\.json: "scenario-zbrush-automation" is already excluded with "skills\/dcc"/,
  );
  agent([EXCLUDED, EXCLUDED]);
  failsWith(
    generate(),
    /scenario-agent\.json: "scenario-excluded" is listed twice in excludedSkills/,
  );
  agent([EXCLUDED], ["skills/dcc", "skills/gone"]);
  failsWith(
    generate(),
    /scenario-agent\.json: no skill sits under "skills\/gone"/,
  );
  writeFileSync(join(root, "scenario-agent.json"), "{}");
  failsWith(
    generate(),
    /scenario-agent\.json: excludedFolders must be an array/,
  );
});

test("model-families.json marks every skill of the groupings it names", (t) => {
  const { families, generate, manifest } = repo(t);
  families(["Core"]);
  assert.equal(generate().status, 0);
  assert.deepEqual(
    manifest().skills.map((skill) => [skill.name, skill.modelFamily]),
    [
      [CORE, true],
      [EXCLUDED, true],
      [EXPERT, false],
    ],
  );
});

test("model-families.json names real groupings of core skills, once each", (t) => {
  const { root, families, generate } = repo(t);
  families(["Gone"]);
  failsWith(
    generate(),
    /model-families\.json: "Gone" is no grouping of skills\.sh\.json/,
  );
  families(["Core", "Core"]);
  failsWith(
    generate(),
    /model-families\.json: "Core" is listed twice in groupings/,
  );
  families(["Expert tools: ZBrush"]);
  failsWith(
    generate(),
    /model-families\.json: grouping "Expert tools: ZBrush" holds the expert tool "scenario-zbrush-automation"/,
  );
  writeFileSync(join(root, "model-families.json"), "{}");
  failsWith(
    generate(),
    /model-families\.json: groupings must be an array of strings/,
  );
});

test("a skill outside every grouping fails", (t) => {
  const { groupings, generate } = repo(t);
  groupings([CORE]);
  failsWith(generate("--check"), /"scenario-excluded" is in no grouping/);
});

test("a frontmatter name that differs from the folder fails", (t) => {
  const { skill, generate } = repo(t);
  skill(`skills/${CORE}`, "Use when renamed.", "scenario-renamed");
  failsWith(
    generate("--check"),
    /skills\/scenario-other\/SKILL\.md: frontmatter name must equal the folder name/,
  );
});

test("a staged source that breaks the manifest blocks the commit", (t) => {
  const { agent, git, generate } = repo(t);
  agent(["scenario-gone"]);
  git("add", "scenario-agent.json");
  agent();
  failsWith(
    generate(),
    /staged scenario-agent\.json: "scenario-gone" has no skill/,
  );
});

test("a source missing from the index fails instead of skipping the staged copy", (t) => {
  const { git, generate } = repo(t);
  git("rm", "-q", "--cached", "scenario-agent.json");
  failsWith(
    generate(),
    /scenario-agent\.json is not in the index.*run git add scenario-agent\.json/,
  );
});

test("model-families.json missing from the index fails too", (t) => {
  const { git, generate } = repo(t);
  git("rm", "-q", "--cached", "model-families.json");
  failsWith(
    generate(),
    /model-families\.json is not in the index.*run git add model-families\.json/,
  );
});

test("outside a git repository, the manifest is still written", (t) => {
  const { root, skill, generate, manifest } = repo(t);
  rmSync(join(root, ".git"), { recursive: true });
  skill(`skills/${CORE}`, "Use when the description changed.");
  const result = generate();
  assert.equal(result.status, 0, result.stderr);
  assert.equal(
    manifest().skills[0].description,
    "Use when the description changed.",
  );
});
