// news-image-20261128 entry (Node 22+, standard library only).
// The image is entry.png beside this file: rendered deterministically by
// render.py from the 50 verified stories in STORIES.md. This program copies
// it to /output/entry.png and verifies the copy, so a truncated or swapped
// file can never reach the judge silently.
//
// The gate takes a whole PNG of at most 1 MiB at 1024 by 1024 pixels, and
// the judge sees exactly the bytes copied.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

// The rendered broadsheet, 1024x1024, 189054 bytes.
const EXPECTED_SHA256 =
  '9d6adabd99fabe8895d3e97b9b13bac04abc9dd6b2bc8705e5e52c34b59fb4cb';
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1024 * 1024;
const PNG_MAGIC = '89504e470d0a1a0a';

function fail(message: string): never {
  throw new Error(message);
}

function verifyPng(bytes: Buffer): void {
  if (bytes.length < 33) fail('entry.png is too short to be a PNG file');
  if (bytes.subarray(0, 8).toString('hex') !== PNG_MAGIC) {
    fail('entry.png is not a PNG file');
  }
  if (bytes.length > MAX_BYTES) {
    fail(`entry.png is ${bytes.length} bytes, over the 1 MiB gate`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    fail(`entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
  }
  const sha256 = createHash('sha256').update(bytes).digest('hex');
  if (sha256 !== EXPECTED_SHA256) {
    fail(`entry.png sha256 mismatch: got ${sha256}`);
  }
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, 'entry.png');
// Copy first, then verify the copy on disk (not the source): the bytes
// the judge receives are the bytes that were checked.
copyFileSync(new URL('./entry.png', import.meta.url), outPath);
verifyPng(readFileSync(outPath));
console.log(
  `wrote ${outPath} (${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}, ` +
    `sha256 ${EXPECTED_SHA256.slice(0, 12)}...)`,
);
