import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { readGltf, report, turnPage } from "./preview-3d.mjs";

const SCRIPT = fileURLToPath(new URL("./preview-3d.mjs", import.meta.url));
const MAC_BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender";
const BLENDER = [process.env.BLENDER, "blender", MAC_BLENDER].find(
  (path) => path && !spawnSync(path, ["--version"]).error,
);

/** A 1 x 2 x 3 box (Y up in the file), optionally skinned to a bone that an animation turns. */
function box({ skinned = false } = {}) {
  const corners = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [
    i & 1 ? 1 : 0,
    i & 2 ? 2 : 0,
    i & 4 ? 3 : 0,
  ]);
  const faces = [
    [0, 2, 3, 1],
    [4, 5, 7, 6],
    [0, 1, 5, 4],
    [2, 6, 7, 3],
    [0, 4, 6, 2],
    [1, 3, 7, 5],
  ].flatMap(([a, b, c, d]) => [a, b, c, a, c, d]);
  const chunks = [];
  const gltf = {
    asset: { version: "2.0" },
    scene: 0,
    scenes: [{ nodes: [0] }],
    nodes: [{ mesh: 0, name: "box" }],
    materials: [{ name: "red" }, { name: "spare" }],
    meshes: [
      {
        primitives: [{ attributes: { POSITION: 0 }, indices: 1, material: 0 }],
      },
    ],
    bufferViews: [],
    accessors: [],
  };
  const add = (array, componentType, type, count, extra = {}) => {
    const bytes = Buffer.from(array.buffer);
    const padded = Buffer.concat([bytes, Buffer.alloc(-bytes.length & 3)]);
    const byteOffset = chunks.reduce((sum, c) => sum + c.length, 0);
    chunks.push(padded);
    gltf.bufferViews.push({ buffer: 0, byteOffset, byteLength: bytes.length });
    const bufferView = gltf.bufferViews.length - 1;
    gltf.accessors.push({ bufferView, componentType, type, count, ...extra });
    return gltf.accessors.length - 1;
  };
  const range = { min: [0, 0, 0], max: [1, 2, 3] };
  add(new Float32Array(corners.flat()), 5126, "VEC3", 8, range);
  add(new Uint16Array(faces), 5123, "SCALAR", faces.length);
  if (skinned) {
    const attributes = gltf.meshes[0].primitives[0].attributes;
    attributes.JOINTS_0 = add(new Uint8Array(32), 5121, "VEC4", 8);
    const weights = new Float32Array(32).map((_, i) => (i % 4 ? 0 : 1));
    attributes.WEIGHTS_0 = add(weights, 5126, "VEC4", 8);
    gltf.nodes = [
      { mesh: 0, skin: 0, name: "box" },
      { name: "bone", children: [2] },
      { name: "tip", translation: [0, 1, 0] },
    ];
    gltf.scenes[0].nodes = [0, 1];
    gltf.skins = [{ joints: [1, 2] }];
    const input = add(new Float32Array([0, 1]), 5126, "SCALAR", 2, {
      min: [0],
      max: [1],
    });
    const turn = new Float32Array([0, 0, 0, 1, 0, 1, 0, 0]);
    const output = add(turn, 5126, "VEC4", 2);
    gltf.animations = [
      {
        name: "spin|fast",
        samplers: [{ input, output }],
        channels: [{ sampler: 0, target: { node: 1, path: "rotation" } }],
      },
    ];
  }
  const bin = Buffer.concat(chunks);
  gltf.buffers = [{ byteLength: bin.length }];
  const text = JSON.stringify(gltf);
  const json = Buffer.from(text.padEnd(Math.ceil(text.length / 4) * 4));
  const u32 = (...values) => Buffer.from(new Uint32Array(values).buffer);
  const total = 12 + 8 + json.length + 8 + bin.length;
  return Buffer.concat([
    ...[Buffer.from("glTF"), u32(2, total)],
    ...[u32(json.length), Buffer.from("JSON"), json],
    ...[u32(bin.length), Buffer.from("BIN\0"), bin],
  ]);
}

