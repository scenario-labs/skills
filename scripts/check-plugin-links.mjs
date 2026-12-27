#!/usr/bin/env node
// Checks that every plugin of .claude-plugin/marketplace.json stands alone: a
// local Markdown link or image in one of its skills must resolve inside a skill
// of the same plugin. Someone who picks one group in the `npx skills add`
// picker gets only that group's skills, so a link to any other skill breaks.
// A skill's own README.md is skipped: it is for maintainers and may link out.
import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { parsers } from "prettier/plugins/markdown";

const MANIFEST_PATH = ".claude-plugin/marketplace.json";

// Folders count as targets: the expert skills link `scripts/`.
function targetsOf(skills) {
  const targets = new Set();
  for (const skill of skills) {
    const root = path.posix.normalize(skill);
    targets.add(root);
    for (const entry of readdirSync(root, {
      recursive: true,
      withFileTypes: true,
    })) {
      const target = path
        .join(entry.parentPath, entry.name)
        .split(path.sep)
        .join("/");
      if (target !== `${root}/README.md`) targets.add(target);
    }
  }
  return targets;
}

// Every `](target)`, `]: target` and `<file:...>` in the raw text, code samples
// included. Any other autolink needs a web or mail scheme, so it is not local.
// Prettier's parser takes about 20 ms a file, so only a file where one of these
// does not resolve is parsed, to tell a broken link from a code sample.
const candidates = /\](?:\(|:)\s*(?:<([^>\n]*)>|([^\s)]+))|<(file:[^>\s]*)>/gi;

function* destinations(markdown) {
  const nodes = [parsers.markdown.parse(markdown, {})];
  for (const node of nodes) {
    if (["link", "image", "definition"].includes(node.type)) yield node.url;
    nodes.push(...(node.children ?? []));
  }
}

function resolves(targets, file, link) {
  if (/^(?:https?:|mailto:|data:|#|\?)/i.test(link)) return true;
  let target;
  try {
    target = decodeURIComponent(link.split(/[?#]/, 1)[0]);
  } catch {
    return false;
  }
  if (path.win32.isAbsolute(target) || /^file:/i.test(target)) return false;
  const resolved = path.posix.join(path.posix.dirname(file), target);
  return targets.has(resolved.replace(/\/$/, ""));
}

const { plugins } = JSON.parse(readFileSync(MANIFEST_PATH, "utf8"));
const problems = [];
for (const { name, skills } of plugins) {
  const targets = targetsOf(skills);
  for (const file of targets) {
    if (!/\.(?:md|mdx|markdown|mdown)$/i.test(file)) continue;
    const markdown = readFileSync(file, "utf8");
    const suspect = [...markdown.matchAll(candidates)].some(
      (match) => !resolves(targets, file, match[1] ?? match[2] ?? match[3]),
    );
    if (!suspect) continue;
    for (const link of destinations(markdown)) {
      if (!resolves(targets, file, link)) {
        problems.push(`${name}: ${file}: broken link "${link}"`);
      }
    }
  }
}
if (problems.length > 0) {
  console.error(
    "Every local link in a skill must resolve inside its own plugin (one skills.sh.json grouping, plus `scenario` for a core one). Found:",
  );
  for (const problem of problems) console.error(`  ${problem}`);
  process.exit(1);
}
console.log(`Links resolve inside each of the ${plugins.length} plugins`);
