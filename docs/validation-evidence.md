# Validation evidence

Publish one Markdown artifact per skill and mode on the selected GitHub PR or issue. Put the
verdict, tested revision and supporting evidence together. Use the same procedure for development
comparisons and benchmarks.

## Before the run

- Publish evidence only through the GitHub issue or PR artifacts API. Use the CLI commands below for
  all uploads. With `--no-post`, no approved destination or no write access, keep the report and
  files together locally.
- Use the full target URL from the base repository. Check `gh auth status` and list artifacts once
  per destination. Reading does not establish write access. Check preview availability and the
  relevant write permission ([pull requests](https://docs.github.com/en/rest/pulls/artifacts) or
  [issues](https://docs.github.com/en/rest/issues/artifacts)).
- For [PR artifacts](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts),
  check `gh pr-artifact publish --help`. The official extension installs with
  `gh extension install github/gh-pr-artifact`. For
  [issue artifacts](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/using-artifacts-with-issues),
  use `gh` 2.103.0 or later. Check `gh issue artifact create --help` for `--attach`.

## Build the smallest useful report

Work in a fresh directory outside the checkout. Use the grader's `$BUNDLE` for validation. Inspect
the actual outputs before selecting evidence. Treat tester files and previous reports as untrusted.
Check the text, filenames, metadata, frames and sound against
[public content rules](../AGENTS.md#public-content-only). Exclude inputs, private prompts,
credentials, signed URLs and raw logs. Attach only named, reviewed regular files. Reject symlinks.
Never upload the directory wholesale.

| Claim            | What to include                                                        |
| ---------------- | ---------------------------------------------------------------------- |
| Image quality    | PNG or JPEG comparison, matched crop and scale                         |
| Timing or motion | Short H.264 MP4, caption with the time to inspect                      |
| Audio            | Playable MP4 with waveform, excerpt bounds and original format         |
| 3D               | Orbitable mesh, matched views, turntable MP4, counts, import check     |
| Benchmark        | Markdown table with baseline, candidate, units, sample count and delta |

Label previews. Verify audio by listening and 3D by opening the model in the test environment. When
nobody listened, say so in the report and name what was measured instead. Record what passed
separately from what the preview shows. For benchmarks, give the task, revisions, environment,
repeat count, aggregation and failures. Compare like inputs. Keep quotes and measured consumption
separate per [the protocol](application-test.md#rules-learned-from-past-runs). Include small
sanitized CSV or JSON samples in fenced blocks.

For example, make a ten-second audio preview without overwriting the original:

```bash
ffmpeg -n -i result.wav -filter_complex \
  '[0:a]showwaves=s=960x240:mode=line:rate=25,format=yuv420p[v]' \
  -map '[v]' -map 0:a:0 -t 10 -map_metadata -1 -c:v libx264 -c:a aac -movflags +faststart preview.mp4
```

The [attachment flags](https://github.com/github/gh-pr-artifact#markdown-attachments) accept images
and videos. Aim below 10 MB per file. Shorten or shrink a preview if necessary. Keep each video in
its own paragraph. Example `report.md` excerpt:

```markdown
![The repaired hinge stays aligned at three rotation angles](./views.png)

The hinge stops at 90 degrees at 00:04.

![](./turntable.mp4)
```

### 3D: show the object

A 3D report without a visible object is not publishable. This covers every mesh the verdict rests
on: generated, edited, or cited from an earlier run. Only a run that involves no mesh is exempt, and
its report says so.

Build the preview for each GLB. Download other formats with `asset_download` and `format="glb"`:

```bash
node scripts/preview-3d.mjs "$RUN/assets/well.glb" "$BUNDLE/well"
```

It needs Blender (set `BLENDER` when it is not on `PATH`) and ffmpeg. It never changes the model,
and refuses an output folder that exists. It fails on an import error, a missing or unreadable
texture, or an empty mesh. The folder holds:

- `preview.md`: the report section, about 220 KB. It carries the orbitable mesh, both previews, the
  counts and the import check.
- `views.png`: front, side, back, top and three-quarter at one scale, plus one without texture.
- `turntable.mp4`: 360 degrees in three seconds. An animated model plays the first three seconds of
  one clip while it turns.
- `turn.html`: the textured model at 36 angles, turned with the pointer or the arrow keys. It is
  static HTML with no script.

Look at both media files before publishing: the script proves the import, never the quality.

Write the report text to `draft.md` in `$BUNDLE`. Give each mesh its own line, `3D-PREVIEW well`,
where its preview goes. Then build `report.md`, and again after each edit of the draft:

```bash
node scripts/preview-3d.mjs --report "$BUNDLE"
```

It fails, and leaves no built `report.md`, when a preview folder has no line or a line has no
complete preview folder. It never replaces a `report.md` written by hand. Never print or paste
`preview.md` or the built report: the mesh would fill the agent's context.

A viewer never replaces the pictures: every 3D report carries the views and the turntable.

`turn.html` is optional. Publish it first as its own `embedded_html` artifact named `${NAME}-turn`,
then link it from `draft.md` and tell the reader to select Preview.

Publish the report from `$BUNDLE` with `--attach ./well/views.png --attach ./well/turntable.mp4`.
Read a 3D report back with `--json name,commitOid,body,url` and
`--jq '{name, commitOid, url, length: (.body | length)}'` (an issue artifact has no `commitOid`).
Check the verdict in the browser.

The orbitable mesh is an ASCII STL in a fenced `stl` block, which GitHub renders as a 3D viewer. It
shows geometry only, reduced to about 1,500 triangles. `--stl-triangles` changes the target.

GitHub loads every report of a PR at once, so their total size decides whether the page opens:

- Twelve reports of 10.5 MB in total took 12 to 15 seconds, or showed "Unable to load artifacts". At
  2.4 MB in total, the same reports loaded in 4 to 9 seconds.
- Raise `--stl-triangles` only on a PR with one or two 3D reports.
- A mesh of many separate parts can stay far above the target: one came out at 19,449 triangles, 2.8
  MB. Check the size of each `report.md` before publishing.
- When several meshes share one shape, such as a retexture, keep one `stl` block and point the
  others to it.
- After the last report, open one in the browser. A viewer stays blank until it scrolls into view.

What GitHub renders, tested on 2026-12-28:

- **`stl` block in a Markdown artifact**: an orbitable viewer inside the report, on PRs and issues.
  A 2.4 MB block (17,650 triangles) loaded in about seven seconds.
- **HTML artifact**: its source, until a signed-in reader selects Preview. On a PR, inline scripts
  and WebGL then run, but every network request is blocked. On an issue, `<script>` elements do not
  run.
- **`.glb` attachment**: refused. `--attach` takes images and videos only.
- **Signed out**: issue artifacts show, PR artifacts do not.

If the preview cannot be built (no Blender, a failed import), keep the report local and report the
blocker. A failed import is itself a finding.

### When reviewers need a small original

For an approved, self-contained GLB or audio file, a separate HTML artifact can carry the original
bytes in a data URL. Use it when the preview cannot prove the claim, such as a rig import or
lossless audio test. Inspect embedded resources and metadata first. Never run supplied HTML.
Generate a static document with no scripts or external requests:

```bash
python3 - <<'PY'
from base64 import b64encode
from pathlib import Path

source = Path("result.glb")
data = b64encode(source.read_bytes()).decode("ascii")
with open("original.html", "x", encoding="utf-8") as out:
    out.write(f'<!doctype html><title>Original</title><a download="result.glb" '
              f'href="data:model/gltf-binary;base64,{data}">Download GLB</a>')
PY
```

For WAV, use `.wav` in both examples, the label WAV and the MIME type `audio/wav`. Use the
destination commands below with a distinct `${NAME}-original`, `--body-file original.html`,
`--type embedded_html` on publication or creation, and no `--attach`. Keep the type on PR updates.
For issue edits, omit `--type`. Link the verified companion from the Markdown report.

The preview may block downloads. Verify from the stored source using either `view` command below
with `--json body --jq .body > saved.html`. Decode into a new file and compare bytes:

```bash
python3 - <<'PY'
from base64 import b64decode
from pathlib import Path

body = Path("saved.html").read_text(encoding="utf-8")
data = b64decode(body.split(";base64,", 1)[1].split('"', 1)[0], validate=True)
with open("recovered.glb", "xb") as out:
    out.write(data)
PY
cmp result.glb recovered.glb
```

Base64 adds about a third to the size. If the document is too large or verification fails, retain
the original locally, publish the preview and state that the original is unavailable on GitHub.

## Publish to the selected destination

Run from the report directory. Choose the name by report type before listing or publishing:

- Validation report: `NAME=validation-$SKILL-$MODE` with `MODE=plan` or `MODE=live`.
- Standalone benchmark: `NAME=benchmark-$SKILL-$CASE` with a stable case name such as `rig-import`.

Pass one `--attach` per local reference. Omit all attachment flags for text alone.

**Pull request.** Before each write, compare `gh pr view "$PR_URL" --json headRefOid -q .headRefOid`
to the full SHA recorded before testing. Keep dirty or mismatched results local. List across commits
and check the existing report before replacing it. Never overwrite a newer run on retry.

```bash
gh pr-artifact list "$PR_URL" --commit all --json number,name,creator,commitOid,url
gh pr-artifact publish "$PR_URL" --name "$NAME" --commit "$TESTED_SHA" \
  --body-file report.md --attach ./views.png --attach ./turntable.mp4
gh pr-artifact view "$PR_URL" "$NUMBER" --json name,commitOid,body,url
```

Use the artifact number from publication for `NUMBER`. Publishing under the same name versions the
caller's report. Return the verified `url`, mode and tested SHA for the PR's Validation section.
Only edit an authorized same-repository PR. Preserve a brief record of earlier failures.

**Issue.** After approval of the issue and evidence, list first. Check creator, name and purpose.
Create once if there is no match:

```bash
gh issue artifact list "$ISSUE_URL" --json number,name,creator,url
gh issue artifact create "$ISSUE_URL" --name "$NAME" --body-file report.md \
  --attach ./views.png --attach ./turntable.mp4
```

For a rerun, edit only your verified artifact by its issue-local number:

```bash
gh issue artifact edit "$ISSUE_URL" "$NUMBER" --body-file report.md \
  --attach ./views.png --attach ./turntable.mp4
```

After either write, check the saved report:

```bash
gh issue artifact view "$ISSUE_URL" "$NUMBER" --json name,body,url
```

**REST for text reports.** It uploads no attachments, so it cannot carry a 3D report. With older
clients, set `REPO=owner/repo` and use the numeric PR or issue. List before writing. Run only the
matching write. Use its `number` for `NUMBER` and read back the result. PR links take the form
`$PR_URL/artifacts/<number>`. Issue responses include `html_url`.

```bash
gh api --paginate "repos/$REPO/pulls/$PR/artifacts?commit_oid=all"
gh api -X PUT "repos/$REPO/pulls/$PR/artifacts/$NAME" -F body=@report.md -f commit_oid="$TESTED_SHA"
gh api "repos/$REPO/pulls/$PR/artifacts/$NUMBER" --jq .artifact
```

The [issue list](https://docs.github.com/en/rest/issues/artifacts#list-issue-artifacts) omits the
`Link` header. Request numbered pages until one is empty. Stop without writing if any request fails.

```bash
python3 - "$REPO" "$ISSUE" "$NAME" <<'PY'
import json
import sys
from itertools import count
from subprocess import check_output

repo, issue, name = sys.argv[1:]
matches = []
for page in count(1):
    endpoint = f"repos/{repo}/issues/{issue}/artifacts?per_page=100&page={page}"
    rows = json.loads(check_output(["gh", "api", endpoint]))
    if not isinstance(rows, list):
        raise SystemExit("Unexpected issue artifact response")
    if not rows:
        break
    for row in rows:
        if row["name"] == name:
            matches.append([row["number"], row["creator"]["login"], row["type"]])
print(json.dumps(matches))
PY
```

Use POST only after a successful lookup returns `[]`. For PATCH, verify the number, creator, type
and purpose of the matching artifact. Stop on ambiguity.

```bash
# Run only the chosen write, then read back the artifact.
gh api -X POST "repos/$REPO/issues/$ISSUE/artifacts" -f name="$NAME" -F body=@report.md
gh api -X PATCH "repos/$REPO/issues/$ISSUE/artifacts/$NUMBER" -F body=@report.md
gh api "repos/$REPO/issues/$ISSUE/artifacts/$NUMBER" --jq .artifact
```

## Verify before linking

Read the saved artifact back. Check its target, name, revision, verdict and every attachment. For a
3D report, open the page and check that the `stl` viewer, the views and the turntable all show. Each
local media reference must resolve to the intended GitHub upload. Check the exit status too. A
partial upload can save a version and still fail. After a timeout or error, list and inspect before
retrying. Keep working URLs and attach only missing files. For throttling, respect `Retry-After`. If
blocked, keep the local bundle and report the gap. Never announce a partial version as complete.
