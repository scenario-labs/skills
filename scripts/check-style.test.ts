import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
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
const REFERENCE = "skills/scenario-demo/references/notes.md";
const NOTICE = "Notice (not a failure): a table cell";

// Under a git hook, GIT_DIR and friends would point every call at this repo.
const env = Object.fromEntries(
  Object.entries(process.env).filter(([key]) => !key.startsWith("GIT_")),
);

function repo(t, { modules = true } = {}) {
  const root = mkdtempSync(join(tmpdir(), "skills-style-"));
  t.onTestFinished(() => rmSync(root, { recursive: true, force: true }));
  // The frontmatter check imports `yaml` from the repository root.
  if (modules) {
    symlinkSync(join(scripts, "../node_modules"), join(root, "node_modules"));
  }
  for (const file of [
    "check-style.mjs",
    "lib/skill-size.mjs",
    "lib/skills.mjs",
  ]) {
    mkdirSync(dirname(join(root, "scripts", file)), { recursive: true });
    copyFileSync(join(scripts, file), join(root, "scripts", file));
  }
  // The em-dash rule greps these paths and fails when one is missing.
  for (const dir of [
    "docs",
    "tests",
    ".github",
    ".claude/commands",
    ".claude/agents",
  ]) {
    mkdirSync(join(root, dir), { recursive: true });
  }
  for (const file of [
    "README.md",
    "INSTALL.md",
    "AGENTS.md",
    "REVIEW.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "SUPPORT.md",
  ]) {
    writeFileSync(join(root, file), "");
  }
  const write = (file, text) => {
    mkdirSync(dirname(join(root, file)), { recursive: true });
    writeFileSync(join(root, file), text);
  };
  write(
    "skills/scenario-demo/SKILL.md",
    "---\nname: scenario-demo\ndescription: Use when testing.\nlicense: MIT\n---\n\nBody.\n",
  );
  const git = (...args) =>
    execFileSync(
      "git",
      ["-c", "user.name=test", "-c", "user.email=test@example.com", ...args],
      {
        cwd: root,
        env,
        stdio: "pipe",
      },
    );
  git("init", "-q");
  git("add", "-A");
  git("commit", "-q", "-m", "base");
  // Throws on a non-zero exit, so every passing test also proves the notice
  // never fails the check.
  const style = (extra = {}) =>
    execFileSync(process.execPath, [join(root, "scripts/check-style.mjs")], {
      cwd: root,
      env: { ...env, ...extra },
      encoding: "utf8",
      stdio: "pipe",
    });
  return { root, write, git, style };
}

const table = (...rows) =>
  ["| A | B |", "| --- | --- |", ...rows, ""].join("\n");
const cell = (length) => "x".repeat(length);

test("names a staged cell past 200 characters with its line", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `# Notes\n\n${table(`| ${cell(250)} | short |`)}`);
  git("add", REFERENCE);
  const out = style();
  assert.ok(out.includes(NOTICE), out);
  assert.ok(out.includes(`${REFERENCE}:5: a 250-character cell`), out);
});

test("stays quiet for a cell of exactly 200 characters", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, table(`| ${cell(200)} | short |`));
  git("add", REFERENCE);
  assert.ok(!style().includes(NOTICE));
});

test("stays quiet when the file is committed, not staged", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, table(`| ${cell(250)} | short |`));
  git("add", REFERENCE);
  git("commit", "-q", "-m", "table");
  assert.ok(!style().includes(NOTICE));
});

test("measures cells, not a row padded wide by many short cells", (t) => {
  const { write, git, style } = repo(t);
  const wide = `| ${Array(12).fill(cell(30)).join(" | ")} |`;
  write(REFERENCE, ["| h |", "| --- |", wide, ""].join("\n"));
  git("add", REFERENCE);
  assert.ok(wide.length > 200);
  assert.ok(!style().includes(NOTICE));
});

test("keeps an escaped pipe inside its cell", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, table(`| ${cell(120)} \\| ${cell(120)} | short |`));
  git("add", REFERENCE);
  assert.match(style(), /a 2\d\d-character cell/);
});

// The awk version counted bytes, so an accented cell read twice its length.
test("counts a cell's characters, not its bytes", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, table(`| ${"\u00e9".repeat(200)} | short |`));
  git("add", REFERENCE);
  assert.ok(!style().includes(NOTICE));
  write(REFERENCE, table(`| ${"\u00e9".repeat(201)} | short |`));
  git("add", REFERENCE);
  assert.match(style(), /a 201-character cell/);
});

