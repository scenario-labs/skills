# Plugin route: upscales

Read this with the lead's Live channel, when the plugin's tools are connected and signed in. Not
tested end to end.

- An upscale lands as a new document (`new_document`) in sRGB 8-bit, even from an Adobe RGB 16-bit
  source (measured through the panel). Converting back does not restore gamut or depth.
- So use the plugin for a single upscale only.
- A restore or colorize stays on hosted Scenario MCP. It needs P1's padded input and lands through
  `prep`; the plugin captures the open document and lands on its own.
- The plugin cannot land a stack (stages 2 to 5): keep it on hosted Scenario MCP and the toolkit.
