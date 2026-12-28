import { defineConfig } from "vitest/config";

// The suites of the repository's own scripts and hooks (`pnpm test:meta`). It
// is not named vitest.config.ts, which the suites of the skills under tests/
// would load too.
export default defineConfig({
  test: {
    include: ["scripts/*.test.ts", ".claude/hooks/*.test.ts"],
    // These tests wait on git, uv, or Blender: the CI job's own limit applies.
    testTimeout: 0,
  },
});
