#!/usr/bin/env node
// Generates skills-manifest.json, the machine-readable list of every skill, so
// a consumer builds its catalog from one file instead of walking the tree with
// its own rules (docs/skills-manifest.md describes the format):
// - one entry per skill, in skills.sh.json order: the name and description of
//   its SKILL.md frontmatter, its grouping title, its folder, and whether it is
//   an expert tool
// - `scenarioAgent` says whether the Scenario agent, the one built into the
//   Scenario app, runs the skill: every skill except those scenario-agent.json
//   excludes, by folder or by name. No rule about that agent lives in this
//   script, so scenario-agent.json reads as the whole answer
// - `modelFamily` says whether the skill teaches one provider family: every
//   skill of a grouping model-families.json names. A consumer that can list
//   only some skills reads it to tell those guides from the task skills
// Never edit the manifest by hand; edit its sources and run
// `pnpm skills-manifest`. By default regenerates the file in place and, for the
// pre-commit hook, its staged copy from the staged sources. --check verifies
// without rewriting, for `pnpm validate` and CI.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parse } from "yaml";
import {
  EXPERT_CATEGORIES,
  listSkills,
  listSkillsFromPaths,
} from "./lib/skills.mjs";

process.chdir(path.join(path.dirname(fileURLToPath(import.meta.url)), ".."));

const MANIFEST_PATH = "skills-manifest.json";
const GROUPINGS_PATH = "skills.sh.json";
const AGENT_PATH = "scenario-agent.json";
const FAMILIES_PATH = "model-families.json";
// Raise it when a field is removed or changes meaning, never for a new field.
const SCHEMA_VERSION = 1;

const bail = (message) => {
  console.error(message);
  process.exit(1);
};

// `label` prefixes the file names in error messages ("staged " for the index).
// `read` returns a repo-relative file's text, or throws when it is missing.
function render(label, read, skills) {
  const json = (file) => {
    try {
      return JSON.parse(read(file));
    } catch (error) {
      bail(`${label}${file}: not valid JSON (${error.message})`);
    }
  };
  const groupings = json(GROUPINGS_PATH)?.groupings;
  if (!Array.isArray(groupings) || groupings.length === 0) {
    bail(
      `${label}${GROUPINGS_PATH}: groupings must be a non-empty array (see pnpm groupings)`,
    );
  }
  const listOf = (file, source, key) => {
    const list = source?.[key];
    if (!Array.isArray(list) || list.some((item) => typeof item !== "string")) {
      bail(`${label}${file}: ${key} must be an array of strings`);
    }
    const twice = list.find((item, index) => list.indexOf(item) !== index);
    if (twice !== undefined) {
      bail(`${label}${file}: "${twice}" is listed twice in ${key}`);
    }
    return list;
  };
  const agent = json(AGENT_PATH);
  const excludedFolders = listOf(AGENT_PATH, agent, "excludedFolders");
  const excludedSkills = listOf(AGENT_PATH, agent, "excludedSkills");
  const familyGroupings = listOf(
    FAMILIES_PATH,
    json(FAMILIES_PATH),
    "groupings",
  );
  for (const title of familyGroupings) {
    if (!groupings.some((group) => group?.title === title)) {
      bail(
        `${label}${FAMILIES_PATH}: "${title}" is no grouping of ${GROUPINGS_PATH}`,
      );
    }
  }

  const dirOf = new Map(
    skills.map((skill) => [skill.name, skill.dir.split(path.sep).join("/")]),
  );
  const isExpert = (dir) => EXPERT_CATEGORIES.includes(dir.split("/")[1]);
  const folderOf = (dir) =>
    excludedFolders.find((folder) => dir.startsWith(`${folder}/`));
  for (const folder of excludedFolders) {
    if (![...dirOf.values()].some((dir) => dir.startsWith(`${folder}/`))) {
      bail(`${label}${AGENT_PATH}: no skill sits under "${folder}"`);
    }
  }
  for (const name of excludedSkills) {
    if (!dirOf.has(name)) {
      bail(`${label}${AGENT_PATH}: "${name}" has no skill directory`);
    }
    const folder = folderOf(dirOf.get(name));
    if (folder !== undefined) {
      bail(
        `${label}${AGENT_PATH}: "${name}" is already excluded with "${folder}"`,
      );
    }
  }

  const frontmatterOf = (dir) => {
    const file = `${dir}/SKILL.md`;
    let fields;
    try {
      fields = parse(/^---\r?\n([\s\S]*?)\r?\n---/.exec(read(file))?.[1] ?? "");
    } catch (error) {
      bail(`${label}${file}: cannot read the frontmatter (${error.message})`);
    }
    if (fields?.name !== path.posix.basename(dir)) {
      bail(`${label}${file}: frontmatter name must equal the folder name`);
    }
    if (typeof fields.description !== "string" || fields.description === "") {
      bail(`${label}${file}: frontmatter description must be a string`);
    }
    return fields;
  };

  const groups = [];
  const entries = new Map();
  for (const group of groupings) {
    const title = String(group?.title ?? "");
    if (title === "" || !Array.isArray(group.skills)) {
      bail(
        `${label}${GROUPINGS_PATH}: every grouping needs a title and a skills array (see pnpm groupings)`,
      );
    }
    groups.push(
      group.description ? { title, description: group.description } : { title },
    );
    for (const name of group.skills) {
      const dir = dirOf.get(name);
      if (dir === undefined) {
        bail(
          `${label}${GROUPINGS_PATH}: "${name}" in grouping "${title}" has no skill directory (see pnpm groupings)`,
        );
      }
      if (entries.has(name)) {
        bail(
          `${label}${GROUPINGS_PATH}: "${name}" is listed twice (see pnpm groupings)`,
        );
      }
      const modelFamily = familyGroupings.includes(title);
      if (modelFamily && isExpert(dir)) {
        bail(
          `${label}${FAMILIES_PATH}: grouping "${title}" holds the expert tool "${name}", which is no model family skill`,
        );
      }
      entries.set(name, {
        name,
        description: frontmatterOf(dir).description,
        group: title,
        path: dir,
        expert: isExpert(dir),
        scenarioAgent:
          folderOf(dir) === undefined && !excludedSkills.includes(name),
        modelFamily,
      });
    }
  }
  for (const name of dirOf.keys()) {
    if (!entries.has(name)) {
      bail(
        `${label}${GROUPINGS_PATH}: "${name}" is in no grouping (see pnpm groupings)`,
      );
    }
  }

  const manifest = {
    schemaVersion: SCHEMA_VERSION,
    groups,
    skills: [...entries.values()],
  };
  return {
    rendered: `${JSON.stringify(manifest, null, 2)}\n`,
    count: entries.size,
  };
}

