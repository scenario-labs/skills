#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import {
  chmodSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  renameSync,
  rmSync,
  utimesSync,
  writeFileSync,
} from "node:fs";
import path from "node:path";
import { pluginNameOf } from "./lib/plugin-name.mjs";
import { listSkills } from "./lib/skills.mjs";

const connector = {
  mcpServers: {
    scenario: { type: "http", url: "https://mcp.scenario.com/mcp" },
  },
};
const json = (value) => `${JSON.stringify(value, null, 2)}\n`;

function addSkill(files, skill) {
  const root = `skills/${skill.name}`;
  function walk(dir, dest) {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const source = path.join(dir, entry.name);
      const target = `${dest}/${entry.name}`;
      if (target === `${root}/README.md`) continue;
      if (entry.isDirectory()) walk(source, target);
      else if (entry.isFile()) files.set(target, readFileSync(source));
      else throw new Error(`Unsupported plugin file: ${source}`);
    }
  }
  walk(skill.dir, root);
  if (!files.has(`${root}/SKILL.md`)) {
    throw new Error(`Missing ${root}/SKILL.md`);
  }
}

// An indented code block starts after a blank line and holds no links. Indented
// text under a list item is list content, so its links are still checked.
function withoutIndentedCode(markdown) {
  let blank = true;
  let code = false;
  let list = false;
  return markdown
    .split("\n")
    .map((line) => {
      if (/^[ \t]*\r?$/.test(line)) {
        blank = true;
        return line;
      }
      const indented = /^(?: {4}| {0,3}\t)/.test(line);
      if (/^ {0,3}(?:[-*+]|\d{1,9}[.)])[ \t]/.test(line)) list = true;
      else if (blank && !/^[ \t]/.test(line)) list = false;
      code = indented && !list && (blank || code);
      blank = false;
      return code ? "" : line;
    })
    .join("\n");
}

// Inline links and images share a destination syntax. Reference links store
// their destination in a separate [label]: definition. Escape pairs (\\ and
// \`) are consumed before a backtick can open a code span, so an escaped
// backtick stays literal text. A span opens and closes on backtick runs of
// the same length; shorter or longer runs inside it are plain content, and it
// cannot span a blank line, which ends the paragraph. A
// fenced block keeps its whole opening run and closes on a run of its fence
// character at least as long; an unclosed block runs to the end of input.
// A line with more backticks after a backtick run is inline code, not a fence.
function* destinations(markdown) {
  const unfenced = markdown.replace(
    /^ {0,3}((`|~)\2{2,})(?!\2|(?<=`)[^\n]*`).*?(?:^ {0,3}\1\2*[ \t]*\r?$|(?![\s\S]))/gms,
    "",
  );
  const prose = withoutIndentedCode(unfenced).replace(
    /\\[\\`]|(`+)(?:(?:(?!\r?\n[ \t]*\r?\n)[\s\S])*?(?<!`)\1(?!`))?/g,
    (match, ticks) => (ticks && match.length > ticks.length ? "" : match),
  );
  const links =
    /(?:\]\(|^ {0,3}\[[^\]\n]+\]:)\s*(?:<([^>\n]+)>|((?:\\.|[^\s()\\]|\([^()\s]*\))+))/gm;
  for (const match of prose.matchAll(links)) {
    yield (match[1] ?? match[2]).replace(/\\([()])/g, "$1");
  }
}

function checkLinks(name, files) {
  for (const [file, data] of files) {
    if (!/\.(?:md|mdx|markdown|mdown)$/i.test(file)) continue;
    for (const link of destinations(data.toString())) {
      if (/^(?:https?:|mailto:|data:|#|\?)/i.test(link)) continue;
      const target = decodeURIComponent(link.split(/[?#]/, 1)[0]);
      const resolved = path.posix.join(path.posix.dirname(file), target);
      if (
        path.win32.isAbsolute(target) ||
        /^file:/i.test(target) ||
        resolved.startsWith("../") ||
        !files.has(resolved)
      ) {
        throw new Error(`${name}/${file}: invalid plugin link "${link}"`);
      }
    }
  }
}

function planPlugins() {
  const { groupings } = JSON.parse(readFileSync("skills.sh.json", "utf8"));
  const version = readFileSync("version.txt", "utf8").trim();
  const skills = new Map(listSkills().map((skill) => [skill.name, skill]));
  if (skills.get("scenario")?.expert !== false) {
    throw new Error("Missing core skill scenario");
  }
  const plans = new Map();
  for (const { title, description, skills: members } of groupings) {
    const group = members.map((member) => {
      const skill = skills.get(member);
      if (!skill) throw new Error(`${title}: unknown skill ${member}`);
      return skill;
    });
    if (group.some((skill) => skill.expert)) {
      if (group.every((skill) => skill.expert)) continue;
      throw new Error(`${title}: mixes core and expert skills`);
    }
    const slug = pluginNameOf(title);
    const name = `scenario-${slug}`;
    if (!slug || plans.has(name)) {
      throw new Error(`Invalid plugin name: ${name}`);
    }
    const files = new Map([
      [".claude-plugin/plugin.json", json({ name, version, description })],
      [".mcp.json", json(connector)],
    ]);
    for (const skill of new Set([skills.get("scenario"), ...group])) {
      addSkill(files, skill);
    }
    checkLinks(name, files);
    plans.set(name, files);
  }
  return plans;
}

function build(plans) {
  const output = path.resolve("dist/plugins");
  mkdirSync(output, { recursive: true });
  const stage = mkdtempSync(path.join(output, ".build-"));
  try {
    for (const [name, files] of plans) {
      const entries = [];
      for (const [file, data] of files) {
        const entry = `${name}/${file}`;
        const dest = path.join(stage, entry);
        mkdirSync(path.dirname(dest), { recursive: true });
        writeFileSync(dest, data);
        chmodSync(dest, 0o644);
        // Fixed UTC timestamps, sorted files and no extra ZIP metadata.
        utimesSync(dest, 946684800, 946684800);
        entries.push(entry);
      }
      const archive = `${name}.zip`;
      execFileSync("zip", ["-qX", archive, ...entries.sort()], {
        cwd: stage,
        env: { ...process.env, TZ: "UTC", ZIPOPT: "" },
      });
      renameSync(path.join(stage, archive), path.join(output, archive));
    }
    // Drop archives from earlier builds whose grouping no longer exists.
    for (const entry of readdirSync(output, { withFileTypes: true })) {
      const name = entry.name.slice(0, -4);
      if (entry.isFile() && entry.name.endsWith(".zip") && !plans.has(name)) {
        rmSync(path.join(output, entry.name));
      }
    }
  } finally {
    rmSync(stage, { recursive: true, force: true });
  }
}

const plans = planPlugins();
const check = process.argv.includes("--check");
if (!check) build(plans);
console.log(`${check ? "Checked" : "Built"} ${plans.size} core plugins`);
