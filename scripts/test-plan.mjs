#!/usr/bin/env node
// Plans CI's script-tests jobs: which suites a PR can affect, and on how many
// runners. A push to main, or anything this file does not recognize, runs
// every suite.
//
//   node scripts/test-plan.mjs [base-ref]   prints the job outputs, key=value
//
// SKILLS_TEST_TIMINGS holds the timings `test-shards.mjs --history` prints.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { listSkills } from "./lib/skills.mjs";

const FULL_RUNNERS = { "ubuntu-26.04": 4, "ubuntu-24.04": 2 };
const CPUS = 4;
// Seconds of tests a runner should take, about twice its setup time.
const TARGET = 110;

// Files no suite and no `pnpm test:meta` test reads. Anything else outside
// skills/ and tests/<name>/ runs every suite, so a new file is safe by default.
const UNTESTED = [
  /^[^/]+\.md$/,
  /^(docs|resources|\.agents|\.claude-plugin|\.codex|\.cursor|\.vscode)\//,
  /^\.github\/(?!workflows\/ci\.yml$)/,
  /^(skills\.sh|skills-manifest|skills-lock|scenario-agent|model-families|cspell|release-please-config|\.release-please-manifest)\.json$/,
  /^(project-words|version)\.txt$/,
  /^(LICENSE|lychee\.toml|ruff\.toml|\.coderabbit\.yaml|\.editorconfig|\.git-blame-ignore-revs|\.prettierignore|\.prettierrc\.json)$/,
];

// The folder a skill is tested as: its own, or its family's for expert tools.
const unitOf = (skill) => (skill.expert ? path.dirname(skill.dir) : skill.dir);

// Whether a change in one skill can reach another's suite: its tests or code
// name that skill, directly or through a skill they name. Markdown is left
// out, since skills name their siblings there for the agent, not for code.
export function dependencies(skills, files, read) {
  const units = new Map(skills.map((skill) => [skill.name, unitOf(skill)]));
  const direct = new Map();
  for (const file of files) {
    const [top, name] = file.split("/");
    const unit =
      top === "tests"
        ? units.get(name)
        : file.endsWith(".md")
          ? undefined
          : [...units.values()].find((dir) => file.startsWith(`${dir}/`));
    if (!unit) continue;
    const named = direct.get(unit) ?? direct.set(unit, new Set()).get(unit);
    for (const [match] of read(file).matchAll(/scenario-[a-z0-9-]*[a-z0-9]/g)) {
      const other = units.get(match);
      if (other && other !== unit) named.add(other);
    }
  }
  return (name) => {
    const reached = new Set([units.get(name)]);
    for (const unit of reached) {
      for (const other of direct.get(unit) ?? []) reached.add(other);
    }
    return reached;
  };
}

// The suites that `changes` ([status, path] pairs) can affect, or "all".
export function affected(changes, { skills, suites, reach }) {
  const units = new Set();
  for (const [status, file] of changes) {
    if (UNTESTED.some((pattern) => pattern.test(file))) continue;
    // Every family suite checks skill names against the whole repository.
    if (file.endsWith("/SKILL.md") && status !== "M") return "all";
    const skill =
      skills.find(({ dir }) => file.startsWith(`${dir}/`)) ??
      skills.find(
        (entry) => entry.expert && file.startsWith(`${unitOf(entry)}/`),
      ) ??
      skills.find(({ name }) => file.startsWith(`tests/${name}/`));
    if (!skill) return "all";
    units.add(unitOf(skill));
  }
  return suites.filter((name) =>
    [...reach(name)].some((unit) => units.has(unit)),
  );
}

// One matrix entry per runner. `jobs` lists the tests of the chosen suites as
// { path, ffmpeg }, with `ffmpeg` set for those the 24.04 runners take.
export function runners(suites, jobs, times = {}) {
  return Object.entries(FULL_RUNNERS).flatMap(([os, most]) => {
    const known = times[os] ?? {};
    const seconds = Object.values(known).sort((a, b) => a - b);
    const median = seconds[Math.floor(seconds.length / 2)] ?? 10;
    const load = jobs
      .filter((job) => os === "ubuntu-26.04" || job.ffmpeg)
      .reduce((sum, job) => sum + (known[job.path] ?? median), 0);
    const shards =
      suites === "all" ? most : Math.min(most, Math.ceil(load / CPUS / TARGET));
    return Array.from({ length: shards }, (_, index) => ({
      os,
      shard: index + 1,
      shards,
    }));
  });
}

function testsOf(suite) {
  const dir = `tests/${suite}/`;
  const files = readdirSync(dir, { recursive: true }).map(String);
  const jobs = files
    .filter((file) => /^test_[^/\\]*\.py$/.test(file))
    .map((file) => ({
      path: dir + file,
      ffmpeg: /ffmpeg|ffprobe/i.test(readFileSync(dir + file, "utf8")),
    }));
  // Every vitest suite runs on both, as test-skill-scripts.sh selects them.
  if (files.some((file) => file.endsWith(".test.ts")))
    jobs.push({ path: dir, ffmpeg: true });
  return jobs;
}

function plan(base) {
  const git = (...args) =>
    execFileSync("git", args, { encoding: "utf8", maxBuffer: 1 << 26 })
      .split("\0")
      .filter(Boolean);
  const skills = listSkills();
  const suites = skills
    .map(({ name }) => name)
    .filter((name) => existsSync(`tests/${name}`));
  let chosen = "all";
  if (base) {
    // Without rename detection, a moved file lists under both its paths.
    const fields = git("diff", "--name-status", "--no-renames", "-z", base);
    const changes = [];
    for (let i = 0; i < fields.length; i += 2)
      changes.push([fields[i], fields[i + 1]]);
    const reach = dependencies(
      skills,
      git("ls-files", "-z", "skills", "tests"),
      (file) => (existsSync(file) ? readFileSync(file, "latin1") : ""),
    );
    chosen = affected(changes, { skills, suites, reach });
  }
  const jobs = (chosen === "all" ? suites : chosen).flatMap(testsOf);
  const times = JSON.parse(process.env.SKILLS_TEST_TIMINGS || "{}") ?? {};
  return { chosen, matrix: runners(chosen, jobs, times) };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { chosen, matrix } = plan(process.argv[2]);
  const list = chosen === "all" ? chosen : chosen.join(" ");
  console.error(
    `Suites: ${list || "none"}, on ${matrix.length} script-tests runners`,
  );
  console.log(`suites=${list || "none"}`);
  console.log(`matrix=${JSON.stringify(matrix)}`);
}
