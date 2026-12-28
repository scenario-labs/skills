import assert from "node:assert/strict";
import { test } from "vitest";
import { balance, history } from "./test-shards.mjs";

test("timings span shards, keep releases separate and ignore unrelated output", async () => {
  const jobs = [
    "script-tests (ubuntu-24.04, 1)",
    "script-tests (ubuntu-24.04, 2)",
    "script-tests (ubuntu-26.04)",
    "validate",
  ].map((name, id) => ({ name, id, conclusion: "success" }));
  const logs = [
    "2026-01-01T10:00:00Z ok tests/example/test_a.py (12s)\r\n" +
      "2026-01-01T10:00:01Z FAIL tests/example/test_b.py (4s)\n" +
      "2026-01-01T10:00:02Z ok tests/../test_bad.py (5s)\n",
    "2026-01-01T10:00:00Z ok tests/example/test_b.py (0s)",
    "2026-01-01T10:00:00Z ok tests/example/test_a.py (7s)\n" +
      "2026-01-01T10:00:01Z ok tests/example/ (9s)",
  ];
  const result = await history(async (path) => {
    if (path.startsWith("workflows/")) {
      assert.match(path, /event=push&branch=main&status=success/);
      return JSON.stringify({ workflow_runs: [{ id: 42 }] });
    }
    if (path.startsWith("runs/42/jobs")) return JSON.stringify({ jobs });
    return logs[Number(path.split("/")[1])];
  });
  assert.deepEqual(result, {
    "ubuntu-24.04": {
      "tests/example/test_a.py": 12,
      "tests/example/test_b.py": 1,
    },
    "ubuntu-26.04": { "tests/example/test_a.py": 7, "tests/example/": 9 },
  });
});

test("no history distributes jobs evenly in stable path order", async () => {
  assert.deepEqual(await history(async () => '{"workflow_runs":[]}'), {});
  const targets = ["d", "c", "a", "b", "e", "f", "g"];
  const expected = [
    ["a", "d", "g"],
    ["b", "e"],
    ["c", "f"],
  ];
  assert.deepEqual(balance(targets), expected);
  assert.deepEqual(
    balance(targets.reverse(), { deleted: 100 }, [0, 60, 40]),
    expected,
  );
});

test("long jobs run first and the least loaded runner takes the next job", () => {
  const times = { a: 200, b: 140, c: 120, d: 60, e: 40, f: 20 };
  const targets = Object.keys(times).reverse();
  assert.deepEqual(balance(targets, times), [
    ["a", "f"],
    ["c", "e"],
    ["b", "d"],
  ]);
  assert.deepEqual(balance(targets, times, [0, 60, 40]), [
    ["a", "f"],
    ["c", "d"],
    ["b", "e"],
  ]);
});

test("new modules use the median and an obsolete path never enters the queue", () => {
  const times = { slow: 220, medium: 100, fast: 5, deleted: 999 };
  const targets = ["new", "slow", "medium", "fast", "other"];
  const queues = balance(targets, times);
  assert.deepEqual(queues, [["slow"], ["new", "fast"], ["medium", "other"]]);
  assert.deepEqual(queues.flat().sort(), targets.sort());
});

test("the reserve sets how many shards share the jobs", () => {
  const times = { a: 200, b: 140, c: 120, d: 60, e: 40, f: 20 };
  assert.deepEqual(balance(Object.keys(times), times, [0, 0]), [
    ["a", "d", "e"],
    ["b", "c", "f"],
  ]);
});