test("reads the staged file, not a later edit", (t) => {
  const { root, write, git, style } = repo(t);
  write(REFERENCE, table(`| ${cell(250)} | short |`));
  git("add", REFERENCE);
  rmSync(join(root, REFERENCE));
  assert.ok(style().includes(`${REFERENCE}:3: a 250-character cell`));
});

// A diff's own headers can appear in the text it adds, and a user's git
// settings can change its format.
test("maps added lines across files, whatever they hold", (t) => {
  const { write, git, style } = repo(t);
  const other = "skills/scenario-demo/references/other file.md";
  write(REFERENCE, "Old.\n\nKept.\n");
  git("add", REFERENCE);
  git("commit", "-q", "-m", "notes");
  git("config", "color.ui", "always");
  git("config", "diff.noprefix", "true");
  write(
    REFERENCE,
    `++ b/x\n@@ -1 +1 @@\ndiff --git a/x b/x\n\nKept.\n\n${wrapped(41)}\n`,
  );
  write(other, `${wrapped(42)}\n`);
  git("add", "-A");
  const out = style();
  assert.ok(out.includes(`${REFERENCE}:7: a 41-word sentence`), out);
  assert.ok(out.includes(`${other}:1: a 42-word sentence`), out);
});

test("skips table rows inside fenced code", (t) => {
  const { write, git, style } = repo(t);
  write(
    REFERENCE,
    ["```text", `| ${cell(250)} | short |`, "```", ""].join("\n"),
  );
  git("add", REFERENCE);
  assert.ok(!style().includes(NOTICE));
});

test("only reads skill markdown", (t) => {
  const { write, git, style } = repo(t);
  write("docs/notes.md", table(`| ${cell(250)} | short |`));
  git("add", "docs/notes.md");
  assert.ok(!style().includes(NOTICE));
});

const SENTENCE =
  "Notice (not a failure): staged skill markdown adds a sentence";
const TERM = 'Notice (not a failure): staged skill markdown adds "workflow"';
const words = (count) =>
  Array.from({ length: count }, (_, i) => `w${i}`).join(" ");
// Prettier wraps prose, so a sentence usually spans lines.
const wrapped = (count) => {
  const all = words(count).split(" ");
  return `${all.slice(0, 20).join(" ")}\n${all.slice(20).join(" ")}.`;
};

test("names an added sentence past 40 words by its first line", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `# Notes\n\n${wrapped(41)}\n`);
  git("add", REFERENCE);
  const out = style();
  assert.ok(out.includes(SENTENCE), out);
  assert.ok(out.includes(`${REFERENCE}:3: a 41-word sentence`), out);
});

test("stays quiet for a sentence of exactly 40 words", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `${wrapped(40)}\n`);
  git("add", REFERENCE);
  assert.ok(!style().includes(SENTENCE));
});

test("ignores a long sentence on lines the change does not add", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `${wrapped(60)}\n`);
  git("add", REFERENCE);
  git("commit", "-q", "-m", "notes");
  write(REFERENCE, `${wrapped(60)}\n\nA short new line.\n`);
  git("add", REFERENCE);
  assert.ok(!style().includes(SENTENCE));
});

test("names a long sentence when one of its lines is added", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `${wrapped(60)}\n`);
  git("add", REFERENCE);
  git("commit", "-q", "-m", "notes");
  write(REFERENCE, `${wrapped(60).replace("w59", "changed")}\n`);
  git("add", REFERENCE);
  assert.ok(style().includes(`${REFERENCE}:1: a 60-word sentence`));
});

test("ends a sentence at each list item", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `- ${words(25)}\n- ${words(25)}\n1. ${words(25)}\n`);
  git("add", REFERENCE);
  assert.ok(!style().includes(SENTENCE));
});

test("reads e.g. as part of a sentence", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `${words(20)} e.g. ${words(20)}.\n`);
  git("add", REFERENCE);
  assert.ok(style().includes(`${REFERENCE}:1: a 41-word sentence`));
});

test("reads etc. before a lowercase word as part of a sentence", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `${words(20)} etc.)\n${words(20)}.\n`);
  git("add", REFERENCE);
  assert.ok(style().includes(`${REFERENCE}:1: a 41-word sentence`));
});