function workspace(t, bytes = box()) {
  const dir = mkdtempSync(join(tmpdir(), "preview-3d-test-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const model = join(dir, "box.glb");
  writeFileSync(model, bytes);
  // The script's own temporary folder lands here, so a leftover is visible.
  const temp = join(dir, "tmp");
  mkdirSync(temp);
  return { dir, model, temp, out: join(dir, "out") };
}

const run = ({ temp }, blender, ...args) =>
  spawnSync(process.execPath, [SCRIPT, ...args], {
    encoding: "utf8",
    env: { ...process.env, TMPDIR: temp, BLENDER: blender },
  });

/** Stands in for Blender: writes what the Python script would, then exits with `status`. */
function fakeBlender({ dir }, { status = 0, counts = true } = {}) {
  const path = join(dir, "fake-blender.mjs");
  writeFileSync(
    path,
    `#!${process.execPath}
import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
const job = JSON.parse(process.argv.at(-1));
const png = (name, frames) => spawnSync("ffmpeg", ["-v", "error", "-f", "lavfi", "-i",
  "testsrc=s=" + job.size + "x" + job.size, "-frames:v", String(frames), "-start_number", "0",
  job.out + "/" + name]);
png("view-%d.png", 6);
png("turn-%04d.png", job.frames);
writeFileSync(job.out + "/mesh.stl", "solid model\\nendsolid model\\n");
if (${counts}) writeFileSync(job.out + "/counts.json", JSON.stringify({ objects: 1, vertices: 8,
  triangles: 12000, size: [1, 3, 2], blender: "0.0", stlTriangles: job.stlTriangles }));
console.error("fake blender log");
process.exit(${status});
`,
  );
  chmodSync(path, 0o755);
  return path;
}

const probe = (file) =>
  spawnSync(
    "ffprobe",
    [
      ...["-v", "error", "-count_frames", "-of", "csv=p=0", "-show_entries"],
      ...["stream=codec_name,width,height,pix_fmt,nb_read_frames", file],
    ],
    { encoding: "utf8" },
  ).stdout.trim();

test("reads what the file declares and rejects other files", (t) => {
  const { dir, model } = workspace(t, box({ skinned: true }));
  const gltf = readGltf(model);
  assert.equal(gltf.materials.length, 2);
  assert.equal(gltf.animations[0].name, "spin|fast");
  const bad = join(dir, "bad.glb");
  writeFileSync(bad, "solid not a glb, but long enough");
  assert.throws(() => readGltf(bad), /not a binary glTF/);
  writeFileSync(bad, readFileSync(model).subarray(0, 60));
  assert.throws(() => readGltf(bad), /truncated/);
});

test("the report embeds the mesh, both previews and escaped counts", () => {
  const counts = {
    ...{ objects: 1, vertices: 8, triangles: 12, stlTriangles: 12 },
    ...{ size: [1, 3, 2], blender: "5.2.1" },
  };
  const gltf = { materials: [{}], animations: [{ name: "a|b" }, {}] };
  const text = report("x.glb", "well", gltf, counts, "solid m\nendsolid m\n");
  assert.match(text, /```stl\nsolid m\nendsolid m\n```/);
  assert.match(text, /!\[Matched views[^\]]*\]\(\.\/well\/views\.png\)/);
  // GitHub shows a player only for a video in its own paragraph.
  assert.match(text, /\n\n!\[\]\(\.\/well\/turntable\.mp4\)\n\n/);
  assert.match(text, /\| Animations \| 2: a b, animation 1 \|/);
  assert.match(text, /all 12 triangles/);
  counts.triangles = 90000;
  assert.match(
    report("x.glb", "well", {}, counts, ""),
    /decimated from 90,000 to 12 triangles/,
  );
});

test("the turn page needs no script or network and escapes the name", () => {
  const page = turnPage('<b>"&.glb', [Buffer.from("a"), Buffer.from("b")]);
  assert.doesNotMatch(page, /<script|<b>|https?:|\son\w+=/i);
  assert.deepEqual(page.match(/aria-label="[^"]*"/g), [
    'aria-label="0 degrees"',
    'aria-label="180 degrees"',
  ]);
  // An angle shows before the pointer reaches the page.
  assert.equal(page.match(/ checked>/g).length, 1);
});

