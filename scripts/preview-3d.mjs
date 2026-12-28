// Builds the 3D preview a validation report needs (docs/validation-evidence.md):
//   node scripts/preview-3d.mjs <model.glb|model.gltf> <new-output-dir>
//     [--size 480] [--frames 72] [--samples 16] [--stl-triangles 1500]
//   node scripts/preview-3d.mjs --report <bundle-dir>
// The output directory gets views.png, turntable.mp4, preview.md, a report section with the
// orbitable mesh, both previews and the counts, and turn.html, the textured model turned by hand,
// for an HTML artifact of its own. The directory must not exist yet, and the report that includes
// preview.md must sit beside it. The model is only read.
// --report writes <bundle-dir>/report.md: draft.md with each "3D-PREVIEW <folder>" line replaced by
// that folder's preview.md. It fails unless every preview folder is complete and used once.
// Needs Blender (BLENDER, then PATH, then the macOS application) and ffmpeg.
import { spawnSync } from "node:child_process";
import {
  closeSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  openSync,
  readdirSync,
  readFileSync,
  readSync,
  realpathSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { basename, extname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const BLENDER_SCRIPT = fileURLToPath(
  new URL("./lib/preview_3d.py", import.meta.url),
);
const FPS = 24;
const ANGLES = 36;

/** The glTF JSON of a .glb or .gltf file: what the file declares, before any import. */
export function readGltf(path) {
  if (extname(path).toLowerCase() === ".gltf")
    return JSON.parse(readFileSync(path, "utf8"));
  const file = openSync(path, "r");
  try {
    const head = Buffer.alloc(20);
    readSync(file, head, 0, 20, 0);
    if (
      head.toString("latin1", 0, 4) !== "glTF" ||
      head.toString("latin1", 16, 20) !== "JSON"
    )
      throw new Error(`${basename(path)} is not a binary glTF 2.0 file`);
    const json = Buffer.alloc(head.readUInt32LE(12));
    if (readSync(file, json, 0, json.length, 20) !== json.length)
      throw new Error(`${basename(path)} is truncated`);
    return JSON.parse(json.toString("utf8"));
  } finally {
    closeSync(file);
  }
}

// Names come from the model: a code span keeps any Markdown, link or mention in them literal.
const literal = (text) => `\`${String(text).replace(/[|\r\n`]/g, " ")}\``;

/** `folder` is the output folder's name: the report sits beside it. */
export function report(name, folder, gltf, counts, stl) {
  const number = (n) => n.toLocaleString("en-US");
  const animations = (gltf.animations ?? []).map(
    (a, i) => a.name || `animation ${i}`,
  );
  const decimated = counts.stlTriangles < counts.triangles;
  return `### 3D preview: ${literal(name)}

Drag to orbit. Geometry only, ${
    decimated
      ? `reduced from ${number(counts.triangles)} to ${number(counts.stlTriangles)} triangles`
      : `all ${number(counts.stlTriangles)} triangles`
  }: judge surface and texture on the renders below.

\`\`\`stl
${stl.trim()}
\`\`\`

![Matched views: front, side, back, top, three-quarter, and three-quarter without texture](./${folder}/views.png)

Turntable, 360 degrees:

![](./${folder}/turntable.mp4)

| Mesh | Value |
| --- | --- |
| Import check | pass, Blender ${counts.blender} |
| Mesh objects | ${number(counts.objects)} |
| Vertices | ${number(counts.vertices)} |
| Faces (triangles) | ${number(counts.triangles)} |
| Materials | ${(gltf.materials ?? []).length} |
| Textures | ${(gltf.textures ?? []).length} |
| Skins | ${(gltf.skins ?? []).length} |
| Animations | ${animations.length}${animations.length ? `: ${animations.map(literal).join(", ")}` : ""} |
| Size, X x Y x Z, Z up | ${counts.size.join(" x ")} m |
`;
}

const html = (text) =>
  String(text).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