test("ends a sentence at etc. before a capital", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, `${words(30)} etc. Next ${words(30)}.\n`);
  git("add", REFERENCE);
  assert.ok(!style().includes(SENTENCE));
});

test("skips frontmatter, fenced code, and tables for sentences", (t) => {
  const { write, git, style } = repo(t);
  write(
    "skills/scenario-demo/SKILL.md",
    [
      "---",
      "name: scenario-demo",
      `description: Use when ${words(50)}.`,
      "license: MIT",
      "---",
      "",
      "```text",
      words(50),
      "```",
      "",
      `| ${words(50)} |`,
      "",
    ].join("\n"),
  );
  git("add", "-A");
  assert.ok(!style().includes(SENTENCE));
});

test("names an added workflow outside the workflow skills", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, "# Notes\n\nFollow this Workflow.\n\n## WORKFLOW\n");
  git("add", REFERENCE);
  const out = style();
  assert.ok(out.includes(TERM), out);
  assert.ok(out.includes(`  ${REFERENCE}:3\n  ${REFERENCE}:5\n`), out);
});

test("leaves workflow alone in the workflow skills", (t) => {
  const { write, git, style } = repo(t);
  const skill = "skills/scenario-workflows/SKILL.md";
  write(
    skill,
    "---\nname: scenario-workflows\ndescription: Use when testing.\nlicense: MIT\n---\n\nRun a workflow.\n",
  );
  git("add", skill);
  assert.ok(!style().includes(TERM));
});

test("ignores workflow in code, link targets, and skill names", (t) => {
  const { write, git, style } = repo(t);
  write(
    REFERENCE,
    [
      'Call `workflow_run`, or `search` with `target="workflows"`.',
      "Read [the docs](https://example.com/workflows).",
      "See scenario-workflows.",
      "```text",
      "workflow",
      "```",
      "",
    ].join("\n"),
  );
  git("add", REFERENCE);
  assert.ok(!style().includes(TERM));
});

const WEASEL =
  "Notice (not a failure): staged skill markdown adds a weasel word";

test("names an added weasel word with its line", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, "# Notes\n\nIt is Very slow.\n\n| a | probably fine |\n");
  git("add", REFERENCE);
  const out = style();
  assert.ok(out.includes(WEASEL), out);
  assert.ok(
    out.includes(`  ${REFERENCE}:3: Very\n  ${REFERENCE}:5: probably\n`),
    out,
  );
});

test("leaves a weasel word alone in quotes, code, and longer words", (t) => {
  const { write, git, style } = repo(t);
  write(
    REFERENCE,
    [
      'The prompt says "a very busy street,',
      'simply lit" and nothing else.',
      "",
      "Set `quite` there, in [the docs](https://example.com/very).",
      "",
      "Every relatively-placed item, at the very bottom.",
      "```text",
      "very",
      "```",
      "",
    ].join("\n"),
  );
  git("add", REFERENCE);
  assert.ok(!style().includes(WEASEL));
});

test("leaves a weasel word alone in blockquotes and every kind of code", (t) => {
  const { write, git, style } = repo(t);
  write(
    REFERENCE,
    [
      "> A very busy street,",
      "> simply lit.",
      "",
      "Use ``a very `small` value`` here.",
      "",
      "    very = 1",
      "    quite = 2",
      "",
      "- An item.",
      "",
      "    It is probably prose.",
      "",
      "It is really prose.",
      "",
    ].join("\n"),
  );
  git("add", REFERENCE);
  const out = style();
  assert.ok(
    out.includes(`:\n  ${REFERENCE}:11: probably\n  ${REFERENCE}:13: really\n`),
    out,
  );
});

test("an unclosed quote hides only its own paragraph", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, 'A 5" pipe, very long.\n\nIt is very long.\n');
  git("add", REFERENCE);
  const out = style();
  assert.ok(out.includes(`${WEASEL}`), out);
  assert.ok(out.includes(`${REFERENCE}:3: very`), out);
});

test("ignores a weasel word on lines the change does not add", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, "It is very slow.\n");
  git("add", REFERENCE);
  git("commit", "-q", "-m", "notes");
  write(REFERENCE, "It is very slow.\n\nA new line.\n");
  git("add", REFERENCE);
  assert.ok(!style().includes(WEASEL));
});

