#!/usr/bin/env node
// House style checks, shared by CI and the pre-commit hook: `pnpm style`.
// Every file is read once and every rule runs in this process. The shell
// version started several processes per skill and took 20 seconds.
import { execFileSync } from "node:child_process";
import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { listSkills } from "./lib/skills.mjs";

process.chdir(path.join(path.dirname(fileURLToPath(import.meta.url)), ".."));

let failed = false;
const print = (...lines) => {
  for (const line of lines) process.stdout.write(`${line}\n`);
};
const fail = (...lines) => {
  print(...lines);
  failed = true;
};

const contents = new Map();
function read(file) {
  if (!contents.has(file)) contents.set(file, readFileSync(file, "utf8"));
  return contents.get(file);
}

const byName = (a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);

// The files under a path, or the path itself when it is a file. Symlinks are
// skipped, as `grep -r` does. A missing path throws.
function filesUnder(target) {
  if (!statSync(target).isDirectory()) return [target];
  const files = [];
  const walk = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true }).sort(
      byName,
    )) {
      const file = `${dir}/${entry.name}`;
      if (entry.isDirectory()) walk(file);
      else if (entry.isFile()) files.push(file);
    }
  };
  walk(target);
  return files;
}

const isMarkdown = (file) => file.endsWith(".md");

// [{ file, line, text }] for every line `pattern` matches. A path that cannot
// be read fails the check, so a renamed folder never passes as "no match".
// `needle`, a string every match holds, spares splitting most files.
function search(targets, pattern, { only = () => true, needle } = {}) {
  const hits = [];
  for (const target of targets) {
    try {
      for (const file of filesUnder(target)) {
        if (!only(file)) continue;
        const text = read(file);
        if (needle && !text.includes(needle)) continue;
        for (const [index, line] of text.split("\n").entries()) {
          if (pattern.test(line))
            hits.push({ file, line: index + 1, text: line });
        }
      }
    } catch (error) {
      fail(`check-style: cannot read ${target} (${error.message})`);
    }
  }
  return hits;
}

const located = (hit) => `  ${hit.file}:${hit.line}:${hit.text}`;

// Prose rewraps, so a phrase is matched with every run of whitespace folded.
const folded = (text) => text.replace(/[ \t\n\v\f\r]+/g, " ");
const NOT_SERVED = "`skill_get` cannot fetch";

// A skill name standing alone, not the start or end of a longer one.
const named = (names) =>
  new RegExp(`(?<![a-z0-9-])(?:${names.join("|")})(?![a-z0-9-])`, "g");

// Every skill, core and expert tools alike, with its SKILL.md.
const skills = [];
for (const skill of listSkills()) {
  const file = `${skill.dir}/SKILL.md`;
  try {
    skills.push({ ...skill, file, text: read(file) });
  } catch (error) {
    fail(`${file}: cannot be read (${error.code ?? error.message})`);
  }
}

// CODE_OF_CONDUCT.md is excluded on purpose: it is the published Contributor
// Covenant text kept byte-identical to its source, like the vendored dev skills.
// tests/ is searched for the evidence READMEs that skills link as review records.
// Each hit names the offending character: a raw line that begins with a "- "
// list bullet reads like the bullet was the match, which is how a real em dash
// on a bulleted line got misdiagnosed as a false positive.
const EM_DASH = String.fromCodePoint(0x2014);
const emDashes = search(
  [
    "skills",
    "README.md",
    "INSTALL.md",
    "AGENTS.md",
    "REVIEW.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "SUPPORT.md",
    "docs",
    "tests",
    ".github",
    ".claude/commands",
    ".claude/agents",
  ],
  new RegExp(EM_DASH),
  { only: isMarkdown, needle: EM_DASH },
);
if (emDashes.length > 0) {
  fail(
    'Em dashes are forbidden (house style). Each hit below is path:line:column (column counts from 1) with the offending em dash (U+2014) wrapped in >>> <<<; a leading "- " list bullet is an ASCII hyphen, never the match.',
    ...emDashes.map(
      ({ file, line, text }) =>
        `  ${file}:${line}:${[...text.slice(0, text.indexOf(EM_DASH))].length + 1}: ${text.replaceAll(EM_DASH, `>>>${EM_DASH}<<<`)}`,
    ),
  );
}

