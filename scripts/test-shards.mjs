import { execFile } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const exec = promisify(execFile);

// Use only the runner's one-line status records. History supplies weights,
// never the paths to run. The job name also matches pre-sharding runs.
export async function history(api) {
  const {
    workflow_runs: [run],
  } = JSON.parse(
    await api(
      "workflows/ci.yml/runs?event=push&branch=main&status=success&per_page=1",
    ),
  );
  if (!run) return {};
  const { jobs } = JSON.parse(await api(`runs/${run.id}/jobs?per_page=100`));
  const result = {};
  await Promise.all(
    jobs.map(async (job) => {
      const os = /^script-tests \((ubuntu-\d+\.\d+)(?:, \d+)?\)$/.exec(
        job.name,
      )?.[1];
      if (!os || job.conclusion !== "success") return;
      const log = await api(`jobs/${job.id}/logs`);
      const times = (result[os] ??= {});
      for (const [, path, seconds] of log.matchAll(
        /^\S+ ok (tests\/[a-z0-9-]+\/(?:test_[\w.-]+\.py)?) \((\d{1,4})s\)\r?$/gm,
      )) {
        times[path] = Math.max(1, Number(seconds));
      }
    }),
  );
  console.error(`Test timings from main run ${run.id}`);
  return result;
}

// `reserve` holds one entry per shard: the seconds its other work takes.
export function balance(targets, times = {}, reserve = [0, 60, 0]) {
  const known = targets
    .map((path) => times[path])
    .filter(Number.isFinite)
    .sort((a, b) => a - b);
  const estimate = known[Math.floor(known.length / 2)] ?? 1;
  const weight = (path) => times[path] ?? estimate;
  const loads = reserve.map((seconds) => (known.length ? seconds : 0));
  const queues = reserve.map(() => []);
  // Normalize the shell's locale-dependent glob order before the stable sort.
  const ordered = [...targets].sort().sort((a, b) => weight(b) - weight(a));
  for (const path of ordered) {
    const index = loads.indexOf(Math.min(...loads));
    queues[index].push(path);
    loads[index] += weight(path);
  }
  return queues;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (process.argv[2] === "--history") {
    const api = async (path) =>
      (
        await exec(
          "gh",
          [
            "api",
            "--allow-escape-sequences",
            `repos/${process.env.GITHUB_REPOSITORY}/actions/${path}`,
          ],
          { maxBuffer: 8 * 1024 * 1024 },
        )
      ).stdout;
    const times = await history(api);
    console.log(JSON.stringify(times));
  } else {
    const targets = readFileSync(0, "utf8").split("\0").filter(Boolean);
    const times = JSON.parse(process.env.SKILLS_TEST_TIMINGS || "{}") ?? {};
    const [index, count] = process.argv[2].split("/").map(Number);
    const reserve = Array(count).fill(0);
    const all = (process.env.SKILLS_TEST_SUITES || "all") === "all";
    if (all && !process.env.SKILLS_TEST_FFMPEG_ONLY && count > 1) {
      // Shard 2 spends about 15s on all four cores running the meta tests. The
      // last one also runs the combined Vitest coverage suite in the background.
      reserve[1] = 60;
      if (process.env.COVERAGE) reserve[count - 1] += 40;
    }
    const selected = balance(targets, times, reserve)[index - 1];
    console.error(
      `Test timings available for ${targets.filter((path) => path in times).length}/${targets.length} jobs`,
    );
    for (const path of selected) process.stdout.write(path + "\0");
  }
}
