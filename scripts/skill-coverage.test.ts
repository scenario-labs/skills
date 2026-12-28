import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "vitest";
import { keepComment } from "./lib/pr-comment.mjs";
import {
  MARKER,
  NOT_MEASURED,
  buildReport,
  readCobertura,
  readReport,
  renderComment,
} from "./skill-coverage.mjs";

const SCRIPT = fileURLToPath(new URL("./skill-coverage.mjs", import.meta.url));

// files: { "path": [hits, hits] }, as coverage.py and vitest write them.
function cobertura(files, { methods = "<methods/>", valid = 0 } = {}) {
  const hits = Object.values(files).flat() as number[];
  const classes = Object.entries(files).map(
    ([file, lines]) =>
      `<class name="x" filename="${file}" line-rate="1">${methods}<lines>${(lines as number[]).map((hit, i) => `<line number="${i + 1}" hits="${hit}"/>`).join("")}</lines></class>`,
  );
  return `<?xml version="1.0" ?><coverage lines-valid="${hits.length + valid}" lines-covered="${hits.filter(Boolean).length}">${classes.join("\n")}</coverage>`;
}
const figures = (python, javascript = {}) => ({
  python: new Map(Object.entries(python)),
  javascript: new Map(Object.entries(javascript)),
});
const lines = (covered, total) => ({ covered, total });

test("lines add up per skill, from either tool's paths", () => {
  const python = cobertura({
    "scenario-a/scripts/x.py": [1, 0],
    "scenario-a/scripts/y.py": [3],
    "scenario-b/scripts/z.py": [0],
  });
  assert.deepEqual(Object.fromEntries(readCobertura(python)), {
    "scenario-a": lines(2, 3),
    "scenario-b": lines(0, 1),
  });
  const vitest = cobertura(
    { "skills/scenario-a/assets/x.js": [1, 0] },
    {
      methods:
        '<methods><method name="f"><lines><line number="1" hits="1"/></lines></method></methods>',
    },
  );
  assert.deepEqual(readCobertura(vitest).get("scenario-a"), lines(1, 2));
});

test("a report whose totals disagree with its lines is refused", () => {
  const xml = cobertura({ "scenario-a/x.py": [1] }, { valid: 5 });
  assert.throws(() => readCobertura(xml), /totals/);
  assert.throws(() => readCobertura("<html></html>"), /totals/);
});

test("the comment shows only the skills whose suites ran, next to main", () => {
  const now = figures(
    { "scenario-a": lines(9, 10), "scenario-other": lines(1, 10) },
    { "scenario-c": lines(1999, 2000) },
  );
  const main = figures(
    { "scenario-a": lines(8, 10), "scenario-gone": lines(1, 2) },
    { "scenario-c": lines(2000, 2000) },
  );
  const suites = [
    "scenario-a",
    "scenario-c",
    "scenario-gone",
    "scenario-shell",
  ];
  const comment = renderComment(buildReport(suites, now, main), {
    headSha: "a".repeat(40),
    runUrl: "https://github.com/o/r/actions/runs/1",
  });
  assert.deepEqual(
    comment.split("\n").filter((line) => line.startsWith("|")),
    [
      "| Skill | Python | JavaScript |",
      "| --- | ---: | ---: |",
      "| scenario-a | 90.0% (main 80.0%) | - |",
      "| scenario-c | - | 99.9% (main 100.0%) |",
      "| scenario-gone | none (main 50.0%) | - |",
    ],
  );
  assert.match(comment, /`aaaaaaa` · \[run\]/);
});