const { rendered, count } = render(
  "",
  (file) => readFileSync(file, "utf8"),
  listSkills(),
);

const existing = existsSync(MANIFEST_PATH)
  ? readFileSync(MANIFEST_PATH, "utf8")
  : null;

if (process.argv.includes("--check")) {
  if (existing !== rendered) {
    bail(`${MANIFEST_PATH} is out of date; run pnpm skills-manifest`);
  }
  console.log(`${MANIFEST_PATH} is up to date (${count} skills)`);
  process.exit(0);
}

if (existing !== rendered) writeFileSync(MANIFEST_PATH, rendered);

// The commit ships the index, not the working tree the check reads, so the
// staged copy is rendered from the staged sources: a staged description or
// grouping edit reaches the commit, an unstaged one never does.
const git = (args, input) =>
  execFileSync("git", args, {
    input,
    maxBuffer: 256 * 1024 * 1024,
    stdio: ["pipe", "pipe", "ignore"],
  });

// Staged text by path, from one `git cat-file --batch` rather than a process
// per skill. Each answer is "<object> blob <bytes>\n<content>\n", or
// "<name> missing\n" for a path the index lacks.
function readStaged(files) {
  const out = git(
    ["cat-file", "--batch"],
    files.map((file) => `:${file}\n`).join(""),
  );
  const staged = new Map();
  let offset = 0;
  for (const file of files) {
    const end = out.indexOf("\n", offset);
    const header = out.toString("utf8", offset, end).split(" ");
    offset = end + 1;
    if (header.at(-1) === "missing") continue;
    const size = Number(header[2]);
    staged.set(file, out.toString("utf8", offset, offset + size));
    offset += size + 1;
  }
  return staged;
}

let inGit = true;
try {
  git(["rev-parse", "--is-inside-work-tree"]);
} catch {
  // Not in a git repository: there is no commit to prepare.
  inGit = false;
}
let index;
if (inGit) {
  const skills = listSkillsFromPaths(
    git(["ls-files", "-z", "--", "skills"]).toString("utf8").split("\0"),
  );
  const staged = readStaged([
    GROUPINGS_PATH,
    AGENT_PATH,
    FAMILIES_PATH,
    MANIFEST_PATH,
    ...skills.map((skill) => `${skill.dir}/SKILL.md`),
  ]);
  // Skipping here would pass a commit whose manifest nothing can regenerate.
  for (const file of [GROUPINGS_PATH, AGENT_PATH, FAMILIES_PATH]) {
    if (!staged.has(file)) {
      bail(
        `${file} is not in the index, so the commit would lack a source of ${MANIFEST_PATH}; run git add ${file}`,
      );
    }
  }
  index = { skills, staged };
}
if (index) {
  const staged = render(
    "staged ",
    (file) => {
      if (!index.staged.has(file)) throw new Error("not in the index");
      return index.staged.get(file);
    },
    index.skills,
  ).rendered;
  if (staged !== index.staged.get(MANIFEST_PATH)) {
    const blob = git(["hash-object", "-w", "--stdin"], staged)
      .toString("utf8")
      .trim();
    git([
      "update-index",
      "--add",
      "--cacheinfo",
      `100644,${blob},${MANIFEST_PATH}`,
    ]);
  }
}

console.log(
  existing !== rendered
    ? `${MANIFEST_PATH} regenerated (${count} skills)`
    : `${MANIFEST_PATH} already up to date (${count} skills)`,
);
