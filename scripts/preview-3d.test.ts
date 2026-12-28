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
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "vitest";
import { buildReport, readGltf, report, turnPage } from "./preview-3d.mjs";

const SCRIPT = fileURLToPath(new URL("./preview-3d.mjs", import.meta.url));
const MAC_BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender";
const BLENDER = [process.env.BLENDER, "blender", MAC_BLENDER].find(
  (path) => path && !spawnSync(path, ["--version"]).error,
);

/** One white pixel. */
const PNG = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4//8/AAX+Av4N70a4AAAAAElFTkSuQmCC",
  "base64",
);

/**
 * A red 1 x 2 x 3 box (Y up in the file), optionally skinned to a bone that an animation turns,
 * sent `moves` meters along X between frames 1 and 2, textured with `image`, or shrunk to two far `specks`.
 */
function box({ skinned = false, moves = 0, image, specks = false } = {}) {
  let corners = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [
    i & 1 ? 1 : 0,
    i & 2 ? 2 : 0,
    i & 4 ? 3 : 0,
  ]);
  let faces = [
    [0, 2, 3, 1],
    [4, 5, 7, 6],
    [0, 1, 5, 4],
    [2, 6, 7, 3],
    [0, 4, 6, 2],
    [1, 3, 7, 5],
  ].flatMap(([a, b, c, d]) => [a, b, c, a, c, d]);
  if (specks) {
    const [near, far] = [1e-7, [1, 0, 0]];
    corners = [[0, 0, 0], [near, 0, 0], [0, near, 0], far, far, far];
    faces = [0, 1, 2, 3, 4, 5];
  }
  const chunks = [];
  const gltf = {
    asset: { version: "2.0" },
    scene: 0,
    scenes: [{ nodes: [0] }],
    nodes: [{ mesh: 0, name: "box" }],
    materials: [
      {
        name: "red",
        pbrMetallicRoughness: {
          baseColorFactor: [1, 0, 0, 1],
          metallicFactor: 0,
        },
      },
      { name: "spare" },
    ],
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
  add(new Float32Array(corners.flat()), 5126, "VEC3", corners.length, range);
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
  if (moves) {
    const range = { min: [1 / 24], max: [2 / 24] };
    const input = add(
      new Float32Array([1 / 24, 2 / 24]),
      5126,
      "SCALAR",
      2,
      range,
    );
    const path = new Float32Array([0, 0, 0, moves, 0, 0]);
    const output = add(path, 5126, "VEC3", 2);
    gltf.animations = [
      {
        name: "slide",
        samplers: [{ input, output }],
        channels: [{ sampler: 0, target: { node: 0, path: "translation" } }],
      },
    ];
  }
  if (image) {
    const uv = add(new Float32Array(16), 5126, "VEC2", 8);
    gltf.meshes[0].primitives[0].attributes.TEXCOORD_0 = uv;
    const byteOffset = chunks.reduce((sum, c) => sum + c.length, 0);
    chunks.push(Buffer.concat([image, Buffer.alloc(-image.length & 3)]));
    gltf.bufferViews.push({ buffer: 0, byteOffset, byteLength: image.length });
    const bufferView = gltf.bufferViews.length - 1;
    gltf.images = [{ name: "paint", mimeType: "image/png", bufferView }];
    gltf.textures = [{ source: 0 }];
    gltf.materials[0].pbrMetallicRoughness.baseColorTexture = { index: 0 };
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
  t.onTestFinished(() => rmSync(dir, { recursive: true, force: true }));
  const model = join(dir, "box.glb");
  writeFileSync(model, bytes);
  // The script's own temporary folder lands here, so a leftover is visible.
  const temp = join(dir, "tmp");
  mkdirSync(temp);
  return { dir, model, temp, out: join(dir, "out") };
}

const run = ({ temp, path = process.env.PATH }, blender, ...args) =>
  spawnSync(process.execPath, [SCRIPT, ...args], {
    encoding: "utf8",
    env: { ...process.env, PATH: path, TMPDIR: temp, BLENDER: blender },
  });

/** Where the model shows in one square tile or frame, below the label, and its mean color. */
function shape(file, size, { tile = 0, frame = 0 } = {}) {
  const at = `${(tile % 3) * size}:${Math.floor(tile / 3) * size}`;
  const filter = `select=eq(n\\,${frame}),crop=${size}:${size}:${at}`;
  const { stdout } = spawnSync("ffmpeg", [
    ...["-v", "error", "-i", file, "-vf", filter, "-frames:v", "1"],
    ...["-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
  ]);
  assert.equal(stdout.length, size * size * 3);
  const corner = stdout.subarray(-3);
  const hits = [];
  for (let i = 15 * size; i < size * size; i++) {
    const rgb = [...stdout.subarray(i * 3, i * 3 + 3)];
    if (rgb.some((c, k) => Math.abs(c - corner[k]) > 24))
      hits.push([i % size, Math.floor(i / size), ...rgb]);
  }
  const column = (k) => hits.map((hit) => hit[k]);
  const span = (k) => Math.max(...column(k)) - Math.min(...column(k)) + 1;
  const mean = (k) => column(k).reduce((a, b) => a + b, 0) / hits.length;
  return hits.length
    ? { width: span(0), height: span(1), red: mean(2) - mean(3) }
    : { width: 0, height: 0, red: 0 };
}

const near = (actual, expected, what) =>
  assert.ok(
    Math.abs(actual - expected) <= 5,
    `${what}: ${actual}, expected about ${expected}`,
  );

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
  const gltf = {
    materials: [{}],
    animations: [{ name: "a|b`![x](//x.y)" }, {}],
  };
  const text = report("x.glb", "well", gltf, counts, "solid m\nendsolid m\n");
  assert.match(text, /```stl\nsolid m\nendsolid m\n```/);
  assert.match(text, /!\[Matched views[^\]]*\]\(\.\/well\/views\.png\)/);
  // GitHub shows a player only for a video in its own paragraph.
  assert.match(text, /\n\n!\[\]\(\.\/well\/turntable\.mp4\)\n\n/);
  assert.match(
    text,
    /\| Animations \| 2: `a b !\[x\]\(\/\/x\.y\)`, `animation 1` \|/,
  );
  assert.match(text, /all 12 triangles/);
  counts.triangles = 90000;
  assert.match(
    report("x.glb", "well", {}, counts, ""),
    /reduced from 90,000 to 12 triangles/,
  );
});