test("ignores workflow on lines the change does not add", (t) => {
  const { write, git, style } = repo(t);
  write(REFERENCE, "Follow this workflow.\n");
  git("add", REFERENCE);
  git("commit", "-q", "-m", "notes");
  write(REFERENCE, "Follow this workflow.\n\nA new line.\n");
  git("add", REFERENCE);
  assert.ok(!style().includes(TERM));
});

const AGENTS_CAP = "Codex reads by default";

test("fails when AGENTS.md passes 32 KiB", (t) => {
  const { write, style } = repo(t);
  write("AGENTS.md", "x".repeat(32769));
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes(`AGENTS.md is 32769 bytes`), error.stdout);
    assert.ok(error.stdout.includes(AGENTS_CAP), error.stdout);
    return true;
  });
});

test("accepts AGENTS.md of exactly 32 KiB", (t) => {
  const { write, style } = repo(t);
  write("AGENTS.md", "x".repeat(32768));
  assert.ok(!style().includes(AGENTS_CAP));
});

const AGENTS_NOTICE = "Notice (not a failure): AGENTS.md is";

test("notices AGENTS.md past 30 KiB without failing", (t) => {
  const { write, style } = repo(t);
  write("AGENTS.md", "x".repeat(30721));
  const out = style();
  assert.ok(out.includes(`${AGENTS_NOTICE} 30721 bytes`), out);
  assert.ok(!out.includes(AGENTS_CAP), out);
});

test("stays quiet for AGENTS.md of exactly 30 KiB", (t) => {
  const { write, style } = repo(t);
  write("AGENTS.md", "x".repeat(30720));
  assert.ok(!style().includes(AGENTS_NOTICE));
});

test("fails past 32 KiB without the early notice", (t) => {
  const { write, style } = repo(t);
  write("AGENTS.md", "x".repeat(32769));
  assert.throws(style, (error) => {
    assert.ok(!error.stdout.includes(AGENTS_NOTICE), error.stdout);
    return true;
  });
});

const SKILL = "skills/scenario-demo/SKILL.md";
const skill = (body) =>
  `---\nname: scenario-demo\ndescription: Use when testing.\nlicense: MIT\n---\n\n${body}\n`;
const WORD_CAP = "over the 2500-word hard cap";

test("accepts a body of exactly 2500 words", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(words(2500)));
  assert.ok(!style().includes(WORD_CAP));
});

// The caps come from scripts/lib/skill-size.mjs; without it the check must fail,
// never run with empty caps.
test("fails when it cannot read the caps", (t) => {
  const { root, style } = repo(t);
  rmSync(join(root, "scripts/lib/skill-size.mjs"));
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes("cannot read valid caps"), error.stdout);
    return true;
  });
});

for (const [name, from, to] of [
  ["a word cap", "WORD_CAP = 2500", 'WORD_CAP = "2500x"'],
  ["a description cap", "core: 499", "kore: 499"],
]) {
  test(`fails when ${name} is not a positive integer`, (t) => {
    const { root, style } = repo(t);
    const module = join(root, "scripts/lib/skill-size.mjs");
    const text = readFileSync(module, "utf8");
    assert.ok(text.includes(from));
    writeFileSync(module, text.replace(from, to));
    assert.throws(style, (error) => {
      assert.ok(error.stdout.includes("cannot read valid caps"), error.stdout);
      return true;
    });
  });
}

test("fails a body of 2501 words", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(words(2501)));
  assert.throws(style, (error) => {
    assert.ok(
      error.stdout.includes(`${SKILL}: body is 2501 words`),
      error.stdout,
    );
    return true;
  });
});

// GNU wc under LC_ALL=C skips a word made only of non-ASCII bytes, so this
// body read 2500 words there and 2501 on macOS before the count pinned a locale.
test("counts a non-ASCII word whatever the caller's locale", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(`${words(2500)} \u2192`));
  for (const LC_ALL of ["C", "C.UTF-8"]) {
    assert.throws(
      () => style({ LC_ALL }),
      (error) => {
        assert.ok(
          error.stdout.includes(`${SKILL}: body is 2501 words`),
          error.stdout,
        );
        return true;
      },
    );
  }
});

test("fails on an em dash in SUPPORT.md", (t) => {
  const { write, style } = repo(t);
  write("SUPPORT.md", `Ask here ${String.fromCodePoint(0x2014)} or there.\n`);
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes("SUPPORT.md:1:10:"), error.stdout);
    return true;
  });
});

