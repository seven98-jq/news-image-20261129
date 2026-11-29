import { copyFileSync, mkdirSync, statSync } from "node:fs";

import { dirname, join, resolve } from "node:path";

import { fileURLToPath } from "node:url";


// Entry point for the make.fun "Sum up 29 November's world news in
// one image" bounty. Copies this repository's entry.png into the
// output directory. entry.png itself is drawn by draw.py (Pillow,
// no network, no external images); the entry point only copies it,
// so grading needs nothing but node. The grader sets
// MAKEFUN_OUTPUT_DIR; without it, /output is used. Running it twice
// produces byte-identical output.
const outDir = resolve(process.env.MAKEFUN_OUTPUT_DIR || "/output");

const here = dirname(fileURLToPath(import.meta.url));

const dest = join(outDir, "entry.png");


mkdirSync(outDir, { recursive: true });

copyFileSync(join(here, "entry.png"), dest);

console.log(`wrote ${dest} (${statSync(dest).size} bytes)`);