test("without main's report the comment says so, and no skill means no comment", () => {
  const now = figures({ "scenario-a": lines(9, 10) });
  const comment = renderComment(buildReport(["scenario-a"], now, null));
  assert.match(comment, /\| scenario-a \| 90\.0% \|/);
  assert.match(comment, /main's figures were not available/);
  assert.doesNotMatch(comment, /JavaScript/);
  assert.equal(renderComment(buildReport(["scenario-x"], now, null)), null);
});

test("a report that could inject text is refused", () => {
  const good = () =>
    buildReport(
      ["scenario-a"],
      figures({ "scenario-a": lines(1, 2) }),
      figures({ "scenario-a": lines(1, 2) }),
    );
  readReport(good());
  for (const spoil of [
    (report) => (report.version = 2),
    (report) => (report.compared = "yes"),
    (report) => (report.skills[0].name = "[x](http://example.com)"),
    (report) => (report.skills[0].now.python = lines("1", 2)),
    (report) => (report.skills[0].now.python = lines(3, 2)),
    (report) => (report.skills[0].main.python = undefined),
    (report) => (report.skills[0].main = null),
  ]) {
    const report = good();
    spoil(report);
    assert.throws(() => readReport(report), /Invalid coverage report/);
  }
});

test("the command reads both folders and tolerates a missing main", (t) => {
  const root = mkdtempSync(join(tmpdir(), "skills-coverage-"));
  t.onTestFinished(() => rmSync(root, { recursive: true, force: true }));
  for (const [dir, hits] of [
    ["now", [1, 1]],
    ["main", [1, 0]],
  ] as const) {
    mkdirSync(join(root, dir));
    writeFileSync(
      join(root, dir, "python.xml"),
      cobertura({ "scenario-a/x.py": hits }),
    );
  }
  const run = (...args) => {
    const result = spawnSync(process.execPath, [SCRIPT, ...args], {
      cwd: root,
      encoding: "utf8",
    });
    assert.equal(result.status, 0, result.stderr);
    return result.stdout;
  };
  writeFileSync(
    join(root, "report.json"),
    run("--suites", "scenario-a scenario-expert", "now", "main"),
  );
  assert.match(
    run("--markdown", "report.json"),
    /^### Skill coverage[\s\S]*\| scenario-a \| 100\.0% \(main 50\.0%\) \|/,
  );
  const alone = JSON.parse(run("--suites", "scenario-a", "now", "absent"));
  assert.equal(alone.compared, false);
});

// Records what keepComment writes on a PR holding `comments`.
async function kept(body, comments = [], latest = {}) {
  const calls = [];
  const github = {
    paginate: async () => comments,
    rest: {
      pulls: {
        get: async () => ({
          data: { head: { sha: "new" }, state: "open", ...latest },
        }),
      },
      issues: {
        updateComment: async ({ comment_id, body }) =>
          calls.push(["update", comment_id, body]),
        createComment: async ({ issue_number, body }) =>
          calls.push(["create", issue_number, body]),
      },
    },
  };
  const context = {
    repo: { owner: "o", repo: "r" },
    payload: { pull_request: { number: 7, head: { sha: "new" } } },
  };
  await keepComment(
    { github, context },
    { marker: MARKER, body, empty: NOT_MEASURED },
  );
  return calls;
}

test("one comment is created, updated, reset and left alone", async () => {
  const body = `${MARKER}\nnow`;
  const bot = { login: "github-actions[bot]" };
  const earlier = { id: 3, user: bot, body: `${MARKER}\nbefore` };
  assert.deepEqual(await kept(body), [["create", 7, body]]);
  assert.deepEqual(await kept(body, [earlier]), [["update", 3, body]]);
  assert.deepEqual(await kept(null, [earlier]), [["update", 3, NOT_MEASURED]]);
  assert.deepEqual(await kept(null), []);
  assert.deepEqual(await kept(body, [{ ...earlier, body }]), []);
  // Someone quoting the marker is not the report's comment.
  assert.deepEqual(
    await kept(body, [{ ...earlier, user: { login: "someone" } }]),
    [["create", 7, body]],
  );
});

test("an outdated run or a closed PR writes nothing", async () => {
  assert.deepEqual(await kept("x", [], { head: { sha: "newer" } }), []);
  assert.deepEqual(await kept("x", [], { state: "closed" }), []);
});
