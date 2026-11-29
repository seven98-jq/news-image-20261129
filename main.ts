import { execFileSync } from "node:child_process";
import { mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Entry point for the make.fun "Sum up 29 November's world news in
// one image" bounty. Runs draw.py (Pillow, no network, no external
// images) and writes entry.png (1024x1024, under 1 MiB) into
// $MAKEFUN_OUTPUT_DIR (default "out"). Running it twice produces
// byte-identical output.
const dir = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const outPath = join(dir, outDir);

mkdirSync(outPath, { recursive: true });
execFileSync("python3", ["draw.py"], {
  cwd: dir,
  env: { ...process.env, MAKEFUN_OUTPUT_DIR: outDir },
  stdio: "inherit",
});
console.log(`wrote ${join(outDir, "entry.png")}`);
