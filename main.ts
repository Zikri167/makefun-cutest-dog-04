import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const WANTED_WIDTH = 1024;
const WANTED_HEIGHT = 1024;
const MAX_FILE_BYTES = 1048576;
const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function abort(message: string): never {
  throw new Error(message);
}

async function run(): Promise<void> {
  // The picture lives next to this entrypoint, wherever the process
  // happens to be launched from.
  const ownDir = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(ownDir, "entry.png");

  const picture = await readFile(sourcePath);

  if (picture.length === 0) {
    abort(`entry.png is empty (${sourcePath})`);
  }
  if (picture.length > MAX_FILE_BYTES) {
    abort(
      `entry.png is ${picture.length} bytes, over the ${MAX_FILE_BYTES} byte limit`,
    );
  }

  if (
    picture.length < 8 ||
    !picture.subarray(0, 8).equals(PNG_MAGIC)
  ) {
    abort("entry.png does not start with the 8-byte PNG signature");
  }

  // A PNG starts with: 8-byte signature, 4-byte chunk length,
  // 4-byte chunk type ("IHDR"), then width and height as big-endian
  // 32-bit values. The first chunk has to be IHDR.
  if (picture.length < 24) {
    abort("entry.png is too short to hold an IHDR chunk");
  }
  const firstChunk = picture.subarray(12, 16).toString("ascii");
  if (firstChunk !== "IHDR") {
    abort(`first PNG chunk is "${firstChunk}", expected "IHDR"`);
  }

  const width = picture.readUInt32BE(16);
  const height = picture.readUInt32BE(20);
  if (width !== WANTED_WIDTH || height !== WANTED_HEIGHT) {
    abort(
      `entry.png is ${width}x${height}, expected ${WANTED_WIDTH}x${WANTED_HEIGHT}`,
    );
  }

  const sourceHash = createHash("sha256").update(picture).digest("hex");

  const outDir =
    process.env.MAKEFUN_OUTPUT_DIR ??
    process.env.OUTPUT_DIR ??
    "/output";
  await mkdir(outDir, { recursive: true });

  const outPath = join(outDir, "entry.png");
  await writeFile(outPath, picture);

  // Read the copy back and make sure it matches the source exactly.
  const written = await readFile(outPath);
  const writtenHash = createHash("sha256").update(written).digest("hex");
  if (writtenHash !== sourceHash) {
    abort(
      `written entry.png sha256 ${writtenHash} does not match source ${sourceHash}`,
    );
  }
  if (written.length !== picture.length) {
    abort(
      `written entry.png is ${written.length} bytes, expected ${picture.length}`,
    );
  }

  console.log(`output: ${outPath}`);
  console.log(`bytes: ${picture.length}`);
  console.log(`dimensions: ${width}x${height}`);
  console.log(`sha256: ${sourceHash}`);
}

run().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : error);
  process.exit(1);
});