test("fails on an em dash in REVIEW.md", (t) => {
  const { write, style } = repo(t);
  write("REVIEW.md", `Report it ${String.fromCodePoint(0x2014)} or not.\n`);
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes("REVIEW.md:1:11:"), error.stdout);
    return true;
  });
});

test("fails when a searched folder is missing", (t) => {
  const { root, style } = repo(t);
  rmSync(join(root, "docs"), { recursive: true });
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes("cannot read docs"), error.stdout);
    return true;
  });
});

test("fails a skill folder without a SKILL.md", (t) => {
  const { root, style } = repo(t);
  mkdirSync(join(root, "skills/scenario-empty"));
  assert.throws(style, (error) => {
    assert.ok(
      error.stdout.includes("skills/scenario-empty/SKILL.md: cannot be read"),
      error.stdout,
    );
    return true;
  });
});

const INSTALL = "must not carry an install command";

test("fails on an install command in a skill file", (t) => {
  for (const command of [
    "npx skills add scenario-labs/skills --skill <name>",
    "npx skills@1.7.4 add scenario-labs/skills#abc --skill <name>",
  ]) {
    const { write, style } = repo(t);
    write(REFERENCE, `Install it:\n\n${command}\n`);
    assert.throws(style, (error) => {
      assert.ok(error.stdout.includes(INSTALL), error.stdout);
      assert.ok(error.stdout.includes(`${REFERENCE}:3:`), error.stdout);
      return true;
    });
  }
});

test("allows install commands in a family README outside every skill", (t) => {
  const { write, style } = repo(t);
  write(
    "skills/dcc/demo/README.md",
    "npx skills add scenario-labs/skills --skill scenario-demo\n",
  );
  assert.ok(!style().includes(INSTALL));
});

const NEAR_CAP = "Notice (not a failure): a skill body is within 100 words";

test("notices a body within 100 words of the cap without failing", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(words(2400)));
  const out = style();
  assert.ok(out.includes(NEAR_CAP), out);
  assert.ok(out.includes(`  ${SKILL}: 2400 words\n`), out);
});

test("stays quiet for a body of 2399 words", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(words(2399)));
  assert.ok(!style().includes(NEAR_CAP));
});

test("fails past the cap without the near-cap notice", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(words(2501)));
  assert.throws(style, (error) => {
    assert.ok(!error.stdout.includes(NEAR_CAP), error.stdout);
    return true;
  });
});

const FRONTMATTER =
  "Frontmatter holds name, description, and license: MIT only";
const EXPERT = "skills/dcc/demo/scenario-demo-expert/SKILL.md";
const frontmatter = (name, lines) =>
  ["---", `name: ${name}`, ...lines, "---", "", "Body.", ""].join("\n");
// "Use when " is 9 characters. The astral character is one code point but two
// UTF-16 units, and four UTF-8 bytes, so only a code-point count reads n.
const description = (n) =>
  `description: "Use when ${"x".repeat(n - 10)}\u{1F3A8}"`;
const failsWith = (style, ...expected) =>
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes(FRONTMATTER), error.stdout);
    for (const text of expected) {
      assert.ok(error.stdout.includes(text), error.stdout);
    }
    return true;
  });

test("accepts a core description of 499 code points", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    frontmatter("scenario-demo", [description(499), "license: MIT"]),
  );
  assert.ok(!style().includes(FRONTMATTER));
});

test("fails a core description of 500 code points", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    frontmatter("scenario-demo", [description(500), "license: MIT"]),
  );
  failsWith(style, `${SKILL}: description is 500 characters`);
});

test("allows an expert description up to the spec's 1024", (t) => {
  const { write, style } = repo(t);
  write(
    EXPERT,
    frontmatter("scenario-demo-expert", [description(1024), "license: MIT"]),
  );
  assert.ok(!style().includes(FRONTMATTER));
});

test("fails an expert description of 1025 code points", (t) => {
  const { write, style } = repo(t);
  write(
    EXPERT,
    frontmatter("scenario-demo-expert", [description(1025), "license: MIT"]),
  );
  failsWith(style, `${EXPERT}: description is 1025 characters`);
});

test("fails a description with angle brackets", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    frontmatter("scenario-demo", [
      'description: "Use when testing (character: <name>)."',
      "license: MIT",
    ]),
  );
  failsWith(style, `${SKILL}: description holds < or >`);
});

