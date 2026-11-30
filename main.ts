// Cutest Dog Picture Showdown — entrypoint (program/v1).
//
// The picture is pre-rendered at build time and committed as entry.png
// next to this file. At grading time this script only copies that file
// into the output directory and validates it. It never runs the
// renderer, never spawns a subprocess, and never touches the network:
// the grading sandbox is read-only, has no python3, and gives the
// program 60 seconds on 1 CPU.

import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");

function fail(message) {
  console.error(`entry: ${message}`);
  process.exit(1);
}

const outDir =
  process.env.MAKEFUN_OUTPUT_DIR || process.env.OUTPUT_DIR || "/output";

let png;
try {
  png = readFileSync(SOURCE);
} catch {
  fail(`cannot read ${SOURCE}`);
}

// Validate the PNG before writing anything out.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (png.length < 33 || !png.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("entry.png is not a PNG file");
}
if (png.toString("ascii", 12, 16) !== "IHDR") {
  fail("entry.png has no IHDR chunk");
}
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}
if (png.length > 1024 * 1024) {
  fail(`entry.png is ${png.length} bytes, over the 1 MiB limit`);
}

try {
  mkdirSync(outDir, { recursive: true });
} catch {
  fail(`cannot create output directory ${outDir}`);
}

const target = join(outDir, "entry.png");
try {
  // Write fresh content rather than relying on copy semantics.
  writeFileSync(target, png);
} catch {
  fail(`cannot write ${target}`);
}

// Prove the write landed intact.
const written = readFileSync(target);
if (!written.equals(png)) {
  fail("output differs from entry.png");
}

console.log(`entry: wrote ${target} (${png.length} bytes, 1024x1024 PNG)`);