// MCP is the surface a skill teaches (AGENTS.md, "Authoring contract"), so skill
// documentation should not hand an agent the official SDK in place of a tool it
// could call itself. Scripts are free to use the SDK, so a hit here is a notice
// for review to weigh and never a failure: it asks whether the mention describes
// a script or teaches the agent's own route. The pattern is case insensitive, so
// it already covers the SCENARIO_SDK_API_KEY and _SECRET environment variables.
const sdkMentions = search(["skills"], /scenario[-_]sdk/i, {
  only: isMarkdown,
});
if (sdkMentions.length > 0) {
  print(
    'Notice (not a failure): skill documentation mentions the Scenario SDK. Confirm it describes a script rather than the route an agent takes at runtime, per AGENTS.md "Authoring contract". Mentions found:',
    ...sdkMentions.map(located),
  );
}

// An installed skill must not tell an agent to install this repository: an
// unversioned installer resolves a mutable package and revision, and scanners
// read it as an untrusted source. Siblings load through skill_get instead.
// Family READMEs sit outside every skill folder, so no install ships them.
const installs = search(
  ["skills"],
  /skills(?:@[^ ]*)? add +scenario-labs\/skills/,
  {
    only: (file) =>
      !/^skills\/(?:dcc|game-engines)\/[^/]+\/README\.md$/.test(file),
    needle: "scenario-labs/skills",
  },
);
if (installs.length > 0) {
  fail(
    'Skill files must not carry an install command for this repository; point to skill_get or ask the user, per AGENTS.md "Scope and surface". Found:',
    ...installs.map(located),
  );
}

// skill_get serves core skills only, so the sibling-install sentence sends an
// agent missing an expert tool to a "No skill named" dead end. A core skill
// naming one must also say skill_get cannot fetch it.
const expertNames = skills.filter((s) => s.expert).map((s) => s.name);
const unnoted = [];
if (expertNames.length > 0) {
  const pattern = named(expertNames);
  for (const { file, text } of skills.filter((skill) => !skill.expert)) {
    const names = [...new Set(text.match(pattern))].sort();
    if (names.length > 0 && !folded(text).includes(NOT_SERVED)) {
      unnoted.push(`  ${file}: names ${names.join(" ")}`);
    }
  }
}
if (unnoted.length > 0) {
  fail(
    'A core skill naming an expert tool must say it installs locally, so `skill_get` cannot fetch it, per AGENTS.md "Scope and surface". Found:',
    ...unnoted,
  );
}

// A skill that depends entirely on a Scenario plugin lives in that plugin's
// repository, so neither this repository nor skill_get serves it.
const PLUGIN_SKILLS = {
  "scenario-blender": "https://github.com/scenario-labs/blender-plugin",
  "scenario-photoshop": "https://github.com/scenario-labs/photoshop-plugin",
  "scenario-after-effects":
    "https://github.com/scenario-labs/after-effects-plugin",
  "scenario-godot": "https://github.com/scenario-labs/godot-plugin",
};
// Every markdown file a skill ships is read, not SKILL.md alone: an agent can
// meet the name in a reference. A plugin's MCP server can share its skill's
// name (scenario-blender does) and no pattern tells them apart, so a file
// naming either carries the note. A skill's README.md is maintainer notes.
const shipped = skills.map((skill) => ({
  ...skill,
  markdown: filesUnder(skill.dir).filter(
    (file) => isMarkdown(file) && path.basename(file) !== "README.md",
  ),
}));
const misplaced = [];
for (const [name, repository] of Object.entries(PLUGIN_SKILLS)) {
  const pattern = named([name]);
  for (const skill of shipped) {
    if (skill.name === name) {
      misplaced.push(
        `  ${skill.dir}: ${name} lives in ${repository}; delete the folder, or drop the name from PLUGIN_SKILLS in scripts/check-style.mjs`,
      );
      continue;
    }
    for (const file of skill.markdown) {
      const text = read(file);
      if (text.search(pattern) === -1) continue;
      if (text.includes(repository) && folded(text).includes(NOT_SERVED)) {
        continue;
      }
      misplaced.push(`  ${file}: names ${name}; link ${repository}`);
    }
  }
}
if (misplaced.length > 0) {
  fail(
    'A skill file naming a skill from a plugin repository must say where it installs from, so `skill_get` cannot fetch it, per AGENTS.md "Scope and surface". Found:',
    ...misplaced,
  );
}