/** One strip per picture, `step` degrees apart; CSS alone shows the one under the pointer, so the page needs no script. */
export function turnPage(name, jpegs, step) {
  const title = html(name);
  const strips = jpegs.map((jpeg, i) => {
    const angle = Math.round(i * step);
    return `<label><input type="radio" name="angle" aria-label="${angle} degrees"${i ? "" : " checked"}><img alt="${title}, ${angle} degrees" src="data:image/jpeg;base64,${jpeg.toString("base64")}"></label>`;
  });
  return `<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<style>
body { margin: 16px; font: 15px/1.5 system-ui, sans-serif; text-align: center; background: #fff; color: #1f2328 }
div { position: relative; display: flex; width: min(100%, 640px); aspect-ratio: 1; margin: auto; cursor: ew-resize }
div:focus-within { outline: 3px solid #0969da }
label { flex: 1; cursor: inherit }
input { position: absolute; opacity: 0; pointer-events: none }
img { position: absolute; inset: 0; width: 100%; height: 100%; visibility: hidden; pointer-events: none }
input:checked + img { visibility: visible; z-index: 1 }
label:hover img { visibility: visible; z-index: 2 }
</style>
<p>${title}: move the pointer left and right to turn it. Click to hold an angle, or use the arrow keys.</p>
<div>
${strips.join("\n")}
</div>
</html>
`;
}

function findBlender() {
  if (process.env.BLENDER) return process.env.BLENDER;
  const mac = "/Applications/Blender.app/Contents/MacOS/Blender";
  const found = spawnSync("blender", ["--version"]).error === undefined;
  return !found && existsSync(mac) ? mac : "blender";
}

function run(command, args) {
  const result = spawnSync(command, args, {
    encoding: "utf8",
    maxBuffer: 1 << 28,
  });
  if (result.error)
    throw new Error(`Cannot run ${command}: ${result.error.message}`);
  if (result.status !== 0) {
    const log = `${result.stdout}\n${result.stderr}`.trim().split("\n");
    throw new Error(
      `${basename(command)} failed (${result.status ?? result.signal}):\n${log.slice(-20).join("\n")}`,
    );
  }
}