test("the turn page needs no script or network and escapes the name", () => {
  const pictures = [Buffer.from("a"), Buffer.from("b")];
  const page = turnPage('<b>"&.glb', pictures, 90);
  assert.doesNotMatch(page, /<script|<b>|https?:|\son\w+=/i);
  assert.deepEqual(page.match(/aria-label="[^"]*"/g), [
    'aria-label="0 degrees"',
    'aria-label="90 degrees"',
  ]);
  // An angle shows before the pointer reaches the page.
  assert.equal(page.match(/ checked>/g).length, 1);
});

test("assembles the bundle, keeps the model and never overwrites", (t) => {
  const space = workspace(t);
  const before = readFileSync(space.model);
  const blender = fakeBlender(space);
  const args = [space.model, space.out, "--size", "63", "--frames", "41"];
  const first = run(space, blender, ...args);
  assert.equal(first.status, 0, first.stderr);
  assert.deepEqual(readdirSync(space.out).sort(), [
    "preview.md",
    "turn.html",
    "turntable.mp4",
    "views.png",
  ]);
  assert.match(
    readFileSync(join(space.out, "preview.md"), "utf8"),
    /reduced from 12,000 to 1,500 triangles/,
  );
  assert.match(probe(join(space.out, "views.png")), /^png,192,128,/);
  assert.equal(
    probe(join(space.out, "turntable.mp4")),
    "h264,64,64,yuv420p,41",
  );
  // 41 frames thin out to every second one, so the page stays small.
  const page = readFileSync(join(space.out, "turn.html"), "utf8");
  const images = page.match(/data:image\/jpeg;base64,[^"]+/g);
  assert.equal(new Set(images).size, 21);
  // The last strip shows frame 40 of 41, not the last of 21 even steps (343 degrees).
  assert.equal(
    page.match(/aria-label="[^"]*"/g).at(-1),
    'aria-label="351 degrees"',
  );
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

test("a failing ffmpeg leaves no bundle", (t) => {
  const space = workspace(t);
  const bin = join(space.dir, "bin");
  mkdirSync(bin);
  const real = spawnSync("sh", ["-c", "command -v ffmpeg"], {
    encoding: "utf8",
  }).stdout.trim();
  writeFileSync(
    join(bin, "ffmpeg"),
    `#!/bin/sh
case "$*" in *libx264*) echo "fake ffmpeg log" >&2; exit 1 ;; esac
exec "${real}" "$@"
`,
  );
  chmodSync(join(bin, "ffmpeg"), 0o755);
  const path = `${bin}:${process.env.PATH}`;
  const blender = fakeBlender(space);
  const args = [space.model, space.out, "--size", "64", "--frames", "2"];
  const result = run({ ...space, path }, blender, ...args);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /ffmpeg failed \(1\)[^]*fake ffmpeg log/);
  assert.equal(existsSync(space.out), false);
});

test("the report takes every preview once and never keeps a stale one", (t) => {
  const { dir } = workspace(t);
  const mesh = (name) => `### ${name}\n\nsolid model\n`;
  for (const name of ["well", "barrel"]) {
    mkdirSync(join(dir, name));
    writeFileSync(join(dir, name, "preview.md"), mesh(name));
    writeFileSync(join(dir, name, "views.png"), "png");
    writeFileSync(join(dir, name, "turntable.mp4"), "mp4");
  }
  const out = join(dir, "report.md");
  const build = (draft) => {
    writeFileSync(join(dir, "draft.md"), draft);
    return buildReport(dir);
  };
  const good = "# T\n\n3D-PREVIEW well\n\n3D-PREVIEW barrel\r\n\nend\n";
  const mark =
    "<!-- Built from draft.md by scripts/preview-3d.mjs --report -->";
  const built = `${mark}\n# T\n\n${mesh("well")}\n${mesh("barrel")}\nend\n`;
  build(good);
  assert.equal(readFileSync(out, "utf8"), built);
  const bad = {
    "no marker": ["# T\n", /no 3D-PREVIEW line$/],
    "forgotten mesh": ["3D-PREVIEW well\n", /line for barrel/],
    repeated: ["3D-PREVIEW well\n3D-PREVIEW well\n", /bad or repeated/],
    indented: [good.replace("3D-PREVIEW b", "- 3D-PREVIEW b"), /bad or rep/],
    misspelled: [good.replace("barrel", "barel"), /barel has no preview\.md/],
  };
  for (const [name, [draft, error]] of Object.entries(bad)) {
    build(good);
    assert.throws(() => build(draft), error, name);
    assert.equal(existsSync(out), false, `${name} kept the old report`);
  }
  for (const file of ["preview.md", "views.png", "turntable.mp4"]) {
    const path = join(dir, "well", file);
    const bytes = readFileSync(path);
    writeFileSync(path, "");
    assert.throws(() => build(good), new RegExp(`well has no ${file}`));
    rmSync(path);
    assert.throws(() => build(good), new RegExp(`well has no ${file}`));
    assert.throws(() => build("3D-PREVIEW barrel\n"), /line for well/);
    writeFileSync(path, bytes);
  }
  const byHand = "By hand, with its own mesh:\n\nsolid model\n";
  writeFileSync(out, byHand);
  assert.throws(() => build(good), /rename it draft\.md/);
  assert.equal(readFileSync(out, "utf8"), byHand);
  rmSync(out);
  const cli = spawnSync(process.execPath, [SCRIPT, "--report", dir]);
  assert.equal(cli.status, 0);
  assert.equal(readFileSync(out, "utf8"), built);
});

test("bad arguments stop before Blender", (t) => {
  const space = workspace(t);
  assert.match(run(space, "x", space.model).stderr, /Usage/);
  const link = join(space.dir, "link.mjs");
  symlinkSync(SCRIPT, link);
  assert.equal(spawnSync(process.execPath, [link]).status, 1);
  const zero = run(space, "x", space.model, space.out, "--frames", "0");
  assert.match(zero.stderr, /--frames takes a positive integer/);
  const spaced = run(space, "x", space.model, join(space.dir, "my out"));
  assert.match(spaced.stderr, /Name the output folder/);
});

// blender-core.yml fails when one of these skips.
const live = { skip: !BLENDER };
const SIZE = 128;
const fast = ["--size", String(SIZE), "--frames", "2", "--samples", "1"];
const row = (text, name) =>
  text.match(new RegExp(`\\| ${name} \\| (.*) \\|`))[1];

test("Blender shows a plain box from every side", live, (t) => {
  const space = workspace(t);
  const args = [space.model, space.out, ...fast, "--frames", "4"];
  const result = run(space, BLENDER, ...args);
  assert.equal(result.status, 0, result.stderr);
  const text = readFileSync(join(space.out, "preview.md"), "utf8");
  assert.equal(row(text, "Faces \\(triangles\\)"), "12");
  assert.equal(row(text, "Vertices"), "8");
  // Y up in the file is Z up in the report.
  assert.equal(row(text, "Size, X x Y x Z, Z up"), "1 x 3 x 2 m");

  // The camera frames 2.1 radii, so one meter covers this many pixels.
  const meter = SIZE / (2.1 * Math.hypot(1, 2, 3) * 0.5);
  const views = join(space.out, "views.png");
  const sides = { front: [1, 2], side: [3, 2], back: [1, 2], top: [1, 3] };
  Object.entries(sides).forEach(([name, [width, height]], tile) => {
    const seen = shape(views, SIZE, { tile });
    near(seen.width, width * meter, `${name} width`);
    near(seen.height, height * meter, `${name} height`);
  });
  assert.ok(shape(views, SIZE, { tile: 4 }).red > 60, "the color shows");
  const clay = shape(views, SIZE, { tile: 5 });
  assert.ok(clay.width > 40 && Math.abs(clay.red) < 10, "the clay is gray");

  const turntable = join(space.out, "turntable.mp4");
  assert.equal(probe(turntable), `h264,${SIZE},${SIZE},yuv420p,4`);
  near(shape(turntable, SIZE).width, meter, "turntable at 0 degrees");
  const quarter = shape(turntable, SIZE, { frame: 1 });
  near(quarter.width, 3 * meter, "turntable at 90 degrees");

  const points = [...text.matchAll(/^vertex (\S+) (\S+) (\S+)$/gm)];
  const spans = [1, 2, 3].map((axis) => {
    const values = points.map((point) => Number(point[axis]));
    return Math.max(...values) - Math.min(...values);
  });
  assert.ok(Math.abs(spans[1] / spans[0] - 3) < 0.01, `${spans}`);
  assert.ok(Math.abs(spans[2] / spans[0] - 2) < 0.01, `${spans}`);
  assert.equal(text.match(/^facet normal /gm).length, 12);
  assert.doesNotMatch(text, /^facet normal -?0 -?0 -?0$/m);
});

test("Blender's bone helper shapes stay out of the counts", live, (t) => {
  const space = workspace(t, box({ skinned: true }));
  const args = [space.model, space.out, ...fast, "--stl-triangles", "6"];
  const result = run(space, BLENDER, ...args);
  assert.equal(result.status, 0, result.stderr);
  const text = readFileSync(join(space.out, "preview.md"), "utf8");
  assert.equal(row(text, "Mesh objects"), "1");
  assert.equal(row(text, "Faces \\(triangles\\)"), "12");
  assert.equal(row(text, "Skins"), "1");
  assert.equal(row(text, "Animations"), "1: `spin fast`");
  const facets = text.match(/^facet normal /gm).length;
  assert.ok(facets <= 6, `${facets} facets`);
});

test("a model that moves stays in the turntable", live, (t) => {
  const space = workspace(t, box({ moves: 8 }));
  const result = run(space, BLENDER, space.model, space.out, ...fast);
  assert.equal(result.status, 0, result.stderr);
  const turntable = join(space.out, "turntable.mp4");
  for (const frame of [0, 1])
    assert.ok(shape(turntable, SIZE, { frame }).height > 10, `frame ${frame}`);
});

test("an unreadable texture fails the preview", live, (t) => {
  const good = workspace(t, box({ image: PNG }));
  const read = run(good, BLENDER, good.model, good.out, ...fast);
  assert.equal(read.status, 0, read.stderr);
  const corrupt = Buffer.from(PNG).fill(0, 0, 24);
  const bad = workspace(t, box({ image: corrupt }));
  const broken = run(bad, BLENDER, bad.model, bad.out, ...fast);
  assert.equal(broken.status, 1);
  assert.match(broken.stderr, /could not read these textures: paint/);
  assert.equal(existsSync(bad.out), false);
});

test("an empty orbitable mesh fails the preview", live, (t) => {
  const space = workspace(t, box({ specks: true }));
  const result = run(space, BLENDER, space.model, space.out, ...fast);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /orbitable mesh is empty/);
});

test("a file Blender cannot import fails the preview", live, (t) => {
  const bytes = box();
  // Valid JSON, but the index accessor points at a buffer view that does not exist.
  const at = bytes.indexOf('"bufferView":1');
  bytes.write('"bufferView":9', at);
  const space = workspace(t, bytes);
  const result = run(space, BLENDER, space.model, space.out, ...fast);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /import_scene|io_scene_gltf2/);
  assert.equal(existsSync(space.out), false);
});
