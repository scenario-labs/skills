# scenario-artifact-ui: build notes

For the agents and humans working on this skill, not for the agent running it.

## Where the rules come from

- About a dozen Artifact builds and rebuilds in November and December 2026, and about 70 design
  remarks collected on them.
- Nearly every remark had one cause: the page did not use the Scenario app's own layout, components
  and numbers. Each fix that held measured the real value, then applied one rule everywhere.
- The numbers in `references/ui-spec.md` were measured on the live app at 1440 px wide.

## Choices

- **Not an MCP skill.** The Scenario MCP server exposed no Artifact tool when this was written, so
  the skill teaches the messages sent to the builder and the check of the built page. Move the
  procedure to MCP tools when they exist.
- **One script.** `check_ui.js` holds the checks that read computed styles and boxes, and that a
  jsdom suite can test (`tests/scenario-artifact-ui/`). Checks that need a real layout engine, such
  as a dropdown list opening off screen, stay in the "Before it is shared" list.
- **The script runs in the page.** It is one expression, so a browser console or any tool that
  evaluates JavaScript in a page returns its result. It changes nothing on the page.
- **A default, not a design system for everything.** A game or a branded tool keeps its own art
  direction. The skill says so in its Scope.

## Open points

- Panel switches at the right end of the tab row are in the spec but rarely built.
- The order of the result detail's actions differs between builds. The spec follows the app's own
  viewer.
- The app's values change. Re-measure `references/ui-spec.md` when the app's generator page changes.
