// Builds the 3D preview a validation report needs (docs/validation-evidence.md):
//   node scripts/preview-3d.mjs <model.glb|model.gltf> <new-output-dir>
// The output directory gets views.png, turntable.mp4 and preview.md, a report section with the
// orbitable mesh, both previews and the counts. It must not exist yet, and the report that includes
// preview.md must sit beside it. The model is only read.
// Needs Blender (BLENDER, then PATH, then the macOS application) and ffmpeg.
import { spawnSync } from "node:child_process";
import {
  closeSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  openSync,
  readFileSync,
  readSync,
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

const cell = (text) => String(text).replace(/[|\r\n`]/g, " ");

/** `folder` is the output folder's name: the report sits beside it. */
export function report(name, folder, gltf, counts, stl) {
  const number = (n) => n.toLocaleString("en-US");
  const animations = (gltf.animations ?? []).map(
    (a, i) => a.name || `animation ${i}`,
  );
  const decimated = counts.stlTriangles < counts.triangles;
  return `### 3D preview: ${cell(name)}

Drag to orbit. Geometry only, ${
    decimated
      ? `decimated from ${number(counts.triangles)} to ${number(counts.stlTriangles)} triangles`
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
| Import check | pass, Blender ${cell(counts.blender)} |
| Mesh objects | ${number(counts.objects)} |
| Vertices | ${number(counts.vertices)} |
| Faces (triangles) | ${number(counts.triangles)} |
| Materials | ${(gltf.materials ?? []).length} |
| Textures | ${(gltf.textures ?? []).length} |
| Skins | ${(gltf.skins ?? []).length} |
| Animations | ${animations.length}${animations.length ? `: ${animations.map(cell).join(", ")}` : ""} |
| Size, X x Y x Z, Z up | ${counts.size.join(" x ")} m |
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
    const stl = readFileSync(join(work, "mesh.stl"), "utf8");
    writeFileSync(
      join(done, "preview.md"),
      report(basename(model), basename(resolve(out)), gltf, counts, stl),
    );
    mkdirSync(out, { recursive: true });
    for (const name of ["views.png", "turntable.mp4", "preview.md"])
      writeFileSync(join(out, name), readFileSync(join(done, name)), {
        flag: "wx",
      });
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      size: { type: "string", default: "480" },
      frames: { type: "string", default: "72" },
      samples: { type: "string", default: "16" },
      "stl-triangles": { type: "string", default: "6000" },
    },
  });
  if (positionals.length !== 2)
    throw new Error(
      "Usage: node scripts/preview-3d.mjs <model.glb|model.gltf> <new-output-dir>",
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
  console.log(`${out}: preview.md, views.png, turntable.mp4`);
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? "").href) {
  try {
    main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