// 1000-word target, 2500-word hard cap; AGENTS.md "Authoring contract" carries
// the why. The notice exists because two PRs that each pass can break main
// together: #320 and #321 took skills/scenario/SKILL.md to 2548 words.
// The caps live in scripts/lib/skill-size.mjs, which the CI size report reads
// too. A missing module or a cap that is not a positive integer fails the
// check: a bad cap would make every comparison pass.
let size;
try {
  size = await import("./lib/skill-size.mjs");
  const { WORD_CAP, WORD_NOTICE, DESCRIPTION_CAP } = size;
  const caps = [
    WORD_CAP,
    WORD_NOTICE,
    DESCRIPTION_CAP?.core,
    DESCRIPTION_CAP?.expert,
  ];
  if (
    !caps.every((cap) => Number.isSafeInteger(cap) && cap > 0) ||
    WORD_NOTICE >= WORD_CAP
  ) {
    throw new Error("not a positive integer");
  }
} catch {
  print("check-style: cannot read valid caps from scripts/lib/skill-size.mjs");
  process.exit(1);
}
const { WORD_CAP, WORD_NOTICE, DESCRIPTION_CAP, bodyOf, countWords } = size;

const nearCap = [];
for (const { file, text } of skills) {
  // Prettier single-quotes a description that itself holds double quotes.
  if (!/^description: ["']?Use when/m.test(text)) {
    fail(`${file}: description must start with "Use when"`);
  }
  const words = countWords(bodyOf(text));
  if (words > WORD_CAP) {
    fail(`${file}: body is ${words} words, over the ${WORD_CAP}-word hard cap`);
  } else if (words >= WORD_NOTICE) {
    nearCap.push(`  ${file}: ${words} words`);
  }
}
if (nearCap.length > 0) {
  print(
    `Notice (not a failure): a skill body is within ${WORD_CAP - WORD_NOTICE} words of the ${WORD_CAP}-word cap. Two changes that each pass can still break main together, so trim before adding, per AGENTS.md "Frontmatter and budget". Bodies found:`,
    ...nearCap,
  );
}

// The frontmatter contract, AGENTS.md "Frontmatter and budget": name,
// description, and license: MIT, nothing else, and a description under 500
// characters without angle brackets, which claude.ai strips as XML tags. Expert
// tools follow the spec's 1024 (docs/expert-tools.md). skills-ref checks only
// 1024, for every skill. Lengths count code points, as
// scripts/check-groupings.mjs does.
const FRONTMATTER_KEYS = ["name", "description", "license"];
function frontmatterProblems({ file, text, expert }, parse) {
  const block = text.match(/^---\n([\s\S]*?)\n---(?:\n|$)/);
  let frontmatter;
  try {
    frontmatter = block ? parse(block[1]) : null;
  } catch (error) {
    return [
      `${file}: frontmatter is not valid YAML (${error.message.split("\n")[0]})`,
    ];
  }
  if (
    frontmatter === null ||
    typeof frontmatter !== "object" ||
    Array.isArray(frontmatter)
  ) {
    return [`${file}: no frontmatter mapping between --- lines`];
  }
  const problems = Object.keys(frontmatter)
    .filter((key) => !FRONTMATTER_KEYS.includes(key))
    .map(
      (key) =>
        `${file}: frontmatter key "${key}"; only ${FRONTMATTER_KEYS.join(", ")} are allowed`,
    );
  if (frontmatter.license !== "MIT") {
    problems.push(`${file}: frontmatter needs license: MIT`);
  }
  const { description } = frontmatter;
  if (typeof description !== "string") {
    problems.push(`${file}: frontmatter needs a description string`);
    return problems;
  }
  if (/[<>]/.test(description)) {
    problems.push(`${file}: description holds < or >, which claude.ai strips`);
  }
  const length = [...description].length;
  if (expert && length > DESCRIPTION_CAP.expert) {
    problems.push(
      `${file}: description is ${length} characters, over the spec's ${DESCRIPTION_CAP.expert}`,
    );
  } else if (!expert && length > DESCRIPTION_CAP.core) {
    problems.push(
      `${file}: description is ${length} characters; a core skill's stays under ${DESCRIPTION_CAP.core + 1}`,
    );
  }
  return problems;
}
let frontmatter;
try {
  const { parse } = await import("yaml");
  frontmatter = skills.flatMap((skill) => frontmatterProblems(skill, parse));
} catch (error) {
  frontmatter = [error.message];
}
if (frontmatter.length > 0) {
  fail(
    'Frontmatter holds name, description, and license: MIT only, and a description under 500 characters (1024 for expert tools), per AGENTS.md "Frontmatter and budget". Found:',
    ...frontmatter.map((problem) => `  ${problem}`),
  );
}

// Codex reads 32 KiB of AGENTS.md by default and silently drops the rest; an
// untrusted checkout ignores the .codex/config.toml that could raise it.
// The notice gives warning while a change still fits, before the cap fails one.
const AGENTS_LIMIT = 32768;
const AGENTS_NOTICE = 30720;
// A missing AGENTS.md already failed the em-dash search.
const agentsBytes = statSync("AGENTS.md", { throwIfNoEntry: false })?.size ?? 0;
if (agentsBytes > AGENTS_LIMIT) {
  fail(
    `AGENTS.md is ${agentsBytes} bytes, over the ${AGENTS_LIMIT} Codex reads by default. Move content only some tasks need into docs/, behind a pointer, per AGENTS.md "Conventions".`,
  );
} else if (agentsBytes > AGENTS_NOTICE) {
  print(
    `Notice (not a failure): AGENTS.md is ${agentsBytes} bytes, past the ${AGENTS_NOTICE}-byte early warning; the check fails past ${AGENTS_LIMIT}. Move content only some tasks need into docs/, behind a pointer, per AGENTS.md "Conventions".`,
  );
}

// Context fan-out: a skill plus the siblings it names in backticks, weighed
// against the token pool Claude Code re-attaches skills from after compaction.
// AGENTS.md "Authoring contract" carries the why. A notice and never a failure,
// because the total moves when a skill nobody touched grows.
const REATTACH_POOL = 25000;
const REATTACH_PER_SKILL = 5000;
const FANOUT_NOTICE = 20000;
const bodies = new Map();
for (const { name, text } of skills) {
  const body = `${bodyOf(text).trimEnd()}\n`;
  const tokens = Math.floor(Buffer.byteLength(body) / 4);
  bodies.set(name, { body, tokens: Math.min(tokens, REATTACH_PER_SKILL) });
}
const fanouts = [];
for (const [name, { body, tokens }] of bodies) {
  // A name that is not a skill is a model id, or ordinary prose.
  const siblings = new Set(
    [...body.matchAll(/`(scenario(?:-[a-z0-9]+)*)`/g)]
      .map((match) => match[1])
      .filter((sibling) => sibling !== name && bodies.has(sibling)),
  );
  let total = tokens;
  for (const sibling of siblings) total += bodies.get(sibling).tokens;
  if (total >= FANOUT_NOTICE) {
    fanouts.push(
      `  ${name}: with its ${siblings.size} named siblings, about ${total} tokens of the ${REATTACH_POOL}-token pool`,
    );
  }
}
if (fanouts.length > 0) {
  print(
    `Notice (not a failure): a skill's context fan-out is approaching the ${REATTACH_POOL}-token re-attach pool Claude Code shares across skills after compaction. Past it, the least recently invoked skills are dropped entirely. Trim the body, or drop a sibling reference the skill does not need.`,
    ...fanouts,
  );
}

// The rest reads staged skill markdown: CI stages nothing, so it only speaks in
// the pre-commit hook. The staged blob is read rather than the working tree, so
// line numbers match the diff. GIT_INDEX_FILE and friends are inherited on
// purpose: a path-limited commit stages into a temporary index.
const git = (args, options) =>
  execFileSync("git", args, {
    maxBuffer: 1024 ** 3,
    stdio: ["pipe", "pipe", "pipe"],
    ...options,
  });
// Renames are off so a moved file counts as added whole, and user settings
// that change the diff's format are overridden.
const DIFF = ["diff", "--cached", "--no-renames", "--diff-filter=ACMR"];
const STAGED = ["--", "skills/*.md"];

// [{ file, text, added }], `added` being the line numbers the change adds.
function stagedMarkdown() {
  let files;
  try {
    files = git([...DIFF, "--name-only", "-z", ...STAGED])
      .toString()
      .split("\0")
      .filter(Boolean);
  } catch {
    return []; // Not a git checkout, so nothing is staged.
  }
  if (files.length === 0) return [];

  // Sections come in the order --name-only lists the files, so no path is
  // parsed. Text the change adds or removes starts with + or -, so it never
  // reads as a header.
  const added = [];
  const diff = git([
    ...DIFF,
    "--unified=0",
    "--no-color",
    "--no-ext-diff",
    "--no-textconv",
    ...STAGED,
  ])
    .toString()
    .split("\n");
  for (const line of diff) {
    if (line.startsWith("diff --git ")) added.push(new Set());
    const hunk = line.match(/^@@ -\S+ \+(\d+)(?:,(\d+))? @@/);
    if (!hunk) continue;
    const start = Number(hunk[1]);
    const count = Number(hunk[2] ?? 1);
    for (let n = 0; n < count; n++) added.at(-1).add(start + n);
  }
  if (added.length !== files.length) {
    throw new Error("the staged diff does not match the staged files");
  }

  // One process for every blob: "<sha> blob <size>\n<content>\n" each.
  const blobs = git(["cat-file", "--batch"], {
    input: files.map((file) => `:${file}\n`).join(""),
  });
  let offset = 0;
  return files.map((file, index) => {
    const end = blobs.indexOf("\n", offset);
    const header = blobs.toString("utf8", offset, end);
    const size = Number(header.match(/^[0-9a-f]+ blob (\d+)$/)?.[1] ?? NaN);
    if (Number.isNaN(size)) throw new Error(`cannot read staged ${file}`);
    const text = blobs.toString("utf8", end + 1, end + 1 + size);
    offset = end + 1 + size + 1;
    return { file, text, added: added[index] };
  });
}

// Sentence-length table cells. AGENTS.md "Writing" carries the rule and why it
// is a notice scoped to staged files. A cell is measured rather than a row,
// because prettier pads every row to the widest cell.
const CELL_LIMIT = 200;
function longCells({ file, text }) {
  const hits = [];
  let fence = false;
  for (const [index, line] of text.split("\n").entries()) {
    if (/^ *```/.test(line)) {
      fence = !fence;
      continue;
    }
    if (fence || !/^ *\|/.test(line) || /^ *\| *:?-+/.test(line)) continue;
    // An escaped pipe is cell content, not a column boundary.
    const cells = line.replaceAll("\\|", "::").split("|").slice(1, -1);
    const length = cells
      .map((cell) => [...cell.replace(/^ +| +$/g, "")].length)
      .find((count) => count > CELL_LIMIT);
    if (length) hits.push(`  ${file}:${index + 1}: a ${length}-character cell`);
  }
  return hits;
}

// Words that add doubt or emphasis and no fact. Words that can carry a
// condition (usually, often, several, just, clearly) are left out: AGENTS.md
// asks authors to keep those. So is "literally": a model reads a prompt that way.
const WEASEL_WORDS =
  /(?<![\w-])(?<!\bthe )(?:very|really|quite|fairly|extremely|incredibly|highly|remarkably|surprisingly|somewhat|various|numerous|countless|arguably|perhaps|maybe|possibly|probably|presumably|seemingly|apparently|relatively|reasonably|basically|essentially|virtually|practically|simply|obviously|actually|significantly|substantially)(?![\w-])/gi;

// Long sentences, the word "workflow" and weasel words, per AGENTS.md
// "Writing". Only lines the staged change adds count: prettier rewraps a
// paragraph around a one-word fix, and old prose is not the author's to answer
// for.
const SENTENCE_LIMIT = 40;
function proseHits({ file, text, added }) {
  const sentences = [];
  const terms = [];
  const weasels = [];
  // The workflow skills are where the word means what it should.
  const checkTerm = !/^skills\/.*workflow.*\//.test(file);
  let start = 0;
  let words = 0;
  let touched = false;
  let afterEtc = false;
  let quoted = false;
  const finish = () => {
    if (words > SENTENCE_LIMIT && touched) {
      sentences.push(`  ${file}:${start}: a ${words}-word sentence`);
    }
    words = 0;
    touched = false;
    afterEtc = false;
  };
  const lines = text.split("\n");
  let front = lines[0] === "---";
  let fence = false;
  let inList = false;
  let indented = false;
  for (const [index, raw] of lines.entries()) {
    const number = index + 1;
    if (front) {
      if (index > 0 && raw === "---") front = false;
      continue;
    }
    if (/^ *(?:```|~~~)/.test(raw)) {
      finish();
      fence = !fence;
      continue;
    }
    if (fence) continue;
    const item = /^ *(?:[-*+]|[0-9]+[.)]) +/;
    const afterBlank = !lines[index - 1]?.trim();
    if (item.test(raw)) inList = true;
    else if (afterBlank && /^\S/.test(raw)) inList = false;
    // Four spaces after a blank line are code, except under a list item.
    indented =
      !inList && /^(?: {4}|\t)\s*\S/.test(raw) && (afterBlank || indented);
    if (indented) {
      finish();
      continue;
    }
    const isAdded = added.has(number);
    // A code span or a link target is never prose, and a span reads as one word.
    let line = raw
      .replace(/(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)/g, "code")
      .replace(/\]\([^)]*\)/g, "]");
    if (
      checkTerm &&
      isAdded &&
      /(?:^|[^a-z0-9_-])workflows?(?:[^a-z0-9_-]|$)/i.test(line)
    ) {
      terms.push(`  ${file}:${number}`);
    }
    const block = /^ *(?:$|#|\||<!--)/.test(raw);
    // Quoted text is someone else's wording or a sample prompt. A quote can
    // wrap onto the next line, never past its paragraph or list item.
    const blockquote = /^ *>/.test(raw);
    if (block || blockquote || item.test(raw)) quoted = false;
    let own = "";
    for (const [n, part] of line.split('"').entries()) {
      if (n > 0) quoted = !quoted;
      own += quoted ? '"' : part;
    }
    if (isAdded && !blockquote) {
      for (const [word] of own.matchAll(WEASEL_WORDS)) {
        weasels.push(`  ${file}:${number}: ${word}`);
      }
    }
    if (block) {
      quoted = false;
      finish();
      continue;
    }
    line = line.replace(/^ *> */, "");
    if (item.test(line)) {
      finish();
      line = line.replace(item, "");
    }
    for (const word of line.split(/[ \t]+/).filter(Boolean)) {
      // etc. ends a sentence only when the next word does not continue it.
      if (afterEtc && !/^[("*_]*[a-z]/.test(word)) finish();
      afterEtc = false;
      if (words === 0) start = number;
      words++;
      if (isAdded) touched = true;
      if (/^\(?etc\.[)"*_]*$/.test(word)) afterEtc = true;
      else if (
        /[.!?][)"*_]*$/.test(word) &&
        !/^\(?(?:e\.g|i\.e|vs|cf)\.$/.test(word)
      ) {
        finish();
      }
    }
  }
  finish();
  return { sentences, terms, weasels };
}

let staged = [];
try {
  staged = stagedMarkdown();
} catch (error) {
  fail(`check-style: cannot read the staged markdown (${error.message})`);
}
const cells = staged.flatMap(longCells);
if (cells.length > 0) {
  print(
    `Notice (not a failure): a table cell in staged skill markdown runs past ${CELL_LIMIT} characters. Tables never wrap, so rewrite the rows that need sentences as a list (- **term**: sentence), per AGENTS.md "Writing". Cells found:`,
    ...cells,
  );
}
const prose = staged.map(proseHits);
const sentences = prose.flatMap((hits) => hits.sentences);
if (sentences.length > 0) {
  print(
    `Notice (not a failure): staged skill markdown adds a sentence past ${SENTENCE_LIMIT} words. Split it, or make it a list, per AGENTS.md "Writing". Sentences found, by their first line:`,
    ...sentences,
  );
}
const terms = prose.flatMap((hits) => hits.terms);
if (terms.length > 0) {
  print(
    'Notice (not a failure): staged skill markdown adds "workflow" outside the workflow skills. The word names a Scenario workflow (`workflow_run`); for what a skill teaches, say steps or procedure, per AGENTS.md "Writing". Lines found:',
    ...terms,
  );
}
const weasels = prose.flatMap((hits) => hits.weasels);
if (weasels.length > 0) {
  print(
    'Notice (not a failure): staged skill markdown adds a weasel word. Drop it, or give the number or the condition it stands for, per AGENTS.md "Writing". Words found:',
    ...weasels,
  );
}

process.exitCode = failed ? 1 : 0;
