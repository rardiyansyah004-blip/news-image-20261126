// Entry runner: copies the pre-rendered entry.png into the make.fun output dir.
// Stdlib only; deterministic (byte-for-byte copy, no timestamps).
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  console.error("MAKEFUN_OUTPUT_DIR is not set");
  process.exit(1);
}

const png = readFileSync(sourcePath);
if (png.length > 1024 * 1024) {
  console.error(`entry.png is ${png.length} bytes, over the 1 MiB limit`);
  process.exit(1);
}

// PNG header: 8-byte signature, then the IHDR chunk; width/height are the
// first two big-endian uint32s of the IHDR data, at offsets 16 and 20.
if (
  png.length < 24 ||
  png.subarray(12, 16).toString("latin1") !== "IHDR"
) {
  console.error("entry.png is not a valid PNG (missing IHDR chunk)");
  process.exit(1);
}
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  console.error(`entry.png is ${width}x${height}, expected 1024x1024`);
  process.exit(1);
}

const sha256 = createHash("sha256").update(png).digest("hex");

mkdirSync(outDir, { recursive: true });
const destPath = join(outDir, "entry.png");
copyFileSync(sourcePath, destPath);
if (statSync(destPath).size !== png.length) {
  console.error("copied file size does not match entry.png");
  process.exit(1);
}

console.log(`entry.png: ${png.length} bytes, sha256 ${sha256}`);