test("fails a frontmatter key beyond name, description, and license", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    frontmatter("scenario-demo", [
      "description: Use when testing.",
      "license: MIT",
      "compatibility: any",
    ]),
  );
  failsWith(style, `${SKILL}: frontmatter key "compatibility"`);
});

test("fails a license other than MIT", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    frontmatter("scenario-demo", [
      "description: Use when testing.",
      "license: Apache-2.0",
    ]),
  );
  failsWith(style, `${SKILL}: frontmatter needs license: MIT`);
});

test("fails a frontmatter it cannot parse", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    frontmatter("scenario-demo", [
      'description: "Use when testing.',
      "license: MIT",
    ]),
  );
  failsWith(style, `${SKILL}: frontmatter is not valid YAML`);
});

test("fails a SKILL.md with no frontmatter", (t) => {
  const { write, style } = repo(t);
  write(SKILL, "Use when testing.\n");
  failsWith(style, `${SKILL}: no frontmatter mapping`);
});

test("fails when the YAML parser cannot load", (t) => {
  const { style } = repo(t, { modules: false });
  failsWith(style, "Cannot find package 'yaml'");
});

test("leaves the repository's own dev skills alone", (t) => {
  const { write, style } = repo(t);
  write(
    ".agents/skills/demo/SKILL.md",
    frontmatter("demo", [
      "description: Use when testing.",
      "argument-hint: <name>",
    ]),
  );
  assert.ok(!style().includes(FRONTMATTER));
});

const LOCAL = "A core skill naming an expert tool";
const expertSkill = `---\nname: scenario-demo-expert\ndescription: Use when testing.\nlicense: MIT\n---\n\nBody.\n`;

test("fails a core skill naming an expert tool without the skill_get note", (t) => {
  const { write, style } = repo(t);
  write(EXPERT, expertSkill);
  write(SKILL, skill("Sculpting is the `scenario-demo-expert` skill's work."));
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes(LOCAL), error.stdout);
    assert.ok(
      error.stdout.includes(`${SKILL}: names scenario-demo-expert`),
      error.stdout,
    );
    return true;
  });
});

test("accepts the skill_get note wrapped across lines", (t) => {
  const { write, style } = repo(t);
  write(EXPERT, expertSkill);
  write(
    SKILL,
    skill(
      "scenario-demo-expert sculpts. It installs locally, so `skill_get`\ncannot fetch it: ask the user to install it; unattended, proceed\nwithout it and flag the gap.",
    ),
  );
  assert.ok(!style().includes(LOCAL));
});

test("ignores a longer name that only starts with an expert tool's", (t) => {
  const { write, style } = repo(t);
  write(EXPERT, expertSkill);
  write(SKILL, skill("See `scenario-demo-expert-notes`."));
  assert.ok(!style().includes(LOCAL));
});

test("leaves expert tools naming each other alone", (t) => {
  const { write, style } = repo(t);
  write(EXPERT, expertSkill);
  write(
    "skills/dcc/demo/scenario-demo-rigging/SKILL.md",
    `---\nname: scenario-demo-rigging\ndescription: Use when testing.\nlicense: MIT\n---\n\nImports \`scenario-demo-expert\`.\n`,
  );
  assert.ok(!style().includes(LOCAL));
});

const PLUGIN = "A skill file naming a skill from a plugin repository";
const PLUGIN_REPO = "https://github.com/scenario-labs/blender-plugin";
const PLUGIN_NOTE = `It installs from the plugin's [repository](${PLUGIN_REPO}), so \`skill_get\`\ncannot fetch it.`;
const failsPlugin = (style, ...expected) =>
  assert.throws(style, (error) => {
    assert.ok(error.stdout.includes(PLUGIN), error.stdout);
    for (const text of expected) {
      assert.ok(error.stdout.includes(text), error.stdout);
    }
    return true;
  });

test("fails a core skill naming a plugin-repository skill without the note", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill("Inside Blender: `scenario-blender`."));
  failsPlugin(style, `${SKILL}: names scenario-blender`, PLUGIN_REPO);
});

test("fails an expert tool naming a plugin-repository skill without the note", (t) => {
  const { write, style } = repo(t);
  write(
    EXPERT,
    frontmatter("scenario-demo-expert", [
      "description: Use when testing.",
      "license: MIT",
    ]).replace("Body.", "Generation is the scenario-blender skill's work."),
  );
  failsPlugin(style, `${EXPERT}: names scenario-blender`);
});

