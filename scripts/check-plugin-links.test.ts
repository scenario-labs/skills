import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "vitest";

const script = join(import.meta.dirname, "check-plugin-links.mjs");

function fixture(t) {
  const cwd = mkdtempSync(join(tmpdir(), "scenario-plugins-"));
  t.onTestFinished(() => rmSync(cwd, { recursive: true, force: true }));
  function write(file, content) {
    mkdirSync(dirname(join(cwd, file)), { recursive: true });
    writeFileSync(join(cwd, file), content);
  }
  const plugins = [
    {
      name: "01-pets",
      skills: ["./skills/create", "./skills/update", "./skills/scenario"],
    },
    { name: "02-expert", skills: ["./skills/dcc/tools/local"] },
  ];
  write(".claude-plugin/marketplace.json", JSON.stringify({ plugins }));
  write("skills/scenario/SKILL.md", "Setup");
  write("skills/scenario/README.md", "[notes](missing.md)");
  write(
    "skills/dcc/tools/local/SKILL.md",
    "[kit](scripts/kit/) [all](scripts)",
  );
  write("skills/dcc/tools/local/scripts/kit/run.py", "print(1)");
  write("skills/create/SKILL.md", "[setup](../scenario/SKILL.md#setup)");
  write("skills/create/scripts/build.py", "print(1)");
  write("skills/update/SKILL.md", "[build](../create/scripts/build.py)");
  const run = () =>
    execFileSync(process.execPath, [script], { cwd, stdio: "pipe" });
  return { write, run };
}

test("accepts links to files and folders of the same plugin", (t) => {
  fixture(t).run();
});

test("rejects a link to a skill of another plugin, naming the plugin", (t) => {
  const { write, run } = fixture(t);
  write(
    "skills/dcc/tools/local/SKILL.md",
    "[setup](../../../scenario/SKILL.md)",
  );
  assert.throws(
    run,
    /02-expert: skills\/dcc\/tools\/local\/SKILL.md: broken link/,
  );
});

test("reports every broken link in one run", (t) => {
  const { write, run } = fixture(t);
  write("skills/create/SKILL.md", "[a](a.md)");
  write("skills/update/SKILL.md", "[b](b.md) [c](%zz)");
  assert.throws(run, (error) => {
    assert.equal(String(error.stderr).match(/broken link/g).length, 3);
    return true;
  });
});

test("rejects broken links in nested Markdown", (t) => {
  const { write, run } = fixture(t);
  for (const link of [
    "![image](missing.png)",
    "[notes](../../scenario/README.md)",
    "[outside](../../../../version.txt)",
    "[absolute](/skills/scenario/SKILL.md)",
    "[example][ref]\n\n[ref]: missing.md",
    "<file:///missing.md>",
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
    assert.throws(run, /example.md: broken link/);
  }
});

test("skips links inside a code span after an escaped backslash", (t) => {
  const { write, run } = fixture(t);
  write("skills/update/references/example.md", "\\\\`[code](missing.md)`");
  run();
  write("skills/update/references/example.md", "`<file:///missing.md>`");
  run();
});

test("skips links in a code span holding a shorter backtick run", (t) => {
  const { write, run } = fixture(t);
  write("skills/update/references/example.md", "``\\`[x](missing.md)``");
  run();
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
    run();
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
    run();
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
    assert.throws(run, /broken link/);
  }
});