test("assembles the bundle, keeps the model and never overwrites", (t) => {
  const space = workspace(t);
  const before = readFileSync(space.model);
  const blender = fakeBlender(space);
  const args = [space.model, space.out, "--size", "63", "--frames", "40"];
  const first = run(space, blender, ...args);
  assert.equal(first.status, 0, first.stderr);
  assert.deepEqual(readdirSync(space.out).sort(), [
    "preview.md",
    "turn.html",
    "turntable.mp4",
    "views.png",
  ]);
  assert.match(probe(join(space.out, "views.png")), /^png,192,128,/);
  assert.equal(
    probe(join(space.out, "turntable.mp4")),
    "h264,64,64,yuv420p,40",
  );
  // 40 frames thin out to every second one, so the page stays small.
  const page = readFileSync(join(space.out, "turn.html"), "utf8");
  const images = page.match(/data:image\/jpeg;base64,[^"]+/g);
  assert.equal(new Set(images).size, 20);
  assert.deepEqual(readFileSync(space.model), before);
  assert.deepEqual(readdirSync(space.temp), []);

  writeFileSync(join(space.out, "preview.md"), "mine");
  const second = run(space, blender, ...args);
  assert.equal(second.status, 1);
  assert.match(second.stderr, /already exists/);
  assert.equal(readFileSync(join(space.out, "preview.md"), "utf8"), "mine");
});

test("a failed or unfinished Blender leaves no bundle", (t) => {
  const space = workspace(t);
  const failed = run(
    space,
    fakeBlender(space, { status: 1 }),
    ...[space.model, space.out],
  );
  assert.equal(failed.status, 1);
  assert.match(failed.stderr, /failed \(1\)[^]*fake blender log/);
  const unfinished = run(
    space,
    fakeBlender(space, { counts: false }),
    ...[space.model, space.out],
  );
  assert.equal(unfinished.status, 1);
  assert.match(unfinished.stderr, /counts\.json/);
  const missing = run(space, join(space.dir, "nope"), space.model, space.out);
  assert.match(missing.stderr, /Cannot run/);
  assert.equal(existsSync(space.out), false);
  assert.deepEqual(readdirSync(space.temp), []);
});

test("bad arguments stop before Blender", (t) => {
  const space = workspace(t);
  assert.match(run(space, "x", space.model).stderr, /Usage/);
  const zero = run(space, "x", space.model, space.out, "--frames", "0");
  assert.match(zero.stderr, /--frames takes a positive integer/);
  const spaced = run(space, "x", space.model, join(space.dir, "my out"));
  assert.match(spaced.stderr, /Name the output folder/);
});

const live = { skip: BLENDER ? false : "Blender not found" };
const fast = ["--size", "64", "--frames", "2", "--samples", "1"];
const row = (text, name) =>
  text.match(new RegExp(`\\| ${name} \\| (.*) \\|`))[1];

test("Blender renders and counts a plain box", live, (t) => {
  const space = workspace(t);
  const args = [space.model, space.out, ...fast, "--stl-triangles", "6"];
  const result = run(space, BLENDER, ...args);
  assert.equal(result.status, 0, result.stderr);
  const text = readFileSync(join(space.out, "preview.md"), "utf8");
  assert.equal(row(text, "Faces \\(triangles\\)"), "12");
  assert.equal(row(text, "Vertices"), "8");
  // Y up in the file is Z up in the report.
  assert.equal(row(text, "Size, X x Y x Z, Z up"), "1 x 3 x 2 m");
  const facets = text.match(/^facet normal .*$/gm);
  assert.ok(facets.length <= 6 && facets.length > 0, `${facets.length} facets`);
  assert.ok(facets.every((line) => !/normal -?0 -?0 -?0$/.test(line)));
  assert.match(
    probe(join(space.out, "turntable.mp4")),
    /^h264,64,64,yuv420p,2$/,
  );
});

test("Blender's bone helper shapes stay out of the counts", live, (t) => {
  const space = workspace(t, box({ skinned: true }));
  const result = run(space, BLENDER, space.model, space.out, ...fast);
  assert.equal(result.status, 0, result.stderr);
  const text = readFileSync(join(space.out, "preview.md"), "utf8");
  assert.equal(row(text, "Mesh objects"), "1");
  assert.equal(row(text, "Faces \\(triangles\\)"), "12");
  assert.equal(row(text, "Skins"), "1");
  assert.equal(row(text, "Animations"), "1: spin fast");
});

test("a file Blender cannot import fails the preview", live, (t) => {
  const bytes = box();
  // Valid JSON, but the index accessor points at a buffer view that does not exist.
  const at = bytes.indexOf('"bufferView":1');
  bytes.write('"bufferView":9', at);
  const space = workspace(t, bytes);
  const result = run(space, BLENDER, space.model, space.out, ...fast);
  assert.equal(result.status, 1);
  assert.equal(existsSync(space.out), false);
});