// A core skill can already carry the phrase for an expert tool, so the phrase
// alone does not say where the plugin-repository skill installs from.
test("fails a note that leaves out the plugin repository", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    skill(
      "Inside Blender: `scenario-blender`. It installs elsewhere, so `skill_get` cannot fetch it.",
    ),
  );
  failsPlugin(style, `${SKILL}: names scenario-blender`);
});

test("fails a note that names the repository without skill_get", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    skill(`Inside Blender: \`scenario-blender\`, from ${PLUGIN_REPO}.`),
  );
  failsPlugin(style, `${SKILL}: names scenario-blender`);
});

test("fails a reference naming a plugin-repository skill without the note", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(`Inside Blender: \`scenario-blender\`. ${PLUGIN_NOTE}`));
  write(REFERENCE, "Generate it through `scenario-blender`'s 3D lane.\n");
  failsPlugin(style, `${REFERENCE}: names scenario-blender`);
});

test("accepts the plugin-repository note wrapped across lines", (t) => {
  const { write, style } = repo(t);
  write(SKILL, skill(`Inside Blender: \`scenario-blender\`. ${PLUGIN_NOTE}`));
  write(REFERENCE, `The server is \`scenario-blender\`. ${PLUGIN_NOTE}\n`);
  assert.ok(!style().includes(PLUGIN));
});

test("ignores longer names and a skill's README", (t) => {
  const { write, style } = repo(t);
  write(
    SKILL,
    skill(
      "See scenario-blender-expert, `scenario-blender-2d-animation` and scenario_blender.",
    ),
  );
  write("skills/scenario-demo/README.md", "Built beside scenario-blender.\n");
  assert.ok(!style().includes(PLUGIN));
});

test("holds the Photoshop plugin's skill to its own repository", (t) => {
  const { write, style } = repo(t);
  const repository = "https://github.com/scenario-labs/photoshop-plugin";
  const note = (url) =>
    `The \`scenario-photoshop\` tools. It installs from ${url}; \`skill_get\` cannot fetch it.\n`;
  write(SKILL, skill(note(PLUGIN_REPO)));
  failsPlugin(style, `${SKILL}: names scenario-photoshop`, repository);
  write(SKILL, skill(note(repository)));
  assert.ok(!style().includes(PLUGIN));
});

test("holds the After Effects plugin's skill to its own repository", (t) => {
  const { write, style } = repo(t);
  const repository = "https://github.com/scenario-labs/after-effects-plugin";
  const note = (url) =>
    `The \`scenario-after-effects\` tools. It installs from ${url}; \`skill_get\` cannot fetch it.\n`;
  write(SKILL, skill(note(PLUGIN_REPO)));
  failsPlugin(style, `${SKILL}: names scenario-after-effects`, repository);
  write(SKILL, skill(note(repository)));
  assert.ok(!style().includes(PLUGIN));
  write(SKILL, skill("See `scenario-after-effects-expert`."));
  assert.ok(!style().includes(PLUGIN));
});

test("holds the Godot plugin's skill to its own repository", (t) => {
  const { write, style } = repo(t);
  const repository = "https://github.com/scenario-labs/godot-plugin";
  const note = (url) =>
    `The \`scenario-godot\` skill. It installs from ${url}; \`skill_get\` cannot fetch it.\n`;
  write(SKILL, skill(note(PLUGIN_REPO)));
  failsPlugin(style, `${SKILL}: names scenario-godot`, repository);
  write(SKILL, skill(note(repository)));
  assert.ok(!style().includes(PLUGIN));
  write(SKILL, skill("See `scenario-godot-expert` and scenario-godot-*."));
  assert.ok(!style().includes(PLUGIN));
});

test("fails when a plugin-repository skill has a folder here", (t) => {
  const { write, style } = repo(t);
  write(
    "skills/scenario-blender/SKILL.md",
    frontmatter("scenario-blender", [
      "description: Use when testing.",
      "license: MIT",
    ]),
  );
  assert.throws(style, (error) => {
    assert.ok(
      error.stdout.includes(
        `skills/scenario-blender: scenario-blender lives in ${PLUGIN_REPO}`,
      ),
      error.stdout,
    );
    return true;
  });
});
