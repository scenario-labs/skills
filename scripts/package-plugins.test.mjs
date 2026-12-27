import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import {
  existsSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";

const script = join(import.meta.dirname, "package-plugins.mjs");

function fixture(t) {
  const cwd = mkdtempSync(join(tmpdir(), "scenario-plugins-"));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  function write(file, content) {
    mkdirSync(dirname(join(cwd, file)), { recursive: true });
    writeFileSync(join(cwd, file), content);
  }
  const groupings = [
    { title: "Getting started", skills: ["scenario"] },
    { title: "Pet & Art", skills: ["create", "update"] },
    { title: "Expert", skills: ["local"] },
  ];
  write("skills.sh.json", JSON.stringify({ groupings }));
  write("version.txt", "1.2.3\n");
  write("skills/scenario/SKILL.md", "Setup");
  write("skills/scenario/README.md", "[notes](missing.md)");
  write("skills/dcc/tools/local/SKILL.md", "Local only");
  write("skills/create/SKILL.md", "[setup](../scenario/SKILL.md#setup)");
  write("skills/create/scripts/build.py", "print(1)");
  write("skills/update/SKILL.md", "[build](../create/scripts/build.py)");
  const run = (...args) =>
    execFileSync(process.execPath, [script, ...args], { cwd, stdio: "pipe" });
  return { cwd, write, run };
}

test("builds one reproducible, self-contained ZIP per core grouping", (t) => {
  const { cwd, run } = fixture(t);
  run();
  const output = join(cwd, "dist/plugins");
  assert.deepEqual(readdirSync(output).sort(), [
    "scenario-getting-started.zip",
    "scenario-pet-art.zip",
  ]);
  const name = "scenario-pet-art";
  const archive = join(output, `${name}.zip`);
  const unzip = (...args) => execFileSync("unzip", args, { encoding: "utf8" });
  const read = (file) => JSON.parse(unzip("-p", archive, `${name}/${file}`));
  assert.deepEqual(read(".claude-plugin/plugin.json"), {
    name,
    version: "1.2.3",
  });
  assert.deepEqual(read(".mcp.json").mcpServers.scenario, {
    type: "http",
    url: "https://mcp.scenario.com/mcp",
  });
  assert.deepEqual(unzip("-Z1", archive).trim().split("\n"), [
    `${name}/.claude-plugin/plugin.json`,
    `${name}/.mcp.json`,
    `${name}/skills/create/SKILL.md`,
    `${name}/skills/create/scripts/build.py`,
    `${name}/skills/scenario/SKILL.md`,
    `${name}/skills/update/SKILL.md`,
  ]);
  const first = readFileSync(archive);
  run();
  assert.deepEqual(readFileSync(archive), first);
});

test("rebuild removes archives for groupings that no longer exist", (t) => {
  const { cwd, write, run } = fixture(t);
  run();
  const groupings = [
    { title: "Getting started", skills: ["scenario"] },
    { title: "Pets", skills: ["create", "update"] },
  ];
  write("skills.sh.json", JSON.stringify({ groupings }));
  run();
  assert.deepEqual(readdirSync(join(cwd, "dist/plugins")).sort(), [
    "scenario-getting-started.zip",
    "scenario-pets.zip",
  ]);
});

test("--check validates without creating dist", (t) => {
  const { cwd, run } = fixture(t);
  run("--check");
  assert.ok(!existsSync(join(cwd, "dist")));
});

test("rejects broken links in nested Markdown before any output", (t) => {
  const { cwd, write, run } = fixture(t);
  for (const link of [
    "![image](missing.png)",
    "[notes](../../scenario/README.md)",
    "[outside](../../../../version.txt)",
    "[absolute](/skills/scenario/SKILL.md)",
    "[example][ref]\n\n[ref]: missing.md",
    "\\` [escaped](missing.md) `",
    "\\```[x](missing.md)`",
    "```\ncode\n````\n[prose](missing.md)\n```",
    "~~~\ncode\n~~~~\n[prose](missing.md)\n~~~",
    "``\\`\n\n[x](missing.md)\n\n``",
    "``\\`\r\n\r\n[x](missing.md)\r\n\r\n``",
    "````\ncode\n````\n[prose](missing.md)",
    "````\ncode\n`````\n[prose](missing.md)",
    "```\r\ncode\r\n```\r\n[prose](missing.md)",
    "```code```\n[prose](missing.md)",
  ]) {
    write("skills/update/references/example.md", link);
    assert.throws(() => run(), /example.md: invalid plugin link/);
    assert.throws(() => run("--check"), /invalid plugin link/);
    assert.ok(!existsSync(join(cwd, "dist")));
  }
});

test("skips links inside a code span after an escaped backslash", (t) => {
  const { write, run } = fixture(t);
  write("skills/update/references/example.md", "\\\\`[code](missing.md)`");
  run("--check");
});

test("skips links in a code span holding a shorter backtick run", (t) => {
  const { write, run } = fixture(t);
  write("skills/update/references/example.md", "``\\`[x](missing.md)``");
  run("--check");
});

test("skips links in a fenced block closed by a longer run", (t) => {
  const { write, run } = fixture(t);
  for (const block of [
    "```\n[x](missing.md)\n````",
    "~~~\n[x](missing.md)\n~~~~~",
    "````\n```\n[x](missing.md)",
    "```\n[x](missing.md)",
    "````\n```\n[x](missing.md)\n````",
    "```\r\n[x](missing.md)\r\n```\r\n",
  ]) {
    write("skills/update/references/example.md", block);
    run("--check");
  }
});

test("skips links in an indented code block", (t) => {
  const { write, run } = fixture(t);
  for (const block of [
    "    [x](missing.md)",
    "Example:\n\n    [x](missing.md)\n\n    [y](missing.md)\n\nDone.",
    "Example:\n\n\t[x](missing.md)",
    "Example:\r\n\r\n    [x](missing.md)\r\n",
  ]) {
    write("skills/update/references/example.md", block);
    run("--check");
  }
});

test("checks indented links that are not code", (t) => {
  const { write, run } = fixture(t);
  for (const text of [
    "A paragraph\n    [x](missing.md)",
    "- item\n\n    [x](missing.md)",
    "    code\n\n[x](missing.md)",
    "    code\n[x](missing.md)",
  ]) {
    write("skills/update/references/example.md", text);
    assert.throws(() => run("--check"), /invalid plugin link/);
  }
});

test("rejects unknown skills, mixed groups and missing scenario", (t) => {
  const { cwd, write, run } = fixture(t);
  function configure(skills) {
    const groupings = [{ title: "Test", skills }];
    write("skills.sh.json", JSON.stringify({ groupings }));
  }
  configure(["local", "unknown"]);
  assert.throws(() => run("--check"), /unknown skill/);
  configure(["local", "create"]);
  assert.throws(() => run("--check"), /mixes core and expert/);
  configure(["create"]);
  rmSync(join(cwd, "skills/scenario"), { recursive: true });
  assert.throws(() => run("--check"), /Missing core skill scenario/);
});
