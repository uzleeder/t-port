/**
 * Converts the regional guide illustrations (T-Port_All_122_Images.zip) into web images.
 *
 *   node scripts/build_guide_images.mjs <unzipped folder>
 *
 * Reads scripts/guide_images.json (place -> illustration) and writes 1280px WebP files to
 * frontend/public/images/guide/<region>/<place>.webp. Run from the repository root; uses the
 * frontend's sharp.
 */
import { mkdirSync, readdirSync, readFileSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const sharp = createRequire(join(ROOT, "frontend/package.json"))("sharp");
const src = process.argv[2];
if (!src) throw new Error("usage: node scripts/build_guide_images.mjs <unzipped folder>");

const map = JSON.parse(readFileSync(join(ROOT, "scripts/guide_images.json"), "utf8"));
const originals = readdirSync(join(src, "Original_Illustrations"));
const find = (id) =>
  /^\d{3}$/.test(id)
    ? join(src, "Original_Illustrations", originals.find((f) => f.startsWith(`${id}_`)))
    : join(src, "Samarkand_Updates", `${id}.png`);

let total = 0;
for (const [key, id] of Object.entries(map)) {
  if (key.startsWith("_")) continue;
  const out = join(ROOT, "frontend/public/images/guide", `${key}.webp`);
  mkdirSync(dirname(out), { recursive: true });
  await sharp(find(id)).resize({ width: 1280, height: 720, fit: "cover" }).webp({ quality: 74 }).toFile(out);
  total += statSync(out).size;
}
console.log(`wrote ${Object.keys(map).length - 1} images, ${(total / 1024 / 1024).toFixed(1)} MB`);