export function preview(model, out, options) {
  if (existsSync(out)) throw new Error(`${out} already exists`);
  if (!/^[\w-]+$/.test(basename(resolve(out))))
    throw new Error(
      "Name the output folder with letters, digits, - and _: the report links to it",
    );
  const gltf = readGltf(model);
  run("ffmpeg", ["-version"]); // before the minutes a render can take
  const work = mkdtempSync(join(tmpdir(), "preview-3d-"));
  try {
    const job = { model: resolve(model), out: work, ...options };
    run(findBlender(), [
      "--background",
      "--factory-startup",
      "--python-exit-code",
      "1",
      "--python",
      BLENDER_SCRIPT,
      "--",
      JSON.stringify(job),
    ]);
    // Blender can exit 0 without finishing, so the counts it writes last are the proof.
    const counts = JSON.parse(readFileSync(join(work, "counts.json"), "utf8"));
    const done = join(work, "done");
    mkdirSync(done);
    const ffmpeg = (...args) =>
      run("ffmpeg", ["-v", "error", "-nostdin", ...args]);
    ffmpeg(
      ...["-i", join(work, "view-%d.png")],
      ...["-vf", "tile=3x2", "-frames:v", "1", join(done, "views.png")],
    );
    ffmpeg(
      ...["-framerate", String(FPS), "-i", join(work, "turn-%04d.png")],
      ...["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20"],
      ...["-movflags", "+faststart", join(done, "turntable.mp4")],
    );
    const step = Math.ceil(options.frames / ANGLES);
    ffmpeg(
      ...["-i", join(work, "turn-%04d.png")],
      ...["-vf", `select=not(mod(n\\,${step}))`, "-fps_mode", "passthrough"],
      ...["-q:v", "4", join(work, "angle-%04d.jpg")],
    );
    const jpegs = readdirSync(work)
      .filter((file) => file.startsWith("angle-"))
      .sort()
      .map((file) => readFileSync(join(work, file)));
    writeFileSync(
      join(done, "turn.html"),
      turnPage(basename(model), jpegs, (360 * step) / options.frames),
    );
    const stl = readFileSync(join(work, "mesh.stl"), "utf8");
    writeFileSync(
      join(done, "preview.md"),
      report(basename(model), basename(resolve(out)), gltf, counts, stl),
    );
    mkdirSync(out, { recursive: true });
    // preview.md goes last: a copy that stops early must not look complete.
    for (const name of [
      "views.png",
      "turntable.mp4",
      "turn.html",
      "preview.md",
    ])
      writeFileSync(join(out, name), readFileSync(join(done, name)), {
        flag: "wx",
      });
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

const EVIDENCE = ["preview.md", "views.png", "turntable.mp4"];
const BUILT =
  "<!-- Built from draft.md by scripts/preview-3d.mjs --report -->\n";

export function buildReport(dir) {
  const out = join(dir, "report.md");
  if (existsSync(out)) {
    if (!readFileSync(out, "utf8").startsWith(BUILT))
      throw new Error(`${out} was not built from a draft: rename it draft.md`);
    // A failure below must not leave the previous report ready to publish.
    rmSync(out);
  }
  const used = new Set();
  const lines = readFileSync(join(dir, "draft.md"), "utf8").split(/\r?\n/);
  const text = lines.map((line) => {
    if (!line.includes("3D-PREVIEW")) return line;
    const folder = /^3D-PREVIEW ([\w-]+)\s*$/.exec(line)?.[1];
    if (!folder || used.has(folder))
      throw new Error(`draft.md: bad or repeated marker: ${line}`);
    used.add(folder);
    const missing = EVIDENCE.filter((name) => {
      const file = join(dir, folder, name);
      return !existsSync(file) || !readFileSync(file).length;
    });
    if (missing.length)
      throw new Error(`${folder} has no ${missing.join(", ")}: build it again`);
    return readFileSync(join(dir, folder, "preview.md"), "utf8").trimEnd();
  });
  if (!used.size) throw new Error("draft.md has no 3D-PREVIEW line");
  const unused = readdirSync(dir).filter(
    (name) =>
      !used.has(name) &&
      EVIDENCE.some((file) => existsSync(join(dir, name, file))),
  );
  if (unused.length)
    throw new Error(`draft.md has no 3D-PREVIEW line for ${unused.join(", ")}`);
  writeFileSync(out, BUILT + text.join("\n"), { flag: "wx" });
  return out;
}

function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      size: { type: "string", default: "480" },
      frames: { type: "string", default: "72" },
      samples: { type: "string", default: "16" },
      // GitHub loads every report of a PR at once: see docs/validation-evidence.md before raising it.
      "stl-triangles": { type: "string", default: "1500" },
      report: { type: "string" },
    },
  });
  if (values.report !== undefined && !positionals.length) {
    console.log(buildReport(values.report));
    return;
  }
  if (positionals.length !== 2 || values.report !== undefined)
    throw new Error(
      "Usage: node scripts/preview-3d.mjs <model.glb|model.gltf> <new-output-dir>, or --report <bundle-dir>",
    );
  const count = (name) => {
    const value = Number(values[name]);
    if (!Number.isInteger(value) || value < 1)
      throw new Error(`--${name} takes a positive integer`);
    return value;
  };
  const [model, out] = positionals;
  preview(model, out, {
    // libx264 with yuv420p needs even dimensions.
    size: count("size") + (count("size") % 2),
    frames: count("frames"),
    samples: count("samples"),
    stlTriangles: count("stl-triangles"),
  });
  console.log(`${out}: preview.md, views.png, turntable.mp4, turn.html`);
}

// Node resolves symlinks in import.meta.url but not in argv.
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href
) {
  try {
    main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
