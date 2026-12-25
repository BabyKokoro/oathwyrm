// Turns the binary files of a finished build into text, for hosts that only serve web file types: node tools/text-build.mjs <folder>
import { readdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs'; import { join } from 'node:path';
const dir = join(process.argv[2], 'assets');
for (const f of readdirSync(dir)) { const p = join(dir, f); if (f.endsWith('.woff')) rmSync(p); else if (/\.(glb|bin|mp3)$/.test(f)) { writeFileSync(p + '.txt', readFileSync(p).toString('base64')); rmSync(p); } }
rmSync(join(process.argv[2], 'manifest.webmanifest')); const i = join(process.argv[2], 'index.html');
writeFileSync(i, readFileSync(i, 'utf8').replace(/<link rel="(manifest|apple-touch-icon)"[^>]*>\n?/g, ''));
